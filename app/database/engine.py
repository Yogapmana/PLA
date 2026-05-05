"""
SQLAlchemy engine and session factory.

Uses synchronous engine with PostgreSQL (psycopg2 driver).
Provides get_db() dependency for FastAPI endpoints.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import config

# Create the engine with connection pooling
engine = create_engine(
    config.database_url,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # Verify connections before use
    echo=False,  # Set to True for SQL debugging
)

# Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)


def get_db():
    """
    FastAPI dependency — yields a database session.

    Usage in endpoints:
        @app.get("/example")
        def example(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables defined in models. Called on app startup."""
    from app.database.models import Base

    Base.metadata.create_all(bind=engine)
