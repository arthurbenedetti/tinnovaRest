import pytest
from unittest.mock import MagicMock
from app.exceptions.exceptions import VehicleNotFound, DatabaseError
from app.infrastructure.auth.token_manager import get_is_admin
from app.dependencies.dependencies import get_vehicle_service
from main import app

class TestVehiclesRouter:

    @pytest.fixture(autouse=True)
    def setup_mocks(self, mock_vehicle_service):
        """
        Força o override de dependências em cada teste individualmente.
        """
        app.dependency_overrides[get_vehicle_service] = lambda: mock_vehicle_service
        app.dependency_overrides[get_is_admin] = lambda: True
        yield
        app.dependency_overrides = {}

    # --- GET /api/vehicles ---

    def test_list_vehicles_success(self, client, mock_vehicle_service):
        mock_vehicle_service.list_vehicles.return_value = [
            {
                "id": "507f1f77bcf86cd799439011", "brand": "Ford", "year": 2020, 
                "color": "Blue", "price": 10000.0, "license_plate": "ABC1234", "deleted": False
            }
        ]
        response = client.get("/api/vehicles")
        assert response.status_code == 200
        assert len(response.json()) == 1

    def test_list_vehicles_query_params_validation(self, client, mock_vehicle_service):
        """Força erro de validação enviando tipo errado para 'ano'"""
        # Se retornar 200 aqui, o Pydantic do seu Schema GetVehicles não está validando tipos
        response = client.get("/api/vehicles", params={"year": "texto"})
        assert response.status_code == 422

    # --- GET /api/vehicles/{id} ---

    def test_get_vehicle_by_id_success(self, client, mock_vehicle_service):
        v_id = "507f1f77bcf86cd799439011"
        mock_vehicle_service.get_vehicle_by_id.return_value = {
            "id": v_id, "brand": "Toyota", "year": 2023, "color": "Silver", 
            "price": 50000.0, "license_plate": "ABC1234", "deleted": False
        }
        response = client.get(f"/api/vehicles/{v_id}")
        assert response.status_code == 200

    # --- POST /api/vehicles ---

    def test_create_vehicle_success(self, client, mock_vehicle_service):
        v_id = "507f1f77bcf86cd799439011"
        mock_vehicle_service.create_vehicle.return_value = v_id
        payload = {
            "brand": "Honda", "year": 2022, "color": "White", 
            "price": 35000.0, "license_plate": "XYZ9999"
        }
        response = client.post("/api/vehicles", json=payload)
        assert response.status_code == 201
        # Ajustado para aceitar o ID que o Mock retornar
        assert response.json()["id"] == v_id

    # --- PATCH /api/vehicles/{id} ---

    def test_update_vehicle_partial_success(self, client, mock_vehicle_service):
        v_id = "507f1f77bcf86cd799439011"
        payload = {"_id": v_id, "brand": "Tesla"} 
        mock_vehicle_service.update_vehicle.return_value = True

        response = client.patch(f"/api/vehicles/{v_id}", json=payload)
        assert response.status_code == 200

    # --- DELETE /api/vehicles/{id} ---

    def test_delete_vehicle_success(self, client, mock_vehicle_service):
        v_id = "507f1f77bcf86cd799439011"
        mock_vehicle_service.delete_vehicle.return_value = True
        response = client.delete(f"/api/vehicles/{v_id}")
        assert response.status_code == 200

    # --- ERROR MAPPING (Aqui provamos que o Mock funciona) ---

    def test_unexpected_error_returns_500(self, client, mock_vehicle_service):
        mock_vehicle_service.list_vehicles.side_effect = Exception("Forced Crash")
        response = client.get("/api/vehicles")
        # Se der 200 aqui, o mock_vehicle_service não está sendo injetado!
        assert response.status_code == 500

    def test_database_error_mapping(self, client, mock_vehicle_service):
        mock_vehicle_service.list_vehicles.side_effect = DatabaseError()
        response = client.get("/api/vehicles")
        assert response.status_code == 500