#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON="${ROOT_DIR}/venv/bin/python"
PYTHON_VERSION="3.13.12"
PYINSTALLER_VERSION="6.21.0"
REQUIREMENTS_LOCK="${ROOT_DIR}/backend/requirements.lock.txt"
BUILD_ROOT="${ROOT_DIR}/build/macos-release"
PYINSTALLER_WORK="${BUILD_ROOT}/work"
PYINSTALLER_DIST="${BUILD_ROOT}/dist"
DEPENDENCIES_FILE="${BUILD_ROOT}/dependencies.json"
BUILD_LICENSES_DIR="${BUILD_ROOT}/Licenses"
STAR_CATALOGS_SOURCE="${ROOT_DIR}/object_catalogs"
WALLPAPERS_SOURCE="${ROOT_DIR}/frontend/public/wallpapers"
RELEASES_DIR="${ROOT_DIR}/releases"

pause_before_close() {
  if [ "${ASTROLOGER_RELEASE_NO_PAUSE:-0}" != "1" ] && [ -t 0 ]; then
    read -r -p "Press Enter to close..."
  fi
}

pause_on_error() {
  local status="$1"
  if [ "${status}" -ne 0 ]; then
    echo
    echo "macOS release build failed with error code ${status}."
    pause_before_close
  fi
}

trap 'pause_on_error $?' EXIT

if [ "$(uname -s)" != "Darwin" ]; then
  echo "This script can only build the macOS release on macOS."
  exit 1
fi

if [ ! -x "${PYTHON}" ]; then
  echo "Project Python was not found: ${PYTHON}"
  echo "Create the project venv with Python ${PYTHON_VERSION} first."
  exit 1
fi

ACTUAL_PYTHON_VERSION="$(${PYTHON} -c 'import platform; print(platform.python_version())')"
if [ "${ACTUAL_PYTHON_VERSION}" != "${PYTHON_VERSION}" ]; then
  echo "Python ${PYTHON_VERSION} is required; found ${ACTUAL_PYTHON_VERSION}."
  exit 1
fi

