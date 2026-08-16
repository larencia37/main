"""Datos iniciales de demostración."""
from datetime import date, datetime, timedelta, timezone

from database import SessionLocal, engine, Base
from models import (
    Allergy, Appointment, Consent, DentalChart, Diagnosis,
    InventoryItem, Invoice, InvoiceItem, MedicalRecord, Medication,
    Patient, Payment, Tenant, TreatmentPlan, TreatmentPlanItem, User,
    VitalSign,
)
from security import hash_password


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if db.query(Tenant).first():
        db.close()
        return

    tenant = Tenant(name="Clínica Caracas", legal_name="Clínica Caracas C.A.",
                    rif="J-12345678-9", address="Av. Principal, Caracas", phone="0212-5550000")
    db.add(tenant)
    db.flush()

    admin = User(email="admin@clinica.ve", full_name="Administrador General",
                 hashed_password=hash_password("admin123"), role="admin",
                 tenant_id=tenant.id, is_superuser=True, specialty="Administración")
    med = User(email="medico@clinica.ve", full_name="Dra. María Pérez",
               hashed_password=hash_password("medico123"), role="medico",
               tenant_id=tenant.id, specialty="Medicina General", license_number="M-12345")
    odonto = User(email="odonto@clinica.ve", full_name="Dr. Juan Rodríguez",
                  hashed_password=hash_password("odonto123"), role="odonto",
                  tenant_id=tenant.id, specialty="Odontología", license_number="O-67890")
    recep = User(email="recepcion@clinica.ve", full_name="Lucía González",
                 hashed_password=hash_password("recep123"), role="recepcion", tenant_id=tenant.id)
    caja = User(email="caja@clinica.ve", full_name="Pedro Castro",
                hashed_password=hash_password("caja123"), role="caja", tenant_id=tenant.id)
    db.add_all([admin, med, odonto, recep, caja])
    db.flush()

    p1 = Patient(tenant_id=tenant.id, first_name="Carlos", last_name="Mendoza",
                 document_type="V", document_number="12345678", birth_date=date(1985, 4, 12),
                 gender="M", phone="0414-1234567", email="carlos@example.com",
                 address="Caracas", insurance="Seguros Venezuela",
                 allergies_summary="Penicilina", history_summary="Hipertensión controlada",
                 consent_accepted=datetime.now(timezone.utc))
    p2 = Patient(tenant_id=tenant.id, first_name="Ana", last_name="Díaz",
                 document_type="V", document_number="87654321", birth_date=date(1990, 9, 3),
                 gender="F", phone="0424-7654321", email="ana@example.com",
                 address="Caracas", consent_accepted=datetime.now(timezone.utc))
    db.add_all([p1, p2])
    db.flush()

    for p in (p1, p2):
        db.add(DentalChart(tenant_id=tenant.id, patient_id=p.id, teeth_json="{}"))
        db.add(MedicalRecord(tenant_id=tenant.id, patient_id=p.id, record_number=f"HC-{p.id:06d}"))

    db.add(Allergy(tenant_id=tenant.id, patient_id=p1.id, substance="Penicilina",
                   reaction="Urticaria", severity="moderada"))
    db.add(Medication(tenant_id=tenant.id, patient_id=p1.id, name="Losartán 50mg",
                      dose="1 tableta", frequency="Cada 24h", prescribed_by=med.id))
    db.add(VitalSign(tenant_id=tenant.id, patient_id=p1.id, taken_by=med.id,
                     temperature_c=36.7, heart_rate=78, systolic_bp=120, diastolic_bp=80, weight_kg=75))

    now = datetime.now(timezone.utc)
    db.add(Appointment(tenant_id=tenant.id, patient_id=p1.id, provider_id=med.id,
                       scheduled_at=now + timedelta(hours=2), appointment_type="Control",
                       status="confirmada", reason="Control de presión"))
    db.add(Appointment(tenant_id=tenant.id, patient_id=p2.id, provider_id=odonto.id,
                       scheduled_at=now + timedelta(days=1), appointment_type="Odontología",
                       status="programada", reason="Limpieza dental"))

    # Diagnóstico CIE-10
    db.add(Diagnosis(tenant_id=tenant.id, patient_id=p1.id, provider_id=med.id,
                     cie10_code="I10", description="Hipertensión esencial (primaria)"))

    # Plan odontológico + factura exenta de IVA
    plan = TreatmentPlan(tenant_id=tenant.id, patient_id=p2.id, provider_id=odonto.id,
                         title="Plan de rehabilitación oral", total=350.0, status="planificado")
    plan.items = [
        TreatmentPlanItem(tooth_number="36", surface="O", procedure="Resina fotocurada", price=120.0),
        TreatmentPlanItem(tooth_number="11", procedure="Profilaxis dental", price=80.0),
        TreatmentPlanItem(tooth_number="26", procedure="Endodoncia", price=150.0),
    ]
    db.add(plan)
    db.flush()

    inv = Invoice(tenant_id=tenant.id, patient_id=p2.id, number="F-2026-000001",
                  subtotal=350.0, iva_amount=0.0, iva_rate=0.0, total=350.0,
                  currency="USD", status="pagada", payment_method="efectivo",
                  treatment_plan_id=plan.id, created_by=caja.id,
                  notes="Servicios odontológicos exentos de IVA según Ley del IVA Venezuela.")
    inv.items = [
        InvoiceItem(description="Resina fotocurada pieza 36", quantity=1, unit_price=120, iva_exempt=True, amount=120),
        InvoiceItem(description="Profilaxis dental", quantity=1, unit_price=80, iva_exempt=True, amount=80),
        InvoiceItem(description="Endodoncia pieza 26", quantity=1, unit_price=150, iva_exempt=True, amount=150),
    ]
    inv.payments = [Payment(tenant_id=tenant.id, amount=350.0, method="efectivo", received_by=caja.id)]
    db.add(inv)

    # Inventario
    db.add_all([
        InventoryItem(tenant_id=tenant.id, sku="ANES-001", name="Lidocaína 2%", category="Anestesia",
                      stock=50, min_stock=10, cost=2.5, price=8, lot="L2026A", expiration_date=date(2027, 1, 1)),
        InventoryItem(tenant_id=tenant.id, sku="MAT-002", name="Resina fotocurada A2", category="Material dental",
                      stock=8, min_stock=10, cost=15, price=45, lot="R-55", expiration_date=date(2026, 12, 1)),
        InventoryItem(tenant_id=tenant.id, sku="INS-010", name="Guantes descartables (caja)", category="Insumo",
                      stock=100, min_stock=20, cost=6, price=15),
    ])

    db.add(Consent(tenant_id=tenant.id, patient_id=p1.id, consent_type="registro_y_datos",
                   document_version="v1.0", accepted=True, signature_text="Carlos Mendoza"))
    db.commit()
    db.close()
    print("✔ Datos de demostración creados.")
    print("Usuarios: admin@clinica.ve/admin123 | medico@clinica.ve/medico123 | odonto@clinica.ve/odonto123")


if __name__ == "__main__":
    seed()
