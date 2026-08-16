from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from database import get_db
from models.clinical import Allergy, ClinicalNote, Diagnosis, Medication, VitalSign
from models.patient import Patient
from models.user import User
from schemas.clinical import (
    AllergyCreate,
    AllergyRead,
    ClinicalNoteCreate,
    ClinicalNoteRead,
    DiagnosisCreate,
    DiagnosisRead,
    MedicationCreate,
    MedicationRead,
    VitalSignCreate,
    VitalSignRead,
)
from security import compute_hash, get_current_user, get_tenant_id, require_permission, write_audit

router = APIRouter(prefix="/clinical")


def _patient(db: Session, tenant_id: int, patient_id: int) -> Patient:
    p = db.query(Patient).filter(Patient.id == patient_id, Patient.tenant_id == tenant_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    return p


# ---------------- Alergias ----------------
@router.post("/allergies", response_model=AllergyRead, status_code=201)
def add_allergy(payload: AllergyCreate, db: Session = Depends(get_db),
                tenant_id: int = Depends(get_tenant_id),
                user: User = Depends(require_permission("clinical:write"))):
    _patient(db, tenant_id, payload.patient_id)
    allergy = Allergy(tenant_id=tenant_id, **payload.model_dump())
    db.add(allergy)
    db.commit()
    db.refresh(allergy)
    return allergy


@router.get("/allergies/{patient_id}", response_model=list[AllergyRead])
def list_allergies(patient_id: int, db: Session = Depends(get_db),
                   tenant_id: int = Depends(get_tenant_id),
                   user: User = Depends(require_permission("clinical:read"))):
    return db.query(Allergy).filter(Allergy.tenant_id == tenant_id, Allergy.patient_id == patient_id).all()


# ---------------- Medicamentos ----------------
@router.post("/medications", response_model=MedicationRead, status_code=201)
def add_medication(payload: MedicationCreate, db: Session = Depends(get_db),
                   tenant_id: int = Depends(get_tenant_id),
                   user: User = Depends(require_permission("clinical:write"))):
    _patient(db, tenant_id, payload.patient_id)
    med = Medication(tenant_id=tenant_id, prescribed_by=user.id, **payload.model_dump(exclude_unset=True))
    db.add(med)
    db.commit()
    db.refresh(med)
    return med


@router.get("/medications/{patient_id}", response_model=list[MedicationRead])
def list_medications(patient_id: int, active_only: bool = True, db: Session = Depends(get_db),
                     tenant_id: int = Depends(get_tenant_id),
                     user: User = Depends(require_permission("clinical:read"))):
    q = db.query(Medication).filter(Medication.tenant_id == tenant_id, Medication.patient_id == patient_id)
    if active_only:
        q = q.filter(Medication.is_active == 1)
    return q.all()


# ---------------- Signos vitales ----------------
@router.post("/vitals", response_model=VitalSignRead, status_code=201)
def add_vitals(payload: VitalSignCreate, db: Session = Depends(get_db),
               tenant_id: int = Depends(get_tenant_id),
               user: User = Depends(require_permission("vitals:write"))):
    _patient(db, tenant_id, payload.patient_id)
    v = VitalSign(tenant_id=tenant_id, taken_by=user.id, **payload.model_dump())
    db.add(v)
    db.commit()
    db.refresh(v)
    return v


@router.get("/vitals/{patient_id}", response_model=list[VitalSignRead])
def list_vitals(patient_id: int, limit: int = 50, db: Session = Depends(get_db),
                tenant_id: int = Depends(get_tenant_id),
                user: User = Depends(require_permission("clinical:read"))):
    return (db.query(VitalSign)
            .filter(VitalSign.tenant_id == tenant_id, VitalSign.patient_id == patient_id)
            .order_by(VitalSign.taken_at.desc()).limit(limit).all())


# ---------------- Notas clínicas / evoluciones (SOAP) ----------------
@router.post("/notes", response_model=ClinicalNoteRead, status_code=201)
def create_note(payload: ClinicalNoteCreate, request: Request, db: Session = Depends(get_db),
                tenant_id: int = Depends(get_tenant_id),
                user: User = Depends(require_permission("clinical:write"))):
    _patient(db, tenant_id, payload.patient_id)
    note = ClinicalNote(
        tenant_id=tenant_id,
        provider_id=user.id,
        **payload.model_dump(exclude={"sign"}),
    )
    if payload.sign:
        note.signed_at = datetime.now(timezone.utc)
        note.signature_hash = compute_hash({
            "note_id": None,
            "patient_id": note.patient_id,
            "provider_id": user.id,
            "content": f"{note.subjective}|{note.objective}|{note.assessment}|{note.plan}",
            "ts": note.signed_at.isoformat(),
        })
    db.add(note)
    db.flush()
    if note.signature_hash:
        note.signature_hash = compute_hash({
            "note_id": note.id,
            "patient_id": note.patient_id,
            "provider_id": user.id,
            "content": f"{note.subjective}|{note.objective}|{note.assessment}|{note.plan}",
            "ts": note.signed_at.isoformat(),
        })
    write_audit(db, user=user, action="create", entity="clinical_note", entity_id=note.id, request=request)
    db.commit()
    db.refresh(note)
    return note


@router.get("/notes/{patient_id}", response_model=list[ClinicalNoteRead])
def list_notes(patient_id: int, db: Session = Depends(get_db),
               tenant_id: int = Depends(get_tenant_id),
               user: User = Depends(require_permission("clinical:read"))):
    return (db.query(ClinicalNote)
            .filter(ClinicalNote.tenant_id == tenant_id, ClinicalNote.patient_id == patient_id)
            .order_by(ClinicalNote.note_date.desc()).all())


# ---------------- Diagnósticos CIE-10 ----------------
@router.post("/diagnoses", response_model=DiagnosisRead, status_code=201)
def add_diagnosis(payload: DiagnosisCreate, db: Session = Depends(get_db),
                  tenant_id: int = Depends(get_tenant_id),
                  user: User = Depends(require_permission("clinical:write"))):
    _patient(db, tenant_id, payload.patient_id)
    d = Diagnosis(tenant_id=tenant_id, provider_id=user.id, **payload.model_dump())
    db.add(d)
    db.commit()
    db.refresh(d)
    return d


@router.get("/diagnoses/{patient_id}", response_model=list[DiagnosisRead])
def list_diagnoses(patient_id: int, db: Session = Depends(get_db),
                   tenant_id: int = Depends(get_tenant_id),
                   user: User = Depends(require_permission("clinical:read"))):
    return db.query(Diagnosis).filter(Diagnosis.tenant_id == tenant_id, Diagnosis.patient_id == patient_id).all()
