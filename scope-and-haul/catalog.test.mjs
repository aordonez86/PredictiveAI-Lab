import test from 'node:test';
import assert from 'node:assert/strict';
import { freshness, quotePlan, syntheticOffers, validateOffer } from './catalog.mjs';
import { buildRemodelPlan } from './remodel.mjs';

const plan = buildRemodelPlan({ roomType: 'bedroom', length: 10, width: 10, height: 8,
  waste: 10, floorFinish: 'vinyl' });

test('quote uses package coverage and integer purchase quantities', () => {
  const requirement = plan.requirements.find(item => item.id === 'bedroom_floor');
  const offers = syntheticOffers([requirement]);
  const quote = quotePlan({ requirements: [requirement] }, offers,
    new Date('2026-12-20T13:00:00.000Z'));
  assert.equal(requirement.quantity, 110);
  assert.equal(quote.lines[0].selected.purchaseUnits, 6);
  assert.equal(quote.knownSubtotalCents, offers[0].priceCents * 6);
});

test('quote never converts incompatible units without declared coverage', () => {
  const requirement = { id: 'tile', label: 'Tile', quantity: 80, unit: 'sq_ft' };
  const offer = { ...syntheticOffers([{...requirement, trade:'tile'}])[0],
    coverageQuantity: null, coverageUnit: null, soldUnit: 'each' };
  const quote = quotePlan({ requirements: [requirement] }, [offer]);
  assert.equal(quote.lines[0].selected.extendedCents, null);
  assert.equal(quote.coverageUnknownLines, 1);
  assert.equal(quote.knownSubtotalCents, 0);
});

test('out-of-stock and weak matches cannot become selected candidates', () => {
  const requirement = { id: 'toilet', label: 'Toilet', quantity: 1, unit: 'each' };
  const base = syntheticOffers([{...requirement, trade:'plumbing'}])[0];
  const quote = quotePlan({ requirements: [requirement] }, [
    { ...base, productId: 'OUT', inStock: false, priceCents: 100 },
    { ...base, productId: 'WEAK', matchScore: 0.1, priceCents: 200 },
    { ...base, productId: 'GOOD', matchScore: 0.8, priceCents: 300 },
  ]);
  assert.equal(quote.lines[0].selected.productId, 'GOOD');
});

test('offer contract rejects invalid prices and timestamps', () => {
  const offer = syntheticOffers(plan.requirements.slice(0, 1))[0];
  assert.throws(() => validateOffer({ ...offer, priceCents: 0 }), RangeError);
  assert.throws(() => validateOffer({ ...offer, observedAt: 'unknown' }), RangeError);
  assert.throws(() => validateOffer({ ...offer, sourceKind: 'unknown' }), /source kind/);
});

test('current, compatible evidence ranks ahead of stale or weak cheap offers', () => {
  const now = new Date('2026-12-20T12:00:00.000Z');
  const requirement = { id: 'toilet', label: 'Toilet', quantity: 1, unit: 'each' };
  const base = syntheticOffers([{ ...requirement, trade: 'plumbing' }], now.toISOString())[0];
  const stale = { ...base, productId: 'STALE', priceCents: 100, matchScore: 1,
    sourceKind: 'live_partner_api', observedAt: '2026-12-20T08:00:00.000Z' };
  const weak = { ...base, productId: 'WEAK', priceCents: 50, matchScore: 0.2 };
  const current = { ...base, productId: 'CURRENT', priceCents: 700, matchScore: 0.9 };
  const result = quotePlan({ requirements: [requirement] }, [stale, weak, current], now);
  assert.equal(result.lines[0].selected.productId, 'CURRENT');
  assert.equal(freshness({ ...base, observedAt: '2026-12-20T12:30:00.000Z' }, now).state, 'future');
});

test('future-dated evidence is excluded from a quote', () => {
  const now = new Date('2026-12-20T12:00:00.000Z');
  const requirement = { id: 'toilet', label: 'Toilet', quantity: 1, unit: 'each' };
  const future = { ...syntheticOffers([{ ...requirement, trade: 'plumbing' }])[0],
    observedAt: '2026-12-20T12:30:00.000Z' };
  const result = quotePlan({ requirements: [requirement] }, [future], now);
  assert.equal(result.lines[0].selected, null);
});
