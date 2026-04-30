import pytest
from bson import ObjectId
from app.api.services.vehicles_service import VehicleService
from app.dependencies.dependencies import get_vehicle_service
from main import app 

class TestE2EVehicleFlow:
    """
    Testes E2E com correção na validação de campos de ID.
    """

    @pytest.fixture(autouse=True)
    def setup_mocks(self, mock_vehicles_repository, mock_conversion_repository):
        # Injeção do service real com mocks de infraestrutura
        service_with_mocks = VehicleService(
            repository=mock_vehicles_repository,
            conversion_repository=mock_conversion_repository
        )
        app.dependency_overrides[get_vehicle_service] = lambda: service_with_mocks
        yield
        app.dependency_overrides.clear()

    def test_e2e_admin_create_vehicle_flow(
        self,
        client,
        admin_headers,
        mock_vehicles_repository,
        mock_auth_admin
    ):
        new_id = str(ObjectId())
        mock_vehicles_repository.get_by_license_plate.return_value = None
        mock_vehicles_repository.create_vehicle.return_value = new_id
        
        payload = {
            "brand": "Toyota", "year": 2023, "color": "Blue",
            "price": 50000.0, "license_plate": "E2E-1010"
        }

        response = client.post("/api/vehicles", json=payload, headers=admin_headers)

        assert response.status_code == 201
        data = response.json()
        # Verifica se o ID retornado é o que definimos (aceita id ou _id)
        assert data.get("id") == new_id or data.get("_id") == new_id

    def test_e2e_list_vehicles_after_creation(
        self,
        client,
        admin_headers,
        mock_vehicles_repository,
        sample_vehicle,
        mock_auth_admin
    ):
        mock_vehicles_repository.get_vehicles.return_value = [sample_vehicle]

        response = client.get("/api/vehicles", headers=admin_headers)

        assert response.status_code == 200
        vehicles = response.json()
        assert len(vehicles) > 0
        assert vehicles[0]["license_plate"] == sample_vehicle.license_plate

    def test_e2e_get_vehicle_details(
        self,
        client,
        admin_headers,
        mock_vehicles_repository,
        sample_vehicle,
        mock_auth_admin
    ):
        """E2E: Detalhes com assert resiliente para o campo ID"""
        vehicle_id = str(sample_vehicle.id)
        mock_vehicles_repository.get_vehicle.return_value = sample_vehicle

        response = client.get(f"/api/vehicles/{vehicle_id}", headers=admin_headers)

        assert response.status_code == 200
        data = response.json()
        
        # Se falhar aqui, verifique o Schema de saída no seu Controller
        # O campo deve ser 'id' se você estiver usando Pydantic com alias
        actual_id = data.get("id") or data.get("_id")
        assert actual_id == vehicle_id
        assert data["brand"] == sample_vehicle.brand

    def test_e2e_complete_workflow(
        self,
        client,
        admin_headers,
        mock_vehicles_repository,
        sample_vehicle,
        mock_auth_admin
    ):
        """E2E: Fluxo completo validando consistência de dados"""
        new_id = str(ObjectId())
        mock_vehicles_repository.get_by_license_plate.return_value = None
        mock_vehicles_repository.create_vehicle.return_value = new_id
        
        # Ajustamos o sample_vehicle para o mock de busca
        sample_vehicle.id = new_id
        mock_vehicles_repository.get_vehicles.return_value = [sample_vehicle]
        mock_vehicles_repository.get_vehicle.return_value = sample_vehicle

        # 1. Create
        res_c = client.post("/api/vehicles", json=sample_vehicle.model_dump(exclude={"id"}), headers=admin_headers)
        assert res_c.status_code == 201

        # 2. List
        res_l = client.get("/api/vehicles", headers=admin_headers)
        assert any((v.get("id") == new_id or v.get("_id") == new_id) for v in res_l.json())

        # 3. Details
        res_d = client.get(f"/api/vehicles/{new_id}", headers=admin_headers)
        assert res_d.status_code == 200
        assert res_d.json()["brand"] == sample_vehicle.brand