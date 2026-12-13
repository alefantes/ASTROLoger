#ASTROLoger/backend/app/api/v1/__init__.py
from .equipment import router as equipment_router
from .sessions import router as sessions_router
from .upload import router as upload_router
from .optical_trains import router as optical_trains_router
from .photos import router as photos_router
from .guide_logs import router as guide_logs_router
from .fits import router as fits_router
