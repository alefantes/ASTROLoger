import unittest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import Base
from app.models.catalog import (
    CatalogSource,
    CelestialObject,
    ObjectClass,
    ObjectDesignation,
    ObjectName,
)
from app.services.catalog_service import (
    catalog_map_features,
    celestial_dso_type,
    import_csv,
    merge_duplicate_catalog_objects,
    search_catalog_objects,
)


class CatalogServiceTest(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine)
        self.db.add_all([
            ObjectClass(code="cluster", display_name="Star cluster"),
            ObjectClass(code="galaxy", display_name="Galaxy"),
        ])
        sources = {
            "M": CatalogSource(code="M", display_name="Messier", object_count=1, enabled=True),
            "NGC": CatalogSource(code="NGC", display_name="NGC", object_count=1, enabled=True),
            "IC": CatalogSource(code="IC", display_name="IC", object_count=2, enabled=True),
        }
        self.db.add_all(sources.values())
        self.db.flush()

        self.db.add_all([
            self.make_object(sources["M"], "45", 56.745, 24.117, 1.2, "cluster", "Open cluster", "Pleiades"),
            self.make_object(sources["NGC"], "45", 15, 2, 5, "galaxy", "G"),
            self.make_object(sources["IC"], "45", 30, 3, 5.5, "galaxy", "G"),
            self.make_object(sources["IC"], "1234", 60, 5, 12, "galaxy", "G"),
        ])
        self.db.commit()

    @staticmethod
    def make_object(source, number, ra_deg, dec_deg, magnitude, object_class, subtype, common_name=None):
        designation = f"{source.code} {number}"
        obj = CelestialObject(
            primary_name=common_name or designation,
            object_class=object_class,
            object_subtype=subtype,
            ra_deg=ra_deg,
            dec_deg=dec_deg,
            coordinate_frame="ICRS",
            coordinate_epoch=2000.0,
            magnitude=magnitude,
        )
        obj.designations.append(ObjectDesignation(
            source=source,
            catalog_number=number,
            designation=designation,
            normalized_designation=f"{source.code}{number}",
            is_primary=True,
        ))
        if common_name:
            obj.names.append(ObjectName(
                name=common_name,
                normalized_name=common_name.casefold(),
                language="und",
                name_type="common",
            ))
        return obj

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_numeric_search_prioritizes_messier(self):
        results = search_catalog_objects(self.db, "45", 10)
        self.assertEqual(
            [(obj.catalog, obj.number) for obj in results[:3]],
            [("M", "45"), ("NGC", "45"), ("IC", "45")],
        )

    def test_catalog_designation_variants(self):
        for query in ("M45", "M 45", "М45", "М 45", "45."):
            with self.subTest(query=query):
                result = search_catalog_objects(self.db, query, 1)
                self.assertEqual((result[0].catalog, result[0].number), ("M", "45"))
        result = search_catalog_objects(self.db, "IC 1234", 1)
        self.assertEqual((result[0].catalog, result[0].number), ("IC", "1234"))

    def test_map_is_geojson_and_uses_ra_degrees(self):
        result = catalog_map_features(self.db, 6)
        self.assertEqual(result["type"], "FeatureCollection")
        messier = next(feature for feature in result["features"] if feature["id"] == "M 45")
        self.assertEqual(messier["geometry"]["coordinates"], [56.745, 24.117])
        self.assertEqual(messier["properties"]["catalog"], "M")
        self.assertEqual(messier["properties"]["type"], "oc")
        self.assertNotIn("IC 1234", [feature["id"] for feature in result["features"]])

    def test_nova_and_supernova_have_custom_map_types(self):
        self.assertEqual(celestial_dso_type("Nova"), "nova")
        self.assertEqual(celestial_dso_type("Supernova"), "sn")

    def test_import_attaches_second_catalog_to_existing_object(self):
        ngc_source = self.db.query(CatalogSource).filter_by(code="NGC").one()
        andromeda = self.make_object(
            ngc_source,
            "224",
            10.6847917,
            41.2690556,
            3.44,
            "galaxy",
            "G",
            "Andromeda Galaxy",
        )
        self.db.add(andromeda)
        self.db.commit()

        csv_content = (
            "catalog,number,common_name,ra,dec,object_type,magnitude\n"
            "M,31,Andromeda Galaxy,00 42 44,+41 16 09,Galaxy,3.4\n"
        ).encode()
        result = import_csv(self.db, csv_content, "messier.csv")

        matches = (
            self.db.query(CelestialObject)
            .join(ObjectName)
            .filter(ObjectName.normalized_name == "andromeda galaxy")
            .all()
        )
        self.assertEqual(len(matches), 1)
        self.assertEqual(result["created"], 0)
        self.assertEqual(result["linked"], 1)
        self.assertEqual(
            {(item.source.code, item.catalog_number) for item in matches[0].designations},
            {("M", "31"), ("NGC", "224")},
        )
        self.assertEqual(matches[0].catalog, "M")
        self.assertEqual(matches[0].number, "31")

    def test_import_does_not_merge_same_name_at_distant_coordinates(self):
        ngc_source = self.db.query(CatalogSource).filter_by(code="NGC").one()
        self.db.add(self.make_object(
            ngc_source,
            "999",
            120.0,
            20.0,
            5.0,
            "galaxy",
            "G",
            "Repeated Name",
        ))
        self.db.commit()

        csv_content = (
            "catalog,number,common_name,ra,dec,object_type,magnitude\n"
            "M,99,Repeated Name,01 00 00,+20 00 00,Galaxy,5.0\n"
        ).encode()
        result = import_csv(self.db, csv_content, "messier.csv")

        self.assertEqual(result["created"], 1)
        self.assertEqual(result["linked"], 0)

    def test_existing_duplicate_objects_can_be_consolidated(self):
        messier_source = self.db.query(CatalogSource).filter_by(code="M").one()
        ngc_source = self.db.query(CatalogSource).filter_by(code="NGC").one()
        self.db.add_all([
            self.make_object(
                messier_source, "31", 10.683333, 41.269167, 3.4,
                "galaxy", "Galaxy", "Andromeda Galaxy",
            ),
            self.make_object(
                ngc_source, "224", 10.684792, 41.269056, 3.44,
                "galaxy", "G", "Andromeda Galaxy",
            ),
        ])
        self.db.commit()

        preview = merge_duplicate_catalog_objects(self.db, dry_run=True)
        self.assertEqual(preview["groups"], 1)
        self.assertEqual(preview["merged"], 1)
        self.assertEqual(
            self.db.query(CelestialObject)
            .join(ObjectName)
            .filter(ObjectName.normalized_name == "andromeda galaxy")
            .count(),
            2,
        )

        result = merge_duplicate_catalog_objects(self.db, dry_run=False)
        self.db.commit()
        self.assertEqual(result["merged"], 1)
        merged = (
            self.db.query(CelestialObject)
            .join(ObjectName)
            .filter(ObjectName.normalized_name == "andromeda galaxy")
            .one()
        )
        self.assertEqual(
            {(item.source.code, item.catalog_number) for item in merged.designations},
            {("M", "31"), ("NGC", "224")},
        )
        self.assertEqual((merged.catalog, merged.number), ("M", "31"))

    def test_close_objects_from_same_catalog_are_not_consolidated(self):
        ngc_source = self.db.query(CatalogSource).filter_by(code="NGC").one()
        self.db.add_all([
            self.make_object(
                ngc_source, "4038", 180.4708, -18.8676, 10.7,
                "galaxy", "G", "Antennae Galaxies",
            ),
            self.make_object(
                ngc_source, "4039", 180.4729, -18.8862, 11.1,
                "galaxy", "G", "Antennae Galaxies",
            ),
        ])
        self.db.commit()

        result = merge_duplicate_catalog_objects(self.db, dry_run=True)
        self.assertEqual(result["groups"], 0)
        self.assertEqual(result["merged"], 0)

    def test_messier_object_only_merges_with_nearest_catalog_match(self):
        messier_source = self.db.query(CatalogSource).filter_by(code="M").one()
        ngc_source = self.db.query(CatalogSource).filter_by(code="NGC").one()
        self.db.add_all([
            self.make_object(
                messier_source, "102", 100.0, 40.0, 9.9,
                "galaxy", "G", None,
            ),
            self.make_object(
                ngc_source, "5866", 100.01, 40.0, 10.0,
                "galaxy", "G", None,
            ),
            self.make_object(
                ngc_source, "5867", 100.02, 40.0, 11.0,
                "galaxy", "G", None,
            ),
        ])
        self.db.commit()

        preview = merge_duplicate_catalog_objects(self.db, dry_run=True)
        self.assertEqual(preview["groups"], 1)
        self.assertEqual(preview["merged"], 1)
        self.assertEqual(
            set(preview["details"][0]["designations"]),
            {"M 102", "NGC 5866"},
        )


if __name__ == "__main__":
    unittest.main()
