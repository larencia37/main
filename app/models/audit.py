from sqlalchemy import Column, String, Integer, DateTime, Text, Boolean, ForeignKey, func
from database import Base


class AuditLog(Base):
    """Bitácora de auditoría inmutable (append-only a nivel de aplicación)."""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, nullable=True, index=True)
    user_id = Column(Integer, nullable=True, index=True)
    user_email = Column(String(255), nullable=True)
    action = Column(String(100), nullable=False)  # create/update/delete/login/export...
    entity = Column(String(100), nullable=False)
    entity_id = Column(String(100), nullable=True)
    ip = Column(String(64), nullable=True)
    details = Column(Text, nullable=True)
    hash = Column(String(128), nullable=True)  # sello de integridad
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)


class Consent(Base):
    """Consentimientos informados (Ley Mensajes de Datos + protección datos)."""
    __tablename__ = "consents"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    consent_type = Column(String(100), nullable=False)  # registro/tratamiento/proteccion_datos
    document_version = Column(String(50), nullable=True)
    accepted = Column(Boolean, default=False, nullable=False)
    signature_text = Column(String(255), nullable=True)  # nombre/firma digital simple
    signature_hash = Column(String(128), nullable=True)
    ip = Column(String(64), nullable=True)
    accepted_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
