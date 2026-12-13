import argparse
import json
import sqlite3
from datetime import datetime
from pathlib import Path

from app.database import SessionLocal, engine
from app.services.catalog_service import merge_duplicate_catalog_objects


def backup_sqlite_database():
    database_path = Path(engine.url.database).resolve()
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_path = database_path.with_name(f"{database_path.name}.backup-{timestamp}")
    with sqlite3.connect(database_path) as source, sqlite3.connect(backup_path) as target:
        source.backup(target)
    return backup_path


def main():
    parser = argparse.ArgumentParser(
        description="Merge catalog aliases that were imported as duplicate celestial objects."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Apply changes. Without this flag the command performs a dry run.",
    )
    args = parser.parse_args()

    backup_path = backup_sqlite_database() if args.apply else None
    db = SessionLocal()
    try:
        result = merge_duplicate_catalog_objects(db, dry_run=not args.apply)
        if args.apply:
            db.commit()
        else:
            db.rollback()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

    if backup_path:
        result["backup"] = str(backup_path)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
