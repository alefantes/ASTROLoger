#ASTROLoger/backend/app/models/__init__.py
from .equipment import Equipment
from .session import Session
from .photo import Photo
from .optical_train import OpticalTrain
from .catalog import (
    CatalogSource,
    CelestialObject,
    FavoriteObject,
    ObjectClass,
    ObjectDesignation,
    ObjectName,
)
from .plugin import Plugin
from .eula import EulaAcceptance
from .nina_equipment_import import NinaEquipmentImport
