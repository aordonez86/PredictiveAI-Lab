const colors=['#b4d3b0','#a6cedc','#ded099','#c3b3db','#e1aa99','#9bb8ae'];
const select=document.querySelector('#method');
const chart=document.querySelector('#chart');
const summary=document.querySelector('#summary');
const table=document.querySelector('#events');
function render(data){
 const result=data.workshop.schedules[select.value];
 summary.textContent='Duración total: '+result.makespan+' · cota inferior: '+data.workshop.bound;
 chart.replaceChildren(); table.replaceChildren();
 for(const machine of [...new Set(result.events.map(e=>e.machine))].sort((a,b)=>a-b)){
  const row=document.createElement('div');row.className='row';
  const label=document.createElement('span');label.textContent='M'+(machine+1);
  const track=document.createElement('div');track.className='track';
  for(const event of result.events.filter(e=>e.machine===machine)){
   const bar=document.createElement('span');bar.className='bar';
   bar.style.left=100*event.start/result.makespan+'%';
   bar.style.width=100*(event.end-event.start)/result.makespan+'%';
   bar.style.background=colors[event.job%colors.length];bar.textContent='P'+(event.job+1);
   bar.title='Pedido '+(event.job+1)+', '+event.start+'–'+event.end;track.append(bar);
  }row.append(label,track);chart.append(row);
 }
 for(const e of [...result.events].sort((a,b)=>a.start-b.start)){
  const row=document.createElement('tr');
  for(const value of [e.job+1,e.machine+1,e.start,e.end]){const cell=document.createElement('td');cell.textContent=value;row.append(cell)}
  table.append(row);
 }
}
fetch('../results.json').then(r=>{if(!r.ok)throw Error('No se pudo cargar');return r.json()}).then(data=>{select.addEventListener('change',()=>render(data));render(data)}).catch(e=>summary.textContent=e.message);
