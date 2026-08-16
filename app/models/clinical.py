from sqlalchemy import Column, String, Integer, Date, DateTime, Text, Float, ForeignKey, func
from sqlalchemy.orm import relationship
from database import Base


class MedicalRecord(Base):
    """Carpeta/historia clínica por paciente (una por paciente por sede)."""
    __tablename__ = "medical_records"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, unique=True)
    record_number = Column(String(50), nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    patient = relationship("Patient")


class VitalSign(Base):
    __tablename__ = "vital_signs"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    taken_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    taken_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    temperature_c = Column(Float, nullable=True)
    heart_rate = Column(Integer, nullable=True)
    respiratory_rate = Column(Integer, nullable=True)
    systolic_bp = Column(Integer, nullable=True)
    diastolic_bp = Column(Integer, nullable=True)
    weight_kg = Column(Float, nullable=True)
    height_cm = Column(Float, nullable=True)
    spo2 = Column(Float, nullable=True)
    notes = Column(Text, nullable=True)


class Allergy(Base):
    __tablename__ = "allergies"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    substance = Column(String(255), nullable=False)
    reaction = Column(String(500), nullable=True)
    severity = Column(String(50), nullable=True)  # leve/moderada/grave
    is_active = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class Medication(Base):
    __tablename__ = "medications"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    dose = Column(String(100), nullable=True)
    frequency = Column(String(100), nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    prescribed_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    notes = Column(Text, nullable=True)
    is_active = Column(Integer, default=1, nullable=False)


class ClinicalNote(Base):
    """Evolución clínica en formato SOAP, con firma electrónica simple (hash)."""
    __tablename__ = "clinical_notes"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    provider_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    appointment_id = Column(Integer, ForeignKey("appointments.id", ondelete="SET NULL"), nullable=True)
    note_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    note_type = Column(String(50), default="medica")  # medica/odonto/enfermeria
    subjective = Column(Text, nullable=True)  # motivo/anamnesis
    objective = Column(Text, nullable=True)   # examen/signos
    assessment = Column(Text, nullable=True)  # diagnóstico
    plan = Column(Text, nullable=True)        # plan/indicaciones
    cie10_codes = Column(String(500), nullable=True)  # ej J45,E11
    signature_hash = Column(String(128), nullable=True)
    signed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    provider = relationship("User")
    patient = relationship("Patient")


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    note_id = Column(Integer, ForeignKey("clinical_notes.id", ondelete="CASCADE"), nullable=True)
    cie10_code = Column(String(20), nullable=False, index=True)
    description = Column(String(500), nullable=True)
    diagnosed_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    provider_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    is_active = Column(Integer, default=1, nullable=False)
