import pytest
from bson import ObjectId
from app.schemas.vehicle_schemas import SortOrder, VehicleFilter

class TestVehiclesRepositoryGets:
    """Integration tests for VehicleRepository read operations"""

    def test_get_vehicle_by_id_success(self, vehicles_repo, sample_vehicle_data):
        """Test fetching a single vehicle by its ID"""
        # Arrange
        vehicle_id_str = vehicles_repo.create_vehicle(sample_vehicle_data)
        vehicle_id = ObjectId(vehicle_id_str)

        # Act
        found = vehicles_repo.get_vehicle(vehicle_id)

        # Assert
        assert found is not None
        assert found.brand == sample_vehicle_data["brand"]
        assert str(found.id) == vehicle_id_str

    def test_get_vehicle_by_id_not_found(self, vehicles_repo):
        """Test that fetching a non-existent ID returns None"""
        # Act
        found = vehicles_repo.get_vehicle(ObjectId())

        # Assert
        assert found is None

    def test_get_by_license_plate_success(self, vehicles_repo, sample_vehicle_data):
        """Test fetching a vehicle by its unique plate"""
        # Arrange
        vehicles_repo.create_vehicle(sample_vehicle_data)

        # Act
        found = vehicles_repo.get_by_license_plate(sample_vehicle_data["license_plate"])

        # Assert
        assert found is not None
        assert found.license_plate == sample_vehicle_data["license_plate"]

    def test_get_by_license_plate_not_found(self, vehicles_repo):
        """Test that fetching a non-existent plate returns None"""
        # Act
        found = vehicles_repo.get_by_license_plate("NON-EXISTENT")

        # Assert
        assert found is None

    def test_get_vehicles_sorting_asc_desc(self, db_raw, vehicles_repo):
        """Test that sorting by price works in both directions"""
        # Arrange: Documentos completos para satisfazer o model Vehicle
        base = {"year": 2020, "color": "Preto", "deleted": False}
        
        v1 = {**base, "brand": "A", "price": 10.0, "license_plate": "P1"}
        v2 = {**base, "brand": "B", "price": 50.0, "license_plate": "P2"}
        v3 = {**base, "brand": "C", "price": 30.0, "license_plate": "P3"}
        
        db_raw.insert_many([v1, v2, v3])

        empty_filter = VehicleFilter()

        # Act
        res_asc = vehicles_repo.get_vehicles(empty_filter, 1, 10, "price", SortOrder.ASC)
        res_desc = vehicles_repo.get_vehicles(empty_filter, 1, 10, "price", SortOrder.DESC)

        # Assert
        assert [v.price for v in res_asc] == [10.0, 30.0, 50.0]
        assert [v.price for v in res_desc] == [50.0, 30.0, 10.0]


    def test_get_vehicles_combined_filters(self, vehicles_repo):
        """Test filtering by multiple fields simultaneously (Brand, Year, Price Range)"""
        # Arrange
        vehicles = [
            {"brand": "Ford", "year": 2020, "price": 15000, "license_plate": "F1", "color": "Blue", "deleted": False},
            {"brand": "Ford", "year": 2022, "price": 25000, "license_plate": "F2", "color": "Black", "deleted": False},
            {"brand": "Fiat", "year": 2022, "price": 20000, "license_plate": "F3", "color": "White", "deleted": False},
            {"brand": "Ford", "year": 2022, "price": 40000, "license_plate": "F4", "color": "Red", "deleted": False},
        ]
        
        # Inserindo os dados
        for v in vehicles: 
            vehicles_repo.create_vehicle(v)

        # Filtro: Ford, Ano 2022, Preço entre 20k e 30k
        filters = VehicleFilter(
            brand="Ford", 
            year=2022, 
            min_price=20000, 
            max_price=30000
        )

        # Act
        results = vehicles_repo.get_vehicles(filters, 1, 10, None, SortOrder.ASC)

        # Assert
        assert len(results) == 1
        assert results[0].brand == "Ford"
        assert results[0].price == 25000
        assert results[0].color == "Black" # Só para garantir que o Pydantic mapeou tudo

    def test_get_vehicles_pagination(self, db_raw, vehicles_repo):
        """Test that page and limit skip records correctly"""
        # Arrange: 5 veículos completos
        vehicles = []
        for i in range(5):
            vehicles.append({
                "brand": "Test", 
                "license_plate": f"PL{i}", 
                "price": 100.0 * i, 
                "year": 2020,      # Obrigatório
                "color": "Branco", # Obrigatório
                "deleted": False
            })
        db_raw.insert_many(vehicles)

        empty_filter = VehicleFilter()

        # Act
        results = vehicles_repo.get_vehicles(empty_filter, page=2, limit=2, sort_by="price", sort_order=SortOrder.ASC)

        # Assert
        assert len(results) == 2
        assert results[0].price == 200.0
        assert results[1].price == 300.0

    def test_get_vehicle_by_id_excluded_if_soft_deleted(self, vehicles_repo, sample_vehicle_data):
        """Test that a soft-deleted vehicle is not returned by get_vehicle"""
        # Arrange
        v_id_str = vehicles_repo.create_vehicle(sample_vehicle_data)
        v_id = ObjectId(v_id_str)
        vehicles_repo.soft_delete_vehicle(v_id)

        # Act
        found = vehicles_repo.get_vehicle(v_id)

        # Assert
        assert found is None

    def test_get_by_license_plate_excluded_if_soft_deleted(self, vehicles_repo, sample_vehicle_data):
        """Test that a soft-deleted vehicle is not returned by license plate"""
        # Arrange
        vehicles_repo.create_vehicle(sample_vehicle_data)
        plate = sample_vehicle_data["license_plate"]
        
        # Pegamos o ID para deletar
        temp_vehicle = vehicles_repo.get_by_license_plate(plate)
        vehicles_repo.soft_delete_vehicle(ObjectId(temp_vehicle.id))

        # Act
        found = vehicles_repo.get_by_license_plate(plate)

        # Assert
        assert found is None

    def test_get_vehicles_list_excludes_deleted_by_default(self, vehicles_repo, sample_vehicle_data):
        """Test that the main list only shows non-deleted vehicles by default"""
        # Arrange
        v1_data = {**sample_vehicle_data, "license_plate": "V1-ACTIVE"}
        v2_data = {**sample_vehicle_data, "license_plate": "V2-DELETED"}
        
        vehicles_repo.create_vehicle(v1_data)
        v2_id = vehicles_repo.create_vehicle(v2_data)
        vehicles_repo.soft_delete_vehicle(ObjectId(v2_id))

        # Act
        # O VehicleFilter padrão tem deleted=False
        results = vehicles_repo.get_vehicles(VehicleFilter(), 1, 10, None, SortOrder.ASC)

        # Assert
        assert len(results) == 1
        assert results[0].license_plate == "V1-ACTIVE"

    def test_get_vehicles_list_can_show_deleted_if_requested(self, vehicles_repo, sample_vehicle_data):
        """Test that we can explicitly fetch only deleted vehicles using the filter"""
        # Arrange
        v1_id = vehicles_repo.create_vehicle(sample_vehicle_data)
        vehicles_repo.soft_delete_vehicle(ObjectId(v1_id))

        # Act
        # Criamos um filtro pedindo especificamente os deletados
        filter_deleted = VehicleFilter(deleted=True)
        results = vehicles_repo.get_vehicles(filter_deleted, 1, 10, None, SortOrder.ASC)

        # Assert
        assert len(results) == 1
        assert results[0].license_plate == sample_vehicle_data["license_plate"]
        assert results[0].deleted is True