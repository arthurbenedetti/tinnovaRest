import pytest
from bson import ObjectId
from app.exceptions.exceptions import DatabaseError
from pymongo.errors import DuplicateKeyError

class TestVehiclesRepositoryWrites:
    """Integration tests for VehicleRepository write operations (CUD)"""

    def test_create_vehicle_success(self, vehicles_repo, sample_vehicle_data):
        """Test happy path for vehicle creation"""
        # Act
        vehicle_id = vehicles_repo.create_vehicle(sample_vehicle_data)

        # Assert
        assert isinstance(vehicle_id, str)
        found = vehicles_repo.get_vehicle(ObjectId(vehicle_id))
        assert found.license_plate == sample_vehicle_data["license_plate"]

    def test_create_vehicle_duplicate_license_plate(self, db_raw, vehicles_repo, sample_vehicle_data):
        """Test adding two vehicles with the same license plate"""
        # Arrange: Garantir que o índice único existe no banco de teste
        db_raw.create_index("license_plate", unique=True)
        
        vehicles_repo.create_vehicle(sample_vehicle_data)
        
        # Act & Assert: O driver deve lançar erro de duplicidade que o repo converte em DatabaseError
        with pytest.raises(DatabaseError):
            vehicles_repo.create_vehicle(sample_vehicle_data)

    def test_create_vehicle_missing_required_fields(self, vehicles_repo):
        """Test adding a vehicle with missing fields (Ensures Pydantic catches it on read)"""
        # Adicionamos 'deleted': False para que a query do repo encontre o documento.
        # Omitimos 'year', 'color' e 'price' para forçar o erro do Pydantic.
        incomplete_data = {
            "brand": "Ford", 
            "license_plate": "MISSING-FIELDS", 
            "deleted": False  # <--- ESSENCIAL
        }
        
        vehicle_id = vehicles_repo.create_vehicle(incomplete_data)
        
        # Agora o find_one vai achar o doc, tentar fazer Vehicle(**data) e estourar a exception
        from pydantic import ValidationError
        with pytest.raises(ValidationError):
            vehicles_repo.get_vehicle(ObjectId(vehicle_id))

    def test_update_vehicle_success(self, vehicles_repo, sample_vehicle_data):
        """Test happy path for updating vehicle data"""
        # Arrange
        v_id = ObjectId(vehicles_repo.create_vehicle(sample_vehicle_data))
        update_payload = {"color": "Hot Pink", "price": 99999.9}

        # Act
        success = vehicles_repo.update_vehicle(v_id, update_payload)

        # Assert
        assert success is True
        updated = vehicles_repo.get_vehicle(v_id)
        assert updated.color == "Hot Pink"
        assert updated.price == 99999.9

    def test_update_to_existing_license_plate(self, db_raw, vehicles_repo):
        """Test updating a vehicle's plate to one that already exists in another record"""
        # Arrange
        db_raw.create_index("license_plate", unique=True)
        v1 = {"brand": "Ford", "year": 2020, "color": "Red", "price": 100, "license_plate": "PLATE-1", "deleted": False}
        v2 = {"brand": "Fiat", "year": 2021, "color": "Blue", "price": 200, "license_plate": "PLATE-2", "deleted": False}
        
        id1 = ObjectId(vehicles_repo.create_vehicle(v1))
        vehicles_repo.create_vehicle(v2)

        # Act & Assert: Tentar mudar a placa do v1 para a placa do v2
        with pytest.raises(DatabaseError):
            vehicles_repo.update_vehicle(id1, {"license_plate": "PLATE-2"})

    def test_soft_delete_vehicle_success(self, vehicles_repo, sample_vehicle_data):
        """Test marking a vehicle as deleted"""
        # Arrange
        v_id = ObjectId(vehicles_repo.create_vehicle(sample_vehicle_data))

        # Act
        success = vehicles_repo.soft_delete_vehicle(v_id)

        # Assert
        assert success is True
        # O get_vehicle deve retornar None porque ele filtra por deleted=False
        assert vehicles_repo.get_vehicle(v_id) is None
        
        # Verificar se ainda existe no banco, mas com flag True
        raw_doc = vehicles_repo._collection.find_one({"_id": v_id})
        assert raw_doc["deleted"] is True

    def test_update_soft_deleted_vehicle_fails(self, vehicles_repo, sample_vehicle_data):
        """Test that we cannot update a vehicle that was soft deleted"""
        # Arrange
        v_id = ObjectId(vehicles_repo.create_vehicle(sample_vehicle_data))
        vehicles_repo.soft_delete_vehicle(v_id)

        # Act
        success = vehicles_repo.update_vehicle(v_id, {"color": "Gold"})

        # Assert
        assert success is False # A query do update tem {'deleted': False}