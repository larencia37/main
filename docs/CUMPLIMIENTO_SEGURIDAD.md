# Manual de Cumplimiento y Seguridad

## 1. Marco normativo aplicable (Venezuela, 2026)

| Norma | Implicación en el sistema |
|---|---|
| Constitución (arts. 28 y 60) | Protección de datos de salud, vida privada e intimidad. Acceso/rectificación (hábeas data). |
| TSJ Sala Constitucional N° 1318/2011 | Datos de salud como altamente sensibles; consentimiento, finalidad y confidencialidad. |
| Ley Orgánica de Salud | Historia clínica única, exacta, completa, comprensible y certificada por el profesional tratante. |
| Código de Deontología Médica | HC completa, secreto profesional, acceso reservado. |
| Ley de Mensajes de Datos y Firmas Electrónicas | Validez jurídica de notas y consentimientos electrónicos; sello de integridad. |
| Ley Especial contra Delitos Informáticos | Acceso no autorizado, manipulación y sabotaje tipificados; controles técnicos/organizativos. |
| Ley del IVA / Providencias SENIAT | Servicios médico-asistenciales/odontológicos exentos; facturación digital según corresponda. |
| HC Única Digital (MPPS/MINCYT) | Exportación/interoperabilidad de la historia clínica en formato estructurado. |

## 2. Controles implementados

- **Autenticación fuerte:** JWT con expiración, contraseñas hasheadas con bcrypt.
- **RBAC:** matriz de roles/permisos (`app/security.py`).
- **Aislamiento multi-tenant:** cada consulta filtra por `tenant_id` derivado del token.
- **Auditoría inmutable:** registro append-only con hash SHA-256 por evento.
- **Firma electrónica de notas clínicas:** hash del contenido + marca de tiempo.
- **Consentimientos:** tabla `consents` con aceptación, versión del documento y hash.
- **Borrado lógico de pacientes:** se conserva la HC por requisitos legales.
- **Exención de IVA:** aplicada por defecto a servicios de salud.
- **Exportación HC Única:** JSON estructurado con trazabilidad.
- **Cifrado en tránsito:** HTTPS en despliegue (Google/Proxy).
- **Cifrado en reposo:** provisto por la infraestructura (SQLite/Postgres/Drive).

## 3. Políticas operativas recomendadas

1. Designar un responsable de datos/protección.
2. Capacitar al personal en confidencialidad y delitos informáticos.
3. Recoger consentimiento informado al registro del paciente y por procedimientos sensibles.
4. Minimizar datos: no registrar información innecesaria.
5. Revisión trimestral de usuarios y permisos.
6. Monitorear la bitácora de auditoría ante incidentes.
7. Respaldos cifrados con prueba de restauración periódica.
8. Definir retención: conservar HC según normativa sanitaria; destrucción segura al vencer.

## 4. Respuesta a incidentes

1. Contener (revocar sesiones/tokens, aislar registro).
2. Preservar evidencia (audit_logs, accesos).
3. Notificar a la dirección y, cuando aplique, a los afectados y autoridades.
4. Investigar causa raíz y aplicar correctivos.
5. Documentar y mejorar controles.

## 5. Checklist de auditoría

- [ ] Cada usuario tiene rol y permisos acordes a su función.
- [ ] No hay cuentas compartidas.
- [ ] Las notas clínicas críticas están firmadas.
- [ ] Los pacientes otorgaron consentimiento.
- [ ] Las facturas respetan exención de IVA.
- [ ] Existen respaldos recientes y verificados.
- [ ] La bitácora no presenta huecos ni alteraciones.
- [ ] Se revisaron los accesos de administradores.
- [ ] El despliegue usa HTTPS y `SECRET_KEY` robusta.
