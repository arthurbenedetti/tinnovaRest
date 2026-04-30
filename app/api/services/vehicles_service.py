from typing import List, Optional, Tuple
from bson import ObjectId
from pymongo import ASCENDING, DESCENDING

from app.models.vehicles_models import Vehicle
from app.schemas.vehicle_schemas import SortOrder, VehicleFilter
from app.schemas.vehicle_output_schemas import VehicleOutput
from app.schemas.vehicles_input_schemas import GetVehicles, PostVehicle, PatchVehicle
from app.exceptions.exceptions import VehicleAlreadyExists, VehicleNotFound, InvalidID
from app.api.repositories.vehicles_repository import AbstractVehiclesRepository
from app.api.repositories.conversion_repository import AbstractConversionRepository

class VehicleService:
    def __init__(
        self,
        repository: AbstractVehiclesRepository,
        conversion_repository: AbstractConversionRepository
    ):
        self.repository = repository
        self.conversion_repository = conversion_repository

    def create_vehicle(self, payload: PostVehicle) -> str:
        existing = self.repository.get_by_license_plate(payload.license_plate)
        if existing:
            raise VehicleAlreadyExists(f"Vehicle with plate {payload.license_plate} already exists.")
        
        vehicle_data = payload.model_dump()
        vehicle_data["deleted"] = False
        
        if vehicle_data.get("price"):
            usd_rate = self.conversion_repository.get_usd_to_brl()
            vehicle_data["price"] = vehicle_data["price"] / usd_rate

        return self.repository.create_vehicle(vehicle_data)


    def get_vehicle_by_id(self, vehicle_id_str: str) -> VehicleOutput:
        if not ObjectId.is_valid(vehicle_id_str):
            raise InvalidID(f"ID '{vehicle_id_str}' is not a valid 24-character hex string.")

        vehicle = self.repository.get_vehicle(ObjectId(vehicle_id_str))

        if not vehicle:
            raise VehicleNotFound(f"Vehicle with id {vehicle_id_str} not found.")

        if vehicle.price:
            usd_rate = self.conversion_repository.get_usd_to_brl()
            vehicle.price = vehicle.price * usd_rate

        return VehicleOutput(**vehicle.model_dump())


    def list_vehicles(self, params: GetVehicles) -> List[VehicleOutput]:
        filters = VehicleFilter(
            brand=params.brand,
            year=params.year,
            color=params.color,
            min_price=params.min_price,
            max_price=params.max_price,
            deleted=False
        )
        
        sort_order = SortOrder.ASC if params.sort_order == "asc" else SortOrder.DESC
        
        vehicles : List[Vehicle] = self.repository.get_vehicles(
            filters=filters,
            page=params.page,
            limit=params.limit,
            sort_by=params.sort_by,
            sort_order=sort_order
        )
        
        # Convert prices from USD to BRL
        usd_rate = self.conversion_repository.get_usd_to_brl()
        for vehicle in vehicles:
            if vehicle.price:
                vehicle.price = vehicle.price * usd_rate
        
        return [VehicleOutput(**vehicle.model_dump()) for vehicle in vehicles]

    def update_vehicle(self, vehicle_id_str: str, payload: PatchVehicle) -> None:
        """
        Updates a vehicle with the provided patch data.
        Only updates fields that are not None (partial updates).
        If license_plate is being changed, validates it's not already in use.
        Converts price from BRL to USD before storing.
        """
        vehicle = self.repository.get_vehicle(payload.id)
        if not vehicle:
            raise VehicleNotFound(f"Vehicle with id {vehicle_id_str} not found.")

        if payload.license_plate and payload.license_plate != vehicle.license_plate:
            existing = self.repository.get_by_license_plate(payload.license_plate)
            if existing:
                raise VehicleAlreadyExists(f"Vehicle with plate {payload.license_plate} already exists.")

        update_data = payload.model_dump(exclude={'id'}, exclude_none=True)
        
        if "price" in update_data and update_data["price"]:
            usd_rate = self.conversion_repository.get_usd_to_brl()
            update_data["price"] = update_data["price"] / usd_rate
        
        if not update_data:
            return

        self.repository.update_vehicle(payload.id, update_data)

    def delete_vehicle(self, vehicle_id_str: str) -> None:
        """
        Soft deletes a vehicle by marking it as deleted.
        """
        if not ObjectId.is_valid(vehicle_id_str):
            raise InvalidID(f"ID '{vehicle_id_str}' is not a valid 24-character hex string.")

        vehicle_id = ObjectId(vehicle_id_str)
        vehicle = self.repository.get_vehicle(vehicle_id)
        if not vehicle:
            raise VehicleNotFound(f"Vehicle with id {vehicle_id_str} not found.")

        self.repository.soft_delete_vehicle(vehicle_id)