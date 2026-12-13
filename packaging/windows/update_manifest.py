import argparse
import json
import re
from pathlib import Path


def build_number(version: str) -> int:
    match = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:[-_ ]?(.*))?$", version or "")
    if not match:
        return 0

    major, minor, patch, suffix = match.groups()
    build = int(major) * 1_000_000 + int(minor) * 1_000 + int(patch)
    beta_match = re.search(r"beta[_-]?(\d+)", suffix or "", re.IGNORECASE)
    if beta_match:
        return build * 100 + int(beta_match.group(1))
    return build * 100 + 99


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--release-base-url", required=True)
    parser.add_argument("--release-tag", required=True)
    parser.add_argument("--zip-name", required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    base_url = args.release_base_url.rstrip("/")
    manifest = {
        "version": args.version,
        "build": build_number(args.version),
        "release_url": f"{base_url}/tag/{args.release_tag}",
        "windows_x64": {
            "url": f"{base_url}/download/{args.release_tag}/{args.zip_name}",
            "sha256": args.sha256,
        },
    }
    Path(args.output).write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
