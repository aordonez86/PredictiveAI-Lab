import test from 'node:test';
import assert from 'node:assert/strict';
import { reconcile, credentials } from './reconcile.mjs';
const original = {id:'A', revision:1, orders:['pending'], payments:[]};
const paid = {...original, revision:2, payments:[100]};
const approved = {...original, revision:3, orders:['approved']};
test('parallel decisions and receipts survive in either direction', () => {
  for (const [a,b] of [[paid,approved],[approved,paid]]) {
    const merged = reconcile([original],[a],[b]);
    assert.deepEqual(merged,[{...approved, payments:[100], revision:4}]);
    assert.deepEqual(reconcile([b],merged,[b]), merged);
  }
});
test('unknown ancestry and competing edits stop', () => {
  assert.throws(()=>reconcile([], [paid], [approved]));
  assert.throws(()=>reconcile([original],[paid],[{...paid,payments:[200]}]));
});
test('individual keys replace legacy access', () => {
  const key = 'a'.repeat(32);
  const lookup = credentials(JSON.stringify([{name:'test', role:'viewer', key}]), 'legacy');
  assert.equal(lookup('Bearer '+key).role,'viewer');
  assert.ok(!lookup('Bearer legacy'));
});
