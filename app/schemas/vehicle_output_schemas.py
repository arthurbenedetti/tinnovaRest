from typing import Annotated, Optional

from bson import ObjectId
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field


def validate_id(v: any) -> str:
    if not ObjectId.is_valid(str(v)):
        raise ValueError("Invalid ObjectId format")
    return str(v)

PyObjectId = Annotated[str, BeforeValidator(validate_id)]

class VehicleOutput(BaseModel):
    """
    Vehicle output schema - returned to clients without the internal 'deleted' flag.
    """
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    brand: str
    year: int
    color: str
    price: float
    license_plate: str

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )
