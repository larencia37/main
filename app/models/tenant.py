from sqlalchemy import Column, String, Integer, Boolean, DateTime, func
from database import Base


class Tenant(Base):
    """Sede/clínica multi-tenant."""
    __tablename__ = "tenants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True)
    legal_name = Column(String(255), nullable=True)
    rif = Column(String(50), nullable=True, index=True)
    address = Column(String(500), nullable=True)
    phone = Column(String(50), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
