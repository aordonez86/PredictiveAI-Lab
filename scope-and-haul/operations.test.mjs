import test from 'node:test';
import assert from 'node:assert/strict';
import { schedule, reconcile, dispatch } from './operations.mjs';
import { pilot } from './scenario.mjs';

test('pilot propagates only dependent dates, reconciles cents and improves synthetic mileage', () => {
  const result = pilot({area: 500, waste: 10, material: 3.2, labor: 2.4, delivery: 150, disposal: 240, extraTrip: 120, extraLabor: 280, margin: 25});
  assert.deepEqual(result.baseline.map(task => task.finish), [1, 1, 3]);
  assert.deepEqual(result.revised.map(task => task.finish), [2, 1, 4]);
  assert.equal(result.costs.reduce((sum, row) => sum + row.variance, 0), 10000);
  assert.deepEqual([result.solo.miles, result.pooled.miles], [72, 28]);
  assert.deepEqual([result.solo.emptyMiles, result.pooled.emptyMiles], [36, 10]);
  assert.equal(result.pooled.unassigned.length, 0);
});

test('rejects cycles and invalid costs', () => {
  assert.throws(() => schedule([{id: 'x', days: 1, after: ['x']}]), /cycle/);
  assert.throws(() => reconcile([{budget: 1, change: -2, actual: 0}]), /Invalid/);
});

test('reports infeasible orders without late service', () => {
  const orders = [{id: 'x', stop: 1, load: 1, open: 0, close: 2, service: 1}];
  assert.deepEqual(dispatch(orders, 1, 20, [[0, 3], [3, 0]]).unassigned, ['x']);
});
