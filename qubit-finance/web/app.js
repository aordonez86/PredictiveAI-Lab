const el=id=>document.getElementById(id);
function row(target,values){
 const tr=document.createElement('tr');
 for(const value of values){const td=document.createElement('td');td.textContent=value;tr.append(td)}
 target.append(tr);
}
const num=x=>x===null?'—':Number(x).toFixed(4);
const pct=x=>(100*x).toFixed(2)+' %';
function render(report){
 const r=report.portfolio.find(x=>x.assets===Number(el('size').value)&&x.seed===Number(el('seed').value));
 const noise=el('noise').value;
 el('summary').textContent='Cardinalidad: '+r.cardinality+' · costo óptimo: '+num(r.optimum)+' · brecha búsqueda local: '+num(r.classical_local_gap);
 el('portfolio').replaceChildren();
 const uniform=r.uniform_feasible;
 row(el('portfolio'),['Uniforme factible',pct(uniform.feasible_probability),pct(uniform.optimal_probability),num(uniform.best_gap)]);
 for(const [name,method] of Object.entries(r.methods)){
  const v=method.noise[noise];
  row(el('portfolio'),[name.replace('_',' / '),pct(v.feasible_probability),pct(v.optimal_probability),num(v.best_gap)]);
 }
 const o=report.strike_sensitivity[el('strike').value];
 el('price').textContent='Precio de referencia del árbol: '+num(o.reference_price)+' · amplitud: '+num(o.amplitude);
 el('option').replaceChildren();
 for(const v of o.rows)row(el('option'),[v.bits,v.grover_calls,num(v.qae_rmse_exact_distribution),num(v.payoff_mc_rmse),num(v.bernoulli_mc_rmse)]);
}
fetch('../results.json').then(r=>{if(!r.ok)throw Error('No se pudo cargar el benchmark');return r.json()}).then(report=>{
 for(const id of ['size','seed','noise','strike'])el(id).addEventListener('change',()=>render(report));render(report);
}).catch(e=>el('summary').textContent=e.message);
