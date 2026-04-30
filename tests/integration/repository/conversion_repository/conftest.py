import os
import pytest
from dotenv import load_dotenv
from bson import ObjectId

# Infraestrutura
from app.infrastructure.database.mongo_client import MongoConnector
from app.infrastructure.database.redis_client import RedisConnector
from app.infrastructure.http.http_client import HttpClient

# Repositórios
from app.api.repositories.vehicles_repository import VehiclesRepository
from app.api.repositories.conversion_repository import ConversionRepository

load_dotenv()


@pytest.fixture(scope="session")
def mongo_connector():
    """Conexão única com MongoDB de teste para toda a sessão."""
    test_uri = os.getenv("MONGO_URI_TEST", "mongodb://admin:admin@localhost:27017/tinnova_vehicles_test?authSource=admin")
    test_db = "tinnova_vehicles_test"
    
    connector = MongoConnector(mongo_uri=test_uri, db_name=test_db)
    connector.connect()
    yield connector
    connector.close()

@pytest.fixture(scope="session")
def redis_connector():
    """Conexão única com Redis de teste (DB 1) para toda a sessão."""
    test_uri = os.getenv("REDIS_URI_TEST", "redis://:password@localhost:6379/1")
    
    connector = RedisConnector(redis_uri=test_uri)
    connector.get_redis().flushdb()
    
    yield connector
    connector.close()

@pytest.fixture(scope="session")
def http_client():
    """Client HTTP real para ser injetado (será mockado nos testes de repo)."""
    return HttpClient()

@pytest.fixture(scope="function")
def vehicles_repo(mongo_connector):
    """Instancia o repositório de veículos e limpa a coleção antes de cada teste."""
    db = mongo_connector.get_db()
    db["vehicles"].delete_many({}) 
    return VehiclesRepository(mongo_connector)

@pytest.fixture(scope="function")
def conversion_repo(http_client, redis_connector):
    """Instancia o repositório de conversão. O cache é limpo via redis_connector se necessário."""
    return ConversionRepository(
        http_client=http_client,
        redis_client=redis_connector,
        redis_cache_key="usd_to_brl_rate_test"
    )


@pytest.fixture(scope="function")
def db_raw(mongo_connector):
    """Acesso direto à coleção para inserções manuais nos testes."""
    return mongo_connector.get_db()["vehicles"]

@pytest.fixture
def sample_vehicle_data():
    """Massa de dados padrão que respeita o Schema Vehicle do Pydantic."""
    return {
        "brand": "Toyota",
        "year": 2023,
        "color": "Blue",
        "price": 50000.0,
        "license_plate": "ABC1234",
        "deleted": False
    }