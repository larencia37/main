/**
 * Capa de acceso a datos (Data Access Object) sobre Google Sheets.
 * Cada hoja actúa como una tabla; la primera fila es el encabezado.
 */

function sheetToObjects_(sheetName) {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(sheetName);
  const values = sh.getDataRange().getValues();
  if (values.length < 2) return [];
  const headers = values[0];
  return values.slice(1).map(function (row) {
    const obj = {};
    headers.forEach(function (h, i) { obj[h] = row[i]; });
    return obj;
  });
}

function appendRow_(sheetName, obj, headers) {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(sheetName);
  const row = headers.map(function (h) { return obj[h] !== undefined ? obj[h] : ''; });
  sh.appendRow(row);
  return obj;
}

function findRow_(sheetName, field, value) {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(sheetName);
  const data = sh.getDataRange().getValues();
  const headers = data[0];
  const idx = headers.indexOf(field);
  for (let i = 1; i < data.length; i++) {
    if (String(data[i][idx]) === String(value)) return { rowIndex: i + 1, data: data[i], headers: headers };
  }
  return null;
}

function crearPaciente(datos) {
  const user = Session.getActiveUser().getEmail();
  const paciente = {
    ID: uuid_(),
    Cedula: datos.cedula,
    Nombres: datos.nombres,
    Apellidos: datos.apellidos,
    FechaNac: datos.fechaNac || '',
    Sexo: datos.sexo || '',
    Telefono: datos.telefono || '',
    Email: datos.email || '',
    Direccion: datos.direccion || '',
    Seguro: datos.seguro || '',
    Alergias: datos.alergias || '',
    Antecedentes: datos.antecedentes || '',
    FechaRegistro: new Date(),
    Activo: true
  };
  appendRow_('Pacientes', paciente,
    ['ID', 'Cedula', 'Nombres', 'Apellidos', 'FechaNac', 'Sexo', 'Telefono', 'Email',
     'Direccion', 'Seguro', 'Alergias', 'Antecedentes', 'FechaRegistro', 'Activo']);
  audit_(user, 'create', 'Paciente', paciente.ID, paciente);
  return paciente;
}

function buscarPacientes(texto) {
  const lista = sheetToObjects_('Pacientes');
  if (!texto) return lista;
  const t = String(texto).toLowerCase();
  return lista.filter(function (p) {
    return String(p.Cedula).toLowerCase().indexOf(t) >= 0 ||
           String(p.Nombres).toLowerCase().indexOf(t) >= 0 ||
           String(p.Apellidos).toLowerCase().indexOf(t) >= 0;
  });
}

function registrarEvolucion(datos) {
  const user = Session.getActiveUser().getEmail();
  const payload = [datos.pacienteId, datos.subjetivo, datos.objetivo, datos.evaluacion, datos.plan].join('|');
  const firmaHash = Utilities.base64Encode(
    Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, payload + new Date().toISOString())
  );
  const evo = {
    ID: uuid_(),
    PacienteID: datos.pacienteId,
    Fecha: new Date(),
    ProfesionalID: user,
    Tipo: datos.tipo || 'medica',
    Subjetivo: datos.subjetivo || '',
    Objetivo: datos.objetivo || '',
    Evaluacion: datos.evaluacion || '',
    Plan: datos.plan || '',
    CIE10: datos.cie10 || '',
    FirmaHash: firmaHash,
    FirmadoFecha: new Date()
  };
  appendRow_('HC_Evoluciones', evo,
    ['ID', 'PacienteID', 'Fecha', 'ProfesionalID', 'Tipo', 'Subjetivo', 'Objetivo',
     'Evaluacion', 'Plan', 'CIE10', 'FirmaHash', 'FirmadoFecha']);
  audit_(user, 'create', 'Evolucion', evo.ID, { pacienteId: datos.pacienteId });
  return evo;
}

function guardarOdontograma(pacienteId, teethJson) {
  const user = Session.getActiveUser().getEmail();
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Odontograma');
  const found = findRow_('Odontograma', 'PacienteID', pacienteId);
  if (found) {
    sh.getRange(found.rowIndex, 3).setValue(JSON.stringify(teethJson));
    sh.getRange(found.rowIndex, 4).setValue(user);
    sh.getRange(found.rowIndex, 5).setValue((found.data[4] || 0) + 1);
  } else {
    sh.appendRow([pacienteId, new Date(), JSON.stringify(teethJson), user, 1]);
  }
  audit_(user, 'update', 'Odontograma', pacienteId, {});
  return { ok: true };
}
