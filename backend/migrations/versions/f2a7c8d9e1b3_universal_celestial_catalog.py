"""create universal celestial object catalog

Revision ID: f2a7c8d9e1b3
Revises: c4d9a78e2f10
Create Date: 2026-07-04
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f2a7c8d9e1b3"
down_revision: Union[str, Sequence[str], None] = "c4d9a78e2f10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "object_classes",
        sa.Column("code", sa.String(), nullable=False),
        sa.Column("display_name", sa.String(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("code"),
    )
    op.bulk_insert(
        sa.table(
            "object_classes",
            sa.column("code", sa.String()),
            sa.column("display_name", sa.String()),
            sa.column("description", sa.Text()),
        ),
        [
            {"code": "star", "display_name": "Star", "description": None},
            {"code": "galaxy", "display_name": "Galaxy", "description": None},
            {"code": "nebula", "display_name": "Nebula", "description": None},
            {"code": "cluster", "display_name": "Star cluster", "description": None},
            {"code": "quasar", "display_name": "Quasar", "description": None},
            {"code": "black_hole", "display_name": "Black hole", "description": None},
            {"code": "other", "display_name": "Other", "description": None},
        ],
    )

    op.create_table(
        "celestial_objects",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("primary_name", sa.String(), nullable=True),
        sa.Column("object_class", sa.String(), nullable=False),
        sa.Column("object_subtype", sa.String(), nullable=True),
        sa.Column("ra_deg", sa.Float(), nullable=False),
        sa.Column("dec_deg", sa.Float(), nullable=False),
        sa.Column("coordinate_frame", sa.String(), nullable=False),
        sa.Column("coordinate_epoch", sa.Float(), nullable=False),
        sa.Column("constellation", sa.String(), nullable=True),
        sa.Column("magnitude", sa.Float(), nullable=True),
        sa.Column("magnitude_band", sa.String(), nullable=True),
        sa.Column("distance_pc", sa.Float(), nullable=True),
        sa.Column("redshift", sa.Float(), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint("ra_deg >= 0 AND ra_deg < 360", name="ck_celestial_objects_ra"),
        sa.CheckConstraint("dec_deg >= -90 AND dec_deg <= 90", name="ck_celestial_objects_dec"),
        sa.CheckConstraint("distance_pc IS NULL OR distance_pc >= 0", name="ck_celestial_objects_distance"),
        sa.ForeignKeyConstraint(["object_class"], ["object_classes.code"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    for column in (
        "id", "object_class", "object_subtype", "ra_deg", "dec_deg",
        "constellation", "magnitude",
    ):
        op.create_index(f"ix_celestial_objects_{column}", "celestial_objects", [column])

    op.add_column("catalog_sources", sa.Column("source_url", sa.String(), nullable=True))
    op.add_column("catalog_sources", sa.Column("version", sa.String(), nullable=True))
    op.add_column("catalog_sources", sa.Column("object_class", sa.String(), nullable=True))
    op.add_column("catalog_sources", sa.Column("metadata_json", sa.JSON(), nullable=True))
    op.create_index("ix_catalog_sources_object_class", "catalog_sources", ["object_class"])

    op.create_table(
        "object_designations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("object_id", sa.Integer(), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("catalog_number", sa.String(), nullable=False),
        sa.Column("designation", sa.String(), nullable=False),
        sa.Column("normalized_designation", sa.String(), nullable=False),
        sa.Column("is_primary", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(["object_id"], ["celestial_objects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["catalog_sources.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_id", "catalog_number", name="uq_designation_source_number"),
        sa.UniqueConstraint(
            "source_id", "normalized_designation", name="uq_designation_source_normalized"
        ),
    )
    for column in ("id", "object_id", "source_id", "designation", "normalized_designation"):
        op.create_index(f"ix_object_designations_{column}", "object_designations", [column])
    op.create_index(
        "uq_object_primary_designation",
        "object_designations",
        ["object_id"],
        unique=True,
        sqlite_where=sa.text("is_primary = 1"),
    )

    op.create_table(
        "object_names",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("object_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("normalized_name", sa.String(), nullable=False),
        sa.Column("language", sa.String(), nullable=False),
        sa.Column("name_type", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["object_id"], ["celestial_objects.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("object_id", "name", "language", name="uq_object_name_language"),
    )
    for column in ("id", "object_id", "name", "normalized_name"):
        op.create_index(f"ix_object_names_{column}", "object_names", [column])

    op.create_table(
        "favorite_objects",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("object_id", sa.Integer(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["object_id"], ["celestial_objects.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("object_id"),
    )
    op.create_index("ix_favorite_objects_id", "favorite_objects", ["id"])
    op.create_index("ix_favorite_objects_object_id", "favorite_objects", ["object_id"], unique=True)

    # Preserve existing catalog rows when upgrading a populated database.
    op.execute(sa.text("""
        INSERT INTO celestial_objects (
            id, primary_name, object_class, object_subtype, ra_deg, dec_deg,
            coordinate_frame, coordinate_epoch,
            magnitude, magnitude_band, created_at, updated_at
        )
        SELECT
            id,
            COALESCE(NULLIF(common_name, ''), NULLIF(name, ''), catalog || ' ' || number),
            CASE
                WHEN lower(COALESCE(object_type, '')) IN ('*', '**', 'nova', 'double star') THEN 'star'
                WHEN lower(COALESCE(object_type, '')) LIKE '%gal%' OR object_type IN ('G', 'GPair', 'GTrpl', 'GGroup') THEN 'galaxy'
                WHEN lower(COALESCE(object_type, '')) IN ('qso', 'quasar') THEN 'quasar'
                WHEN lower(COALESCE(object_type, '')) LIKE '%black hole%' THEN 'black_hole'
                WHEN lower(COALESCE(object_type, '')) LIKE '%neb%' OR object_type IN ('PN', 'HII', 'Cl+N', 'RfN', 'EmN', 'SNR') THEN 'nebula'
                WHEN lower(COALESCE(object_type, '')) LIKE '%cluster%' OR object_type IN ('OCl', 'GCl', '*Ass') THEN 'cluster'
                ELSE 'other'
            END,
            object_type,
            ra_decimal * 15.0,
            dec_decimal,
            'ICRS',
            2000.0,
            magnitude,
            'V',
            CURRENT_TIMESTAMP,
            CURRENT_TIMESTAMP
        FROM catalog_objects
        WHERE ra_decimal IS NOT NULL AND dec_decimal IS NOT NULL
    """))

    op.execute(sa.text("""
        INSERT INTO object_designations (
            object_id, source_id, catalog_number, designation,
            normalized_designation, is_primary
        )
        SELECT
            o.id, s.id, o.number, o.catalog || ' ' || o.number,
            upper(replace(o.catalog || o.number, ' ', '')), 1
        FROM catalog_objects AS o
        JOIN catalog_sources AS s ON s.code = o.catalog
        JOIN celestial_objects AS c ON c.id = o.id
    """))

    op.execute(sa.text("""
        INSERT INTO object_names (object_id, name, normalized_name, language, name_type)
        SELECT id, common_name, lower(trim(common_name)), 'und', 'common'
        FROM catalog_objects
        WHERE common_name IS NOT NULL AND trim(common_name) <> ''
          AND id IN (SELECT id FROM celestial_objects)
    """))

    with op.batch_alter_table("sessions") as batch_op:
        batch_op.add_column(sa.Column("celestial_object_id", sa.Integer(), nullable=True))
        batch_op.create_index("ix_sessions_celestial_object_id", ["celestial_object_id"])
        batch_op.create_foreign_key(
            "fk_sessions_celestial_object_id",
            "celestial_objects",
            ["celestial_object_id"],
            ["id"],
            ondelete="SET NULL",
        )
    op.execute(sa.text("""
        UPDATE sessions
        SET celestial_object_id = catalog_object_id
        WHERE catalog_object_id IN (SELECT id FROM celestial_objects)
    """))
    with op.batch_alter_table("sessions") as batch_op:
        batch_op.drop_constraint("fk_sessions_catalog_object_id", type_="foreignkey")
        batch_op.drop_index("ix_sessions_catalog_object_id")
        batch_op.drop_column("catalog_object_id")

    op.drop_index("ix_catalog_objects_id", table_name="catalog_objects")
    op.drop_table("catalog_objects")


def downgrade() -> None:
    op.create_table(
        "catalog_objects",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("catalog", sa.String(), nullable=False),
        sa.Column("number", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=True),
        sa.Column("common_name", sa.String(), nullable=True),
        sa.Column("ra", sa.String(), nullable=True),
        sa.Column("dec", sa.String(), nullable=True),
        sa.Column("ra_decimal", sa.Float(), nullable=True),
        sa.Column("dec_decimal", sa.Float(), nullable=True),
        sa.Column("object_type", sa.String(), nullable=True),
        sa.Column("magnitude", sa.Float(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_catalog_objects_id", "catalog_objects", ["id"])
    op.execute(sa.text("""
        INSERT INTO catalog_objects (
            id, catalog, number, name, common_name, ra_decimal, dec_decimal,
            object_type, magnitude
        )
        SELECT
            o.id, s.code, d.catalog_number, replace(d.designation, ' ', ''),
            o.primary_name, o.ra_deg / 15.0, o.dec_deg, o.object_subtype, o.magnitude
        FROM celestial_objects AS o
        JOIN object_designations AS d ON d.object_id = o.id AND d.is_primary = 1
        JOIN catalog_sources AS s ON s.id = d.source_id
    """))

    with op.batch_alter_table("sessions") as batch_op:
        batch_op.add_column(sa.Column("catalog_object_id", sa.Integer(), nullable=True))
        batch_op.create_index("ix_sessions_catalog_object_id", ["catalog_object_id"])
        batch_op.create_foreign_key(
            "fk_sessions_catalog_object_id",
            "catalog_objects",
            ["catalog_object_id"],
            ["id"],
            ondelete="SET NULL",
        )
    op.execute(sa.text("UPDATE sessions SET catalog_object_id = celestial_object_id"))
    with op.batch_alter_table("sessions") as batch_op:
        batch_op.drop_constraint("fk_sessions_celestial_object_id", type_="foreignkey")
        batch_op.drop_index("ix_sessions_celestial_object_id")
        batch_op.drop_column("celestial_object_id")

    op.drop_table("favorite_objects")
    op.drop_table("object_names")
    op.drop_table("object_designations")
    op.drop_table("celestial_objects")
    op.drop_table("object_classes")

    op.drop_index("ix_catalog_sources_object_class", table_name="catalog_sources")
    op.drop_column("catalog_sources", "metadata_json")
    op.drop_column("catalog_sources", "object_class")
    op.drop_column("catalog_sources", "version")
    op.drop_column("catalog_sources", "source_url")
