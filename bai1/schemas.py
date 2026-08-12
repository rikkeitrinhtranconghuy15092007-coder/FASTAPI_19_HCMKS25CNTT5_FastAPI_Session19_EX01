from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class WarehouseCreate(BaseModel):
    warehouse_name: str = Field(..., min_length=1)
    location: str = Field(..., min_length=1)


class PackageInWarehouseResponse(BaseModel):
    id: int
    package_code: str
    weight: float

    class Config:
        from_attributes = True


class WarehouseDetailResponse(BaseModel):
    id: int
    warehouse_name: str
    location: str
    packages: List[PackageInWarehouseResponse] = []

    class Config:
        from_attributes = True

class PackageUpdate(BaseModel):
    """Cho phép cập nhật động (PATCH) - mọi field đều optional"""
    package_code: Optional[str] = Field(None, min_length=1)
    weight: Optional[float] = None
    warehouse_id: Optional[int] = None


class PackageResponse(BaseModel):
    id: int
    package_code: str
    weight: float
    warehouse_id: int

    class Config:
        from_attributes = True


class WaybillResponse(BaseModel):
    id: int
    tracking_number: str
    shipping_status: str
    package_id: int

    class Config:
        from_attributes = True


class ResponseEnvelope(BaseModel):
    success: bool
    status_code: int
    message: str
    data: Optional[Any] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    path: Optional[str] = None
