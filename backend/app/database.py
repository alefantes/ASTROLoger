#ASTROLoger/backend/app/database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import event

from .config import DATABASE_URL
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

@event.listens_for(engine, "connect")
def sqlite_casefold(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

    def casefold(value):
        if value is None:
            return None
        return value.casefold()

    dbapi_connection.create_function(
        "CASEFOLD",
        1,
        casefold
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def add_favorite_column():
    conn = engine.connect()
    # Проверяем существование колонки
    inspector = inspect(engine)
    columns = [col['name'] for col in inspector.get_columns('sessions')]
    if 'is_favorite' not in columns:
        conn.execute(text("ALTER TABLE sessions ADD COLUMN is_favorite BOOLEAN DEFAULT 0"))
        conn.commit()
    conn.close()
