import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    """Retorna o TestClient do FastAPI para integração de controllers."""
    return TestClient(app)

@pytest.fixture
def mock_vehicle_service():
    """Mock genérico para o serviço de veículos."""
    return MagicMock()

@pytest.fixture
def mock_mongo_client():
    """Mock para a classe MongoClient do pymongo."""
    with MagicMock() as mock:
        yield mock