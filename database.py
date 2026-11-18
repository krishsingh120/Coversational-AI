"""Root entry point for the database module.
Re-exports objects from DB.database.
"""
from DB.database import (
    Appointment,
    Base,
    DATABASE_URL,
    DEFAULT_DB_FILE,
    SessionLocal,
    engine,
    get_db,
    init_db,
)

__all__ = [
    "Appointment",
    "Base",
    "DATABASE_URL",
    "DEFAULT_DB_FILE",
    "SessionLocal",
    "engine",
    "get_db",
    "init_db",
]
