# 🦷 VeneHealth — Sistema Hospitalario y Odontológico (Venezuela)

Sistema administrativo hospitalario y odontológico **HIS ligero + Practice Management**, con cumplimiento de la normativa venezolana. Incluye:

- Gestión de **pacientes** (cédula/RIF, seguros/IVSS, contacto de emergencia).
- **Agenda/citas** con estados y profesionales.
- **Historia clínica electrónica** evoluciones SOAP, alergias, medicamentos, signos vitales, diagnósticos **CIE-10** y **firma electrónica** (hash SHA-256).
- **Módulo odontológico** con **odontograma FDI interactivo** y planes de tratamiento/presupuestos.
- **Facturación y caja** con **exención de IVA** para servicios médico-asistenciales/odontológicos, múltiples métodos de pago y numeración secuencial.
- **Inventario/kardex** con alertas de stock bajo y lotes/vencimientos.
- **Reportes/dashboard** y **exportación JSON para la Historia Clínica Única Digital** (MPPS/MINCYT).
- **RBAC**, **auditoría inmutable** y **consentimientos informados**.
- Implementación de referencia adicional en **Google Apps Script + Sheets** (`apps_script/`).
- Manuales de usuario, administrador, técnico y de cumplimiento en `docs/`.

## Cumplimiento normativo

- Constitución de la República Bolivariana de Venezuela, arts. 28 y 60, y sentencia TSJ 1318/2011 (protección de datos sensibles / hábeas data).
- Ley Orgánica de Salud (historia clínica única, completa, confidencial).
- Ley de Mensajes de Datos y Firmas Electrónicas (sello de integridad y firmas).
- Ley Especial contra Delitos Informáticos (RBAC + auditoría).
- Ley del IVA / Providencias SENIAT (servicios de salud exentos; integración con software homologado cuando aplique).
- Preparado para interoperabilidad con la **Historia Clínica Única Digital** nacional.

## Inicio rápido (local)

```bash
cd app
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

Abra **http://localhost:8000**. La base SQLite se crea automáticamente con datos de demostración.

### Docker

```bash
docker compose up --build
```

### Usuarios de demostración

| Correo | Contraseña | Rol |
|---|---|---|
| admin@clinica.ve | admin123 | Administrador |
| medico@clinica.ve | medico123 | Médico |
| odonto@clinica.ve | odonto123 | Odontólogo |
| recepcion@clinica.ve | recep123 | Recepción |
| caja@clinica.ve | caja123 | Caja |

## Documentación de la API

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Estructura

```
app/
  main.py              # FastAPI, routers, estáticos, seed
  config.py            # Configuración (SQLite/Postgres, IVA, etc.)
  database.py          # SQLAlchemy
  security.py          # JWT, RBAC, hash, auditoría
  seed.py              # Datos de demostración
  models/              # Modelos ORM
  schemas/             # Esquemas Pydantic
  api/v1/              # Endpoints REST
  static/              # SPA (HTML/CSS/JS)
apps_script/           # Implementación Google Sheets + Apps Script
docs/                  # Manuales y cumplimiento
docker-compose.yml
```

## Producción

- Use PostgreSQL configurando `DATABASE_URL`.
- Cambie `SECRET_KEY` y restrinja CORS.
- Sirva tras HTTPS y configure backups.
- Para facturación fiscal formal, integre con un proveedor de software **homologado por el SENIAT**.
- Revise `docs/CUMPLIMIENTO_SEGURIDAD.md` antes del go-live.

## Licencia / uso

Software de referencia para clínicas y consultorios en Venezuela. Revise con asesoría legal y contable local los requisitos fiscales y de protección de datos aplicables a su organización.
