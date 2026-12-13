#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Usage: $0 /exact/path/to/ASTROLoger.app"
  echo "User data in Library/Application Support is never removed."
  exit 1
fi

APP_PATH="$1"
if [ "$(basename "${APP_PATH}")" != "ASTROLoger.app" ]; then
  echo "Refusing to remove a path not named ASTROLoger.app: ${APP_PATH}"
  exit 1
fi

if [ ! -f "${APP_PATH}/Contents/Info.plist" ]; then
  echo "ASTROLoger.app was not found at: ${APP_PATH}"
  exit 1
fi

echo "The following test application will be removed:"
echo "${APP_PATH}"
echo
echo "User data will not be removed."
read -r -p "Type REMOVE to continue: " CONFIRMATION

if [ "${CONFIRMATION}" != "REMOVE" ]; then
  echo "Cancelled."
  exit 0
fi

rm -rf -- "${APP_PATH}"
echo "Removed: ${APP_PATH}"
