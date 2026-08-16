from sqlalchemy import Column, String, Integer, Date, DateTime, Text, ForeignKey, func
from sqlalchemy.orm import relationship
from database import Base


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    first_name = Column(String(255), nullable=False)
    last_name = Column(String(255), nullable=False)
    document_type = Column(String(20), default="V", nullable=False)  # V/E/J/P
    document_number = Column(String(50), nullable=False, index=True)  # cédula/RIF
    birth_date = Column(Date, nullable=True)
    gender = Column(String(20), nullable=True)  # M/F/O
    blood_type = Column(String(10), nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(255), nullable=True)
    address = Column(String(500), nullable=True)
    insurance = Column(String(255), nullable=True)
    insurance_policy = Column(String(100), nullable=True)
    emergency_contact = Column(String(255), nullable=True)
    emergency_phone = Column(String(50), nullable=True)
    allergies_summary = Column(Text, nullable=True)
    history_summary = Column(Text, nullable=True)
    photo_url = Column(String(500), nullable=True)
    consent_accepted = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    tenant = relationship("Tenant")
