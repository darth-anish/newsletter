from .config import DATABASE_URL
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import logging

# Initialize engine lazily to avoid raising errors at import time (e.g., missing DATABASE_URL)
engine = None
SessionLocal = None

if DATABASE_URL:
    try:
        engine = create_engine(DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)
    except Exception as exc:
        logging.exception("Failed to create DB engine: %s", exc)
        # Fallback: create an unbound sessionmaker so imports don't fail
        SessionLocal = sessionmaker()
else:
    # No DATABASE_URL provided (e.g., in local dev before env set)
    SessionLocal = sessionmaker()

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        try:
            db.close()
        except Exception:
            pass
