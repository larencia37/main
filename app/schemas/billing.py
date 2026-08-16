from pydantic import BaseModel
from datetime import datetime


class InvoiceItemCreate(BaseModel):
    description: str
    quantity: float = 1
    unit_price: float = 0
    iva_exempt: bool = True


class InvoiceItemRead(InvoiceItemCreate):
    id: int
    amount: float

    class Config:
        from_attributes = True


class InvoiceCreate(BaseModel):
    patient_id: int
    items: list[InvoiceItemCreate]
    treatment_plan_id: int | None = None
    notes: str | None = None
    currency: str = "USD"
    apply_iva: bool = False  # por defecto servicios médicos exentos


class PaymentCreate(BaseModel):
    invoice_id: int
    amount: float
    method: str
    reference: str | None = None
    notes: str | None = None


class PaymentRead(PaymentCreate):
    id: int
    tenant_id: int
    paid_at: datetime
    received_by: int | None = None

    class Config:
        from_attributes = True


class InvoiceRead(BaseModel):
    id: int
    tenant_id: int
    patient_id: int
    number: str
    invoice_date: datetime
    subtotal: float
    iva_amount: float
    iva_rate: float
    total: float
    currency: str
    status: str
    payment_method: str | None = None
    notes: str | None = None
    treatment_plan_id: int | None = None
    items: list[InvoiceItemRead] = []
    payments: list[PaymentRead] = []
    created_at: datetime

    class Config:
        from_attributes = True
