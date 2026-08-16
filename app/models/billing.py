from sqlalchemy import Column, String, Integer, DateTime, Text, Float, Boolean, ForeignKey, func
from sqlalchemy.orm import relationship
from database import Base


class Invoice(Base):
    """Factura/nota. Servicios médicos/odontológicos exentos de IVA en VE."""
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True)
    number = Column(String(50), nullable=False, unique=True, index=True)  # N° control/factura
    invoice_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    subtotal = Column(Float, default=0.0, nullable=False)
    iva_amount = Column(Float, default=0.0, nullable=False)
    iva_rate = Column(Float, default=0.0, nullable=False)
    total = Column(Float, default=0.0, nullable=False)
    currency = Column(String(10), default="USD", nullable=False)
    status = Column(String(30), default="emitida")  # emitida/pagada/parcial/anulada
    payment_method = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
    treatment_plan_id = Column(Integer, ForeignKey("treatment_plans.id", ondelete="SET NULL"), nullable=True)
    pdf_path = Column(String(500), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    items = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="invoice", cascade="all, delete-orphan")
    patient = relationship("Patient")


class InvoiceItem(Base):
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False, index=True)
    description = Column(String(500), nullable=False)
    quantity = Column(Float, default=1.0, nullable=False)
    unit_price = Column(Float, default=0.0, nullable=False)
    iva_exempt = Column(Boolean, default=True, nullable=False)
    amount = Column(Float, default=0.0, nullable=False)

    invoice = relationship("Invoice", back_populates="items")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    method = Column(String(50), nullable=False)  # efectivo/transferencia/tarjeta/seguro/zelle
    reference = Column(String(100), nullable=True)
    paid_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    received_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    notes = Column(Text, nullable=True)

    invoice = relationship("Invoice", back_populates="payments")
