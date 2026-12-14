import { propose, decide } from './changes.mjs';
import { pilot } from './scenario.mjs';
import { estimate } from './estimator.mjs';

const form = document.querySelector('#inputs');
const detail = document.querySelector('#detail');
const status = document.querySelector('#status');
const customer = document.querySelector('#customer');
const print = document.querySelector('#print');
const dollars = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
const percent = new Intl.NumberFormat('en-US', { style: 'percent', maximumFractionDigits: 1 });
const currency = cents => dollars.format(cents / 100);

const operations = document.querySelector('#operations');
const delay = document.querySelector('#delay');

const cartons = document.querySelector('#carton-inputs');
function syncPurchaseMode() {
  const byArea = form.elements.purchaseMode.value === 'area';
  cartons.hidden = cartons.disabled = byArea;
  for (const name of ['area', 'material']) {
    const input = form.elements[name];
    input.disabled = input.closest('label').hidden = !byArea;
  }
}
syncPurchaseMode();

const accept = document.querySelector('#accept');
let baseline;
function hideEstimate() {
  document.querySelector('#offers').textContent = '';
  baseline = null;
  accept.hidden = true;
  detail.hidden = customer.hidden = print.hidden = true;
  operations.textContent = '';
}

function calculate() {
  hideEstimate();
  if (!form.checkValidity()) {
    status.textContent = 'Check required fields and numeric limits.';
    return;
  }
  try {
    const input = Object.fromEntries(new FormData(form));
    const result = estimate(input);
    if (!delay.value || !delay.checkValidity()) throw new Error('Enter a delivery delay from 0 to 365 days.');
    const plan = pilot(input, Number(delay.value));
    operations.textContent = [
      'PLAN · elapsed days [start, finish)',
      ...plan.revised.map((task, i) => `${task.id}: ${plan.baseline[i].start}–${plan.baseline[i].finish} → ${task.start}–${task.finish}`),
      '',
      'COST CLOSE · original + approved change → actual (variance from revised)',
      ...plan.costs.map(row => `${row.id}: ${currency(row.budget)} + ${currency(row.change)} → ${currency(row.actual)} (${currency(row.variance)})`),
      `Total variance: ${currency(plan.costs.reduce((sum, row) => sum + row.variance, 0))}`,
      '',
      'DISPATCH · one vehicle, synthetic miles and minutes',
      ...[['One per trip', plan.solo], ['Consolidated', plan.pooled]].map(([label, route]) =>
        `${label}: ${route.miles} mi, ${route.emptyMiles} empty mi, ${route.unassigned.length} unassigned, ${route.lateStops} late`),
      ...plan.pooled.trips.map(trip => trip.map(stop => `${stop.id} at min ${stop.arrival}`).join(' → ')),
    ].join('\n');
    const options = result.purchase ? '<h2>Carton comparison</h2><p>Required, including waste: ' +
      result.purchase.required.toFixed(2) + ' sq ft.</p><ul>' +
      [['Shared across rooms', result.purchase.pooled], ['Allocated per room', result.purchase.separate]]
        .map(([label, row]) => `<li>${label}: ${row.count} cartons · ${currency(row.cost)} · ${row.surplus.toFixed(2)} sq ft above requirement</li>`).join('') +
      '</ul>' : '';
    const rows = result.scenarios.map(item =>
      `<tr><th scope="row">${item.name}</th><td>${currency(item.cost)}</td>
      <td>${currency(item.contribution)}</td><td>${percent.format(item.margin)}</td></tr>`
    ).join('');
    detail.innerHTML = `${options}<h2>Internal cost breakdown</h2>
      <dl><dt>Material for ${result.units} sq ft</dt><dd>${currency(result.materials)}</dd>
      <dt>Labor</dt><dd>${currency(result.labor)}</dd>
      <dt>Delivery</dt><dd>${currency(result.delivery)}</dd>
      <dt>Removal and disposal</dt><dd>${currency(result.disposal)}</dd></dl>
      <table><caption>Scenarios at the same quoted price</caption>
      <thead><tr><th scope="col">Scenario</th><th scope="col">Cost</th>
      <th scope="col">Contribution</th><th scope="col">Margin</th></tr></thead>
      <tbody>${rows}</tbody></table>`;
    document.querySelector('#scope').textContent =
      `Flooring replacement for ${result.area} sq ft, including materials, installation, delivery, removal and disposal.`;
    document.querySelector('#total').textContent = `Estimated total: ${currency(result.price)}`;
    detail.hidden = customer.hidden = print.hidden = false;
    baseline = { price: result.price, cost: result.cost, finish: plan.revised.at(-1).finish };
    accept.hidden = false;
    status.textContent = 'Estimate updated.';
  } catch (error) {
    status.textContent = error.message;
  }
}

form.addEventListener('input', () => {
  syncPurchaseMode();
  hideEstimate();
  status.textContent = 'Inputs changed. Recalculate before printing.';
});
form.addEventListener('submit', event => {
  event.preventDefault();
  calculate();
});
delay.addEventListener('input', calculate);
print.addEventListener('click', () => window.print());
calculate();

import { save, readJobs } from './ledger.mjs';
import { totals, receive, bids, reclaim } from './portfolio.mjs';

const el = id => document.getElementById(id);
const values = id => Object.fromEntries(new FormData(el(id)));
const cents = amount => Math.round(Number(amount) * 100);
let job;
let busy = false;

function describe(value) {
  return [currency(value.price), 'cost ' + currency(value.cost),
    percent.format((value.price - value.cost) / value.price) + ' margin',
    'finish day ' + value.finish].join(' · ');
}

