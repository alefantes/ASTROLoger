import json
import os
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def dependency_file_candidates():
    root = repo_root()
    candidates = []
    configured_path = os.environ.get("ASTROLOGER_DEPENDENCIES_FILE")
    if configured_path:
        candidates.append(Path(configured_path).expanduser())
    return candidates + [
        root / "backend" / "data" / "dependencies.json",
        root / "dependencies.json",
        root / "app" / "dependencies.json",
    ]


def dependency_file_path() -> Path:
    return dependency_file_candidates()[0]


def first_existing_path(candidates):
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def parse_requirement(line: str):
    value = line.strip()
    if not value or value.startswith("#"):
        return None

    value = value.split("#", 1)[0].strip()
    if not value:
        return None

    for marker in ("==", ">=", "<=", "~=", "!=", ">", "<"):
        if marker in value:
            name, version = value.split(marker, 1)
            return {
                "name": name.strip(),
                "version": f"{marker}{version.strip()}",
            }

    return {"name": value, "version": ""}


def python_dependencies():
    root = repo_root()
    requirements_path = first_existing_path([
        root / "backend" / "requirements.lock.txt",
        root / "backend" / "requirements.txt",
    ])
    if requirements_path is None:
        return []

    dependencies = []
    for line in requirements_path.read_text(encoding="utf-8").splitlines():
        dependency = parse_requirement(line)
        if dependency:
            dependencies.append(dependency)
    return dependencies


def frontend_dependencies():
    root = repo_root()
    package_path = first_existing_path([
        root / "frontend" / "package.json",
    ])
    if package_path is None:
        return []

    package_data = json.loads(package_path.read_text(encoding="utf-8"))
    dependencies = []
    for section in ("dependencies", "devDependencies"):
        for name, version in package_data.get(section, {}).items():
            dependencies.append({
                "name": name,
                "version": version,
                "section": section,
            })
    return dependencies


def build_dependency_manifest():
    root = repo_root()
    python_source_path = first_existing_path([
        root / "backend" / "requirements.lock.txt",
        root / "backend" / "requirements.txt",
    ])
    python_source = (
        str(python_source_path.relative_to(root))
        if python_source_path is not None
        else "backend/requirements.txt"
    )

    return {
        "groups": [
            {
                "key": "python",
                "title": "Python",
                "source": python_source,
                "items": python_dependencies(),
            },
            {
                "key": "frontend",
                "title": "Vite / frontend",
                "source": "frontend/package.json",
                "items": frontend_dependencies(),
            },
        ]
    }


def write_dependency_manifest(path: Path | None = None):
    target_path = path or dependency_file_path()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    manifest = build_dependency_manifest()
    target_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def source_manifests_available() -> bool:
    root = repo_root()
    return (
        first_existing_path([
            root / "backend" / "requirements.lock.txt",
            root / "backend" / "requirements.txt",
        ]) is not None
        and (root / "frontend" / "package.json").is_file()
    )


def read_dependency_manifest():
    dependency_file = first_existing_path(dependency_file_candidates())
    if dependency_file is None:
        return {"groups": []}
    return json.loads(dependency_file.read_text(encoding="utf-8"))
