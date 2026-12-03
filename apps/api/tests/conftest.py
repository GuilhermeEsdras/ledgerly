import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app


@pytest.fixture
def client() -> TestClient:
    # Requests like client.get("/health") go to /wallet/api/health, as in production.
    return TestClient(app, base_url=f"http://testserver{get_settings().api_prefix}")
