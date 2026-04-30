
from fastapi import Depends

from app.api.repositories.vehicles_repository import VehiclesRepository
from app.api.repositories.conversion_repository import ConversionRepository
from app.api.services.vehicles_service import VehicleService
from app.infrastructure.database.mongo_client import MongoConnector
from app.infrastructure.database.redis_client import RedisConnector
from app.infrastructure.http.http_client import HttpClient


def get_mongo_instance() -> MongoConnector:
    mongo_instance = MongoConnector()
    return mongo_instance

def get_http_instance() -> HttpClient:
    client_instance = HttpClient()
    return client_instance

def get_redis_instance() -> RedisConnector:
    redis_instance = RedisConnector()
    return redis_instance


def get_conversion_repository(
    http_client: HttpClient = Depends(get_http_instance),
    redis_client: RedisConnector = Depends(get_redis_instance)
) -> ConversionRepository:
    return ConversionRepository(http_client=http_client, redis_client=redis_client)


def get_vehicle_repository(mongo: MongoConnector = Depends(get_mongo_instance)) -> VehiclesRepository:
    return VehiclesRepository(mongo=mongo)


def get_vehicle_service(
    repository: VehiclesRepository = Depends(get_vehicle_repository),
    conversion_repository: ConversionRepository = Depends(get_conversion_repository)
) -> VehicleService:
    return VehicleService(repository=repository, conversion_repository=conversion_repository)

