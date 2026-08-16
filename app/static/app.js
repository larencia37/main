// VeneHealth — frontend SPA (vanilla JS)
const API = '/api/v1';
let state = { token: localStorage.getItem('vh_token') || null, user: null, page: 'dashboard' };

const PAGES = [
  { id: 'dashboard', label: 'Inicio', icon: '🏠', perm: 'patients:read' },
  { id: 'patients', label: 'Pacientes', icon: '👥', perm: 'patients:read' },
  { id: 'appointments', label: 'Agenda', icon: '📅', perm: 'appointments:read' },
  { id: 'clinical', label: 'Historia Clínica', icon: '🩺', perm: 'clinical:read' },
  { id: 'dental', label: 'Odontograma', icon: '🦷', perm: 'dental:read' },
  { id: 'billing', label: 'Facturación', icon: '🧾', perm: 'billing:read' },
  { id: 'inventory', label: 'Inventario', icon: '📦', perm: 'inventory:read' },
  { id: 'reports', label: 'Reportes', icon: '📊', perm: 'patients:read' },
  { id: 'audit', label: 'Auditoría', icon: '🔒', perm: 'admin' },
];

const ROLE_LABELS = {
  admin: 'Administrador', medico: 'Médico', odonto: 'Odontólogo',
  recepcion: 'Recepción', enfermera: 'Enfermería', caja: 'Caja', staff: 'Personal',
};

// ---------------- API ----------------
async function api(path, opts = {}) {
  const headers = { 'Content-Type': 'application/json', ...(opts.headers || {}) };
  if (state.token) headers.Authorization = `Bearer ${state.token}`;
  const res = await fetch(API + path, { ...opts, headers, body: opts.body ? JSON.stringify(opts.body) : undefined });
  if (res.status === 401) { logout(); throw new Error('No autenticado'); }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail));
  return data;
}

function toast(msg, kind = '') {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.className = 'toast ' + kind;
  setTimeout(() => el.classList.add('hidden'), 3500);
}

// ---------------- Auth ----------------
document.getElementById('login-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const email = document.getElementById('email').value;
  const password = document.getElementById('password').value;
  const err = document.getElementById('login-error');
  err.textContent = '';
  try {
    const res = await fetch(API + '/auth/token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ username: email, password }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Error al iniciar sesión');
    state.token = data.access_token;
    state.user = data.user;
    localStorage.setItem('vh_token', state.token);
    showApp();
  } catch (ex) { err.textContent = ex.message; }
});

document.getElementById('logout').addEventListener('click', logout);
function logout() {
  state.token = null; state.user = null;
  localStorage.removeItem('vh_token');
  document.getElementById('app-view').classList.add('hidden');
  document.getElementById('login-view').classList.remove('hidden');
}

async function showApp() {
  document.getElementById('login-view').classList.add('hidden');
  document.getElementById('app-view').classList.remove('hidden');
  if (!state.user) state.user = await api('/auth/me');
  document.getElementById('user-name').textContent = state.user.full_name;
  document.getElementById('user-role').textContent = ROLE_LABELS[state.user.role] || state.user.role;
  renderNav();
  go(state.page);
}

function hasPerm(perm) {
  if (state.user?.is_superuser || state.user?.role === 'admin') return true;
  // permiso simple basado en rol (el backend es la fuente de verdad)
  const map = {
    'patients:read': ['medico', 'odonto', 'recepcion', 'enfermera', 'caja'],
    'patients:write': ['medico', 'odonto', 'recepcion'],
    'appointments:read': ['medico', 'odonto', 'recepcion'],
    'appointments:write': ['medico', 'odonto', 'recepcion'],
    'clinical:read': ['medico', 'odonto', 'enfermera'],
    'clinical:write': ['medico', 'odonto', 'enfermera'],
    'dental:read': ['odonto'],
    'dental:write': ['odonto'],
    'billing:read': ['caja', 'odonto', 'recepcion'],
    'billing:write': ['caja'],
    'inventory:read': ['caja'],
    'inventory:write': ['caja'],
    'vitals:write': ['enfermera', 'medico', 'odonto'],
  };
  return (map[perm] || []).includes(state.user?.role);
}

function renderNav() {
  const nav = document.getElementById('nav');
  nav.innerHTML = '';
  PAGES.filter(p => p.perm === 'admin' ? state.user.role === 'admin' || state.user.is_superuser : hasPerm(p.perm))
    .forEach(p => {
      const a = document.createElement('a');
      a.className = 'nav-item' + (state.page === p.id ? ' active' : '');
      a.innerHTML = `<span>${p.icon}</span> ${p.label}`;
      a.onclick = () => go(p.id);
      nav.appendChild(a);
    });
}

