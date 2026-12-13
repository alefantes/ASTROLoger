#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SOURCE_MANIFEST="${ROOT_DIR}/releases/update_mac.json"
TEST_MANIFEST="${ROOT_DIR}/releases/update_mac_test.json"
PYTHON_BIN="${PYTHON_BIN:-/usr/bin/python3}"

if [ ! -x "${PYTHON_BIN}" ]; then
  PYTHON_BIN="$(command -v python3 || true)"
fi

if [ -z "${PYTHON_BIN}" ] || [ ! -x "${PYTHON_BIN}" ]; then
  echo "python3 was not found."
  echo
  read -r -p "Press Enter to close..."
  exit 1
fi

if [ ! -f "${SOURCE_MANIFEST}" ]; then
  echo "Source manifest was not found:"
  echo "${SOURCE_MANIFEST}"
  echo
  read -r -p "Press Enter to close..."
  exit 1
fi

APP_BINARY="$(find "${ROOT_DIR}/releases" -path "*/ASTROLoger.app/Contents/MacOS/ASTROLoger" -type f -print0 | xargs -0 ls -t | head -n 1 || true)"
if [ -z "${APP_BINARY}" ] || [ ! -x "${APP_BINARY}" ]; then
  echo "Production ASTROLoger.app was not found in releases/."
  echo "Build or unpack a macOS release first."
  echo
  read -r -p "Press Enter to close..."
  exit 1
fi

"${PYTHON_BIN}" -c '
import json
import re
from pathlib import Path

source = Path("'"${SOURCE_MANIFEST}"'")
target = Path("'"${TEST_MANIFEST}"'")
data = json.loads(source.read_text(encoding="utf-8"))

version = str(data.get("version") or "1.0.0-Klepp_beta1")
match = re.search(r"beta[_-]?(\d+)", version, re.IGNORECASE)
if match:
    next_beta = int(match.group(1)) + 1
    data["version"] = re.sub(
        r"beta[_-]?\d+",
        f"beta{next_beta}",
        version,
        flags=re.IGNORECASE,
    )
else:
    data["version"] = f"{version}-test"

data["build"] = int(data.get("build") or 0) + 1
target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(data["version"])
print(data["build"])
'

echo "Starting production ASTROLoger.app with test update manifest:"
echo "${APP_BINARY}"
echo
echo "Manifest:"
echo "${TEST_MANIFEST}"
echo

export ASTROLOGER_UPDATE_MANIFEST_URL="file://${TEST_MANIFEST}"
exec "${APP_BINARY}"
