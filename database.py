from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from backend.config import settings
import logging

logger = logging.getLogger(__name__)

database_url = settings.DATABASE_URL
is_sqlite = database_url.startswith("sqlite")

connect_args = {"check_same_thread": False} if is_sqlite else {}

engine = create_engine(database_url, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def run_migrations():
    """
    Safe incremental migrations for SQLite.
    Adds any missing columns without dropping existing data.
    """
    if not is_sqlite:
        return  # MySQL handles this via Alembic in production

    migrations = [
        ("interview_sessions", "selected_rounds", "TEXT DEFAULT NULL"),
    ]

    with engine.connect() as conn:
        for table, column, col_def in migrations:
            try:
                # Check if column exists
                result = conn.execute(text(f"PRAGMA table_info({table})"))
                columns = [row[1] for row in result.fetchall()]
                if column not in columns:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {col_def}"))
                    conn.commit()
                    logger.info(f"Migration: added column '{column}' to '{table}'")
            except Exception as e:
                logger.warning(f"Migration skipped for {table}.{column}: {e}")
