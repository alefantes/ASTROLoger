#ASTROLoger/backend/app/config.py
import os
BASE_DIR = os.environ.get("ASTROLOGER_DATA_DIR") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(BASE_DIR, exist_ok=True)
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
GUIDE_LOG_DIR = os.path.join(UPLOAD_DIR, "guide_logs")
PREVIEW_SIZE = (300, 300)
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'astrologer.db')}"
