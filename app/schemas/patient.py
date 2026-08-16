from pydantic import BaseModel, EmailStr
from datetime import date, datetime


class PatientBase(BaseModel):
    first_name: str
    last_name: str
    document_type: str = "V"
    document_number: str
    birth_date: date | None = None
    gender: str | None = None
    blood_type: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    address: str | None = None
    insurance: str | None = None
    insurance_policy: str | None = None
    emergency_contact: str | None = None
    emergency_phone: str | None = None
    allergies_summary: str | None = None
    history_summary: str | None = None


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    document_type: str | None = None
    document_number: str | None = None
    birth_date: date | None = None
    gender: str | None = None
    blood_type: str | None = None
    phone: str | None = None
    email: EmailStr | None = None
    address: str | None = None
    insurance: str | None = None
    insurance_policy: str | None = None
    emergency_contact: str | None = None
    emergency_phone: str | None = None
    allergies_summary: str | None = None
    history_summary: str | None = None
    is_active: int | None = None


class PatientRead(PatientBase):
    id: int
    tenant_id: int
    is_active: int
    consent_accepted: datetime | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
