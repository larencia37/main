from pydantic import BaseModel
from datetime import datetime


class TenantCreate(BaseModel):
    name: str
    legal_name: str | None = None
    rif: str | None = None
    address: str | None = None
    phone: str | None = None


class TenantRead(BaseModel):
    id: int
    name: str
    legal_name: str | None = None
    rif: str | None = None
    address: str | None = None
    phone: str | None = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
