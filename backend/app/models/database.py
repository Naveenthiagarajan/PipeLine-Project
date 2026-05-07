"""Database connection and session management."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import get_settings

settings = get_settings()

# For demo/dev, use SQLite if PostgreSQL is not available
import os
if os.getenv("USE_SQLITE", "true").lower() == "true":
    SQLALCHEMY_DATABASE_URL = "sqlite:///./dataquality.db"
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL, 
        connect_args={"check_same_thread": False}
    )
else:
    SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL
    engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency that provides a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize the database, creating all tables."""
    from app.models.models import User, Pipeline, PipelineRun, DataQualityMetric, Anomaly, Alert, AIInsight, PipelineEvent
    Base.metadata.create_all(bind=engine)
