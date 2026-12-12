import test from 'node:test';
import assert from 'node:assert/strict';
import { propose, decide, current } from './changes.mjs';

const base = { price: 447520, cost: 335640, finish: 4 };
const proposal = propose(base, 'Subfloor repair', 24000, 32000, 2);

test('pending and rejected changes preserve the accepted baseline', () => {
  assert.deepEqual(current(proposal), base);
  const rejected = decide(proposal, 'rejected');
  assert.deepEqual(current(decide(rejected, 'approved')), base);
});

test('approval is final and applied once', () => {
  const approved = decide(proposal, 'approved');
  assert.deepEqual(current(decide(approved, 'approved')), { price: 479520, cost: 359640, finish: 6 });
  assert.equal(decide(approved, 'rejected'), approved);
  assert.deepEqual(approved.base, base);
});

test('rejects fractional days, negative charges and blank work', () => {
  for (const args of [['Repair', 1, 2, 0.5], ['Repair', 1, -2, 1], [' ', 1, 2, 1]]) {
    assert.throws(() => propose(base, ...args), RangeError);
  }
});
