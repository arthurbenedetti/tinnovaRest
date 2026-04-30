from dataclasses import dataclass
from enum import Enum
from typing import Optional

class SortOrder(Enum):
    ASC = "asc"
    DESC = "desc"

@dataclass(frozen=True)
class VehicleFilter:
    brand: Optional[str] = None
    year: Optional[int] = None
    color: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    deleted: bool = False