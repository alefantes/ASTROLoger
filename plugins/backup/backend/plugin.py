import json
import os
from datetime import datetime
from app.plugins.base import BasePlugin

class Plugin(BasePlugin):
    def get_routes(self):
        @self.router.post("/create")
        async def create_backup():
            db_path = "astrologer.db"
            if not os.path.exists(db_path):
                return {
                    "success": False,
                    "message_key": "database_not_found",
                    "message": "Database file not found",
                }
            backups_dir = "backups"
            os.makedirs(backups_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"astrologer_backup_{timestamp}.db"
            backup_path = os.path.join(backups_dir, backup_filename)
            try:
                import shutil

                shutil.copy2(db_path, backup_path)
                return {
                    "success": True,
                    "message_key": "backup_created",
                    "message": f"Backup created: {backup_filename}",
                    "filename": backup_filename,
                    "path": backup_path,
                }
            except Exception as e:
                return {"success": False, "message": str(e)}
        return self.router
