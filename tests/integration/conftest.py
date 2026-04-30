import pytest
import os
from typing import Generator
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from bson import ObjectId

from main import app
from app.models.vehicles_models import Vehicle

# --- Fixtures de Infraestrutura ---

@pytest.fixture
def client() -> TestClient:
    """Cria um TestClient para a aplicação FastAPI"""
    return TestClient(app)

# --- Fixtures de Autenticação (Mocks de Runtime) ---

@pytest.fixture
def mock_auth_admin():
    """
    Mocka o Keycloak para retornar um usuário com role 'admin'.
    Aplica o patch diretamente na instância global usada pelo app.
    """
    target = 'app.infrastructure.auth.token_manager._token_manager.keycloak.decode_token'
    with patch(target) as mock_decode:
        mock_decode.return_value = {
            "sub": "admin-user",
            "realm_access": {"roles": ["admin", "user"]},
            "preferred_username": "admin"
        }
        yield mock_decode

@pytest.fixture
def mock_auth_user():
    """Mocka o Keycloak para retornar um usuário comum (sem admin)"""
    target = 'app.infrastructure.auth.token_manager._token_manager.keycloak.decode_token'
    with patch(target) as mock_decode:
        mock_decode.return_value = {
            "sub": "regular-user",
            "realm_access": {"roles": ["user"]},
            "preferred_username": "user"
        }
        yield mock_decode

# --- Fixtures de Tokens e Headers ---

@pytest.fixture
def admin_token() -> str:
    return "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.admin_payload.test_signature"

@pytest.fixture
def user_token() -> str:
    return "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.user_payload.test_signature"

@pytest.fixture
def admin_headers(admin_token: str) -> dict:
    return {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }

@pytest.fixture
def user_headers(user_token: str) -> dict:
    return {
        "Authorization": f"Bearer {user_token}",
        "Content-Type": "application/json"
    }

# --- Fixtures de Repositório (Mocks) ---

@pytest.fixture
def mock_vehicles_repository():
    """Mock completo do repositório de veículos"""
    repo = Mock()
    repo.get_by_license_plate.return_value = None
    repo.create_vehicle.return_value = str(ObjectId())
    repo.get_vehicle.return_value = None
    repo.get_vehicles.return_value = []
    repo.update_vehicle.return_value = None
    repo.delete_vehicle.return_value = None
    return repo

@pytest.fixture
def mock_conversion_repository():
    """Mock do serviço de conversão de moeda"""
    repo = Mock()
    repo.get_usd_to_brl.return_value = 5.0
    return repo

# --- Fixtures de Dados de Teste ---

@pytest.fixture
def sample_vehicle_data():
    """Dicionário de dados base para um veículo"""
    return {
        "_id": ObjectId(),
        "brand": "Toyota",
        "year": 2023,
        "color": "Blue",
        "price": 50000.0,
        "license_plate": "ABC1234",
        "deleted": False
    }

@pytest.fixture
def sample_vehicle(sample_vehicle_data):
    """Instância do modelo Vehicle para retorno de mocks"""
    return Vehicle(**sample_vehicle_data)