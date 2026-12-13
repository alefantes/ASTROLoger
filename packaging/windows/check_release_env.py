from __future__ import annotations

import argparse
import re
import sys
from importlib.metadata import distributions
from pathlib import Path


WINDOWS_UNSUPPORTED_PACKAGES = {"uvloop"}


def canonical(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--requirements-lock", required=True)
    parser.add_argument("--pyinstaller-version", required=True)
    args = parser.parse_args()

    installed = {
        canonical(dist.metadata["Name"]): dist.version
        for dist in distributions()
        if dist.metadata.get("Name")
    }

    missing: list[str] = []
    mismatched: list[tuple[str, str, str]] = []
    skipped: list[str] = []
    requirements_path = Path(args.requirements_lock)

    with requirements_path.open(encoding="utf-8") as requirements:
        for raw_line in requirements:
            line = raw_line.strip()
            if not line or line.startswith("#") or "==" not in line:
                continue
            name, expected = line.split("==", 1)
            if canonical(name) in {canonical(pkg) for pkg in WINDOWS_UNSUPPORTED_PACKAGES}:
                skipped.append(name)
                continue
            actual = installed.get(canonical(name))
            if actual is None:
                missing.append(name)
            elif actual != expected:
                mismatched.append((name, expected, actual))

    pyinstaller_actual = installed.get(canonical("pyinstaller"))
    if pyinstaller_actual is None:
        missing.append("pyinstaller")
    elif pyinstaller_actual != args.pyinstaller_version:
        mismatched.append(("pyinstaller", args.pyinstaller_version, pyinstaller_actual))

    if canonical("pyinstaller-hooks-contrib") not in installed:
        missing.append("pyinstaller-hooks-contrib")

    tkinter_error = None
    try:
        import tkinter as tk

        root = tk.Tk()
        root.withdraw()
        root.destroy()
    except Exception as exc:
        tkinter_error = exc

    if skipped:
        print(
            "Skipping Windows-unsupported packages: "
            + ", ".join(sorted(skipped))
        )

    if missing or mismatched or tkinter_error is not None:
        print(
            "The project venv is not ready for an offline Windows release build.",
            file=sys.stderr,
        )
        if missing:
            print("Missing packages: " + ", ".join(sorted(missing)), file=sys.stderr)
        for name, expected, actual in mismatched:
            print(
                f"Version mismatch: {name}=={actual}, expected {expected}",
                file=sys.stderr,
            )
        if tkinter_error is not None:
            print(
                "Tkinter is not usable in this Python installation. "
                "Repair or reinstall Python with Tcl/Tk and IDLE enabled.",
                file=sys.stderr,
            )
            print(f"Tkinter error: {tkinter_error}", file=sys.stderr)
        print(
            "Install dependencies with scripts\\win\\install_release_windows_deps.bat.",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
