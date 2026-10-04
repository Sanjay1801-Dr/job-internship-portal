import logging
from sqlalchemy import Engine
from app.database.base import Base
from app.database.session import engine
# Import all models to register them on Base.metadata
import app.models  # noqa: F401

logger = logging.getLogger("app.database.init_db")


def init_db(target_engine: Engine = None) -> None:
    """
    Safely creates all database tables defined in the SQLAlchemy models.
    Uses `checkfirst=True` to never drop or destroy existing tables or data.
    """
    db_engine = target_engine or engine
    logger.info("Initializing database tables...")
    try:
        Base.metadata.create_all(bind=db_engine, checkfirst=True)
        logger.info("Database tables initialized successfully.")
    except Exception as exc:
        logger.error(f"Failed to initialize database tables: {exc}")
        raise


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("Executing safe database initialization...")
    init_db()
    print("Database initialization complete.")
