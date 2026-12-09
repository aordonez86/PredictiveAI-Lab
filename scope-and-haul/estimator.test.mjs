import assert from 'node:assert/strict';
import test from 'node:test';
import { estimate } from './estimator.mjs';

const example = { area: 500, waste: 10, material: 3.2, labor: 2.4,
  delivery: 150, disposal: 240, extraTrip: 120, extraLabor: 280, margin: 25 };

test('reproduces the synthetic estimate and holds price fixed under overruns', () => {
  const result = estimate(example);
  assert.equal(result.units, 550);
  assert.equal(result.cost, 335000);
  assert.equal(result.price, 446667);
  assert.deepEqual(result.scenarios.map(item => item.contribution), [111667, 99667, 71667]);
});

test('rounds fractional purchase area and flags losses under a large overrun', () => {
  const result = estimate({ ...example, area: 500.1, margin: 0 });
  assert.equal(result.units, 551);
  assert.equal(result.scenarios[2].contribution, -40000);
});

test('rejects missing, negative, nonfinite and out-of-range amounts', () => {
  for (const patch of [{area: 0}, {margin: 100}, {delivery: -1}, {labor: ''}, {material: Infinity}]) {
    assert.throws(() => estimate({ ...example, ...patch }), RangeError);
  }
});
