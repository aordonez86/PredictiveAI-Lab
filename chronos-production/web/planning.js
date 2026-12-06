const el=id=>document.getElementById(id);
const colors=['#b4d3b0','#a6cedc','#ded099','#c3b3db','#e1aa99','#9bb8ae'];
const format=x=>x===null?'—':Number(x).toFixed(1);
function node(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n;}
function row(parent,values){const tr=node('tr');for(const v of values)tr.append(node('td',v));parent.append(tr);}
function render(data){
 const p=data.selected[el('policy').value], key=el('resource').value;
 const span=p.training.makespan;
 el('message').textContent=data.candidates+' planes factibles evaluados · '+data.pareto.length+' no dominados';
 el('metrics').replaceChildren();
 for(const [label,value] of [['Duración nominal',span+' min'],['Retraso ponderado',p.training.weighted_tardiness],['CVaR90 evaluación',format(p.holdout.cvar90)]]){
  const div=node('div');div.append(node('small',label),node('strong',value));el('metrics').append(div);
 }
 el('chart').replaceChildren();el('events').replaceChildren();
 for(const id of [...new Set(p.events.map(e=>e[key]))].sort((a,b)=>a-b)){
  const r=node('div');r.className='row';
  const track=node('div');track.className='track';
  for(const e of p.events.filter(e=>e[key]===id)){
   const bar=node('span','P'+(e.job+1));bar.className='bar';bar.style.left=100*e.start/span+'%';bar.style.width=100*(e.end-e.start)/span+'%';bar.style.background=colors[e.job%colors.length];
   bar.title='Pedido '+(e.job+1)+' · '+e.start+'–'+e.end+' min';track.append(bar);
  }r.append(node('span',(key==='machine'?'M':'O')+(id+1)),track);el('chart').append(r);
 }
 for(const e of [...p.events].sort((a,b)=>a.start-b.start))row(el('events'),[e.job+1,e.machine+1,e.worker+1,e.start,e.end]);
 el('comparison').replaceChildren();
 const a=data.selected.deterministic.holdout,b=data.selected.robust.holdout;
 for(const [label,key] of [['Costo promedio','mean_cost'],['CVaR90','cvar90'],['Duración media factible','mean_makespan_feasible'],['Pedidos a tiempo (%)','mean_on_time_feasible'],['Escenarios inviables','failed_runs']]){
  const scale=key==='mean_on_time_feasible'?100:1;
  row(el('comparison'),[label,a[key]===null?'—':format(a[key]*scale),b[key]===null?'—':format(b[key]*scale)]);
 }
 const c=data.paired_comparison;
 el('paired').textContent='Reducción media emparejada: '+format(c.mean_cost_reduction)+' · IC bootstrap 95% ['+c.bootstrap_95_interval.map(format).join(', ')+'] · victorias robustas '+c.robust_wins+'/100.';
 el('pareto').replaceChildren();for(const p of data.pareto)row(el('pareto'),[p.id,p.makespan,p.weighted_tardiness,format(p.cvar90)]);
}
fetch('../results-v5.json').then(r=>{if(!r.ok)throw Error('No se pudo cargar el escenario');return r.json()}).then(data=>{
 for(const id of ['policy','resource'])el(id).addEventListener('change',()=>render(data));render(data);
}).catch(e=>el('message').textContent=e.message);
