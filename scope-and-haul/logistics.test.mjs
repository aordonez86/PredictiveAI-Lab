import test from 'node:test';
import assert from 'node:assert/strict';
import { optimize } from './logistics.mjs';
import { validate } from './backup.mjs';
import { estimate } from './estimator.mjs';

const jobs = [{id:'A', stock:10, key:'oak'}, {id:'B', need:10, unit:8500, key:'oak'},
  {id:'C', need:10, unit:7500, key:'oak'}];
const lane = {from:'A', to:'B', fixed:18000, handling:900};

test('explicit trip charge, handling, and optional skip', () => {
  assert.equal(optimize(jobs,[lane]).net,58000);
  assert.equal(optimize(jobs,[{...lane, fixed:90000}]).moves.length,0);
});
test('lower gross value can give higher net savings', () => {
  const plan = optimize(jobs,[lane,{...lane,to:'C',fixed:1000}]);
  assert.equal(plan.net,65000);
  assert.equal(plan.moves[0].to,'C');
  assert.throws(() => optimize(jobs,[{...lane,handling:-1}]));
});
test('restore checks totals, payments and duplicate jobs', () => {
  const input = {area:500, waste:10, material:3.2, labor:2.4, delivery:150, disposal:240, extraTrip:120, extraLabor:280, margin:25};
  const {price,cost} = estimate(input);
  const job = {input, id:'A', client:'X', supplier:'Y', revision:1, delay:'1',
    base:{price,cost,finish:4}, payments:[], orders:[]};
  assert.equal(validate({version:1,jobs:[job]}).length,1);
  assert.throws(() => validate({version:1,jobs:[job,job]}));
  job.payments.push({ref:'A',amount:price+1});
  assert.throws(() => validate({version:1,jobs:[job]}));
});
