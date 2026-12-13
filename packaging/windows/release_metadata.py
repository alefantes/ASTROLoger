from __future__ import annotations

import argparse
import platform
import re
from pathlib import Path


def backend_version(root_dir: Path) -> str:
    version_file = root_dir / "backend" / "app" / "version.py"
    text = version_file.read_text(encoding="utf-8")
    match = re.search(r'^BACKEND_VERSION\s*=\s*"([^"]*)"', text, re.MULTILINE)
    return match.group(1) if match else ""


def safe_version(version: str) -> str:
    safe = re.sub(r"[^0-9A-Za-z._-]+", "-", version)
    safe = re.sub(r"-{2,}", "-", safe).strip("-")
    return safe or "0.0.0"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root-dir")
    parser.add_argument(
        "field",
        choices=("python-version", "backend-version", "safe-version"),
    )
    args = parser.parse_args()

    if args.field == "python-version":
        print(platform.python_version())
        return 0

    if not args.root_dir:
        parser.error("--root-dir is required for backend metadata")

    version = backend_version(Path(args.root_dir))
    if args.field == "backend-version":
        print(version)
    else:
        print(safe_version(version))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
