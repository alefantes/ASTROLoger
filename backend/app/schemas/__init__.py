#ASTROLoger/backend/app/schemas/__init__.py
from .equipment import EquipmentBase, EquipmentCreate, EquipmentUpdate, EquipmentResponse
from .session import SessionBase, SessionCreate, SessionUpdate, SessionResponse
from .photo import PhotoBase, PhotoCreate, PhotoResponse
from .optical_train import OpticalTrainBase, OpticalTrainCreate, OpticalTrainUpdate, OpticalTrainResponse
from .guide_log import GuideLogFileResponse
