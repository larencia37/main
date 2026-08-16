# Manual del Administrador — VeneHealth

## 1. Puesta en marcha

### Opción A — Ejecución local (SQLite, recomendada para pruebas)
```bash
cd app
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```
Abra `http://localhost:8000`. La base `venehealth.db` se crea automáticamente con datos de demostración.

### Opción B — Docker
```bash
docker compose up --build
```

### Opción C — PostgreSQL
Configure la variable de entorno:
```
DATABASE_URL=postgresql+psycopg2://usuario:clave@host:5432/venehealth
```

## 2. Variables de entorno

| Variable | Descripción | Defecto |
|---|---|---|
| `DATABASE_URL` | Cadena de conexión SQLAlchemy | `sqlite:///./venehealth.db` |
| `SECRET_KEY` | Secreto para firmar JWT y hashes de auditoría | (cambiar en producción) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Duración del token | 480 |
| `IVA_RATE` | Tasa de IVA general | 0.16 |
| `MEDICAL_SERVICES_IVA_EXEMPT` | Servicios médicos exentos | true |
| `CURRENCY` | Moneda | USD |
| `VENEHEALTH_SEED` | Crea datos de demo al arrancar | 1 |

## 3. Gestión de usuarios

Los usuarios se crean a través del endpoint `POST /api/v1/auth/register` (en producción detrás de invitación/admin). Roles válidos: `admin`, `medico`, `odonto`, `recepcion`, `enfermera`, `caja`, `staff`.

Recomendaciones:
- Crear el administrador inicial y desactivar el registro abierto.
- Usar contraseñas fuertes y, en lo posible, Google Workspace SSO (adaptando el login).
- Cada usuario pertenece a un tenant (sede).

## 4. Respaldos

- **SQLite:** copia periódica del archivo `venehealth.db` (detener la app o usar `.backup`).
- **PostgreSQL:** `pg_dump venehealth > backup.sql`.
- Documentos/adjuntos: almacenar en storage cifrado (MinIO/S3).
- El sistema mantiene bitácora de auditoría inmutable.

## 5. Seguridad

- Despliegue siempre detrás de HTTPS.
- Cambie `SECRET_KEY`.
- El middleware CORS debe restringirse a los dominios de la clínica en producción.
- Realice auditorías semestrales de accesos y revisión normativa.
- Aplique principios de mínimo privilegio.

## 6. Cumplimiento venezolano

- **Ley Orgánica de Salud:** historia clínica conservada íntegra; borrado lógico.
- **CRBV arts. 28 y 60 + TSJ 1318/2011:** datos de salud sensibles, consentimiento y acceso/rectificación.
- **Ley de Mensajes de Datos y Firmas Electrónicas:** sello SHA-256 en evoluciones firmadas.
- **Ley contra Delitos Informáticos:** control de acceso RBAC + logs.
- **SENIAT/IVA:** servicios médico-odontológicos exentos; numeración secuencial.
- **HC Única Digital (MPPS/MINCYT):** exportación JSON en `/reports/export/hc-unica`.

> La homologación SENIAT del software de facturación debe realizarse ante el proveedor autorizado o el ente tributario cuando la clínica lo requiera. Este sistema genera los comprobantes internos; para emisión fiscal formal se recomienda integrar con un proveedor homologado.

## 7. Monitoreo de cuotas (Apps Script)

Si usa la versión Google Sheets/Apps Script en `apps_script/`:
- Runtime máximo 6 min/ejecución.
- Use triggers fraccionados y `LockService` para numeración de facturas.
- Procese lotes con `getValues/setValues` y minimice lecturas/escrituras.

## 8. Solución de problemas

| Problema | Causa / solución |
|---|---|
| No inicia sesión | Credenciales incorrectas o usuario inactivo. Reinicie la base de demo. |
| Error 403 | Su rol no tiene permiso sobre el módulo. |
| Error 401 | Token expirado; inicie sesión nuevamente. |
| Tabla no existe | Elimine `venehealth.db` y reinicie para recrear el esquema. |
