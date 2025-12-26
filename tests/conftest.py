import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel

from app.db.session import engine
from app.main import app


@pytest.fixture(autouse=True, scope="function")
# Create and tear down database tables around each test.
# Ensures isolation and a clean schema per test function.
# Uses the shared engine configured for the app.
def _create_test_db():
    SQLModel.metadata.create_all(bind=engine)
    yield
    SQLModel.metadata.drop_all(bind=engine)


@pytest.fixture
# Provide a TestClient for exercising the FastAPI app.
# Yields a client with context-managed startup/shutdown.
# Allows simple HTTP calls in tests.
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client
