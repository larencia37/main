/**
 * VeneHealth — Backend Google Apps Script (opcional / alternativa sobre Google Sheets)
 * -----------------------------------------------------------------------------------
 * Implementación de referencia que cumple el plan original sobre Google Sheets + Apps Script.
 * Sirve como capa ligera de datos, auditoría y facturación para clínicas en Venezuela.
 *
 * Cómo usar:
 *   1. Crear una Google Sheet.
 *   2. Extensiones → Apps Script.
 *   3. Pegar este archivo y los archivos hermanos (Database.gs, Facturacion.gs).
 *   4. Ejecutar inicializarBase() una sola vez.
 *   5. Implementar como Web App (yo / dominio).
 *
 * Normativa considerada:
 *   - Ley Orgánica de Salud (HC única, completa, confidencial).
 *   - CRBV arts. 28 y 60 + TSJ 1318/2011 (datos sensibles / hábeas data).
 *   - Ley de Mensajes de Datos y Firmas Electrónicas (hash + sello temporal).
 *   - Ley Especial contra Delitos Informáticos (control de acceso + auditoría).
 *   - IVA 0% en servicios médico-asistenciales/odontológicos.
 */

const HOJAS = [
  'Pacientes', 'Usuarios', 'Citas', 'HC_Evoluciones', 'Odontograma',
  'PlanesTratamiento', 'Facturas', 'MovimientosInventario', 'Inventario',
  'LogsAuditoria', 'Consentimientos', 'Config'
];

const ROLES = {
  admin: ['*'],
  medico: ['patients:read', 'patients:write', 'clinical:*', 'appointments:*', 'dental:read'],
  odonto: ['patients:read', 'patients:write', 'clinical:*', 'appointments:*', 'dental:*', 'billing:read'],
  recepcion: ['patients:read', 'patients:write', 'appointments:*', 'billing:read'],
  enfermera: ['patients:read', 'clinical:read', 'clinical:write', 'vitals:*'],
  caja: ['billing:*', 'patients:read', 'inventory:read']
};

function inicializarBase() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  HOJAS.forEach(function (nombre) {
    if (!ss.getSheetByName(nombre)) ss.insertSheet(nombre);
  });

  ensureHeader_('Pacientes', ['ID', 'Cedula', 'Nombres', 'Apellidos', 'FechaNac', 'Sexo',
    'Telefono', 'Email', 'Direccion', 'Seguro', 'Alergias', 'Antecedentes', 'FechaRegistro', 'Activo']);
  ensureHeader_('Usuarios', ['ID', 'EmailGoogle', 'Nombre', 'Rol', 'Especialidad', 'Activo', 'Creado']);
  ensureHeader_('Citas', ['ID', 'PacienteID', 'ProfesionalID', 'Inicio', 'Fin', 'Tipo', 'Estado', 'Notas', 'CalendarEventID']);
  ensureHeader_('HC_Evoluciones', ['ID', 'PacienteID', 'Fecha', 'ProfesionalID', 'Tipo', 'Subjetivo',
    'Objetivo', 'Evaluacion', 'Plan', 'CIE10', 'FirmaHash', 'FirmadoFecha']);
  ensureHeader_('Odontograma', ['PacienteID', 'Fecha', 'TeethJSON', 'ProfesionalID', 'Version']);
  ensureHeader_('Facturas', ['ID', 'NumeroControl', 'PacienteID', 'Fecha', 'Subtotal', 'IVA', 'Total',
    'EstadoPago', 'MetodoPago', 'ItemsJSON', 'PDF_DriveID']);
  ensureHeader_('Inventario', ['ID', 'SKU', 'Nombre', 'Categoria', 'Stock', 'Minimo', 'Costo', 'Precio', 'Lote', 'Vencimiento']);
  ensureHeader_('MovimientosInventario', ['ID', 'ItemID', 'Tipo', 'Cantidad', 'Razon', 'Fecha', 'Usuario']);
  ensureHeader_('LogsAuditoria', ['ID', 'Fecha', 'Usuario', 'Accion', 'Entidad', 'EntidadID', 'Detalles', 'Hash']);
  ensureHeader_('Consentimientos', ['ID', 'PacienteID', 'Tipo', 'Version', 'Aceptado', 'Firma', 'Hash', 'Fecha']);
  ensureHeader_('Config', ['Clave', 'Valor']);

  setConfig_('IVA_RATE', 0.16);
  setConfig_('MONEDA', 'USD');
  setConfig_('SERVICIOS_MEDICOS_EXENTOS', true);
  setConfig_('NUM_FACTURA', 0);

  SpreadsheetApp.getUi && SpreadsheetApp.getUi().alert('Base inicializada correctamente.');
}

function ensureHeader_(sheetName, headers) {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(sheetName);
  if (sh.getLastRow() === 0) sh.appendRow(headers);
}

function getConfig_(key, def) {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Config');
  const data = sh.getDataRange().getValues();
  for (let i = 1; i < data.length; i++) if (data[i][0] === key) return data[i][1];
  return def;
}
function setConfig_(key, value) {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Config');
  const data = sh.getDataRange().getValues();
  for (let i = 1; i < data.length; i++) {
    if (data[i][0] === key) { sh.getRange(i + 1, 2).setValue(value); return; }
  }
  sh.appendRow([key, value]);
}

function uuid_() {
  return Utilities.getUuid();
}

function audit_(usuario, accion, entidad, entidadId, detalles) {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('LogsAuditoria');
  const payload = JSON.stringify({ usuario: usuario, accion: accion, entidad: entidad, id: entidadId, detalles: detalles, ts: new Date().toISOString() });
  const hash = Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, payload + getConfig_('SECRET', 'venehealth')));
  sh.appendRow([uuid_(), new Date(), usuario, accion, entidad, entidadId, JSON.stringify(detalles || {}), hash]);
}

function doGet(e) {
  return HtmlService.createHtmlOutputFromFile('index')
    .setTitle('VeneHealth')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

function whoami() {
  return Session.getActiveUser().getEmail();
}
