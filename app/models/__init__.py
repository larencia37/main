from database import Base
from .tenant import Tenant
from .user import User
from .patient import Patient
from .appointment import Appointment
from .clinical import (
    Allergy, ClinicalNote, Diagnosis, MedicalRecord, Medication, VitalSign,
)
from .dental import DentalChart, TreatmentPlan, TreatmentPlanItem
from .billing import Invoice, InvoiceItem, Payment
from .inventory import InventoryItem, InventoryMovement
from .audit import AuditLog, Consent
