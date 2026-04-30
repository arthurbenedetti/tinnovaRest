from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, status
from app.dependencies.dependencies import get_vehicle_service
from app.infrastructure.auth.token_manager import get_is_admin
from app.schemas.vehicle_output_schemas import VehicleOutput
from app.schemas.vehicles_input_schemas import GetVehicles, PostVehicle, PatchVehicle
from app.api.services.vehicles_service import VehicleService
from app.exceptions.exceptions import BaseAPIException
from app.infrastructure.logger import get_logger

logger = get_logger()

router = APIRouter(prefix="/vehicles", tags=["Vehicles"])


@router.get("", response_model=List[VehicleOutput], status_code=status.HTTP_200_OK)
async def list_vehicles(
    is_admin: Annotated[bool, Depends(get_is_admin)],
    params: GetVehicles = Depends(),
    service: VehicleService = Depends(get_vehicle_service)
) -> List[VehicleOutput]:
    """
    List all vehicles with optional filters.
    
    Here is the translation for your documentation:
    Query parameters:

        brand: Filter by brand

        year: Filter by year

        color: Filter by color

        min_price: Filter by minimum price

        max_price: Filter by maximum price

        sort_by: Sort by field (brand, year, color, price)

        sort_order: Sort order (asc, desc)

        page: Page number (default: 1)

        limit: Items per page (default: 10)
        
    """
    try:
        return service.list_vehicles(params)
    except BaseAPIException as e:
        logger.error(f"API Exception in list_vehicles: {e.message}", exc_info=True)
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in list_vehicles: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An unexpected error occurred")


@router.get("/{vehicle_id}", response_model=VehicleOutput, status_code=status.HTTP_200_OK)
async def get_vehicle(
    is_admin: Annotated[bool, Depends(get_is_admin)],
    vehicle_id: str,
    service: VehicleService = Depends(get_vehicle_service)
) -> VehicleOutput:
    """
    Get vehicle details by ID.
    
    Path parameters:
    - vehicle_id: MongoDB ObjectId (24-character hex string)
    """
    try:
        return service.get_vehicle_by_id(vehicle_id)
    except BaseAPIException as e:
        logger.error(f"API Exception in get_vehicle: {e.message}", exc_info=True)
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in get_vehicle: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An unexpected error occurred")


@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_vehicle(
    is_admin: Annotated[bool, Depends(get_is_admin)],
    payload: PostVehicle,
    service: VehicleService = Depends(get_vehicle_service),
) -> dict:
    """
    Create a new vehicle.
    
    **Admin only**
    
    Request body:
    - brand: Vehicle brand (required)
    - year: Vehicle year (required)
    - color: Vehicle color (required)
    - price: Vehicle price in currency units (required)
    - license_plate: Vehicle license plate (required)
    """
    if not is_admin:
        raise HTTPException(status_code=403, detail="Admin role required to create vehicles")
    try:
        vehicle_id = service.create_vehicle(payload)
        return {"id": vehicle_id, "message": "Vehicle created successfully"}
    except BaseAPIException as e:
        logger.error(f"API Exception in create_vehicle: {e.message}", exc_info=True)
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in create_vehicle: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An unexpected error occurred")


@router.put("/{vehicle_id}", response_model=dict, status_code=status.HTTP_200_OK)
async def update_vehicle_full(
    is_admin: Annotated[bool, Depends(get_is_admin)],
    vehicle_id: str,
    payload: PatchVehicle,  # Use PostVehicle to enforce all fields required
    service: VehicleService = Depends(get_vehicle_service),
) -> dict:
    """
    Fully update a vehicle (all fields required).
    
    **Admin only**
    
    Path parameters:
    - vehicle_id: MongoDB ObjectId (24-character hex string)
    
    Request body (all fields required):
    - brand: Vehicle brand
    - year: Vehicle year
    - color: Vehicle color
    - price: Vehicle price
    - license_plate: Vehicle license plate
    """
    if not is_admin:
        raise HTTPException(status_code=403, detail="Admin role required to update vehicles")
    try:       
        patch_payload = PatchVehicle(
            _id=vehicle_id,
            brand=payload.brand,
            year=payload.year,
            color=payload.color,
            price=payload.price,
            license_plate=payload.license_plate
        )
        
        service.update_vehicle(vehicle_id, patch_payload)
        return {"message": "Vehicle updated successfully"}
    except BaseAPIException as e:
        logger.error(f"API Exception in update_vehicle_full: {e.message}", exc_info=True)
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in update_vehicle_full: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An unexpected error occurred")


@router.patch("/{vehicle_id}", response_model=dict, status_code=status.HTTP_200_OK)
async def update_vehicle_partial(
    is_admin: Annotated[bool, Depends(get_is_admin)],
    vehicle_id: str,
    payload: PatchVehicle,
    service: VehicleService = Depends(get_vehicle_service),
) -> dict:
    """
    Partially update a vehicle (only provided fields are updated).
    
    **Admin only**
    
    Path parameters:
    - vehicle_id: MongoDB ObjectId (24-character hex string)
    
    Request body (all fields optional):
    - brand: Vehicle brand
    - year: Vehicle year
    - color: Vehicle color
    - price: Vehicle price
    - license_plate: Vehicle license plate
    """
    if not is_admin:
        raise HTTPException(status_code=403, detail="Admin role required to update vehicles")
    try:
        
        # Reconstruct payload with ID from path parameter to ensure correct ID is used
        patch_data = payload.model_dump(exclude={'id'}, exclude_none=True)
        final_payload = PatchVehicle(_id=vehicle_id, **patch_data)
        service.update_vehicle(vehicle_id, final_payload)
        return {"message": "Vehicle updated successfully"}
    except BaseAPIException as e:
        logger.error(f"API Exception in update_vehicle_partial: {e.message}", exc_info=True)
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in update_vehicle_partial: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An unexpected error occurred")


@router.delete("/{vehicle_id}", response_model=dict, status_code=status.HTTP_200_OK)
async def delete_vehicle(
    is_admin: Annotated[bool, Depends(get_is_admin)],
    vehicle_id: str,
    service: VehicleService = Depends(get_vehicle_service),
) -> dict:
    """
    Soft delete a vehicle (marks as deleted without removing from database).
    
    **Admin only**
    
    Path parameters:
    - vehicle_id: MongoDB ObjectId (24-character hex string)
    """
    if not is_admin:
        raise HTTPException(status_code=403, detail="Admin role required to delete vehicles")
    try:   
        service.delete_vehicle(vehicle_id)
        return {"message": "Vehicle deleted successfully"}
    except BaseAPIException as e:
        logger.error(f"API Exception in delete_vehicle: {e.message}", exc_info=True)
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error in delete_vehicle: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="An unexpected error occurred")
