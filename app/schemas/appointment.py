from pydantic import BaseModel
from datetime import datetime


class AppointmentCreate(BaseModel):
    patient_id: int
    provider_id: int
    scheduled_at: datetime
    duration_minutes: int = 30
    appointment_type: str | None = None
    reason: str | None = None
    notes: str | None = None
    status: str = "scheduled"


class AppointmentUpdate(BaseModel):
    scheduled_at: datetime | None = None
    duration_minutes: int | None = None
    appointment_type: str | None = None
    reason: str | None = None
    notes: str | None = None
    status: str | None = None
    provider_id: int | None = None


class AppointmentRead(BaseModel):
    id: int
    tenant_id: int
    patient_id: int
    provider_id: int
    scheduled_at: datetime
    duration_minutes: int
    appointment_type: str | None = None
    status: str
    reason: str | None = None
    notes: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True
