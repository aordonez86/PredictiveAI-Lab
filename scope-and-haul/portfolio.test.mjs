import test from 'node:test';
import assert from 'node:assert/strict';
import { bids, receive, totals, reclaim } from './portfolio.mjs';
import { propose, decide } from './changes.mjs';

const base = { price: 10000, cost: 7500, finish: 4 };
test('history and receipts reconcile after serialization', () => {
  const extra = propose(base, 'Repair', 200, 300, 1);
  const job = { base, orders: ['approved', 'rejected', 'approved'].map(state => decide(extra, state)), payments: [] };
  receive(job, 'A', 600);
  assert.throws(() => receive(job, ' a ', 600));
  assert.throws(() => receive(job, 'B', 10001));
  assert.deepEqual(totals(JSON.parse(JSON.stringify(job))), {
    price: 10600, cost: 7900, finish: 6, contribution: 2700, balance: 10000, paid: 600,
  });
});

test('bid floor, tie loss and posterior mean', () => {
  const rows = bids(base, 25, [100, 110, 90]);
  assert.deepEqual(rows, [{ discount: 0, price: 10000, probability: 0.4, expected: 1000 }]);
  assert.equal(bids(base, 30, [110]).length, 0);
  assert.throws(() => bids(base, 10, []));
});

test('compatible boxes go to the highest replacement cost first without reuse', () => {
  const jobs = [{ id:'A', key:'oak', stock:3 }, { id:'B', key:'oak', need:3, unit:200 },
    { id:'C', key:'oak', need:2, unit:350 }, { id:'D', key:'pine', need:3, unit:900 }];
  assert.deepEqual(reclaim(jobs), [{from:'A', to:'C', count:2, value:700}, {from:'A', to:'B', count:1, value:200}]);
  assert.equal(jobs[0].stock, 3);
});
