import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# load .env from repo root with override=True
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL environment variable not set. Example: postgresql://user:pass@localhost:5432/dbname"
    )


# create synchronous engine and session factory with fallback to SQLite
import logging

def _make_engine(url: str):
    if url.startswith("sqlite"):
        return create_engine(url, connect_args={"check_same_thread": False})
    return create_engine(url)

try:
    engine = _make_engine(DATABASE_URL)
    # try a quick connection to validate credentials
    conn = engine.connect()
    conn.close()
    logging.info("Connected to primary database.")
except Exception as e:
    logging.error(f"Failed to connect to primary DB ({DATABASE_URL}): {e}")
    # fallback to local sqlite for development so the app can start
    fallback = "sqlite:///./dev.db"
    logging.info(f"Falling back to SQLite at {fallback}")
    engine = _make_engine(fallback)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
