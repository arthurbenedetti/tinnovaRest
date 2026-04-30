import pytest
from unittest.mock import Mock
from bson import ObjectId
from app.models.vehicles_models import Vehicle
from app.api.services.vehicles_service import VehicleService # Certifique-se que o caminho do import está correto

@pytest.fixture
def vehicle_service(mock_vehicles_repository, mock_conversion_repository):
    """Fixture to create the VehicleService instance with mocked dependencies"""
    return VehicleService(
        repository=mock_vehicles_repository,
        conversion_repository=mock_conversion_repository
    )


@pytest.fixture
def mock_vehicles_repository():
    """Mock repository for vehicles"""
    repo = Mock()
    repo.get_by_license_plate = Mock(return_value=None)
    repo.create_vehicle = Mock(return_value=str(ObjectId()))
    repo.get_vehicle = Mock()
    repo.get_vehicles = Mock(return_value=[])
    repo.update_vehicle = Mock(return_value=None)
    repo.delete_vehicle = Mock(return_value=None)
    return repo


@pytest.fixture
def mock_conversion_repository():
    """Mock repository for currency conversion"""
    repo = Mock()
    repo.get_usd_to_brl = Mock(return_value=5.0)
    return repo


@pytest.fixture
def sample_vehicle_data():
    """Sample vehicle data"""
    return {
        "brand": "Toyota",
        "year": 2023,
        "color": "Blue",
        "price": 50000.0,
        "license_plate": "ABC1234",
        "deleted": False
    }


@pytest.fixture
def sample_vehicle(sample_vehicle_data):
    """Create a sample Vehicle instance"""
    vehicle_data = {"_id": ObjectId(), **sample_vehicle_data}
    return Vehicle(**vehicle_data)
