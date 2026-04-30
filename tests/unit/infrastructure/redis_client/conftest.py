import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def mock_vehicle_service():
    return MagicMock()

@pytest.fixture
def mock_redis_client():
    """Mock para a instância da classe Redis."""
    mock = MagicMock()
    mock.ping.return_value = True
    return mock