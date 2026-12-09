import { estimate } from './estimator.mjs';

const form = document.querySelector('#inputs');
const detail = document.querySelector('#detail');
const status = document.querySelector('#status');
const customer = document.querySelector('#customer');
const print = document.querySelector('#print');
const dollars = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
const percent = new Intl.NumberFormat('en-US', { style: 'percent', maximumFractionDigits: 1 });
const currency = cents => dollars.format(cents / 100);

function hideEstimate() {
  detail.hidden = customer.hidden = print.hidden = true;
}

function calculate() {
  hideEstimate();
  try {
    const input = Object.fromEntries(new FormData(form));
    const result = estimate(input);
    const rows = result.scenarios.map(item =>
      `<tr><th scope="row">${item.name}</th><td>${currency(item.cost)}</td>
      <td>${currency(item.contribution)}</td><td>${percent.format(item.margin)}</td></tr>`
    ).join('');
    detail.innerHTML = `<h2>Internal cost breakdown</h2>
      <dl><dt>Material for ${result.units} sq ft</dt><dd>${currency(result.materials)}</dd>
      <dt>Labor</dt><dd>${currency(result.labor)}</dd>
      <dt>Delivery</dt><dd>${currency(result.delivery)}</dd>
      <dt>Removal and disposal</dt><dd>${currency(result.disposal)}</dd></dl>
      <table><caption>Scenarios at the same quoted price</caption>
      <thead><tr><th scope="col">Scenario</th><th scope="col">Cost</th>
      <th scope="col">Contribution</th><th scope="col">Margin</th></tr></thead>
      <tbody>${rows}</tbody></table>`;
    document.querySelector('#scope').textContent =
      `Flooring replacement for ${Number(input.area)} sq ft, including materials, installation, delivery, removal and disposal.`;
    document.querySelector('#total').textContent = `Estimated total: ${currency(result.price)}`;
    detail.hidden = customer.hidden = print.hidden = false;
    status.textContent = 'Estimate updated.';
  } catch (error) {
    status.textContent = error.message;
  }
}

form.addEventListener('input', () => {
  hideEstimate();
  status.textContent = 'Inputs changed. Recalculate before printing.';
});
form.addEventListener('submit', event => {
  event.preventDefault();
  calculate();
});
print.addEventListener('click', () => window.print());
calculate();
