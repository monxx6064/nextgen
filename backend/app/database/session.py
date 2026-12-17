from __future__ import annotations

from typing import Generator
from app.core.config import settings

try:
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker, Session

    engine = create_engine(settings.database_url, pool_pre_ping=True, future=True)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)

    def get_db() -> Generator[Session, None, None]:
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()
except ImportError:
    engine = None
    SessionLocal = None

    def get_db():  # type: ignore[misc]
        yield None
