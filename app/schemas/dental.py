from pydantic import BaseModel
from datetime import datetime


class DentalChartRead(BaseModel):
    id: int
    patient_id: int
    teeth_json: str
    version: int
    updated_by: int | None = None
    updated_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class DentalChartUpdate(BaseModel):
    teeth_json: dict


class TreatmentPlanItemCreate(BaseModel):
    tooth_number: str | None = None
    surface: str | None = None
    procedure: str
    price: float = 0
    sessions: int = 1


class TreatmentPlanItemRead(TreatmentPlanItemCreate):
    id: int
    status: str
    completed_sessions: int

    class Config:
        from_attributes = True


class TreatmentPlanCreate(BaseModel):
    patient_id: int
    title: str
    notes: str | None = None
    items: list[TreatmentPlanItemCreate] = []


class TreatmentPlanUpdate(BaseModel):
    title: str | None = None
    notes: str | None = None
    status: str | None = None


class TreatmentPlanRead(BaseModel):
    id: int
    tenant_id: int
    patient_id: int
    provider_id: int
    title: str
    notes: str | None = None
    status: str
    total: float
    items: list[TreatmentPlanItemRead] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
