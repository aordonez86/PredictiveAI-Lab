import { readJobs, restore } from './ledger.mjs';
import { validate } from './backup.mjs';
import { optimize } from './logistics.mjs';

const get = id => document.getElementById(id);
const money = n => '$' + (n / 100).toFixed(2);
const snapshot = async () => JSON.stringify({ version: 1, jobs: await readJobs() });
const report = message => { get('feedback').textContent = message; };
function action(id, run) {
  get(id).onclick = async () => {
    get(id).disabled = true;
    try { await run(); }
    catch (error) { report(error.message); }
    finally { get(id).disabled = false; }
  };
}

action('download', async () => {
  const body = await snapshot();
  validate(JSON.parse(body));
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([body], { type: 'application/json' }));
  link.download = 'scope-haul.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 5000);
});
action('restore', async () => {
  const file = get('backup').files[0];
  if (!file || file.size > 2000000) throw Error('Choose a JSON file up to 2 MB / Selecciona un JSON de hasta 2 MB');
  await restore(validate(JSON.parse(await file.text())));
  location.reload();
});

const versionKey = 'scope.sync.v5';
const baseline = () => JSON.parse(localStorage.getItem(versionKey) || '{"revision":0,"jobs":[]}');
import { reconcile } from './reconcile.mjs';
import { totals } from './portfolio.mjs';
const portfolio = (await readJobs()).map(totals);
const sum = field => money(portfolio.reduce((total, row) => total + row[field], 0));
get('summary').textContent = 'Contract / Contrato ' + sum('price') +
  ' · Contribution / Contribución ' + sum('contribution') + ' · Due / Saldo ' + sum('balance');
async function remote(method, body, revision) {
  const headers = { Authorization: 'Bearer ' + get('token').value,
    'If-Match': String(revision ?? 0) };
  const response = await fetch('/api/snapshot', { method, headers, body, redirect: 'error' });
  if (!response.ok) throw Error('API ' + response.status + ' · Check server, key and revision / Revisa servidor, clave y versión');
  return response.json();
}
action('upload', async () => {
  const start = baseline();
  const known = new Set((await readJobs()).map(job => job.id));
  if (start.jobs.some(job => !known.has(job.id))) throw Error("Fetch first / Descarga primero");
  const body = await snapshot();
  validate(JSON.parse(body));
  const revision = await remote('PUT', body, start.revision);
  localStorage.setItem(versionKey, JSON.stringify({revision, jobs: JSON.parse(body).jobs}));
  report('Saved / Guardado · v' + revision);
});
action('pull', async () => {
  const { payload, revision } = await remote('GET');
  if (!payload) throw Error('Empty server / Servidor vacío');
  const jobs = validate(JSON.parse(payload));
  const current = await readJobs();
  const merged = reconcile(baseline().jobs, current, jobs);
  await restore(validate({version:1, jobs:merged}), current);
  localStorage.setItem(versionKey, JSON.stringify({revision, jobs}));
  location.reload();
});

action('loadRoutes', async () => {
  const jobs = await readJobs();
  const rows = [];
  const panel = get('routes');
  panel.replaceChildren();
  get('plan').textContent = '';
  for (const a of jobs.filter(j => j.stock)) {
    for (const b of jobs.filter(j => j.need && j.key === a.key)) {
      const row = document.createElement('fieldset');
      row.innerHTML = '<legend></legend><label>Trip / Viaje USD<input required type="number" min="0" max="1000000" step=".01"></label><label>Handling per box / Manejo por caja USD<input required type="number" min="0" max="1000000" step=".01"></label>';
      row.querySelector('legend').textContent = a.id + ' → ' + b.id + ' · ' + a.key;
      panel.append(row);
      rows.push({ from: a.id, to: b.id, row });
    }
  }
  if (!rows.length) panel.textContent = 'No matching cartons / Sin cajas compatibles';
  get('solve').hidden = !rows.length;
  get('routing').oninput = () => { get('plan').textContent = ''; };
  get('routing').onsubmit = async event => {
    event.preventDefault();
    try {
      if (JSON.stringify(jobs) !== JSON.stringify(await readJobs())) throw Error('Reload routes / Actualiza las rutas');
      const lanes = rows.map(({from, to, row}) => {
        const [fixed, handling] = [...row.querySelectorAll('input')].map(field => Math.round(field.valueAsNumber * 100));
        return { from, to, fixed, handling };
      });
      const result = optimize(jobs, lanes);
      get('plan').textContent = [...result.moves.map(m =>
        m.from + ' → ' + m.to + ' × ' + m.count + ' · ' + money(m.gross) + ' − ' + money(m.cost)),
        'Net savings / Ahorro neto ' + money(result.net)].join('\n');
    } catch (error) { get('plan').textContent = error.message; }
  };
});
