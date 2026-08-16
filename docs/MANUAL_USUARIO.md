# Manual de Usuario — VeneHealth

Sistema administrativo hospitalario y odontológico. Interfaz web en español (es-VE).

## 1. Acceso

1. Abra la URL del sistema en su navegador.
2. Ingrese su correo y contraseña corporativos.
3. El sistema muestra el panel según su rol.

### Credenciales de demostración

| Correo | Contraseña | Rol |
|---|---|---|
| admin@clinica.ve | admin123 | Administrador |
| medico@clinica.ve | medico123 | Médico |
| odonto@clinica.ve | odonto123 | Odontólogo |
| recepcion@clinica.ve | recep123 | Recepción |
| caja@clinica.ve | caja123 | Caja |

## 2. Roles y permisos (RBAC)

- **Administrador:** acceso total, usuarios, auditoría, configuración.
- **Médico:** pacientes, agenda, historia clínica médica, evoluciones, diagnósticos CIE-10.
- **Odontólogo:** pacientes, agenda, historia clínica, odontograma FDI, planes de tratamiento.
- **Recepción:** registro de pacientes, agenda, facturación (sólo lectura).
- **Enfermería:** signos vitales, lectura/escritura de notas clínicas.
- **Caja:** facturas, pagos, inventario.

## 3. Módulos

### Pacientes
- **Nuevo paciente:** complete cédula (formato V-/E-/J-/P-), nombres, apellidos y datos de contacto.
- Al crear un paciente se genera automáticamente su historia clínica y odontograma vacío.
- La eliminación es lógica (se conserva la HC por requisitos legales).
- **Búsqueda:** por cédula, nombre o apellido.

### Agenda y citas
- Cree citas asignando paciente y profesional.
- Estados: programada, confirmada, atendida, cancelada, no-show.
- Se recomienda integrar con Google Calendar (ver manual técnico).

### Historia clínica
- Evoluciones en formato **SOAP** (Subjetivo, Objetivo, Evaluación, Plan).
- Diagnósticos con código **CIE-10**.
- Alergias, medicamentos activos y signos vitales.
- **Firma electrónica:** cada nota puede sellarse con hash SHA-256, cumpliendo la Ley de Mensajes de Datos y Firmas Electrónicas.

### Odontograma (FDI)
- Cuadrícula de 32 piezas con nomenclatura FDI.
- Seleccione el estado (caries, obturación, endodoncia, corona, implante, extraído) y haga clic en cada pieza.
- Guarde con el botón **Guardar odontograma**. Se versiona automáticamente.
- Cree planes de tratamiento por pieza/superficie y genere presupuestos.

### Facturación y caja
- Emita facturas con numeración secuencial automática.
- Los **servicios médico-asistenciales y odontológicos son exentos de IVA** (Ley del IVA Venezuela); se marcan por defecto con IVA 0%.
- Registre pagos en efectivo, transferencia, tarjeta, seguro o zelle.
- Para facturación fiscal formal, exporte los datos al software homologado por el SENIAT que utilice la clínica.

### Inventario
- Medicamentos, materiales dentales e insumos.
- Alertas de stock bajo.
- Movimientos de entrada/salida/ajuste con trazabilidad.

### Reportes
- Panel con KPIs: pacientes, citas, facturación, diagnósticos frecuentes.
- **Exportación HC Única Digital:** descargue la historia clínica en JSON estructurado para el sistema nacional MPPS/MINCYT.

### Auditoría (sólo administrador)
- Bitácora inmutable con usuario, acción, entidad, fecha, IP y sello SHA-256.

## 4. Preguntas frecuentes

**¿Por qué no puedo ver ciertos menús?** Su rol no tiene ese permiso. Solicítelo al administrador.

**¿Se puede editar una evolución ya firmada?** No. Debe crear una nueva evolución con la corrección; la nota original permanece inalterada para trazabilidad.

**¿Cómo respaldo la información?** El administrador debe exportar periódicamente la base de datos (ver Manual del Administrador).