function render(jobList) {
  el('balances').textContent = jobList.map(item => {
    const value = totals(item);
    return item.id + ' · ' + [value.price, value.paid, value.balance, value.contribution].map(currency).join(' / ');
  }).join('\n');
  el('routes').replaceChildren();
  el('solve').hidden = true;
  el('plan').textContent = '';
  const selector = el('jobs');
  selector.length = 1;
  const combined = { price: 0, contribution: 0, balance: 0 };
  for (const item of jobList) {
    const result = totals(item);
    selector.add(new Option(item.id + ' · ' + item.client + ' · ' + currency(result.balance) + ' due', item.id));
    for (const key of Object.keys(combined)) combined[key] += result[key];
  }
  el('overview').textContent = jobList.length + ' jobs · contracted ' + currency(combined.price) +
    ' · projected contribution ' + currency(combined.contribution) + ' · due ' + currency(combined.balance);
  job = jobList.find(item => item.id === location.hash.slice(1));
  if (!job) return;
  selector.value = job.id;
  for (const field of form.elements) field.disabled = false;
  delay.disabled = false;
  for (const [key, value] of Object.entries(job.input)) form.elements.namedItem(key).value = value;
  delay.value = job.delay;
  syncPurchaseMode();
  calculate();
  for (const field of form.elements) field.disabled = true;
  delay.disabled = true;
  el('identity').hidden = true;
  el('finance').hidden = el('change').hidden = false;
  status.textContent = job.id + ' · Customer ' + job.client + ' · Supplier ' + job.supplier +
    '. Estimate and synthetic operations above show the original baseline.';
  const pending = job.orders.at(-1)?.state === 'pending';
  el('proposal').hidden = pending;
  el('approve').hidden = el('reject').hidden = !pending;
  const result = totals(job);
  const lines = job.orders.map((item, index) => '#' + (index + 1) + ' ' + item.state + ' · ' +
    item.description + ' · ' + currency(item.price) + ' · cost ' + currency(item.cost) + ' · +' + item.days + ' days');
  el('review').textContent = ['Accepted: ' + describe(job.base), ...lines, 'Current: ' + describe(result)].join('\n');
  el('approved').textContent = ['Job ' + job.id + ' · Original ' + currency(job.base.price),
    ...job.orders.filter(item => item.state === 'approved').map(item =>
      'Approved: ' + item.description + ' · +' + currency(item.price) + ' · +' + item.days + ' days')].join('\n');
  el('total').textContent = 'Current total: ' + currency(result.price);
  el('receipts').textContent = [...job.payments.map(p => p.ref + ' · ' + currency(p.amount)),
    'Paid ' + currency(result.paid) + ' · Balance ' + currency(result.balance)].join('\n');
  const inventory = el('inventory').elements;
  inventory.key.value = job.key ?? '';
  inventory.quantity.value = (job.stock ?? 0) - (job.need ?? 0);
  inventory.unit.value = job.unit ? job.unit / 100 : '';
  const transfers = reclaim(jobList);
  el('matches').textContent = [...transfers.map(t => t.from + ' → ' + t.to + ' · ' + t.count + ' cartons'),
    'Portfolio purchases avoided before transfer costs: ' + currency(transfers.reduce((sum, t) => sum + t.value, 0))].join('\n');
}

async function update(action) {
  if (busy) return;
  busy = true;
  try {
    const next = action(structuredClone(job));
    await save(next);
    history.replaceState(null, '', '#' + next.id);
    render(await readJobs());
    el('payment').reset();
    el('proposal').reset();
  } catch (error) {
    status.textContent = error.message;
    status.scrollIntoView();
  } finally {
    busy = false;
  }
}

el('jobs').onchange = event => {
  location.hash = event.target.value;
  location.reload();
};
el('identity').onsubmit = event => {
  event.preventDefault();
  if (!baseline || job) return;
  update(() => ({ ...values('identity'), input: values('inputs'), delay: delay.value,
    base: baseline, orders: [], payments: [] }));
};
el('proposal').onsubmit = event => {
  event.preventDefault();
  update(next => {
    const data = values('proposal');
    next.orders.push(propose(totals(next), data.work, cents(data.cost), cents(data.charge), Number(data.days)));
    return next;
  });
};
for (const [button, state] of [['approve', 'approved'], ['reject', 'rejected']]) {
  el(button).onclick = () => update(next => {
    const index = next.orders.length - 1;
    next.orders[index] = decide(next.orders[index], state);
    return next;
  });
}
el('payment').onsubmit = event => {
  event.preventDefault();
  update(next => {
    const data = values('payment');
    receive(next, data.ref, cents(data.amount));
    return next;
  });
};
el('inventory').onsubmit = event => {
  event.preventDefault();
  update(next => {
    const data = values('inventory');
    const key = data.key.trim().toUpperCase();
    if (!key) throw Error('Specify a material code.');
    return { ...next, key, stock: Math.max(0, Number(data.quantity)),
      need: Math.max(0, -Number(data.quantity)), unit: cents(data.unit) };
  });
};
el('auction').onsubmit = event => {
  event.preventDefault();
  try {
    if (!baseline) throw Error('Recalculate the estimate first.');
    const data = values('auction');
    const rows = bids(baseline, Number(data.floor), data.rivals.split(',').map(Number));
    el('offers').textContent = rows.length ? ['Synthetic scenarios · ranked by expected contribution',
      ...rows.map(row => row.discount + '% off · ' + currency(row.price) + ' · win ' +
        percent.format(row.probability) + ' · expected ' + currency(row.expected))].join('\n') :
      'No discount satisfies this margin floor.';
  } catch (error) {
    el('offers').textContent = error.message;
  }
};
readJobs().then(render).catch(() => { status.textContent = 'Job register unavailable. Check browser storage.'; });