function go(page) {
  state.page = page;
  renderNav();
  const titles = Object.fromEntries(PAGES.map(p => [p.id, p.label]));
  document.getElementById('page-title').textContent = titles[page] || '';
  document.getElementById('page-actions').innerHTML = '';
  const renderers = { dashboard, patients, appointments, clinical, dental, billing, inventory, reports, audit };
  (renderers[page] || dashboard)();
}

// ---------------- Modal ----------------
function modal(title, bodyEl, onMount) {
  document.getElementById('modal-title').textContent = title;
  const mb = document.getElementById('modal-body');
  mb.innerHTML = '';
  mb.appendChild(bodyEl);
  document.getElementById('modal').classList.remove('hidden');
  if (onMount) onMount(mb);
}
document.getElementById('modal-close').onclick = () => document.getElementById('modal').classList.add('hidden');

function el(tag, attrs = {}, children = []) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'class') e.className = v;
    else if (k.startsWith('on')) e[k.toLowerCase()] = v;
    else if (k === 'html') e.innerHTML = v;
    else e.setAttribute(k, v);
  }
  (Array.isArray(children) ? children : [children]).forEach(c => {
    if (c == null) return;
    e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
  });
  return e;
}

// ---------------- Dashboard ----------------
async function dashboard() {
  const page = document.getElementById('page');
  page.innerHTML = '<p class="muted">Cargando…</p>';
  const d = await api('/reports/dashboard');
  const kpis = [
    ['Pacientes activos', d.patients, '👥'],
    ['Citas totales', d.appointments, '📅'],
    ['Citas por atender', d.pending_appointments, '⏰'],
    ['Facturas emitidas', d.invoices, '🧾'],
    [`Ingresos cobrados (${d.currency})`, d.revenue_collected.toFixed(2), '💰'],
  ];
  page.innerHTML = '';
  const grid = el('div', { class: 'grid kpi' });
  kpis.forEach(([label, value, icon]) => {
    grid.appendChild(el('div', { class: 'card' }, [
      el('div', { class: 'label' }, label),
      el('div', { class: 'value' }, `${icon} ${value}`),
    ]));
  });
  page.appendChild(grid);

  const dx = el('div', { class: 'card', style: 'margin-top:16px' });
  dx.appendChild(el('h3', {}, 'Diagnósticos CIE-10 más frecuentes'));
  if (!d.top_diagnoses.length) dx.appendChild(el('p', { class: 'muted' }, 'Sin datos aún.'));
  else {
    const tbl = el('table');
    tbl.innerHTML = '<thead><tr><th>Código</th><th>Descripción</th><th>Casos</th></tr></thead>';
    const tb = el('tbody');
    d.top_diagnoses.forEach(x => tb.appendChild(el('tr', {}, [
      el('td', {}, x.code), el('td', {}, x.description || '—'), el('td', {}, String(x.count)),
    ])));
    tbl.appendChild(tb); dx.appendChild(tbl);
  }
  page.appendChild(dx);

  page.appendChild(el('div', { class: 'card', style: 'margin-top:16px' }, [
    el('h3', {}, 'Cumplimiento normativo venezolano'),
    el('ul', {}, [
      el('li', {}, 'Ley Orgánica de Salud: historia clínica única, completa y confidencial.'),
      el('li', {}, 'CRBV arts. 28 y 60 + TSJ 1318/2011: protección de datos de salud (hábeas data).'),
      el('li', {}, 'Ley de Mensajes de Datos y Firmas Electrónicas: notas clínicas firmadas con hash.'),
      el('li', {}, 'Ley contra Delitos Informáticos: RBAC y bitácora de auditoría inmutable.'),
      el('li', {}, 'SENIAT / IVA: servicios médico-asistenciales y odontológicos exentos (0%).'),
      el('li', {}, 'Exportación HC Única Digital (MPPS/MINCYT) en JSON estructurado.'),
    ]),
  ]));
}

// ---------------- Pacientes ----------------
async function patients() {
  const page = document.getElementById('page');
  page.innerHTML = '';
  const actions = document.getElementById('page-actions');
  if (hasPerm('patients:write')) {
    const btn = el('button', { class: 'btn primary', onclick: patientForm }, '+ Nuevo paciente');
    actions.appendChild(btn);
  }
  const search = el('input', { placeholder: 'Buscar por cédula, nombre…', oninput: debounce(reload, 300) });
  const toolbar = el('div', { class: 'toolbar' }, [search]);
  page.appendChild(toolbar);
  const tbl = el('table');
  tbl.innerHTML = '<thead><tr><th>Cédula</th><th>Nombre</th><th>Teléfono</th><th>Seguro</th><th>Acciones</th></tr></thead>';
  const tb = el('tbody');
  tbl.appendChild(tb);
  page.appendChild(tbl);

  async function reload() {
    const q = search.value.trim();
    const list = await api('/patients/' + (q ? `?q=${encodeURIComponent(q)}` : ''));
    tb.innerHTML = '';
    list.forEach(p => tb.appendChild(el('tr', {}, [
      el('td', {}, `${p.document_type}-${p.document_number}`),
      el('td', {}, `${p.first_name} ${p.last_name}`),
      el('td', {}, p.phone || '—'),
      el('td', {}, p.insurance || '—'),
      el('td', {}, [
        el('button', { class: 'btn small ghost', onclick: () => openPatient(p.id) }, 'Ver ficha'),
      ]),
    ])));
    if (!list.length) tb.appendChild(el('tr', {}, [el('td', { colspan: 5, class: 'muted' }, 'No hay pacientes.')]));
  }
  reload();
}

