#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${APP_DIR}/venv/bin/python"
REQUIRED_PYTHON="3.13.12"

if [ ! -x "${PYTHON}" ]; then
  echo "Local Python environment was not found."
  echo
  echo "Run this once from the project folder:"
  echo "python3 -m venv venv"
  echo "source venv/bin/activate"
  echo "python -m pip install -r backend/requirements.txt"
  echo
  read -r -p "Press Enter to close..."
  exit 1
fi

CURRENT_PYTHON="$("${PYTHON}" -c 'import sys; print(".".join(map(str, sys.version_info[:3])))')"
if [ "${CURRENT_PYTHON}" != "${REQUIRED_PYTHON}" ]; then
  echo "Wrong Python version in local environment."
  echo "Required: Python ${REQUIRED_PYTHON}"
  echo "Current:  Python ${CURRENT_PYTHON}"
  echo
  echo "Recreate venv with Python ${REQUIRED_PYTHON}, then install dependencies again."
  echo
  read -r -p "Press Enter to close..."
  exit 1
fi

cd "${APP_DIR}"
exec "${PYTHON}" "${APP_DIR}/exec/ASTROLoger_Admin.py"
