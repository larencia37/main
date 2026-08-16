import csv
import io
import json
import os
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Response
from sqlalchemy import func
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models.appointment import Appointment
from models.billing import Invoice, Payment
from models.clinical import Diagnosis
from models.patient import Patient
from models.user import User
from security import get_current_user, get_tenant_id, require_permission, write_audit

router = APIRouter(prefix="/reports")


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db),
              tenant_id: int = Depends(get_tenant_id),
              user: User = Depends(require_permission("patients:read"))):
    patients = db.query(func.count(Patient.id)).filter(Patient.tenant_id == tenant_id, Patient.is_active == 1).scalar()
    appointments = db.query(func.count(Appointment.id)).filter(Appointment.tenant_id == tenant_id).scalar()
    pending = db.query(func.count(Appointment.id)).filter(
        Appointment.tenant_id == tenant_id, Appointment.status.in_(["scheduled", "confirmed"])).scalar()
    revenue = db.query(func.coalesce(func.sum(Payment.amount), 0)).join(Invoice, Invoice.id == Payment.invoice_id).filter(
        Payment.tenant_id == tenant_id).scalar()
    invoices = db.query(func.count(Invoice.id)).filter(Invoice.tenant_id == tenant_id).scalar()

    top_dx = (db.query(Diagnosis.cie10_code, Diagnosis.description, func.count(Diagnosis.id).label("n"))
              .filter(Diagnosis.tenant_id == tenant_id, Diagnosis.is_active == 1)
              .group_by(Diagnosis.cie10_code, Diagnosis.description)
              .order_by(func.count(Diagnosis.id).desc()).limit(10).all())

    return {
        "patients": patients,
        "appointments": appointments,
        "pending_appointments": pending,
        "invoices": invoices,
        "revenue_collected": float(revenue or 0),
        "currency": settings.CURRENCY,
        "top_diagnoses": [{"code": c, "description": d, "count": n} for c, d, n in top_dx],
    }


@router.get("/export/hc-unica")
def export_hc_unica(patient_id: int, db: Session = Depends(get_db),
                    tenant_id: int = Depends(get_tenant_id),
                    user: User = Depends(require_permission("clinical:read"))):
    """Exporta la historia clínica en JSON estructurado para la HC Única Digital (MPPS/MINCYT)."""
    patient = db.query(Patient).filter(Patient.id == patient_id, Patient.tenant_id == tenant_id).first()
    if not patient:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    write_audit(db, user=user, action="export", entity="hc_unica", entity_id=patient_id)
    db.commit()

    payload = {
        "schema": "venehealth.hc-unica.v1",
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "tenant_id": tenant_id,
        "paciente": {
            "nombres": patient.first_name,
            "apellidos": patient.last_name,
            "tipo_documento": patient.document_type,
            "numero_documento": patient.document_number,
            "fecha_nacimiento": patient.birth_date.isoformat() if patient.birth_date else None,
            "sexo": patient.gender,
            "telefono": patient.phone,
            "correo": patient.email,
            "direccion": patient.address,
            "seguro": patient.insurance,
        },
    }
    os.makedirs(settings.EXPORT_DIR, exist_ok=True)
    path = os.path.join(settings.EXPORT_DIR, f"hc_unica_paciente_{patient_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2, default=str)
    return Response(json.dumps(payload, ensure_ascii=False, indent=2, default=str),
                    media_type="application/json",
                    headers={"Content-Disposition": f"attachment; filename=hc_unica_{patient_id}.json"})
