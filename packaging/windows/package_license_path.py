from __future__ import annotations

import argparse
from importlib.metadata import distribution


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("package_name")
    parser.add_argument("suffix")
    args = parser.parse_args()

    dist = distribution(args.package_name)
    for file in dist.files or []:
        if str(file).replace("\\", "/").endswith(args.suffix.replace("\\", "/")):
            print(dist.locate_file(file))
            return 0
    raise FileNotFoundError(
        f"Could not find {args.suffix!r} in {args.package_name!r}"
    )


if __name__ == "__main__":
    raise SystemExit(main())