function patientForm() {
  const form = el('form', { class: 'form-grid' });
  const fields = [
    ['first_name', 'Nombres', 'text', true], ['last_name', 'Apellidos', 'text', true],
    ['document_type', 'Tipo doc (V/E/J/P)', 'text', true], ['document_number', 'N° documento', 'text', true],
    ['birth_date', 'Fecha nacimiento', 'date'], ['gender', 'Sexo (M/F/O)', 'text'],
    ['phone', 'Teléfono', 'tel'], ['email', 'Email', 'email'],
    ['insurance', 'Seguro/IVSS', 'text'], ['insurance_policy', 'Póliza', 'text'],
    ['emergency_contact', 'Contacto emergencia', 'text'], ['emergency_phone', 'Tel. emergencia', 'tel'],
    ['blood_type', 'Tipo de sangre', 'text'], ['address', 'Dirección', 'text'],
  ];
  fields.forEach(([name, label, type, req]) => {
    form.appendChild(el('div', {}, [el('label', {}, label), el('input', { name, type, required: req ? true : false })]));
  });
  form.appendChild(el('div', { class: 'full' }, [
    el('label', {}, 'Alergias'), el('textarea', { name: 'allergies_summary' }),
  ]));
  form.appendChild(el('div', { class: 'full' }, [
    el('label', {}, 'Antecedentes'), el('textarea', { name: 'history_summary' }),
  ]));
  const submit = el('button', { class: 'btn primary full', type: 'submit' }, 'Guardar paciente');
  const wrap = el('div', { class: 'full' }, [submit]);
  form.appendChild(wrap);
  form.onsubmit = async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    try {
      await api('/patients/', { method: 'POST', body: data });
      toast('Paciente registrado', 'ok');
      document.getElementById('modal').classList.add('hidden');
      patients();
    } catch (err) { toast(err.message, 'err'); }
  };
  modal('Nuevo paciente', form);
}

async function openPatient(id) {
  const p = await api('/patients/' + id);
  const box = el('div');
  box.innerHTML = `
    <h3>${p.first_name} ${p.last_name}</h3>
    <p class="muted">${p.document_type}-${p.document_number} · ${p.gender || ''} · ${p.birth_date || ''}</p>
    <div class="form-grid">
      <div><b>Teléfono:</b> ${p.phone || '—'}</div>
      <div><b>Email:</b> ${p.email || '—'}</div>
      <div><b>Seguro:</b> ${p.insurance || '—'} (${p.insurance_policy || ''})</div>
      <div><b>Sangre:</b> ${p.blood_type || '—'}</div>
      <div class="full"><b>Dirección:</b> ${p.address || '—'}</div>
      <div class="full"><b>Alergias:</b> ${p.allergies_summary || '—'}</div>
      <div class="full"><b>Antecedentes:</b> ${p.history_summary || '—'}</div>
    </div>`;
  const tabs = el('div', { style: 'margin-top:18px;display:flex;gap:8px;flex-wrap:wrap' });
  ['Evoluciones', 'Odontograma', 'Plan tratamiento', 'Facturas'].forEach((t, i) => {
    tabs.appendChild(el('button', { class: 'btn small ghost', onclick: () => loadTab(i, p.id, box) }, t));
  });
  box.appendChild(tabs);
  const tabContent = el('div', { style: 'margin-top:14px' });
  box.appendChild(tabContent);
  modal('Ficha del paciente', box);
  loadTab(0, p.id, box);

  async function loadTab(i, pid, container) {
    tabContent.innerHTML = '<p class="muted">Cargando…</p>';
    try {
      if (i === 0) {
        const notes = await api(`/clinical/notes/${pid}`);
        tabContent.innerHTML = '';
        if (!notes.length) tabContent.appendChild(el('p', { class: 'muted' }, 'Sin evoluciones.'));
        notes.forEach(n => tabContent.appendChild(el('div', { class: 'timeline-item' }, [
          el('div', { class: 'meta', html: `<strong>${n.note_type.toUpperCase()}</strong> · ${new Date(n.note_date).toLocaleString('es-VE')} ${n.signed_at ? '· ✅ Firmada electrónicamente' : ''}` }),
          el('div', { html: `<b>Motivo/Subjetivo:</b> ${n.subjective || '—'}<br><b>Objetivo:</b> ${n.objective || '—'}<br><b>Evaluación:</b> ${n.assessment || '—'}<br><b>Plan:</b> ${n.plan || '—'}<br><b>CIE-10:</b> ${n.cie10_codes || '—'}` }),
        ])));
      } else if (i === 1) {
        state._dentalPatient = pid;
        dental(pid, tabContent);
      } else if (i === 2) {
        const plans = await api(`/dental/treatment-plans/${pid}`);
        tabContent.innerHTML = '';
        if (!plans.length) tabContent.appendChild(el('p', { class: 'muted' }, 'Sin planes.'));
        plans.forEach(pl => {
          const items = pl.items.map(it => `<li>${it.tooth_number || ''} ${it.surface || ''} — ${it.procedure} ($${it.price}) <span class="badge ${it.status}">${it.status}</span></li>`).join('');
          tabContent.appendChild(el('div', { class: 'card', html: `<h4>${pl.title} <span class="badge ${pl.status}">${pl.status}</span></h4><ul>${items}</ul><div class="right"><b>Total: $${pl.total.toFixed(2)}</b></div>` }));
        });
      } else if (i === 3) {
        const invs = await api(`/billing/invoices?patient_id=${pid}`);
        tabContent.innerHTML = '';
        if (!invs.length) tabContent.appendChild(el('p', { class: 'muted' }, 'Sin facturas.'));
        invs.forEach(inv => tabContent.appendChild(el('div', { class: 'card' }, [
          el('div', { class: 'flex-between', html: `<b>${inv.number}</b> <span class="badge ${inv.status}">${inv.status}</span>` }),
          el('div', { html: `Fecha: ${new Date(inv.invoice_date).toLocaleDateString('es-VE')}<br>Subtotal: $${inv.subtotal} · IVA: $${inv.iva_amount} (${(inv.iva_rate * 100).toFixed(0)}%)<br><b>Total: $${inv.total}</b>` }),
        ])));
      }
    } catch (e) { tabContent.textContent = e.message; }
  }
}

