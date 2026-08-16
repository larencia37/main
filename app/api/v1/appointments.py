from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from database import get_db
from models.appointment import Appointment, STATUSES
from models.patient import Patient
from models.user import User
from schemas.appointment import AppointmentCreate, AppointmentRead, AppointmentUpdate
from security import get_current_user, get_tenant_id, require_permission, write_audit

router = APIRouter()


@router.post("/", response_model=AppointmentRead, status_code=201)
def create_appointment(
    payload: AppointmentCreate,
    request: Request,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(require_permission("appointments:write")),
):
    if payload.status not in STATUSES:
        raise HTTPException(status_code=400, detail=f"Estado inválido. Opciones: {STATUSES}")
    patient = db.query(Patient).filter(Patient.id == payload.patient_id, Patient.tenant_id == tenant_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    appt = Appointment(tenant_id=tenant_id, **payload.model_dump())
    db.add(appt)
    write_audit(db, user=user, action="create", entity="appointment", entity_id=None, request=request,
                details={"patient_id": payload.patient_id, "scheduled_at": payload.scheduled_at.isoformat()})
    db.commit()
    db.refresh(appt)
    return appt


@router.get("/", response_model=list[AppointmentRead])
def list_appointments(
    status: str | None = None,
    provider_id: int | None = None,
    patient_id: int | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(require_permission("appointments:read")),
):
    q = db.query(Appointment).filter(Appointment.tenant_id == tenant_id)
    if status:
        q = q.filter(Appointment.status == status)
    if provider_id:
        q = q.filter(Appointment.provider_id == provider_id)
    if patient_id:
        q = q.filter(Appointment.patient_id == patient_id)
    if date_from:
        q = q.filter(Appointment.scheduled_at >= date_from)
    if date_to:
        q = q.filter(Appointment.scheduled_at <= date_to)
    return q.order_by(Appointment.scheduled_at).limit(500).all()


@router.get("/{appointment_id}", response_model=AppointmentRead)
def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(require_permission("appointments:read")),
):
    appt = db.query(Appointment).filter(Appointment.id == appointment_id, Appointment.tenant_id == tenant_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    return appt


@router.patch("/{appointment_id}", response_model=AppointmentRead)
def update_appointment(
    appointment_id: int,
    payload: AppointmentUpdate,
    request: Request,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(require_permission("appointments:write")),
):
    appt = db.query(Appointment).filter(Appointment.id == appointment_id, Appointment.tenant_id == tenant_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Cita no encontrada")
    if payload.status and payload.status not in STATUSES:
        raise HTTPException(status_code=400, detail="Estado inválido")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(appt, k, v)
    write_audit(db, user=user, action="update", entity="appointment", entity_id=appt.id, request=request)
    db.commit()
    db.refresh(appt)
    return appt
