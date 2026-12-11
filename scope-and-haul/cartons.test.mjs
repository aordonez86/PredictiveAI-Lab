import test from 'node:test';
import assert from 'node:assert/strict';
import { estimate } from './estimator.mjs';
import { purchaseCartons } from './cartons.mjs';
import { pilot } from './scenario.mjs';

const input = { rooms: [170, 170, 160], waste: 10, coverage: 24, cartonPrice: 76.8,
  purchaseMode: 'pooled', labor: 2.4, delivery: 150, disposal: 240, extraTrip: 120,
  extraLabor: 280, margin: 25 };

test('both strategies cover demand and the selected price flows into estimate and cost close', () => {
  const quote = estimate(input);
  assert.equal(quote.area, 500);
  assert.equal(quote.purchase.required, 550);
  assert.deepEqual([quote.purchase.pooled.count, quote.purchase.separate.count], [23, 24]);
  assert.deepEqual([quote.purchase.pooled.surplus, quote.purchase.separate.surplus], [2, 26]);
  assert.equal(quote.price, 447520);
  assert.equal(estimate({ ...input, purchaseMode: 'separate' }).price, 457760);
  assert.equal(pilot(input).costs[0].budget, 176640);
});

test('exact carton boundary and invalid inputs', () => {
  assert.equal(purchaseCartons([0.1, 0.1, 0.1], 0, 0.1, 1).pooled.count, 3);
  assert.throws(() => purchaseCartons([0, 1, 1], 0, 1, 1), RangeError);
  assert.throws(() => purchaseCartons([1, 1, 1], 0, 0, 1), RangeError);
  assert.throws(() => estimate({ ...input, purchaseMode: 'unknown' }), RangeError);
});
