import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock

from main import app  # Importe sua instância do FastAPI
from app.dependencies.dependencies import get_vehicle_service
from app.infrastructure.auth.token_manager import get_is_admin

@pytest.fixture(scope="module")
def mock_vehicle_service():
    """
    Cria um Mock persistente para o VehicleService.
    Usamos scope="module" para reutilizar o objeto mock entre os testes do arquivo.
    """
    return MagicMock()

@pytest.fixture(scope="module")
def client(mock_vehicle_service):
    """
    Configura o TestClient com overrides de dependência.
    """
    app.dependency_overrides[get_vehicle_service] = lambda: mock_vehicle_service
    
    app.dependency_overrides[get_is_admin] = lambda: True
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides = {}

@pytest.fixture(autouse=True)
def reset_mocks(mock_vehicle_service):
    """
    Garante que as contagens de chamadas e retornos dos Mocks 
    sejam limpas entre cada função de teste individual.
    """
    yield
    mock_vehicle_service.reset_mock(side_effect=True, return_value=True)

@pytest.fixture
def admin_token_header():
    """
    Utilitário para caso você precise simular headers específicos.
    Como estamos usando overrides, isso é opcional, mas útil para documentação.
    """
    return {"Authorization": "Bearer mock-admin-token"}