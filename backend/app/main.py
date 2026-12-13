#ASTROLoger/backend/app/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.database import engine, Base
from app.api.v1 import equipment, sessions, upload, optical_trains, photos, light_pollution, catalog, wallpapers, system, guide_logs, eula, fits, locales
from app.api.v1 import version
from app.plugins.loader import load_plugins
from app.api.v1 import plugins as plugins_api
from app.config import DATABASE_URL, GUIDE_LOG_DIR, UPLOAD_DIR

import os
import mimetypes
from pathlib import Path


mimetypes.add_type("application/javascript", ".mjs")
mimetypes.add_type("application/javascript", ".js")


class SPAStaticFiles(StaticFiles):
    async def get_response(self, path, scope):
        try:
            response = await super().get_response(path, scope)
            if response.status_code != 404:
                return response
        except StarletteHTTPException as exc:
            if exc.status_code != 404:
                raise

        index_path = Path(self.directory) / "index.html"
        if index_path.is_file():
            return FileResponse(index_path)
        raise StarletteHTTPException(status_code=404)


def resolve_frontend_dist_dir():
    configured_dir = os.environ.get("ASTROLOGER_FRONTEND_DIST")
    if configured_dir:
        configured_path = Path(configured_dir).expanduser()
        if (configured_path / "index.html").is_file():
            return configured_path

    app_root = Path(__file__).resolve().parents[2]
    candidates = [
        app_root / "frontend_dist",
        app_root / "frontend" / "dist",
    ]
    for candidate in candidates:
        if (candidate / "index.html").is_file():
            return candidate

    return candidates[-1]


FRONTEND_DIST_DIR = resolve_frontend_dist_dir()
FRONTEND_DIST_ENABLED = FRONTEND_DIST_DIR.is_dir() and (FRONTEND_DIST_DIR / "index.html").is_file()

from alembic.config import Config
from alembic import command

def run_migrations():
    from alembic.config import Config
    from alembic import command
    import os

    backend_dir = os.path.dirname(os.path.dirname(__file__))  # backend (на уровень выше app)
    alembic_ini = os.path.join(backend_dir, "alembic.ini")
    if not os.path.exists(alembic_ini):
        print("alembic.ini not found, falling back to create_all")
        Base.metadata.create_all(bind=engine)
        return

    alembic_cfg = Config(alembic_ini)
    # Указываем абсолютный путь к папке migrations
    alembic_cfg.set_main_option("script_location", os.path.join(backend_dir, "migrations"))
    alembic_cfg.set_main_option("sqlalchemy.url", DATABASE_URL)

    try:
        command.upgrade(alembic_cfg, "head")
        print("Migrations applied successfully")
    except Exception as e:
        if "already exists" in str(e):
            # Если таблицы уже созданы, просто проставляем метку
            command.stamp(alembic_cfg, "head")
        else:
            print(f"Error running migrations: {e}, falling back to create_all")
            Base.metadata.create_all(bind=engine)

# Выполняем миграции (или создаём таблицы, если миграции не готовы)
run_migrations()


app = FastAPI(title="ASTROLoger API", version="0.1.0")
load_plugins(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(os.path.join(UPLOAD_DIR, "sessions"), exist_ok=True)
os.makedirs(os.path.join(UPLOAD_DIR, "equipment"), exist_ok=True)
os.makedirs(GUIDE_LOG_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
wallpapers.WALLPAPERS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/wallpapers", StaticFiles(directory=wallpapers.WALLPAPERS_DIR), name="wallpapers")

app.include_router(equipment.router, prefix="/api/v1")
app.include_router(sessions.router, prefix="/api/v1")
app.include_router(upload.router, prefix="/api/v1")
app.include_router(optical_trains.router, prefix="/api/v1")
app.include_router(photos.router, prefix="/api/v1")
app.include_router(light_pollution.router, prefix="/api/v1")
app.include_router(catalog.router, prefix="/api/v1")
app.include_router(wallpapers.router, prefix="/api/v1")
app.include_router(version.router, prefix="/api/v1")
app.include_router(plugins_api.router, prefix="/api/v1")
app.include_router(system.router, prefix="/api/v1")
app.include_router(guide_logs.router, prefix="/api/v1")
app.include_router(eula.router, prefix="/api/v1")
app.include_router(fits.router, prefix="/api/v1")
app.include_router(locales.router, prefix="/api/v1")

@app.get("/")
def root():
    if FRONTEND_DIST_ENABLED:
        return FileResponse(FRONTEND_DIST_DIR / "index.html")
    return {"message": "ASTROloger API is running"}


if FRONTEND_DIST_ENABLED:
    app.mount("/", SPAStaticFiles(directory=FRONTEND_DIST_DIR, html=True), name="frontend")


@app.get("/{full_path:path}", include_in_schema=False)
def frontend_fallback(full_path: str):
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="Not Found")
    if FRONTEND_DIST_ENABLED:
        return FileResponse(FRONTEND_DIST_DIR / "index.html")
    raise HTTPException(status_code=404, detail="Not Found")
