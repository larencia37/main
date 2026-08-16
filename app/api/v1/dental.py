import json

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from database import get_db
from models.dental import DentalChart, TreatmentPlan, TreatmentPlanItem
from models.patient import Patient
from models.user import User
from schemas.dental import (
    DentalChartRead,
    DentalChartUpdate,
    TreatmentPlanCreate,
    TreatmentPlanRead,
    TreatmentPlanUpdate,
)
from security import get_current_user, get_tenant_id, require_permission, write_audit

router = APIRouter(prefix="/dental")


def _patient(db: Session, tenant_id: int, patient_id: int) -> Patient:
    p = db.query(Patient).filter(Patient.id == patient_id, Patient.tenant_id == tenant_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    return p


@router.get("/chart/{patient_id}", response_model=DentalChartRead)
def get_chart(patient_id: int, db: Session = Depends(get_db),
              tenant_id: int = Depends(get_tenant_id),
              user: User = Depends(require_permission("dental:read"))):
    _patient(db, tenant_id, patient_id)
    chart = db.query(DentalChart).filter(DentalChart.patient_id == patient_id, DentalChart.tenant_id == tenant_id).first()
    if not chart:
        chart = DentalChart(tenant_id=tenant_id, patient_id=patient_id, teeth_json="{}")
        db.add(chart)
        db.commit()
        db.refresh(chart)
    return chart


@router.put("/chart/{patient_id}", response_model=DentalChartRead)
def update_chart(patient_id: int, payload: DentalChartUpdate, request: Request,
                 db: Session = Depends(get_db),
                 tenant_id: int = Depends(get_tenant_id),
                 user: User = Depends(require_permission("dental:write"))):
    _patient(db, tenant_id, patient_id)
    chart = db.query(DentalChart).filter(DentalChart.patient_id == patient_id, DentalChart.tenant_id == tenant_id).first()
    if not chart:
        chart = DentalChart(tenant_id=tenant_id, patient_id=patient_id, teeth_json="{}")
        db.add(chart)
    chart.teeth_json = json.dumps(payload.teeth_json, ensure_ascii=False)
    chart.version += 1
    chart.updated_by = user.id
    write_audit(db, user=user, action="update", entity="dental_chart", entity_id=patient_id, request=request)
    db.commit()
    db.refresh(chart)
    return chart


@router.post("/treatment-plans", response_model=TreatmentPlanRead, status_code=201)
def create_plan(payload: TreatmentPlanCreate, request: Request, db: Session = Depends(get_db),
                tenant_id: int = Depends(get_tenant_id),
                user: User = Depends(require_permission("dental:write"))):
    _patient(db, tenant_id, payload.patient_id)
    plan = TreatmentPlan(
        tenant_id=tenant_id,
        patient_id=payload.patient_id,
        provider_id=user.id,
        title=payload.title,
        notes=payload.notes,
    )
    total = 0.0
    for item in payload.items:
        ti = TreatmentPlanItem(**item.model_dump(), price=item.price)
        total += item.price * 1
        plan.items.append(ti)
    plan.total = total
    db.add(plan)
    write_audit(db, user=user, action="create", entity="treatment_plan", entity_id=None, request=request)
    db.commit()
    db.refresh(plan)
    return plan


@router.get("/treatment-plans/{patient_id}", response_model=list[TreatmentPlanRead])
def list_plans(patient_id: int, db: Session = Depends(get_db),
               tenant_id: int = Depends(get_tenant_id),
               user: User = Depends(require_permission("dental:read"))):
    return db.query(TreatmentPlan).filter(TreatmentPlan.tenant_id == tenant_id, TreatmentPlan.patient_id == patient_id).all()


@router.patch("/treatment-plans/{plan_id}", response_model=TreatmentPlanRead)
def update_plan(plan_id: int, payload: TreatmentPlanUpdate, request: Request,
                db: Session = Depends(get_db),
                tenant_id: int = Depends(get_tenant_id),
                user: User = Depends(require_permission("dental:write"))):
    plan = db.query(TreatmentPlan).filter(TreatmentPlan.id == plan_id, TreatmentPlan.tenant_id == tenant_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan no encontrado")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(plan, k, v)
    write_audit(db, user=user, action="update", entity="treatment_plan", entity_id=plan.id, request=request)
    db.commit()
    db.refresh(plan)
    return plan
