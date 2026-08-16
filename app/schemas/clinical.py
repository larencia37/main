from pydantic import BaseModel
from datetime import date, datetime


class AllergyCreate(BaseModel):
    patient_id: int
    substance: str
    reaction: str | None = None
    severity: str | None = None


class AllergyRead(AllergyCreate):
    id: int
    tenant_id: int
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True


class MedicationCreate(BaseModel):
    patient_id: int
    name: str
    dose: str | None = None
    frequency: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    notes: str | None = None


class MedicationRead(MedicationCreate):
    id: int
    tenant_id: int
    is_active: int

    class Config:
        from_attributes = True


class VitalSignCreate(BaseModel):
    patient_id: int
    temperature_c: float | None = None
    heart_rate: int | None = None
    respiratory_rate: int | None = None
    systolic_bp: int | None = None
    diastolic_bp: int | None = None
    weight_kg: float | None = None
    height_cm: float | None = None
    spo2: float | None = None
    notes: str | None = None


class VitalSignRead(VitalSignCreate):
    id: int
    tenant_id: int
    taken_by: int | None = None
    taken_at: datetime

    class Config:
        from_attributes = True


class ClinicalNoteCreate(BaseModel):
    patient_id: int
    appointment_id: int | None = None
    note_type: str = "medica"
    subjective: str | None = None
    objective: str | None = None
    assessment: str | None = None
    plan: str | None = None
    cie10_codes: str | None = None
    sign: bool = False  # firmar electrónicamente


class ClinicalNoteRead(ClinicalNoteCreate):
    id: int
    tenant_id: int
    provider_id: int
    note_date: datetime
    signature_hash: str | None = None
    signed_at: datetime | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class DiagnosisCreate(BaseModel):
    patient_id: int
    cie10_code: str
    description: str | None = None
    note_id: int | None = None


class DiagnosisRead(DiagnosisCreate):
    id: int
    tenant_id: int
    provider_id: int
    diagnosed_at: datetime
    is_active: int

    class Config:
        from_attributes = True
