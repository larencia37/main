from sqlalchemy import Column, String, Integer, DateTime, Text, Float, Boolean, ForeignKey, func
from sqlalchemy.orm import relationship
from database import Base


class DentalChart(Base):
    """Odontograma: estado de piezas en JSON según nomenclatura FDI.
    Estructura de teeth_json:
    {
      "18": {"surfaces": {"O": "caries", "M": "sano"}, "notes": "", "treatments": []},
      ...
    }
    """
    __tablename__ = "dental_charts"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, unique=True)
    teeth_json = Column(Text, default="{}", nullable=False)
    version = Column(Integer, default=1, nullable=False)
    updated_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    patient = relationship("Patient")


class TreatmentPlan(Base):
    __tablename__ = "treatment_plans"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    provider_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    notes = Column(Text, nullable=True)
    status = Column(String(30), default="planificado")  # planificado/en_progreso/completado/cancelado
    total = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    items = relationship("TreatmentPlanItem", back_populates="plan", cascade="all, delete-orphan")


class TreatmentPlanItem(Base):
    __tablename__ = "treatment_plan_items"

    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("treatment_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    tooth_number = Column(String(10), nullable=True)  # FDI ej 11, 36
    surface = Column(String(10), nullable=True)  # M/D/O/V/I
    procedure = Column(String(255), nullable=False)
    price = Column(Float, default=0.0, nullable=False)
    status = Column(String(30), default="pendiente")  # pendiente/en_progreso/completado
    sessions = Column(Integer, default=1, nullable=False)
    completed_sessions = Column(Integer, default=0, nullable=False)

    plan = relationship("TreatmentPlan", back_populates="items")
