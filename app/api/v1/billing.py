import datetime as dt

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import func
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models.billing import Invoice, InvoiceItem, Payment
from models.patient import Patient
from models.user import User
from schemas.billing import InvoiceCreate, InvoiceRead, PaymentCreate, PaymentRead
from security import get_current_user, get_tenant_id, require_permission, write_audit

router = APIRouter(prefix="/billing")


def _next_invoice_number(db: Session, tenant_id: int) -> str:
    year = dt.datetime.utcnow().year
    count = db.query(func.count(Invoice.id)).filter(Invoice.tenant_id == tenant_id).scalar() or 0
    return f"F-{year}-{(count + 1):06d}"


@router.post("/invoices", response_model=InvoiceRead, status_code=201)
def create_invoice(payload: InvoiceCreate, request: Request, db: Session = Depends(get_db),
                   tenant_id: int = Depends(get_tenant_id),
                   user: User = Depends(require_permission("billing:write"))):
    patient = db.query(Patient).filter(Patient.id == payload.patient_id, Patient.tenant_id == tenant_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    invoice = Invoice(
        tenant_id=tenant_id,
        patient_id=payload.patient_id,
        number=_next_invoice_number(db, tenant_id),
        currency=payload.currency,
        notes=payload.notes,
        treatment_plan_id=payload.treatment_plan_id,
        created_by=user.id,
    )
    subtotal = 0.0
    iva_amount = 0.0
    rate = settings.IVA_RATE if payload.apply_iva else 0.0
    for it in payload.items:
        amount = round(it.quantity * it.unit_price, 2)
        subtotal += amount
        item_iva = 0.0
        if not it.iva_exempt and payload.apply_iva:
            item_iva = round(amount * rate, 2)
            iva_amount += item_iva
        invoice.items.append(InvoiceItem(
            description=it.description,
            quantity=it.quantity,
            unit_price=it.unit_price,
            iva_exempt=it.iva_exempt,
            amount=amount,
        ))
    invoice.subtotal = round(subtotal, 2)
    invoice.iva_rate = rate
    invoice.iva_amount = round(iva_amount, 2)
    invoice.total = round(subtotal + iva_amount, 2)
    db.add(invoice)
    write_audit(db, user=user, action="create", entity="invoice", entity_id=None, request=request,
                details={"total": invoice.total, "iva_exempt": not payload.apply_iva})
    db.commit()
    db.refresh(invoice)
    return invoice


@router.get("/invoices", response_model=list[InvoiceRead])
def list_invoices(status: str | None = None, patient_id: int | None = None,
                  db: Session = Depends(get_db),
                  tenant_id: int = Depends(get_tenant_id),
                  user: User = Depends(require_permission("billing:read"))):
    q = db.query(Invoice).filter(Invoice.tenant_id == tenant_id)
    if status:
        q = q.filter(Invoice.status == status)
    if patient_id:
        q = q.filter(Invoice.patient_id == patient_id)
    return q.order_by(Invoice.invoice_date.desc()).limit(500).all()


@router.get("/invoices/{invoice_id}", response_model=InvoiceRead)
def get_invoice(invoice_id: int, db: Session = Depends(get_db),
                tenant_id: int = Depends(get_tenant_id),
                user: User = Depends(require_permission("billing:read"))):
    inv = db.query(Invoice).filter(Invoice.id == invoice_id, Invoice.tenant_id == tenant_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Factura no encontrada")
    return inv


@router.post("/payments", response_model=PaymentRead, status_code=201)
def add_payment(payload: PaymentCreate, request: Request, db: Session = Depends(get_db),
                tenant_id: int = Depends(get_tenant_id),
                user: User = Depends(require_permission("billing:write"))):
    inv = db.query(Invoice).filter(Invoice.id == payload.invoice_id, Invoice.tenant_id == tenant_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Factura no encontrada")
    paid = sum(p.amount for p in inv.payments) + payload.amount
    inv.status = "pagada" if paid >= inv.total - 0.01 else "parcial"
    inv.payment_method = payload.method
    payment = Payment(tenant_id=tenant_id, received_by=user.id, **payload.model_dump())
    db.add(payment)
    write_audit(db, user=user, action="create", entity="payment", entity_id=payload.invoice_id,
                request=request, details={"amount": payload.amount, "method": payload.method})
    db.commit()
    db.refresh(payment)
    return payment
