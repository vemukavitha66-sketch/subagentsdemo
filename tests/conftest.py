import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.service import service


@pytest.fixture(autouse=True)
def _reset():
    service.reset()
    yield
    service.reset()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def payload():
    return {
        "first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com",
        "department": "Eng", "position": "Engineer", "salary": 5000.0,
        "hire_date": "2020-01-01", "phone": "+1 555-123-4567",
    }