// ---------------- Citas ----------------
async function appointments() {
  const page = document.getElementById('page');
  page.innerHTML = '';
  const actions = document.getElementById('page-actions');
  if (hasPerm('appointments:write')) {
    actions.appendChild(el('button', { class: 'btn primary', onclick: () => appointmentForm() }, '+ Nueva cita'));
  }
  const [list, patientsList] = await Promise.all([api('/appointments/'), api('/patients/')]);
  const tbl = el('table');
  tbl.innerHTML = '<thead><tr><th>Fecha/Hora</th><th>Paciente</th><th>Profesional</th><th>Tipo</th><th>Estado</th><th></th></tr></thead>';
  const tb = el('tbody');
  const pmap = Object.fromEntries(patientsList.map(p => [p.id, `${p.first_name} ${p.last_name}`]));
  list.forEach(a => tb.appendChild(el('tr', {}, [
    el('td', {}, new Date(a.scheduled_at).toLocaleString('es-VE')),
    el('td', {}, pmap[a.patient_id] || `#${a.patient_id}`),
    el('td', {}, `#${a.provider_id}`),
    el('td', {}, a.appointment_type || '—'),
    el('td', {}, `<span class="badge ${a.status}">${a.status}</span>`),
    el('td', {}, a.notes || ''),
  ])));
  tbl.appendChild(tb);
  page.appendChild(tbl);
}

function appointmentForm() {
  const form = el('form', { class: 'form-grid' });
  Promise.all([api('/patients/'), api('/users/providers')]).then(([ps, provs]) => {
    const opts = ps.map(p => `<option value="${p.id}">${p.first_name} ${p.last_name} (${p.document_number})</option>`).join('');
    const propts = provs.map(p => `<option value="${p.id}">${p.full_name} — ${ROLE_LABELS[p.role]}</option>`).join('');
    form.innerHTML = `
      <div class="full"><label>Paciente</label><select name="patient_id" required>${opts}</select></div>
      <div class="full"><label>Profesional</label><select name="provider_id" required>${propts}</select></div>
      <div><label>Tipo</label><input name="appointment_type" value="Consulta general"></div>
      <div><label>Duración (min)</label><input name="duration_minutes" type="number" value="30"></div>
      <div class="full"><label>Fecha y hora</label><input name="scheduled_at" type="datetime-local" required></div>
      <div class="full"><label>Motivo</label><textarea name="reason"></textarea></div>
      <div class="full"><button class="btn primary" type="submit">Guardar cita</button></div>`;
    form.onsubmit = async (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(form).entries());
      data.provider_id = parseInt(data.provider_id);
      data.duration_minutes = parseInt(data.duration_minutes);
      if (data.scheduled_at) data.scheduled_at = new Date(data.scheduled_at).toISOString();
      try {
        await api('/appointments/', { method: 'POST', body: data });
        toast('Cita creada', 'ok');
        document.getElementById('modal').classList.add('hidden');
        appointments();
      } catch (err) { toast(err.message, 'err'); }
    };
  });
  modal('Nueva cita', form);
}

