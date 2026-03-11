"""
Pytest configuration and shared fixtures for backend tests.
Set test env before app imports so get_settings() uses test values.
"""
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Set test env before any app code that reads settings
os.environ["DATABASE_URL"] = os.environ.get("DATABASE_URL", "sqlite:///:memory:")
os.environ["JWT_SECRET"] = os.environ.get("JWT_SECRET", "test-secret-key")

from app.core.config import get_settings

get_settings.cache_clear()

from app.db.session import Base, get_db
from app.main import app


@pytest.fixture
def db_engine():
    # Ensure all models are registered with Base before create_all
    import app.models.category  # noqa: F401
    import app.models.prompt  # noqa: F401
    import app.models.role  # noqa: F401
    import app.models.subcategory  # noqa: F401
    import app.models.user  # noqa: F401

    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # single connection so :memory: DB is shared
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def db_session(db_engine):
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
