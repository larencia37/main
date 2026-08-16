from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import or_
from sqlalchemy.orm import Session, selectinload

from database import get_db
from models.clinical import Allergy, Medication, VitalSign
from models.dental import DentalChart
from models.patient import Patient
from models.user import User
from schemas.patient import PatientCreate, PatientRead, PatientUpdate
from security import get_current_user, get_tenant_id, require_permission, write_audit

router = APIRouter()


def _get_patient_or_404(db: Session, tenant_id: int, patient_id: int) -> Patient:
    patient = db.query(Patient).filter(Patient.id == patient_id, Patient.tenant_id == tenant_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    return patient


@router.post("/", response_model=PatientRead, status_code=201)
def create_patient(
    payload: PatientCreate,
    request: Request,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(require_permission("patients:write")),
):
    exists = (
        db.query(Patient)
        .filter(
            Patient.tenant_id == tenant_id,
            Patient.document_number == payload.document_number,
            Patient.document_type == payload.document_type,
        )
        .first()
    )
    if exists:
        raise HTTPException(status_code=400, detail="Ya existe un paciente con ese documento")
    patient = Patient(tenant_id=tenant_id, **payload.model_dump())
    patient.consent_accepted = datetime.now(timezone.utc)
    db.add(patient)
    db.flush()

    # Crear odontograma vacío para el paciente
    db.add(DentalChart(tenant_id=tenant_id, patient_id=patient.id, teeth_json="{}"))

    write_audit(db, user=user, action="create", entity="patient", entity_id=patient.id, request=request)
    db.commit()
    db.refresh(patient)
    return patient


@router.get("/", response_model=list[PatientRead])
def list_patients(
    q: str | None = Query(None, description="Buscar por cédula, nombre o apellido"),
    limit: int = Query(100, le=500),
    offset: int = 0,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(require_permission("patients:read")),
):
    query = db.query(Patient).filter(Patient.tenant_id == tenant_id, Patient.is_active == 1)
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                Patient.document_number.ilike(like),
                Patient.first_name.ilike(like),
                Patient.last_name.ilike(like),
                Patient.full_name if hasattr(Patient, "full_name") else Patient.first_name.ilike(like),
            )
        )
    return query.order_by(Patient.last_name, Patient.first_name).offset(offset).limit(limit).all()


@router.get("/{patient_id}", response_model=PatientRead)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(require_permission("patients:read")),
):
    return _get_patient_or_404(db, tenant_id, patient_id)


@router.patch("/{patient_id}", response_model=PatientRead)
def update_patient(
    patient_id: int,
    payload: PatientUpdate,
    request: Request,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(require_permission("patients:write")),
):
    patient = _get_patient_or_404(db, tenant_id, patient_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(patient, key, value)
    write_audit(db, user=user, action="update", entity="patient", entity_id=patient.id, request=request)
    db.commit()
    db.refresh(patient)
    return patient


@router.delete("/{patient_id}")
def delete_patient(
    patient_id: int,
    request: Request,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
    user: User = Depends(require_permission("patients:write")),
):
    patient = _get_patient_or_404(db, tenant_id, patient_id)
    # Borrado lógico (la HC debe conservarse por requisitos legales)
    patient.is_active = 0
    write_audit(db, user=user, action="deactivate", entity="patient", entity_id=patient.id, request=request)
    db.commit()
    return {"message": "Paciente desactivado. La historia clínica se conserva por requisitos legales."}