// ---------------- Clínico ----------------
async function clinical() {
  const page = document.getElementById('page');
  page.innerHTML = '<p class="muted">Cargando…</p>';
  const ps = await api('/patients/');
  page.innerHTML = '';
  const sel = el('select', { onchange: (e) => e.target.value && loadClinical(parseInt(e.target.value)) });
  sel.innerHTML = '<option value="">— Seleccione paciente —</option>' +
    ps.map(p => `<option value="${p.id}">${p.first_name} ${p.last_name} (${p.document_number})</option>`).join('');
  page.appendChild(el('div', { class: 'toolbar' }, [sel]));
  const detail = el('div');
  page.appendChild(detail);
  if (ps.length) loadClinical(ps[0].id);

  async function loadClinical(pid) {
    detail.innerHTML = '<p class="muted">Cargando historia…</p>';
    const [notes, allergies, meds, vitals, dx] = await Promise.all([
      api(`/clinical/notes/${pid}`), api(`/clinical/allergies/${pid}`),
      api(`/clinical/medications/${pid}`), api(`/clinical/vitals/${pid}`),
      api(`/clinical/diagnoses/${pid}`),
    ]);
    detail.innerHTML = '';
    if (hasPerm('clinical:write')) {
      const btn = el('button', { class: 'btn primary', onclick: () => noteForm(pid) }, '+ Nueva evolución (SOAP)');
      detail.appendChild(el('div', { class: 'toolbar' }, [btn]));
    }
    const sections = [
      ['Alergias', allergies.map(a => `${a.substance} (${a.severity || '—'})`)],
      ['Medicamentos activos', meds.map(m => `${m.name} ${m.dose || ''} ${m.frequency || ''}`)],
      ['Diagnósticos CIE-10', dx.map(d => `${d.cie10_code} — ${d.description || ''}`)],
    ];
    sections.forEach(([title, items]) => {
      const c = el('div', { class: 'card', style: 'margin-bottom:12px' });
      c.appendChild(el('h4', {}, title));
      c.appendChild(el('ul', {}, items.length ? items.map(i => el('li', {}, i)) : [el('li', { class: 'muted' }, 'Ninguno')]));
      detail.appendChild(c);
    });
    const c = el('div', { class: 'card' });
    c.appendChild(el('h4', {}, 'Evoluciones (SOAP)'));
    if (!notes.length) c.appendChild(el('p', { class: 'muted' }, 'Sin evoluciones.'));
    notes.forEach(n => c.appendChild(el('div', { class: 'timeline-item' }, [
      el('div', { class: 'meta', html: `<strong>${new Date(n.note_date).toLocaleString('es-VE')}</strong> · ${n.note_type} ${n.signed_at ? '· ✅ Firmada' : ''}` }),
      el('div', { html: `<b>S:</b> ${n.subjective || '—'}<br><b>O:</b> ${n.objective || '—'}<br><b>A:</b> ${n.assessment || '—'}<br><b>P:</b> ${n.plan || '—'}<br><b>CIE-10:</b> ${n.cie10_codes || '—'}` }),
    ])));
    detail.appendChild(c);
  }

  function noteForm(pid) {
    const form = el('form', { class: 'soap' });
    form.innerHTML = `
      <div><label>Tipo</label><select name="note_type"><option>medica</option><option>odonto</option><option>enfermeria</option></select></div>
      <div><label>Subjetivo / Motivo / Anamnesis</label><textarea name="subjective"></textarea></div>
      <div><label>Objetivo / Examen físico</label><textarea name="objective"></textarea></div>
      <div><label>Evaluación / Diagnóstico</label><textarea name="assessment"></textarea></div>
      <div><label>Plan / Indicaciones</label><textarea name="plan"></textarea></div>
      <div><label>Códigos CIE-10 (separados por coma)</label><input name="cie10_codes" placeholder="I10,J45.9"></div>
      <div><label><input type="checkbox" name="sign" checked> Firmar electrónicamente (sello SHA-256)</label></div>
      <button class="btn primary" type="submit">Guardar evolución</button>`;
    form.onsubmit = async (e) => {
      e.preventDefault();
      const f = Object.fromEntries(new FormData(form).entries());
      f.sign = !!f.sign;
      try {
        await api('/clinical/notes', { method: 'POST', body: { patient_id: pid, ...f } });
        toast('Evolución guardada y firmada', 'ok');
        document.getElementById('modal').classList.add('hidden');
        loadClinical(pid);
      } catch (err) { toast(err.message, 'err'); }
    };
    modal('Nueva evolución clínica', form);
  }
}

