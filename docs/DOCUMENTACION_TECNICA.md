# Documentación Técnica — VeneHealth

## Arquitectura

```
Navegador (HTML/CSS/JS) ──HTTP/JSON──> FastAPI (Uvicorn)
                                         │
                          ┌──────────────┼───────────────┐
                          ▼              ▼               ▼
                     SQLAlchemy      Seguridad        Exportación
                     (SQLite/PG)    (JWT+RBAC+hash)    JSON HC Única
```

- **Backend:** Python 3.11 + FastAPI + SQLAlchemy 2.0.
- **Frontend:** SPA vanilla servida como estáticos (`app/static/`).
- **Base de datos:** SQLite (desarrollo) o PostgreSQL (producción).
- **Autenticación:** OAuth2 Password Flow + JWT (python-jose).
- **Contraseñas:** bcrypt (passlib).
- **Auditoría:** bitácora con sello SHA-256 (encadenamiento simple).
- **Apps Script:** implementación de referencia en `apps_script/` sobre Google Sheets.

## Modelo de datos

| Tabla | Descripción |
|---|---|
| `tenants` | Sedes clínicas multi-tenant |
| `users` | Usuarios con rol y colegiatura |
| `patients` | Pacientes con datos venezolanos (cédula/RIF) |
| `appointments` | Agenda |
| `medical_records` | Número de historia clínica |
| `vital_signs` | Signos vitales |
| `allergies` | Alergias |
| `medications` | Medicamentos activos/históricos |
| `clinical_notes` | Evoluciones SOAP firmadas |
| `diagnoses` | Diagnósticos CIE-10 |
| `dental_charts` | Odontograma FDI en JSON |
| `treatment_plans` / `treatment_plan_items` | Planes odontológicos |
| `invoices` / `invoice_items` / `payments` | Facturación |
| `inventory_items` / `inventory_movements` | Kardex |
| `audit_logs` | Bitácora inmutable |
| `consents` | Consentimientos informados |

## Matriz de permisos

Definida en `app/security.py:ROLE_PERMISSIONS`. Cada endpoint usa `Depends(require_permission("..."))`. El tenant se deriva del JWT (no se confía en una cabecera).

## API principal

- `POST /api/v1/auth/token` — login (form-data).
- `POST /api/v1/auth/register` — registro (demo/producción restringido).
- `GET /api/v1/auth/me` — usuario actual.
- CRUD `/patients`, `/appointments`.
- `/clinical/allergies`, `/medications`, `/vitals`, `/notes`, `/diagnoses`.
- `/dental/chart/{patient_id}` (GET/PUT), `/dental/treatment-plans`.
- `/billing/invoices`, `/billing/payments`.
- `/inventory/items`, `/inventory/movements`.
- `/reports/dashboard`, `/reports/export/hc-unica`.
- `/audit/logs` (admin).
- `/users/providers`.

Documentación interactiva en `/docs` (Swagger) y `/redoc`.

## Formato de exportación HC Única Digital (JSON)

```json
{
  "schema": "venehealth.hc-unica.v1",
  "exported_at": "2026-08-16T...",
  "tenant_id": 1,
  "paciente": {
    "nombres": "...", "apellidos": "...",
    "tipo_documento": "V", "numero_documento": "12345678",
    "fecha_nacimiento": "1985-04-12", "sexo": "M",
    "telefono": "...", "correo": "...", "direccion": "..."
  }
}
```

Extender con evoluciones, diagnósticos CIE-10, odontograma y alergias según el esquema oficial que publique MPPS/MINCYT.

## Convenciones de código

- Modelos en `app/models/`, esquemas Pydantic en `app/schemas/`, routers en `app/api/v1/`.
- Cada router filtra por `tenant_id` derivado del usuario.
- Las acciones sensibles escriben en `audit_logs` con sello SHA-256.
- Las facturas son inmutables: las correcciones se hacen con notas de crédito/débito (a implementar).

## Despliegue en producción

1. Use PostgreSQL y `SECRET_KEY` fuerte desde variables de entorno.
2. Sirva estáticos con un proxy (Nginx/Caddy) y HTTPS.
3- Configure CORS con dominios específicos.
4. Configure backups automáticos y rotación.
5. Integre un proveedor de facturación SENIAT homologado si la clínica requiere factura digital fiscal.
6. (Opcional) Añade Google Workspace SSO/OAuth.

## Ruta de migración desde Google Sheets

Los datos en Hojas pueden importarse a la base relacional mediante CSV por cada hoja/tabla. La estructura del Apps Script (`apps_script/`) mantiene los mismos nombres de campo para facilitar la migración.
