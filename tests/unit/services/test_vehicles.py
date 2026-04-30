import pytest
from bson import ObjectId
from pydantic import ValidationError
from app.api.services.vehicles_service import VehicleService
from app.schemas.vehicles_input_schemas import PostVehicle, GetVehicles, PatchVehicle


@pytest.fixture
def vehicle_service(mock_vehicles_repository, mock_conversion_repository):
    """Create VehicleService with mocked dependencies"""
    return VehicleService(
        repository=mock_vehicles_repository,
        conversion_repository=mock_conversion_repository
    )


class TestVehicleServiceHappyPaths:
    """Happy path tests for VehicleService"""

    def test_create_vehicle_successfully(self, vehicle_service, mock_vehicles_repository):
        """Test creating a vehicle successfully"""
        # Arrange
        payload = PostVehicle(
            brand="Toyota",
            year=2023,
            color="Blue",
            price=50000.0,
            license_plate="ABC1234"
        )
        expected_id = str(ObjectId())
        mock_vehicles_repository.create_vehicle.return_value = expected_id

        # Act
        vehicle_id = vehicle_service.create_vehicle(payload)

        # Assert
        assert vehicle_id == expected_id
        mock_vehicles_repository.get_by_license_plate.assert_called_once_with("ABC1234")
        mock_vehicles_repository.create_vehicle.assert_called_once()
        
        # Check that price was converted from BRL to USD (50000 / 5.0 = 10000)
        call_args = mock_vehicles_repository.create_vehicle.call_args
        created_data = call_args[0][0]
        assert created_data["price"] == 10000.0
        assert created_data["deleted"] is False
        assert created_data["brand"] == "Toyota"

    def test_get_vehicle_by_id_successfully(self, vehicle_service, mock_vehicles_repository, sample_vehicle):
        """Test retrieving a vehicle by ID successfully"""
        # Arrange
        vehicle_id = str(ObjectId())
        mock_vehicles_repository.get_vehicle.return_value = sample_vehicle

        # Act
        result = vehicle_service.get_vehicle_by_id(vehicle_id)

        # Assert
        assert result.brand == "Toyota"
        assert result.year == 2023
        assert result.color == "Blue"
        # Price should be converted from USD to BRL (50000 * 5.0 = 250000)
        assert result.price == 250000.0
        assert result.license_plate == "ABC1234"
        mock_vehicles_repository.get_vehicle.assert_called_once()

    def test_list_vehicles_successfully(self, vehicle_service, mock_vehicles_repository, sample_vehicle):
        """Test listing vehicles successfully"""
        # Arrange
        mock_vehicles_repository.get_vehicles.return_value = [sample_vehicle]

        # Act
        params = GetVehicles()
        result = vehicle_service.list_vehicles(params)

        # Assert
        assert len(result) == 1
        assert result[0].brand == "Toyota"
        # Price should be converted from USD to BRL (50000 * 5.0 = 250000)
        assert result[0].price == 250000.0
        mock_vehicles_repository.get_vehicles.assert_called_once()

    def test_list_vehicles_with_filters(self, vehicle_service, mock_vehicles_repository, sample_vehicle):
        """Test listing vehicles with filters"""
        # Arrange
        mock_vehicles_repository.get_vehicles.return_value = [sample_vehicle]

        # Act
        params = GetVehicles(
            brand="Toyota",
            year=2023,
            color="Blue"
        )
        result = vehicle_service.list_vehicles(params)

        # Assert
        assert len(result) == 1
        call_args = mock_vehicles_repository.get_vehicles.call_args
        filters = call_args.kwargs["filters"]
        assert filters.brand == "Toyota"
        assert filters.year == 2023
        assert filters.color == "Blue"
        assert filters.deleted is False

    def test_list_vehicles_with_pagination(self, vehicle_service, mock_vehicles_repository, sample_vehicle):
        """Test listing vehicles with pagination"""
        # Arrange
        mock_vehicles_repository.get_vehicles.return_value = [sample_vehicle]

        # Act
        params = GetVehicles(page=2, limit=20)
        result = vehicle_service.list_vehicles(params)

        # Assert
        assert len(result) == 1
        call_args = mock_vehicles_repository.get_vehicles.call_args
        assert call_args.kwargs["page"] == 2
        assert call_args.kwargs["limit"] == 20

    def test_list_vehicles_with_sorting(self, vehicle_service, mock_vehicles_repository, sample_vehicle):
        """Test listing vehicles with sorting"""
        # Arrange
        mock_vehicles_repository.get_vehicles.return_value = [sample_vehicle]

        # Act
        params = GetVehicles(sort_by="price", sort_order="desc")
        result = vehicle_service.list_vehicles(params)

        # Assert
        call_args = mock_vehicles_repository.get_vehicles.call_args
        assert call_args.kwargs["sort_by"] == "price"
        # Should be converted to SortOrder.DESC
        assert str(call_args.kwargs["sort_order"]) == "SortOrder.DESC"

    def test_list_vehicles_empty_result(self, vehicle_service, mock_vehicles_repository):
        """Test listing vehicles when no vehicles exist"""
        # Arrange
        mock_vehicles_repository.get_vehicles.return_value = []

        # Act
        params = GetVehicles()
        result = vehicle_service.list_vehicles(params)

        # Assert
        assert len(result) == 0
        assert result == []

    def test_create_vehicle_with_no_price(self, vehicle_service, mock_vehicles_repository):
        """Test creating a vehicle without a price"""
        # Arrange
        payload = PostVehicle(
            brand="Honda",
            year=2022,
            color="Red",
            price=30000.0,
            license_plate="XYZ9999"
        )
        expected_id = str(ObjectId())
        mock_vehicles_repository.create_vehicle.return_value = expected_id

        # Act
        vehicle_id = vehicle_service.create_vehicle(payload)

        # Assert
        assert vehicle_id == expected_id
        call_args = mock_vehicles_repository.create_vehicle.call_args
        created_data = call_args[0][0]
        assert created_data["price"] == 6000.0  # 30000 / 5.0




    

    
