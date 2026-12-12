import { propose, decide, current } from './changes.mjs';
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

const proposal = document.querySelector('#proposal');
const review = document.querySelector('#review');
const approve = document.querySelector('#approve');
const reject = document.querySelector('#reject');
let order;

function lock(fields) {
  for (const field of fields.elements) field.disabled = true;
}

accept.onclick = () => {
  lock(form);
  delay.disabled = true;
  accept.hidden = true;
  document.querySelector('#change').hidden = false;
  status.textContent = 'Estimate accepted. Breakdown and synthetic pilot above show the original baseline.';
};

function summary(value) {
  return [currency(value.price), 'cost ' + currency(value.cost),
    percent.format((value.price - value.cost) / value.price) + ' margin',
    'finish day ' + value.finish].join(' · ');
}

function renderOrder() {
  const revised = current(order);
  approve.hidden = reject.hidden = order.state !== 'pending';
  review.textContent = [
    order.description + ' — ' + order.state,
    'Accepted: ' + summary(order.base),
    'Current: ' + summary(revised),
  ].join('\n');
  review.style.whiteSpace = 'pre-line';
  if (order.state === 'approved') {
    document.querySelector('#approved').textContent =
      'Original estimate ' + currency(order.base.price) + '. Approved addition: ' +
      order.description + ' (+' + currency(order.price) + ', +' + order.days + ' days).';
    document.querySelector('#total').textContent = 'Revised total: ' + currency(revised.price);
  }
}

proposal.onsubmit = event => {
  event.preventDefault();
  if (order) return;
  const values = Object.fromEntries(new FormData(proposal));
  try {
    order = propose(baseline, values.work, Math.round(values.cost * 100),
      Math.round(values.charge * 100), Number(values.days));
    lock(proposal);
    renderOrder();
  } catch (error) {
    review.textContent = error.message;
  }
};
for (const [button, state] of [[approve, 'approved'], [reject, 'rejected']]) {
  button.onclick = () => {
    order = decide(order, state);
    renderOrder();
  };
}
