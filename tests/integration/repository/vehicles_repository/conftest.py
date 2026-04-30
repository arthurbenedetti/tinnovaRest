import os

from dotenv import load_dotenv
import pytest
from app.infrastructure.database.mongo_client import MongoConnector
from app.api.repositories.vehicles_repository import VehiclesRepository

load_dotenv()
@pytest.fixture(scope="session")
def mongo_connector():
    """
    Cria uma conexão única para toda a sessão de testes.
    Usa o banco 'tinnova_test' (ou o nome que você definiu para testes).
    """
    # Você pode forçar a URI e o DB de teste aqui
    test_uri = os.getenv("MONGO_URI_TEST", "mongodb://localhost:27017")
    test_db = "tinnova_vehicles_test" 

    print(test_uri)
    
    connector = MongoConnector(mongo_uri=test_uri, db_name=test_db)
    connector.connect()
    yield connector
    connector.close()

@pytest.fixture(scope="function")
def vehicles_repo(mongo_connector):
    """
    Instancia o repositório real apontando para o banco de teste.
    Limpa a coleção 'vehicles' antes de cada teste.
    """
    # Limpeza (Setup)
    db = mongo_connector.get_db()
    db["vehicles"].delete_many({})
    
    # Instancia o repositório real
    repository = VehiclesRepository(mongo_connector)
    return repository

@pytest.fixture(scope="function")
def vehicles_repo(mongo_connector):
    """Instancia o repositório real e limpa a coleção antes de cada teste."""
    db = mongo_connector.get_db()
    db["vehicles"].delete_many({})
    
    return VehiclesRepository(mongo_connector)

@pytest.fixture(scope="function")
def db_raw(mongo_connector):
    """
    Retorna a coleção do banco de dados diretamente.
    Útil para inserir dados 'na mão' via PyMongo e testar se o REPO consegue ler.
    """
    db = mongo_connector.get_db()
    return db["vehicles"]

@pytest.fixture
def sample_vehicle_data():
    """Dados padrão para popular o banco nos testes de integração."""
    return {
        "brand": "Toyota",
        "year": 2023,
        "color": "Blue",
        "price": 50000.0,
        "license_plate": "ABC1234",
        "deleted": False
    }