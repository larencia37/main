from pydantic import BaseModel
from datetime import date, datetime


class InventoryItemCreate(BaseModel):
    sku: str | None = None
    name: str
    category: str | None = None
    unit: str = "unidad"
    stock: float = 0
    min_stock: float = 0
    cost: float = 0
    price: float = 0
    lot: str | None = None
    expiration_date: date | None = None


class InventoryItemUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    unit: str | None = None
    stock: float | None = None
    min_stock: float | None = None
    cost: float | None = None
    price: float | None = None
    lot: str | None = None
    expiration_date: date | None = None
    is_active: int | None = None


class InventoryItemRead(InventoryItemCreate):
    id: int
    tenant_id: int
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True


class MovementCreate(BaseModel):
    item_id: int
    movement_type: str  # entrada/salida/ajuste
    quantity: float
    unit_cost: float | None = None
    reason: str | None = None
    related_id: str | None = None


class MovementRead(MovementCreate):
    id: int
    tenant_id: int
    created_by: int | None = None
    created_at: datetime

    class Config:
        from_attributes = True
