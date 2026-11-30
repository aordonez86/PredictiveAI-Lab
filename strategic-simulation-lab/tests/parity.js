const assert=require("node:assert/strict");
const {transition}=require("../ui.js");
const c=require("../config.json");
const r=transition(c,{inventory:0,backlog:0,incoming:0,spent:0,cost:0},{demand:100,supply:50,disrupted:true},25);
assert.deepEqual([r.served,r.backlog,r.incoming,r.spent],[50,50,25,1000000]);
const r2=transition(c,r,{demand:100,supply:100,disrupted:true},0);
assert.deepEqual([r2.served,r2.on_time,r2.backlog],[125,75,25]);
assert.throws(()=>transition(c,{...r,spent:c.budget},{demand:1,supply:1},25));
