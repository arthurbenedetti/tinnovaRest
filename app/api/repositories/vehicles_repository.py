from abc import ABC, abstractmethod
from typing import List, Optional, Tuple
from bson import ObjectId
from pydantic import ValidationError
from pymongo import ASCENDING, DESCENDING
from app.exceptions.exceptions import DatabaseError
from app.infrastructure.database.mongo_client import MongoConnector
from app.infrastructure.logger import get_logger
from app.models.vehicles_models import Vehicle
from app.schemas.vehicle_schemas import SortOrder, VehicleFilter

logger = get_logger()

class AbstractVehiclesRepository(ABC):
    @abstractmethod
    def get_vehicle(self, vehicle_id: ObjectId) -> Optional[Vehicle]:
        """Fetches a single vehicle by its database ID."""
        pass

    @abstractmethod
    def get_vehicles(self, 
        filters: VehicleFilter, 
        page: int, 
        limit: int, 
        sort_by: Optional[str], 
        sort_order: SortOrder) -> List[Vehicle]:
        """Fetches a list of vehicles based on pre-constructed MongoDB filters."""
        pass

    @abstractmethod
    def create_vehicle(self, vehicle_data: dict) -> str:
        """Inserts a new vehicle document into the database."""
        pass

    @abstractmethod
    def get_by_license_plate(self, license_plate: str) -> Optional[Vehicle]:
        """Finds a vehicle by its unique license plate."""
        pass

    @abstractmethod
    def soft_delete_vehicle(self, vehicle_id: ObjectId) -> bool:
        """Soft deletes a vehicle by marking it as deleted with a timestamp."""
        pass

    @abstractmethod
    def update_vehicle(self, vehicle_id: ObjectId, update_data: dict) -> bool:
        """Updates a vehicle with the provided data."""
        pass


class VehiclesRepository(AbstractVehiclesRepository):
    def __init__(self, mongo: MongoConnector):
        self.mongo = mongo
        self._collection = self.mongo.get_db()["vehicles"]
    
    def get_by_license_plate(self, license_plate: str) -> Optional[Vehicle]:
        try:
            data = self._collection.find_one({"license_plate": license_plate, "deleted": False})
            return Vehicle(**data) if data else None
        except Exception as e:
            logger.error(f"Error checking plate {license_plate}: {e}", exc_info=True)
            raise DatabaseError()


    def get_vehicle(self, vehicle_id: ObjectId) -> Optional[Vehicle]:
        try:
            data = self._collection.find_one({'_id': vehicle_id, 'deleted': False})
            if not data:
                return None
            return Vehicle(**data)
        except ValidationError as e:
            logger.error(f"Data integrity error for vehicle {vehicle_id}: {e}")
            raise 
        except Exception as e:
            logger.error(f"Database failure fetching vehicle {vehicle_id}: {e}", exc_info=True)
            raise DatabaseError()

    def get_vehicles(
        self, 
        filters: VehicleFilter, 
        page: int, 
        limit: int, 
        sort_by: Optional[str], 
        sort_order: SortOrder
    ) -> List[Vehicle]:
        mongo_query = {"deleted": filters.deleted}
        
        if filters.brand: mongo_query["brand"] = filters.brand
        if filters.year: mongo_query["year"] = filters.year
        if filters.color: mongo_query["color"] = filters.color

        price_query = {}
        if filters.min_price is not None: price_query["$gte"] = filters.min_price
        if filters.max_price is not None: price_query["$lte"] = filters.max_price
        if price_query: mongo_query["price"] = price_query

        skip = (page - 1) * limit
        cursor = self._collection.find(mongo_query)

        if sort_by:
            direction = ASCENDING if sort_order == SortOrder.ASC else DESCENDING
            cursor = cursor.sort(sort_by, direction)

        return [Vehicle(**doc) for doc in cursor.skip(skip).limit(limit)]
         

    def create_vehicle(self, vehicle_data: dict) -> str:
        try:
            result = self._collection.insert_one(vehicle_data)
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Database failure creating vehicle: {e}", exc_info=True)
            raise DatabaseError()


    def soft_delete_vehicle(self, vehicle_id: ObjectId) -> bool:
        try:
            result = self._collection.update_one(
                {'_id': vehicle_id},
                {'$set': {'deleted': True}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Database failure soft deleting vehicle {vehicle_id}: {e}", exc_info=True)
            raise DatabaseError()

    def update_vehicle(self, vehicle_id: ObjectId, update_data: dict) -> bool:
        try:
            result = self._collection.update_one(
                {'_id': vehicle_id, 'deleted': False},
                {'$set': update_data}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Database failure updating vehicle {vehicle_id}: {e}", exc_info=True)
            raise DatabaseError()