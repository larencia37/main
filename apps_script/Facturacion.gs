/**
 * Facturación según normativa SENIAT / IVA Venezuela.
 * - Servicios médico-asistenciales y odontológicos exentos de IVA.
 * - Numeración secuencial de facturas, almacenada en Config.
 * - Generación de PDF en Drive (plantilla DocumentApp).
 */

function emitirFactura(datos) {
  const user = Session.getActiveUser().getEmail();
  const numero = siguienteNumeroFactura_();
  let subtotal = 0;
  (datos.items || []).forEach(function (it) { subtotal += (it.cantidad || 1) * (it.precio || 0); });

  // IVA: los servicios de salud/odontología son exentos.
  const aplicaIva = !!datos.aplicarIva;
  const tasaIva = Number(getConfig_('IVA_RATE', 0.16));
  const iva = aplicaIva ? subtotal * tasaIva : 0;
  const total = subtotal + iva;

  const factura = {
    ID: uuid_(),
    NumeroControl: numero,
    PacienteID: datos.pacienteId,
    Fecha: new Date(),
    Subtotal: subtotal,
    IVA: iva,
    Total: total,
    EstadoPago: 'emitida',
    MetodoPago: datos.metodoPago || '',
    ItemsJSON: JSON.stringify(datos.items || [])
  };

  appendRow_('Facturas', factura,
    ['ID', 'NumeroControl', 'PacienteID', 'Fecha', 'Subtotal', 'IVA', 'Total',
     'EstadoPago', 'MetodoPago', 'ItemsJSON']);
  audit_(user, 'create', 'Factura', factura.ID, { numero: numero, total: total, iva: iva });

  const pdfId = generarPdFFactura_(factura);
  const found = findRow_('Facturas', 'ID', factura.ID);
  if (found) {
    const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Facturas');
    sh.getRange(found.rowIndex, 10).setValue(pdfId);
  }
  return factura;
}

function siguienteNumeroFactura_() {
  const lock = LockService.getScriptLock();
  lock.waitLock(5000);
  try {
    let n = Number(getConfig_('NUM_FACTURA', 0)) + 1;
    const year = new Date().getFullYear();
    setConfig_('NUM_FACTURA', n);
    return Utilities.formatString('F-%04d-%06d', year, n);
  } finally {
    lock.releaseLock();
  }
}

function registrarPago(facturaId, monto, metodo, referencia) {
  const user = Session.getActiveUser().getEmail();
  // Nota: los pagos podrían vivir en una hoja Pagos; aquí se actualiza el estado en Facturas.
  const found = findRow_('Facturas', 'ID', facturaId);
  if (!found) throw new Error('Factura no encontrada');
  const total = Number(found.data[6]);
  const pagado = monto >= total - 0.01;
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Facturas');
  sh.getRange(found.rowIndex, 8).setValue(pagado ? 'pagada' : 'parcial');
  sh.getRange(found.rowIndex, 9).setValue(metodo);
  audit_(user, 'create', 'Pago', facturaId, { monto: monto, metodo: metodo, referencia: referencia });
  return { ok: true, estado: pagado ? 'pagada' : 'parcial' };
}

function generarPdFFactura_(factura) {
  const doc = DocumentApp.create('Factura ' + factura.NumeroControl);
  const body = doc.getBody();
  body.appendParagraph('FACTURA').setHeading(DocumentApp.ParagraphHeading.HEADING1);
  body.appendParagraph('N°: ' + factura.NumeroControl);
  body.appendParagraph('Fecha: ' + new Date(factura.Fecha).toLocaleString());
  body.appendParagraph('Paciente ID: ' + factura.PacienteID);
  body.appendParagraph('');
  const items = JSON.parse(factura.ItemsJSON || '[]');
  items.forEach(function (it) {
    body.appendParagraph((it.cantidad || 1) + ' x ' + it.descripcion + '  $' + it.precio);
  });
  body.appendParagraph('');
  body.appendParagraph('Subtotal: $' + Number(factura.Subtotal).toFixed(2));
  body.appendParagraph('IVA: $' + Number(factura.IVA).toFixed(2) + ' (servicios médicos exentos: 0%)');
  body.appendParagraph('TOTAL: $' + Number(factura.Total).toFixed(2));
  body.appendParagraph('');
  body.appendParagraph('Documento emitido conforme a la normativa del SENIAT. ' +
    'Los servicios médico-asistenciales y odontológicos se encuentran exentos de IVA.');
  doc.saveAndClose();
  const pdf = doc.getAs('application/pdf');
  const file = DriveApp.createFile(pdf);
  DriveApp.getFileById(doc.getId()).setTrashed(true);
  return file.getId();
}