// ---------------- Dental ----------------
const TOOTH_STATES = [
  ['sano', 'Sano', '#fff'], ['caries', 'Caries', '#fecaca'],
  ['obturacion', 'Obturación', '#fde68a'], ['endodoncia', 'Endodoncia', '#c7d2fe'],
  ['corona', 'Corona', '#e9d5ff'], ['implante', 'Implante', '#bbf7d0'],
  ['extraido', 'Extraído', '#d1d5db'],
];
// FDI: adulto 11-18,21-28,31-38,41-48
const FDI_TEETH = [18,17,16,15,14,13,12,11, 21,22,23,24,25,26,27,28,
                   48,47,46,45,44,43,42,41, 31,32,33,34,35,36,37,38];

async function dental(patientId, container) {
  const root = container || document.getElementById('page');
  if (!patientId) {
    root.innerHTML = '<p class="muted">Seleccione un paciente en Pacientes → pestaña Odontograma.</p>';
    const ps = await api('/patients/');
    const sel = el('select', { onchange: (e) => e.target.value && dental(parseInt(e.target.value), root) });
    sel.innerHTML = '<option value="">— Seleccione paciente —</option>' +
      ps.map(p => `<option value="${p.id}">${p.first_name} ${p.last_name}</option>`).join('');
    root.prepend(sel);
    return;
  }
  root.innerHTML = '<p class="muted">Cargando odontograma…</p>';
  const chart = await api(`/dental/chart/${patientId}`);
  let teeth = {};
  try { teeth = JSON.parse(chart.teeth_json || '{}'); } catch {}

  const wrap = el('div', { class: 'odonto-wrap' });
  const legend = el('div', { class: 'legend' });
  TOOTH_STATES.forEach(([k, label, color]) => legend.appendChild(el('span', {}, [el('i', { style: `background:${color}` }), label])));
  wrap.appendChild(legend);

  const grid = el('div', { class: 'odonto' });
  let selected = 'caries';
  FDI_TEETH.forEach(num => {
    const state = (teeth[num] && teeth[num].state) || 'sano';
    const t = el('div', { class: `tooth ${state === 'sano' ? '' : state}`, title: `${num}: ${state}`,
      onclick: () => {
        teeth[num] = { ...(teeth[num] || {}), state: selected };
        t.className = `tooth ${selected === 'sano' ? '' : selected}`;
      } }, [el('span', { class: 'num' }, String(num))]);
    grid.appendChild(t);
  });
  wrap.appendChild(grid);

  const stateSel = el('select', {}, TOOTH_STATES.map(([k, l]) => el('option', { value: k }, l)));
  stateSel.onchange = () => { selected = stateSel.value; };
  selected = stateSel.value;
  wrap.appendChild(el('div', { class: 'form-row' }, [el('label', {}, 'Estado a marcar:'), stateSel]));

  const save = el('button', { class: 'btn primary', onclick: async () => {
    try {
      await api(`/dental/chart/${patientId}`, { method: 'PUT', body: { teeth_json: teeth } });
      toast('Odontograma guardado', 'ok');
    } catch (e) { toast(e.message, 'err'); }
  } }, 'Guardar odontograma');
  wrap.appendChild(save);

  // Plan de tratamiento
  wrap.appendChild(el('h3', { style: 'margin-top:18px' }, 'Plan de tratamiento'));
  const planForm = el('form', { class: 'form-grid' });
  planForm.innerHTML = `
    <div class="full"><label>Título</label><input name="title" value="Plan odontológico" required></div>
    <div><label>Pieza (FDI)</label><input name="tooth_number" placeholder="ej. 36"></div>
    <div><label>Superficie</label><input name="surface" placeholder="M/D/O/V/I"></div>
    <div><label>Procedimiento</label><input name="procedure" required placeholder="Resina, endodoncia…"></div>
    <div><label>Precio (USD)</label><input name="price" type="number" step="0.01" value="0"></div>
    <div class="full"><button class="btn primary" type="submit">Agregar plan</button></div>`;
  planForm.onsubmit = async (e) => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(planForm).entries());
    f.price = parseFloat(f.price);
    try {
      await api('/dental/treatment-plans', { method: 'POST', body: {
        patient_id: patientId, title: f.title, items: [{ tooth_number: f.tooth_number, surface: f.surface, procedure: f.procedure, price: f.price }] } });
      toast('Plan guardado', 'ok');
      dental(patientId, root);
    } catch (err) { toast(err.message, 'err'); }
  };
  wrap.appendChild(planForm);

  root.innerHTML = '';
  root.appendChild(wrap);
}

