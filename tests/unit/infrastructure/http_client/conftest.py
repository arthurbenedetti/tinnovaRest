import pytest
from unittest.mock import MagicMock

@pytest.fixture
def mock_vehicle_service():
    """Mock genérico do serviço de veículos para testes de integração de controller"""
    return MagicMock()

# Se você precisar de um client HTTP configurado para vários testes:
@pytest.fixture
def global_http_client():
    from app.infrastructure.http.http_client import HttpClient
    return HttpClient(base_url="http://localhost:8000")