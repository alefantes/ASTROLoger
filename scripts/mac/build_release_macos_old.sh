#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="$(sed -n 's/^BACKEND_VERSION *= *"\([^"]*\)".*/\1/p' "${ROOT_DIR}/backend/app/version.py" | head -n 1)"
if [ -z "${VERSION}" ]; then
  VERSION="0.0.0"
fi
SAFE_VERSION="$(printf "%s" "${VERSION}" | sed 's/[^0-9A-Za-z._-]/-/g; s/-\\{2,\\}/-/g; s/^-//; s/-$//')"
if [ -z "${SAFE_VERSION}" ]; then
  SAFE_VERSION="0.0.0"
fi
ARCH="$(uname -m)"
STAMP="$(date +%Y%m%d-%H%M%S)"
RELEASE_NAME="ASTROLoger-${SAFE_VERSION}-macos-${ARCH}-${STAMP}"
RELEASES_DIR="${ROOT_DIR}/releases"
STAGE_DIR="${RELEASES_DIR}/${RELEASE_NAME}"

mkdir -p \
  "${STAGE_DIR}/app/backend" \
  "${STAGE_DIR}/app/frontend_dist" \
  "${STAGE_DIR}/app/plugins" \
  "${STAGE_DIR}/app/object_catalogs" \
  "${STAGE_DIR}/data/uploads/sessions" \
  "${STAGE_DIR}/data/uploads/equipment" \
  "${STAGE_DIR}/data/uploads/guide_logs" \
  "${STAGE_DIR}/data/wallpapers" \
  "${STAGE_DIR}/licenses"

npm --prefix "${ROOT_DIR}/frontend" run build

cp -R "${ROOT_DIR}/frontend/dist/." "${STAGE_DIR}/app/frontend_dist/"
cp -R "${ROOT_DIR}/backend/app" "${STAGE_DIR}/app/backend/app"
cp -R "${ROOT_DIR}/backend/migrations" "${STAGE_DIR}/app/backend/migrations"
cp "${ROOT_DIR}/backend/alembic.ini" "${STAGE_DIR}/app/backend/alembic.ini"
cp "${ROOT_DIR}/backend/requirements.txt" "${STAGE_DIR}/app/backend/requirements.txt"
cp -R "${ROOT_DIR}/plugins/." "${STAGE_DIR}/app/plugins/"
cp -R "${ROOT_DIR}/object_catalogs/." "${STAGE_DIR}/app/object_catalogs/"

DEPENDENCIES_FILE="${STAGE_DIR}/app/dependencies.json" \
PYTHONPATH="${ROOT_DIR}/backend" \
python3 -c 'import os; from pathlib import Path; from app.services.dependency_manifest_service import write_dependency_manifest; write_dependency_manifest(Path(os.environ["DEPENDENCIES_FILE"]))'
cp "${STAGE_DIR}/app/dependencies.json" "${STAGE_DIR}/licenses/DEPENDENCIES.json"

if [ -d "${ROOT_DIR}/frontend/public/wallpapers" ]; then
  cp -R "${ROOT_DIR}/frontend/public/wallpapers/." "${STAGE_DIR}/data/wallpapers/"
fi

for license_file in \
  LICENSE \
  LICENSE_RU \
  NOTICE \
  NOTICE_RU \
  THIRD_PARTY_NOTICES.md \
  THIRD_PARTY_NOTICES_RU.md \
  CONTRIBUTOR_LICENSE_AGREEMENT.md \
  CONTRIBUTOR_LICENSE_AGREEMENT_RU.md \
  CONTRIBUTING.md \
  CONTRIBUTING_RU.md
do
  if [ -f "${ROOT_DIR}/Licenses/${license_file}" ]; then
    cp "${ROOT_DIR}/Licenses/${license_file}" "${STAGE_DIR}/licenses/${license_file}"
  fi
done

if [ -f "${ROOT_DIR}/frontend/public/vendor/celestial/LICENSE" ]; then
  mkdir -p "${STAGE_DIR}/licenses/vendor/celestial"
  cp "${ROOT_DIR}/frontend/public/vendor/celestial/LICENSE" "${STAGE_DIR}/licenses/vendor/celestial/LICENSE"
fi

npm --prefix "${ROOT_DIR}/frontend" ls --omit=dev --all > "${STAGE_DIR}/licenses/NPM_DEPENDENCIES.txt" || true

cat > "${STAGE_DIR}/start.command" <<'START_SCRIPT'
#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${APP_DIR}/app/.venv/bin/python"
REQUIREMENTS="${APP_DIR}/app/backend/requirements.txt"
DEPS_MARKER="${APP_DIR}/app/.venv/.astrologer-deps-installed"
HOST="127.0.0.1"
PORT="8000"

pause_on_error() {
  local status="$1"
  if [ "${status}" -ne 0 ]; then
    echo
    echo "ASTROLoger stopped with error code ${status}."
    read -r -p "Press Enter to close..."
  fi
}

trap 'pause_on_error $?' EXIT

