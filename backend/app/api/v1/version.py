#ASTROLoger\backend\app\api\v1\version.py
from fastapi import APIRouter
from app.version import BACKEND_VERSION, API_VERSION
from app.services.dependency_manifest_service import (
    read_dependency_manifest,
    source_manifests_available,
    write_dependency_manifest,
)
from app.services.update_service import (
    check_for_update,
    get_update_progress as get_service_update_progress,
    install_macos_update,
)

router = APIRouter(prefix="/version", tags=["version"])

@router.get("/")
async def get_version():
    return {
        "backend": BACKEND_VERSION,
        "api": API_VERSION
    }


@router.get("/dependencies")
async def get_dependencies():
    if source_manifests_available():
        write_dependency_manifest()
    return read_dependency_manifest()


@router.get("/update")
async def get_update_status():
    return check_for_update()


@router.post("/update/install-macos")
async def install_update_macos():
    return install_macos_update()


@router.get("/update/progress")
async def get_update_progress():
    return get_service_update_progress()
