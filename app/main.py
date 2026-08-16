import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.v1 import appointments, audit, auth, billing, clinical, dental, inventory, patients, reports, users
from config import settings
from database import Base, engine
from seed import seed

# Crear tablas y datos de demostración
Base.metadata.create_all(bind=engine)
if os.environ.get("VENEHEALTH_SEED", "1") == "1":
    seed()

app = FastAPI(
    title="VeneHealth — Sistema Hospitalario y Odontológico",
    description=(
        "HIS ligero + Practice Management odontológico, cumpliendo normativa venezolana "
        "(Ley Orgánica de Salud, arts. 28 y 60 CRBV, TSJ 1318/2011, Ley de Mensajes de Datos y Firmas Electrónicas, "
        "Ley contra Delitos Informáticos, exención de IVA en servicios médico-asistenciales)."
    ),
    version=settings.APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.CORS_ORIGINS.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["Autenticación"])
app.include_router(patients.router, prefix="/api/v1/patients", tags=["Pacientes"])
app.include_router(appointments.router, prefix="/api/v1/appointments", tags=["Agenda y Citas"])
app.include_router(clinical.router, prefix="/api/v1", tags=["Historia Clínica"])
app.include_router(dental.router, prefix="/api/v1", tags=["Módulo Odontológico"])
app.include_router(billing.router, prefix="/api/v1", tags=["Facturación y Caja"])
app.include_router(inventory.router, prefix="/api/v1", tags=["Inventario"])
app.include_router(reports.router, prefix="/api/v1", tags=["Reportes e Interoperabilidad"])
app.include_router(users.router, prefix="/api/v1", tags=["Usuarios"])
app.include_router(audit.router, prefix="/api/v1", tags=["Auditoría y Seguridad"])


@app.get("/api/v1/health", tags=["Sistema"])
def health():
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.APP_VERSION}


# Frontend estático
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")


@app.get("/")
def index():
    return FileResponse(os.path.join(os.path.dirname(__file__), "static", "index.html"))