VERSION="$(sed -n 's/^BACKEND_VERSION *= *"\([^"]*\)".*/\1/p' "${ROOT_DIR}/backend/app/version.py" | head -n 1)"
if [ -z "${VERSION}" ]; then
  echo "BACKEND_VERSION was not found in backend/app/version.py."
  exit 1
fi

SAFE_VERSION="$(printf "%s" "${VERSION}" | sed 's/[^0-9A-Za-z._-]/-/g; s/-\{2,\}/-/g; s/^-//; s/-$//')"
PLIST_VERSION="$(printf "%s" "${VERSION}" | sed -n 's/^\([0-9][0-9]*\(\.[0-9][0-9]*\)\{1,2\}\).*/\1/p')"
if [ -z "${PLIST_VERSION}" ]; then
  echo "BACKEND_VERSION must start with a numeric macOS version, for example 0.1.0."
  exit 1
fi
ARCH="$(uname -m)"
STAMP="$(date +%Y%m%d-%H%M%S)"
RELEASE_NAME="ASTROLoger-${SAFE_VERSION}-macos-${ARCH}-${STAMP}"
STAGE_DIR="${RELEASES_DIR}/${RELEASE_NAME}"
ZIP_PATH="${RELEASES_DIR}/${RELEASE_NAME}.zip"

echo "Cleaning previous macOS build workspace..."
rm -rf "${BUILD_ROOT}"
mkdir -p "${BUILD_ROOT}" "${RELEASES_DIR}"

echo "Checking the locked Python environment without installing packages..."
REQUIREMENTS_LOCK="${REQUIREMENTS_LOCK}" \
PYINSTALLER_VERSION="${PYINSTALLER_VERSION}" \
"${PYTHON}" -c '
import os
import re
import sys
from importlib.metadata import distributions

def canonical(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()

installed = {
    canonical(dist.metadata["Name"]): dist.version
    for dist in distributions()
    if dist.metadata.get("Name")
}

missing = []
mismatched = []
requirements_path = os.environ["REQUIREMENTS_LOCK"]
with open(requirements_path, encoding="utf-8") as requirements:
    for raw_line in requirements:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "==" not in line:
            continue
        name, expected = line.split("==", 1)
        actual = installed.get(canonical(name))
        if actual is None:
            missing.append(name)
        elif actual != expected:
            mismatched.append((name, expected, actual))

pyinstaller_expected = os.environ["PYINSTALLER_VERSION"]
pyinstaller_actual = installed.get(canonical("pyinstaller"))
if pyinstaller_actual is None:
    missing.append("pyinstaller")
elif pyinstaller_actual != pyinstaller_expected:
    mismatched.append(("pyinstaller", pyinstaller_expected, pyinstaller_actual))

if canonical("pyinstaller-hooks-contrib") not in installed:
    missing.append("pyinstaller-hooks-contrib")

if missing or mismatched:
    print("The project venv is not ready for an offline release build.", file=sys.stderr)
    if missing:
        print("Missing packages:", ", ".join(sorted(missing)), file=sys.stderr)
    for name, expected, actual in mismatched:
        print(f"Version mismatch: {name}=={actual}, expected {expected}", file=sys.stderr)
    print("Prepare the environment with scripts/mac/build_release_macos_web_install.sh first.", file=sys.stderr)
    sys.exit(1)
'
"${PYTHON}" -m pip check

echo "Building the frontend..."
if [ ! -d "${ROOT_DIR}/frontend/node_modules" ]; then
  echo "frontend/node_modules was not found."
  echo "Prepare frontend dependencies with scripts/mac/build_release_macos_web_install.sh first."
  exit 1
fi
VITE_EXTERNAL_LOCALES=1 npm --prefix "${ROOT_DIR}/frontend" run build

rm -rf "${BUILD_LICENSES_DIR}"
cp -R "${ROOT_DIR}/Licenses" "${BUILD_LICENSES_DIR}"

PYINSTALLER_LICENSE="$(${PYTHON} -c 'from importlib.metadata import distribution; d=distribution("pyinstaller"); print(next(str(d.locate_file(f)) for f in d.files if str(f).endswith("licenses/COPYING.txt")))')"
PYINSTALLER_HOOKS_LICENSE="$(${PYTHON} -c 'from importlib.metadata import distribution; d=distribution("pyinstaller-hooks-contrib"); print(next(str(d.locate_file(f)) for f in d.files if str(f).endswith("licenses/LICENSE")))')"
cp "${PYINSTALLER_LICENSE}" "${BUILD_LICENSES_DIR}/PYINSTALLER_COPYING.txt"
cp "${PYINSTALLER_HOOKS_LICENSE}" "${BUILD_LICENSES_DIR}/PYINSTALLER_HOOKS_CONTRIB_LICENSE.txt"

echo "Generating the dependency manifest..."
DEPENDENCIES_FILE="${DEPENDENCIES_FILE}" \
PYTHONPATH="${ROOT_DIR}/backend" \
"${PYTHON}" -c 'import os; from pathlib import Path; from app.services.dependency_manifest_service import write_dependency_manifest; write_dependency_manifest(Path(os.environ["DEPENDENCIES_FILE"]))'

rm -rf "${PYINSTALLER_WORK}" "${PYINSTALLER_DIST}"

echo "Building ASTROLoger.app..."
ASTROLOGER_BUILD_VERSION="${PLIST_VERSION}" \
ASTROLOGER_DEPENDENCIES_MANIFEST="${DEPENDENCIES_FILE}" \
ASTROLOGER_LICENSES_DIR="${BUILD_LICENSES_DIR}" \
PYINSTALLER_CONFIG_DIR="${PYINSTALLER_CONFIG_DIR:-${BUILD_ROOT}/pyinstaller-config}" \
"${PYTHON}" -m PyInstaller \
  --noconfirm \
  --clean \
  --workpath "${PYINSTALLER_WORK}" \
  --distpath "${PYINSTALLER_DIST}" \
  "${ROOT_DIR}/packaging/macos/ASTROLoger.spec"

APP_PATH="${PYINSTALLER_DIST}/ASTROLoger.app"
if [ ! -d "${APP_PATH}" ]; then
  echo "PyInstaller did not create ${APP_PATH}."
  exit 1
fi

SELECTED_PLUGINS="$("${PYTHON}" - "${ROOT_DIR}/plugins/plugins.json" <<'PY'
import json
import sys
from pathlib import Path

selection_path = Path(sys.argv[1])
selection_text = selection_path.read_text(encoding="utf-8") if selection_path.is_file() else ""
selection = json.loads(selection_text) if selection_text.strip() else []
if not isinstance(selection, list) or any(not isinstance(name, str) for name in selection):
    raise SystemExit("plugins/plugins.json must contain a JSON array of plugin folder names")
print("\n".join(selection))
PY
)"

while IFS= read -r PLUGIN_NAME; do
  [ -n "${PLUGIN_NAME}" ] || continue
  for REQUIRED_FILE in manifest.json backend/plugin.py frontend/PluginComponent.vue; do
    if [ ! -f "${APP_PATH}/Contents/Resources/plugins/${PLUGIN_NAME}/${REQUIRED_FILE}" ]; then
      echo "Plugin ${PLUGIN_NAME} is missing from the app bundle: ${REQUIRED_FILE}" >&2
      exit 1
    fi
  done
done <<< "${SELECTED_PLUGINS}"


codesign --force --deep --sign - "${APP_PATH}"
codesign --verify --deep --strict "${APP_PATH}"

mkdir -p "${STAGE_DIR}"
ditto "${APP_PATH}" "${STAGE_DIR}/ASTROLoger.app"
mkdir -p "${STAGE_DIR}/plugins"
cp "${ROOT_DIR}/README.md" "${STAGE_DIR}/README.md"
cp "${ROOT_DIR}/README_RU.md" "${STAGE_DIR}/README_RU.md"
cp -R "${BUILD_LICENSES_DIR}" "${STAGE_DIR}/Licenses"

if [ -d "${STAR_CATALOGS_SOURCE}" ]; then
  mkdir -p "${STAGE_DIR}/object_catalogs"
  ditto "${STAR_CATALOGS_SOURCE}" "${STAGE_DIR}/object_catalogs"
fi

if [ -d "${WALLPAPERS_SOURCE}" ]; then
  mkdir -p "${STAGE_DIR}/wallpapers"
  ditto "${WALLPAPERS_SOURCE}" "${STAGE_DIR}/wallpapers"
fi

find "${STAGE_DIR}" \( -name ".DS_Store" -o -name "._*" \) -type f -delete
find "${STAGE_DIR}" -name "__MACOSX" -type d -prune -exec rm -rf {} +

COPYFILE_DISABLE=1 ditto -c -k --norsrc --keepParent "${STAGE_DIR}" "${ZIP_PATH}"
if zipinfo -1 "${ZIP_PATH}" | grep -E '(^|/)(\.DS_Store|__MACOSX|\._)' >/dev/null; then
  echo "Release archive contains macOS metadata files." >&2
  exit 1
fi
CHECKSUM="$(shasum -a 256 "${ZIP_PATH}" | awk '{print $1}')"
printf "%s  %s\n" "${CHECKSUM}" "$(basename "${ZIP_PATH}")" > "${ZIP_PATH}.sha256"
UPDATE_MANIFEST="${RELEASES_DIR}/update_mac.json"
RELEASE_TAG="v${SAFE_VERSION}"
RELEASE_BASE_URL="${ASTROLOGER_RELEASE_BASE_URL:-https://github.com/alefantes/ASTROLoger_Releases/releases}"
ZIP_BASENAME="$(basename "${ZIP_PATH}")"

VERSION="${VERSION}" \
RELEASE_TAG="${RELEASE_TAG}" \
RELEASE_BASE_URL="${RELEASE_BASE_URL}" \
ZIP_BASENAME="${ZIP_BASENAME}" \
CHECKSUM="${CHECKSUM}" \
ARCH="${ARCH}" \
UPDATE_MANIFEST="${UPDATE_MANIFEST}" \
"${PYTHON}" -c '
import json
import os
import re
from pathlib import Path

def build_number(version):
    match = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:[-_ ]?(.*))?$", version or "")
    if not match:
        return 0

    major, minor, patch, suffix = match.groups()
    build = int(major) * 1_000_000 + int(minor) * 1_000 + int(patch)
    suffix_text = suffix or ""
    beta_match = re.search(r"beta[_-]?(\d+)", suffix_text, re.IGNORECASE)
    if beta_match:
        return build * 100 + int(beta_match.group(1))
    return build * 100 + 99

arch = os.environ["ARCH"]
asset_key = "macos_arm64" if arch == "arm64" else "macos_x64"
base_url = os.environ["RELEASE_BASE_URL"].rstrip("/")
tag = os.environ["RELEASE_TAG"]
zip_name = os.environ["ZIP_BASENAME"]
version = os.environ["VERSION"]
manifest = {
    "version": version,
    "build": build_number(version),
    "release_url": f"{base_url}/tag/{tag}",
    asset_key: {
        "url": f"{base_url}/download/{tag}/{zip_name}",
        "sha256": os.environ["CHECKSUM"],
    },
}
Path(os.environ["UPDATE_MANIFEST"]).write_text(
    json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8",
)
'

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
echo "Update manifest:"
echo "${UPDATE_MANIFEST}"
echo

echo "Cleaning successful macOS build workspace..."
rm -rf "${BUILD_ROOT}"

pause_before_close
