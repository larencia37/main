from sqlalchemy import Column, String, Integer, DateTime, Text, Float, Date, ForeignKey, func
from sqlalchemy.orm import relationship
from database import Base


class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    sku = Column(String(100), nullable=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=True)  # medicamento/material dental/insumo
    unit = Column(String(50), default="unidad", nullable=False)
    stock = Column(Float, default=0.0, nullable=False)
    min_stock = Column(Float, default=0.0, nullable=False)
    cost = Column(Float, default=0.0, nullable=False)
    price = Column(Float, default=0.0, nullable=False)
    lot = Column(String(100), nullable=True)
    expiration_date = Column(Date, nullable=True)
    is_active = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    item_id = Column(Integer, ForeignKey("inventory_items.id", ondelete="CASCADE"), nullable=False, index=True)
    movement_type = Column(String(30), nullable=False)  # entrada/salida/ajuste
    quantity = Column(Float, nullable=False)
    unit_cost = Column(Float, default=0.0, nullable=True)
    reason = Column(String(255), nullable=True)
    related_id = Column(String(100), nullable=True)  # factura/tratamiento
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    item = relationship("InventoryItem")
