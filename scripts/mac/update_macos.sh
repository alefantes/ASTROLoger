#!/usr/bin/env bash
set -euo pipefail

ZIP_PATH=""
APP_PATH=""
APP_PID=""
LOG_PATH=""

while [ "$#" -gt 0 ]; do
  case "$1" in
    --zip)
      ZIP_PATH="$2"
      shift 2
      ;;
    --app)
      APP_PATH="$2"
      shift 2
      ;;
    --pid)
      APP_PID="$2"
      shift 2
      ;;
    --log)
      LOG_PATH="$2"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

if [ -z "${ZIP_PATH}" ] || [ -z "${APP_PATH}" ] || [ -z "${APP_PID}" ]; then
  echo "Usage: update_macos.sh --zip file.zip --app ASTROLoger.app --pid PID [--log file]" >&2
  exit 2
fi

if [ -n "${LOG_PATH}" ]; then
  mkdir -p "$(dirname "${LOG_PATH}")"
  exec >>"${LOG_PATH}" 2>&1
fi

echo "ASTROLoger macOS updater started at $(date)"
echo "Zip: ${ZIP_PATH}"
echo "App: ${APP_PATH}"
echo "PID: ${APP_PID}"

for _ in $(seq 1 120); do
  if ! kill -0 "${APP_PID}" 2>/dev/null; then
    break
  fi
  sleep 1
done

if kill -0 "${APP_PID}" 2>/dev/null; then
  echo "Timed out waiting for ASTROLoger to exit." >&2
  exit 1
fi

WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/astrologer-update.XXXXXX")"
cleanup() {
  rm -rf "${WORK_DIR}"
}
trap cleanup EXIT

echo "Extracting update archive..."
ditto -x -k "${ZIP_PATH}" "${WORK_DIR}"
echo "Update archive extracted."
NEW_APP="$(find "${WORK_DIR}" -name "ASTROLoger.app" -type d -print | head -n 1)"
if [ -z "${NEW_APP}" ]; then
  echo "ASTROLoger.app was not found inside the update archive." >&2
  exit 1
fi

APP_PARENT="$(dirname "${APP_PATH}")"
APP_NAME="$(basename "${APP_PATH}")"
BACKUP_PATH="${APP_PARENT}/${APP_NAME}.previous-update"

rm -rf "${BACKUP_PATH}"
if [ -d "${APP_PATH}" ]; then
  echo "Moving current app bundle to backup..."
  mv "${APP_PATH}" "${BACKUP_PATH}"
fi

echo "Copying updated app bundle..."
if ! ditto "${NEW_APP}" "${APP_PATH}"; then
  echo "Failed to copy new app bundle; restoring previous version." >&2
  rm -rf "${APP_PATH}"
  if [ -d "${BACKUP_PATH}" ]; then
    mv "${BACKUP_PATH}" "${APP_PATH}"
  fi
  exit 1
fi

echo "Updated app bundle copied successfully."
rm -rf "${BACKUP_PATH}"
xattr -dr com.apple.quarantine "${APP_PATH}" 2>/dev/null || true
if rm -f "${ZIP_PATH}"; then
  echo "Removed downloaded update archive."
else
  echo "Warning: could not remove downloaded update archive: ${ZIP_PATH}" >&2
fi
echo "Launching updated ASTROLoger..."
open "${APP_PATH}"
echo "ASTROLoger update finished at $(date)"