// ---------------- Facturación ----------------
async function billing() {
  const page = document.getElementById('page');
  page.innerHTML = '';
  if (hasPerm('billing:write')) {
    document.getElementById('page-actions').appendChild(el('button', { class: 'btn primary', onclick: invoiceForm }, '+ Nueva factura'));
  }
  const list = await api('/billing/invoices');
  const tbl = el('table');
  tbl.innerHTML = '<thead><tr><th>N°</th><th>Fecha</th><th>Subtotal</th><th>IVA</th><th>Total</th><th>Estado</th><th>Pago</th></tr></thead>';
  const tb = el('tbody');
  list.forEach(inv => tb.appendChild(el('tr', {}, [
    el('td', {}, inv.number),
    el('td', {}, new Date(inv.invoice_date).toLocaleDateString('es-VE')),
    el('td', {}, `$${inv.subtotal}`),
    el('td', {}, `$${inv.iva_amount} (${(inv.iva_rate * 100).toFixed(0)}%)`),
    el('td', {}, `<b>$${inv.total}</b>`),
    el('td', {}, `<span class="badge ${inv.status}">${inv.status}</span>`),
    el('td', {}, inv.status !== 'pagada' && hasPerm('billing:write')
      ? `<button class="btn small primary" onclick="payInvoice(${inv.id}, ${inv.total})">Pagar</button>` : (inv.payment_method || '—')),
  ])));
  tbl.appendChild(tb);
  page.appendChild(tbl);
  page.appendChild(el('p', { class: 'muted', style: 'margin-top:12px' },
    'Los servicios médico-asistenciales y odontológicos están exentos de IVA según la Ley del IVA de Venezuela. Las facturas se emiten con IVA 0% por defecto.'));
}

window.payInvoice = async (id, total) => {
  const method = prompt('Método de pago (efectivo/transferencia/tarjeta/seguro/zelle):', 'efectivo');
  if (!method) return;
  const amount = parseFloat(prompt('Monto:', total));
  if (!amount) return;
  try {
    await api('/billing/payments', { method: 'POST', body: { invoice_id: id, amount, method } });
    toast('Pago registrado', 'ok');
    billing();
  } catch (e) { toast(e.message, 'err'); }
};

async function invoiceForm() {
  const ps = await api('/patients/');
  const form = el('form');
  form.innerHTML = `
    <div class="form-grid">
      <div class="full"><label>Paciente</label><select name="patient_id" required>${
        ps.map(p => `<option value="${p.id}">${p.first_name} ${p.last_name}</option>`).join('')}</select></div>
      <div class="full"><label>Concepto</label><input name="description" required value="Consulta médica"></div>
      <div><label>Cantidad</label><input name="quantity" type="number" step="0.01" value="1"></div>
      <div><label>Precio unitario (USD)</label><input name="unit_price" type="number" step="0.01" value="0"></div>
      <div class="full"><label><input type="checkbox" name="iva"> Aplicar IVA 16% (sólo bienes/no exentos)</label></div>
      <div class="full"><button class="btn primary" type="submit">Emitir factura</button></div>
    </div>`;
  form.onsubmit = async (e) => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(form).entries());
    try {
      await api('/billing/invoices', { method: 'POST', body: {
        patient_id: parseInt(f.patient_id),
        apply_iva: !!f.iva,
        items: [{ description: f.description, quantity: parseFloat(f.quantity), unit_price: parseFloat(f.unit_price), iva_exempt: !f.iva }],
      } });
      toast('Factura emitida', 'ok');
      document.getElementById('modal').classList.add('hidden');
      billing();
    } catch (err) { toast(err.message, 'err'); }
  };
  modal('Nueva factura', form);
}

// ---------------- Inventario ----------------
async function inventory() {
  const page = document.getElementById('page');
  page.innerHTML = '';
  if (hasPerm('inventory:write')) {
    document.getElementById('page-actions').appendChild(el('button', { class: 'btn primary', onclick: itemForm }, '+ Nuevo ítem'));
  }
  const list = await api('/inventory/items');
  const tbl = el('table');
  tbl.innerHTML = '<thead><tr><th>SKU</th><th>Nombre</th><th>Categoría</th><th>Stock</th><th>Mín.</th><th>Lote</th><th>Vence</th><th>Estado</th></tr></thead>';
  const tb = el('tbody');
  list.forEach(i => {
    const low = i.stock <= i.min_stock;
    tb.appendChild(el('tr', {}, [
      el('td', {}, i.sku || '—'), el('td', {}, i.name), el('td', {}, i.category || '—'),
      el('td', {}, `${i.stock} ${i.unit}`), el('td', {}, String(i.min_stock)),
      el('td', {}, i.lot || '—'), el('td', {}, i.expiration_date || '—'),
      el('td', {}, low ? '<span class="badge noshow">Stock bajo</span>' : '<span class="badge completado">OK</span>'),
    ]));
  });
  tbl.appendChild(tb);
  page.appendChild(tbl);
}

