

from datetime import datetime
from typing import Literal, Optional

from bson import ObjectId
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class GetVehicles(BaseModel):
    brand: Optional[str] = None
    year: Optional[int] = None
    color: Optional[str] = None
    
    min_price: Optional[float] = Field(default=None, ge=0)
    max_price: Optional[float] = Field(default=None, ge=0)

    sort_by: Optional[Literal["brand", "year", "color", "price"]] = None
    sort_order: Literal["asc", "desc"] = "asc"
    
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=10, ge=1, le=100)

    @model_validator(mode='after')
    def check_price_range(self) -> 'GetVehicles':
        if self.min_price is not None and self.max_price is not None:
            if self.min_price > self.max_price:
                raise ValueError("min_price cannot be greater than max_price")
        return self


class PostVehicle(BaseModel):
    brand: str = Field(..., min_length=1, max_length=50, examples=["Toyota"])
    year: int = Field(..., ge=1886, le=datetime.now().year + 1, description="The vehicle year")
    color: str = Field(..., min_length=3)
    price: float = Field(..., gt=0, description="Price must be bigger than 0")
    license_plate: str = Field(
        ..., 
        min_length=2, 
        max_length=15, 
        pattern=r"^[A-Z0-9\-\s]+$",
        description="International license plate format"
    )

    @field_validator('license_plate', mode='before')
    @classmethod
    def normalize_plate(cls, v: str) -> str:
        return v.strip().upper()


class PatchVehicle(BaseModel):
    # ID obrigatório (sem valor default ou Optional)
    id: str = Field(..., alias="_id", description="The mandatory 24-character hex ID")
    
    brand: Optional[str] = Field(None, min_length=1, max_length=50)
    year: Optional[int] = Field(None, ge=1886, le=datetime.now().year + 1)
    color: Optional[str] = Field(None, min_length=3)
    price: Optional[float] = Field(None, gt=0)
    license_plate: Optional[str] = Field(None, min_length=2, max_length=15, pattern=r"^[A-Z0-9\-\s]+$")

    @field_validator('id', mode='after')
    @classmethod
    def validate_and_transform_id(cls, v: str) -> ObjectId:
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId format. Must be a 24-character hex string.")
        return ObjectId(v)

    @field_validator('license_plate', mode='before')
    @classmethod
    def normalize_plate(cls, v: Optional[str]) -> Optional[str]:
        return v.strip().upper() if v else v

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True
    )