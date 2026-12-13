#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON="${ROOT_DIR}/venv/bin/python"
PYTHON_VERSION="3.13.12"
PYINSTALLER_VERSION="6.21.0"
REQUIREMENTS_LOCK="${ROOT_DIR}/backend/requirements.lock.txt"

pause_before_close() {
  if [ "${ASTROLOGER_RELEASE_NO_PAUSE:-0}" != "1" ] && [ -t 0 ]; then
    read -r -p "Press Enter to close..."
  fi
}

pause_on_error() {
  local status="$1"
  if [ "${status}" -ne 0 ]; then
    echo
    echo "macOS release dependency installation failed with error code ${status}."
    pause_before_close
  fi
}

trap 'pause_on_error $?' EXIT

if [ "$(uname -s)" != "Darwin" ]; then
  echo "This script can only install macOS release dependencies on macOS."
  exit 1
fi

if [ ! -x "${PYTHON}" ]; then
  echo "Project Python was not found: ${PYTHON}"
  echo "Create the project venv with Python ${PYTHON_VERSION} first."
  exit 1
fi

ACTUAL_PYTHON_VERSION="$("${PYTHON}" -c 'import platform; print(platform.python_version())')"
if [ "${ACTUAL_PYTHON_VERSION}" != "${PYTHON_VERSION}" ]; then
  echo "Python ${PYTHON_VERSION} is required; found ${ACTUAL_PYTHON_VERSION}."
  exit 1
fi

echo "Installing locked macOS release Python dependencies..."
"${PYTHON}" -m pip install -r "${REQUIREMENTS_LOCK}"

echo "Installing PyInstaller..."
"${PYTHON}" -m pip install "pyinstaller==${PYINSTALLER_VERSION}"

"${PYTHON}" -m pip check

echo
echo "macOS release dependencies are ready."
pause_before_close
