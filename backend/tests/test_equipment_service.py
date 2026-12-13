import unittest

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import Base
from app.models import Equipment, OpticalTrain
from app.models.session import Session as ObservationSession
from app.services.equipment_service import delete_equipment


class EquipmentServiceTest(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine)

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def make_equipment(self):
        equipment = Equipment(name="ASI533", category="camera")
        self.db.add(equipment)
        self.db.commit()
        return equipment

    def test_delete_equipment_blocks_when_used_in_optical_train(self):
        equipment = self.make_equipment()
        train = OpticalTrain(name="Main train", equipment=[equipment])
        self.db.add(train)
        self.db.commit()

        with self.assertRaises(HTTPException) as exc:
            delete_equipment(self.db, equipment.id)

        self.assertEqual(exc.exception.status_code, 409)
        self.assertEqual(
            exc.exception.detail,
            "Equipment cannot be deleted because it is used in optical trains",
        )
        self.assertIsNotNone(self.db.get(Equipment, equipment.id))

    def test_delete_equipment_blocks_when_used_directly_in_session(self):
        equipment = self.make_equipment()
        session = ObservationSession(title="M31", equipment=[equipment])
        self.db.add(session)
        self.db.commit()

        with self.assertRaises(HTTPException) as exc:
            delete_equipment(self.db, equipment.id)

        self.assertEqual(exc.exception.status_code, 409)
        self.assertEqual(
            exc.exception.detail,
            "Equipment cannot be deleted because it is used in sessions",
        )
        self.assertIsNotNone(self.db.get(Equipment, equipment.id))

    def test_delete_equipment_allows_unused_equipment(self):
        equipment = self.make_equipment()

        self.assertTrue(delete_equipment(self.db, equipment.id))
        self.assertIsNone(self.db.get(Equipment, equipment.id))


if __name__ == "__main__":
    unittest.main()
