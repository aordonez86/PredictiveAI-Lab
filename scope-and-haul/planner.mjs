import { buildRemodelPlan } from './remodel.mjs';
import { quotePlan, syntheticOffers } from './catalog.mjs';

const get = id => document.getElementById(id);
const money = cents => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(cents / 100);
const form = get('room-plan');
let plan = null;

function values(formElement) {
  return Object.fromEntries(new FormData(formElement));
}

function cell(row, value) {
  const element = document.createElement('td');
  element.textContent = String(value);
  row.append(element);
  return element;
}

function synchronizeRoom() {
  const room = form.elements.roomType.value;
  for (const fieldset of form.querySelectorAll('[data-rooms]')) {
    const visible = fieldset.dataset.rooms.split(' ').includes(room);
    fieldset.hidden = !visible;
    fieldset.disabled = !visible;
  }
  get('schedule').hidden = true;
  get('market').hidden = true;
  get('planner-status').textContent = 'Scope changed. Generate the material schedule again.';
  plan = null;
}

function renderPlan(next) {
  const body = get('bom-rows');
  body.replaceChildren();
  for (const item of next.requirements) {
    const row = document.createElement('tr');
    cell(row, item.trade);
    cell(row, item.label + (item.required ? '' : ' · contingent'));
    cell(row, `${item.quantity} ${item.unit.replace('_', ' ')}`);
    cell(row, item.note);
    body.append(row);
  }
  const flags = get('review-flags');
  flags.replaceChildren(...next.reviewFlags.map(message => {
    const item = document.createElement('li');
    item.textContent = message;
    return item;
  }));
  get('plan-summary').textContent = `${next.roomType.toUpperCase()} · ${next.dimensions.areaSqFt} sq ft · ` +
    `${next.requirements.length} material lines · ${next.dimensions.wastePercent}% declared waste`;
  get('schedule').hidden = get('market').hidden = false;
}

function sourceLabel(offer) {
  if (offer.sourceKind === 'live_partner_api') return 'LIVE PARTNER API';
  if (offer.sourceKind === 'daily_affiliate_feed') return 'DAILY AFFILIATE FEED';
  if (offer.sourceKind === 'manual_quote') return 'AUTHORIZED QUOTE';
  return 'SYNTHETIC DEMO';
}

function renderQuote(offers, message = '') {
  const quote = quotePlan(plan, offers);
  const body = get('offer-rows');
  body.replaceChildren();
  for (const line of quote.lines) {
    const row = document.createElement('tr');
    cell(row, line.requirement.label);
    if (!line.selected) {
      const missing = cell(row, 'No qualifying offer');
      missing.colSpan = 6;
      missing.className = 'warning';
      body.append(row);
      continue;
    }
    const offer = line.selected;
    cell(row, `${offer.retailer} · ${offer.storeId || 'store unconfirmed'}`);
    const product = document.createElement('td');
    if (offer.productUrl) {
      const link = document.createElement('a');
      link.href = offer.productUrl;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = offer.title;
      product.append(link);
    } else product.textContent = offer.title;
    row.append(product);
    cell(row, money(offer.priceCents));
    cell(row, offer.purchaseUnits ?? 'coverage needed');
    cell(row, offer.extendedCents === null ? 'pending coverage' : money(offer.extendedCents));
    cell(row, `${sourceLabel(offer)} · ${new Date(offer.observedAt).toLocaleString('en-US')} · ${offer.freshness.state}`);
    body.append(row);
  }
  get('offer-table').hidden = false;
  get('quote-summary').textContent = `Known material subtotal ${money(quote.knownSubtotalCents)} · ` +
    `${quote.pricedLines}/${quote.lines.length} lines extended · ${quote.missingLines} missing · ` +
    `${quote.coverageUnknownLines} need package coverage`;
  get('market-status').textContent = message;
}

form.addEventListener('input', event => {
  if (event.target.name === 'roomType') synchronizeRoom();
  else if (plan) {
    plan = null;
    get('schedule').hidden = get('market').hidden = true;
    get('planner-status').textContent = 'Dimensions changed. Generate the material schedule again.';
  }
});

form.addEventListener('submit', event => {
  event.preventDefault();
  try {
    if (!form.checkValidity()) throw new Error('Check the room dimensions.');
    plan = buildRemodelPlan(values(form));
    renderPlan(plan);
    get('planner-status').textContent = 'Material schedule generated from declared dimensions.';
    get('offer-table').hidden = true;
    get('quote-summary').textContent = '';
  } catch (error) {
    get('planner-status').textContent = error.message;
  }
});

get('demo-prices').addEventListener('click', () => {
  if (!plan) return;
  renderQuote(syntheticOffers(plan.requirements, new Date().toISOString()),
    'Synthetic prices loaded for interface testing. They are not market prices.');
});

get('authorized-prices').addEventListener('click', async () => {
  if (!plan) return;
  const market = get('market-inputs');
  if (!market.checkValidity()) {
    get('market-status').textContent = 'Check location and server access fields.';
    return;
  }
  const data = values(market);
  const providers = [...market.querySelectorAll('[name=provider]:checked')].map(item => item.value);
  if (!providers.length) {
    get('market-status').textContent = 'Select at least one authorized provider.';
    return;
  }
  const button = get('authorized-prices');
  button.disabled = true;
  get('market-status').textContent = 'Requesting authorized catalog offers…';
  try {
    const response = await fetch('/api/catalog/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${data.token}` },
      body: JSON.stringify({
        zipCode: data.zipCode,
        providers,
        stores: { lowes: data.lowesStore, 'homedepot-feed': data.homeDepotStore,
          'authorized-feed': data.authorizedStore },
        requirements: plan.requirements.map(({ id, query, quantity, unit }) => ({ id, query, quantity, unit })),
      }),
      redirect: 'error',
    });
    if (!response.ok) throw new Error(`Catalog API ${response.status}. Check the server and access key.`);
    const result = await response.json();
    const errors = result.errors?.map(item => `${item.provider}: ${item.message}`).join(' · ');
    renderQuote(result.offers ?? [], errors || `Offers observed ${new Date(result.observedAt).toLocaleString('en-US')}.`);
  } catch (error) {
    get('market-status').textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

synchronizeRoom();
form.requestSubmit();