while [ "$#" -gt 0 ]; do
  case "$1" in
    --host|-host)
      if [ "$#" -lt 2 ]; then
        echo "Missing value for $1"
        exit 1
      fi
      HOST="$2"
      shift 2
      ;;
    --port|-port)
      if [ "$#" -lt 2 ]; then
        echo "Missing value for $1"
        exit 1
      fi
      PORT="$2"
      shift 2
      ;;
    --help|-h)
      echo "Usage: ./start.command [--host HOST] [--port PORT]"
      echo "Example: ./start.command --host 192.168.5.31 --port 8888"
      read -r -p "Press Enter to close..."
      exit 0
      ;;
    *)
      echo "Unknown argument: $1"
      echo "Usage: ./start.command [--host HOST] [--port PORT]"
      exit 1
      ;;
  esac
done

if ! [[ "${PORT}" =~ ^[0-9]+$ ]] || [ "${PORT}" -lt 1 ] || [ "${PORT}" -gt 65535 ]; then
  echo "Invalid port: ${PORT}"
  echo "Port must be a number from 1 to 65535."
  exit 1
fi

if [ ! -x "${PYTHON}" ]; then
  if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 was not found."
    echo "Install Python 3, then run start.command again."
    exit 1
  fi

  echo "Creating local Python environment..."
  python3 -m venv "${APP_DIR}/app/.venv"
fi

if [ ! -f "${DEPS_MARKER}" ]; then
  echo "Installing local Python dependencies..."
  "${PYTHON}" -m pip install -r "${REQUIREMENTS}"
  "${PYTHON}" -m pip freeze > "${APP_DIR}/licenses/PYTHON_ENVIRONMENT.txt"
  touch "${DEPS_MARKER}"
fi

mkdir -p \
  "${APP_DIR}/data/uploads/sessions" \
  "${APP_DIR}/data/uploads/equipment" \
  "${APP_DIR}/data/uploads/guide_logs" \
  "${APP_DIR}/data/wallpapers"

export ASTROLOGER_DATA_DIR="${APP_DIR}/data"
export ASTROLOGER_FRONTEND_DIST="${APP_DIR}/app/frontend_dist"
export ASTROLOGER_WALLPAPERS_DIR="${APP_DIR}/data/wallpapers"
export PYTHONPATH="${APP_DIR}/app/backend"

cd "${APP_DIR}/app/backend"

echo "Starting ASTROLoger..."
echo "URL: http://${HOST}:${PORT}"
(sleep 2; open "http://${HOST}:${PORT}") >/dev/null 2>&1 &
"${PYTHON}" -m uvicorn app.main:app --host "${HOST}" --port "${PORT}"
START_SCRIPT

chmod +x "${STAGE_DIR}/start.command"

cat > "${STAGE_DIR}/README_RU.txt" <<README_RU
ASTROLoger ${VERSION} для macOS

Как запустить:
1. Откройте папку ${RELEASE_NAME}.
2. Дважды нажмите start.command.
3. Браузер откроет http://127.0.0.1:8000.

Что внутри:
- app/backend — backend ASTROLoger.
- app/frontend_dist — собранный frontend.
- app/plugins — плагины приложения.
- app/object_catalogs — CSV-каталоги для ручного импорта.
- data — чистая пользовательская область. База astrologer.db создается при первом запуске.
- licenses — лицензия проекта, notices, CLA/лицензия разработчика и сведения о зависимостях.

Важно:
- Рабочая база разработчика в релиз не копируется.
- Пользовательские загрузки разработчика в релиз не копируются.
- Карта засветки lightpollution.tif в релиз не включена из-за размера. Ее можно добавить позже отдельно.
- При первом запуске start.command создаст локальную среду app/.venv и установит Python-зависимости туда.
- Для первого запуска нужен доступ к интернету и установленный Python 3.
README_RU

cat > "${STAGE_DIR}/README.txt" <<README
ASTROLoger ${VERSION} for macOS

Run:
1. Open the ${RELEASE_NAME} folder.
2. Double-click start.command.
3. The browser opens http://127.0.0.1:8000.

Included:
- app/backend — ASTROLoger backend.
- app/frontend_dist — built frontend.
- app/plugins — application plugins.
- app/object_catalogs — CSV catalogs for manual import.
- data — clean user data area. astrologer.db is created on first launch.
- licenses — project license, notices, CLA/developer license, and dependency information.

Notes:
- The developer database is not copied into this release.
- Developer uploads are not copied into this release.
- lightpollution.tif is not included because of its size. It can be added later as a separate asset.
- On first launch, start.command creates the local app/.venv environment and installs Python dependencies there.
- First launch requires internet access and an installed Python 3.
README

find "${STAGE_DIR}" -name ".DS_Store" -type f -delete

ZIP_PATH="${RELEASES_DIR}/${RELEASE_NAME}.zip"
(cd "${RELEASES_DIR}" && ditto -c -k --sequesterRsrc --keepParent "${RELEASE_NAME}" "${RELEASE_NAME}.zip")
CHECKSUM="$(shasum -a 256 "${ZIP_PATH}" | awk '{print $1}')"
printf "%s  %s\n" "${CHECKSUM}" "$(basename "${ZIP_PATH}")" > "${ZIP_PATH}.sha256"

echo
echo "Release folder:"
echo "${STAGE_DIR}"
echo
echo "Release archive:"
echo "${ZIP_PATH}"
echo
echo "SHA-256:"
echo "${CHECKSUM}"
echo
echo "Checksum file:"
echo "${ZIP_PATH}.sha256"
echo

if [ "${ASTROLOGER_RELEASE_NO_PAUSE:-0}" != "1" ]; then
  read -r -p "Press Enter to close..."
fi
