try:
    from sqlalchemy.orm import DeclarativeBase

    class Base(DeclarativeBase):
        pass
except ImportError:
    class Base:  # type: ignore[no-redef]
        """Fallback base when SQLAlchemy is not installed in lightweight test environments."""
        pass
