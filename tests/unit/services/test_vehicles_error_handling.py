import pytest
from bson import ObjectId
from app.exceptions.exceptions import VehicleAlreadyExists, VehicleNotFound, InvalidID
from app.schemas.vehicles_input_schemas import PostVehicle, PatchVehicle

class TestVehicleServiceErrorHandling:
    """Test error handling in VehicleService methods using specific exceptions"""

    def test_create_vehicle_already_exists(self, vehicle_service, mock_vehicles_repository, sample_vehicle_data):
        """Test that creating a vehicle with an existing license plate raises VehicleAlreadyExists"""
        # Arrange
        mock_vehicles_repository.get_by_license_plate.return_value = sample_vehicle_data
        payload = PostVehicle(**sample_vehicle_data)

        # Act & Assert
        with pytest.raises(VehicleAlreadyExists):
            vehicle_service.create_vehicle(payload)

    def test_get_vehicle_by_id_not_found(self, vehicle_service, mock_vehicles_repository):
        """Test that getting a vehicle by non-existent ID raises VehicleNotFound"""
        # Arrange
        mock_vehicles_repository.get_vehicle.return_value = None
        non_existent_id = str(ObjectId())

        # Act & Assert
        with pytest.raises(VehicleNotFound):
            vehicle_service.get_vehicle_by_id(non_existent_id)


    def test_patch_vehicle_duplicated_license_plate(self, vehicle_service, mock_vehicles_repository, sample_vehicle):
        """Test that updating a vehicle to a license plate that already exists raises VehicleAlreadyExists"""
        # Arrange
        # Simulamos que o veículo existe no banco para passar pela primeira checagem
        mock_vehicles_repository.get_vehicle.return_value = sample_vehicle
        
        # Simulamos que a NOVA placa já pertence a outro veículo
        existing_vehicle_data = sample_vehicle.model_dump()
        existing_vehicle_data["license_plate"] = "DUPLICATE123"
        mock_vehicles_repository.get_by_license_plate.return_value = existing_vehicle_data

        # Act & Assert
        payload = PatchVehicle(id=str(sample_vehicle.id), license_plate="DUPLICATE123")
        with pytest.raises(VehicleAlreadyExists):
            vehicle_service.update_vehicle(str(sample_vehicle.id), payload)

    def test_patch_vehicle_not_found(self, vehicle_service, mock_vehicles_repository):
        """Test that updating a non-existent vehicle raises VehicleNotFound"""
        # Arrange
        mock_vehicles_repository.get_vehicle.return_value = None
        non_existent_id = str(ObjectId())

        # Act & Assert
        payload = PatchVehicle(id=non_existent_id, color="Green")
        with pytest.raises(VehicleNotFound):
            vehicle_service.update_vehicle(non_existent_id, payload)
    
    def test_delete_vehicle_not_found(self, vehicle_service, mock_vehicles_repository):
        """Test that deleting a non-existent vehicle raises VehicleNotFound"""
        # Arrange
        mock_vehicles_repository.get_vehicle.return_value = None
        non_existent_id = str(ObjectId())

        # Act & Assert
        with pytest.raises(VehicleNotFound):
            vehicle_service.delete_vehicle(non_existent_id)
    
    