function itemForm() {
  const form = el('form', { class: 'form-grid' });
  form.innerHTML = `
    <div><label>SKU</label><input name="sku"></div><div><label>Nombre</label><input name="name" required></div>
    <div><label>Categoría</label><input name="category"></div><div><label>Unidad</label><input name="unit" value="unidad"></div>
    <div><label>Stock inicial</label><input name="stock" type="number" step="0.01" value="0"></div>
    <div><label>Stock mínimo</label><input name="min_stock" type="number" step="0.01" value="0"></div>
    <div><label>Costo</label><input name="cost" type="number" step="0.01" value="0"></div>
    <div><label>Precio</label><input name="price" type="number" step="0.01" value="0"></div>
    <div><label>Lote</label><input name="lot"></div><div><label>Vencimiento</label><input name="expiration_date" type="date"></div>
    <div class="full"><button class="btn primary" type="submit">Guardar</button></div>`;
  form.onsubmit = async (e) => {
    e.preventDefault();
    const f = Object.fromEntries(new FormData(form).entries());
    ['stock', 'min_stock', 'cost', 'price'].forEach(k => f[k] = parseFloat(f[k]));
    try {
      await api('/inventory/items', { method: 'POST', body: f });
      toast('Ítem creado', 'ok');
      document.getElementById('modal').classList.add('hidden');
      inventory();
    } catch (err) { toast(err.message, 'err'); }
  };
  modal('Nuevo ítem de inventario', form);
}

// ---------------- Reportes ----------------
async function reports() {
  const page = document.getElementById('page');
  page.innerHTML = '<p class="muted">Cargando…</p>';
  const d = await api('/reports/dashboard');
  page.innerHTML = '';
  page.appendChild(el('div', { class: 'card' }, [
    el('h3', {}, 'Interoperabilidad — Historia Clínica Única Digital (MPPS/MINCYT)'),
    el('p', {}, 'Exporte la historia clínica de un paciente en JSON estructurado compatible con la HC Única Digital nacional.'),
  ]));
  const ps = await api('/patients/');
  const sel = el('select');
  sel.innerHTML = '<option value="">— Seleccione paciente —</option>' +
    ps.map(p => `<option value="${p.id}">${p.first_name} ${p.last_name} (${p.document_number})</option>`).join('');
  const btn = el('button', { class: 'btn primary', onclick: () => {
    if (sel.value) window.open(API + '/reports/export/hc-unica?patient_id=' + sel.value + '&Authorization=Bearer', '_blank');
  } }, 'Descargar JSON');
  // Authorization via header not possible with window.open; use fetch + blob
  btn.onclick = async () => {
    if (!sel.value) return;
    const res = await fetch(API + '/reports/export/hc-unica?patient_id=' + sel.value, { headers: { Authorization: `Bearer ${state.token}` } });
    const blob = await res.blob();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `hc_unica_${sel.value}.json`;
    a.click();
  };
  page.appendChild(el('div', { class: 'card', style: 'margin-top:14px;display:flex;gap:10px;align-items:center' }, [sel, btn]));

  page.appendChild(el('div', { class: 'card', style: 'margin-top:14px' }, [
    el('h3', {}, 'Resumen estadístico'),
    el('p', {}, `Pacientes: ${d.patients} · Citas: ${d.appointments} · Facturas: ${d.invoices} · Ingresos: $${d.revenue_collected.toFixed(2)}`),
  ]));
}

// ---------------- Auditoría ----------------
async function audit() {
  const page = document.getElementById('page');
  page.innerHTML = '<p class="muted">Cargando bitácora…</p>';
  const logs = await api('/audit/logs?limit=300');
  const tbl = el('table');
  tbl.innerHTML = '<thead><tr><th>Fecha</th><th>Usuario</th><th>Acción</th><th>Entidad</th><th>ID</th><th>IP</th></tr></thead>';
  const tb = el('tbody');
  logs.forEach(l => tb.appendChild(el('tr', {}, [
    el('td', {}, new Date(l.created_at).toLocaleString('es-VE')),
    el('td', {}, l.user_email || '—'),
    el('td', {}, l.action),
    el('td', {}, l.entity),
    el('td', {}, l.entity_id || '—'),
    el('td', {}, l.ip || '—'),
  ])));
  tbl.appendChild(tb);
  page.innerHTML = '';
  page.appendChild(el('p', { class: 'muted' }, 'Bitácora inmutable (append-only) con sello SHA-256. Cumple Ley contra Delitos Informáticos y requisitos de trazabilidad de la HC.'));
  page.appendChild(tbl);
}

function debounce(fn, ms) {
  let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

// Boot
if (state.token) showApp().catch(() => logout());
