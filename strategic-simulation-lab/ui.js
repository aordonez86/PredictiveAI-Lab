"use strict";
function transition(c,s,e,a,last=false){
  if(!c.actions.includes(a)||a*c.unit_extra_cost>c.budget-s.spent||(last&&a!==0))throw Error("Acción no disponible");
  const available=s.inventory+s.incoming+e.supply;
  const served=Math.min(available,s.backlog+e.demand), onTime=Math.max(0,served-s.backlog);
  const inventory=available-served, backlog=s.backlog+e.demand-served;
  return {inventory,backlog,incoming:a,spent:s.spent+a*c.unit_extra_cost,
    cost:s.cost+a*c.unit_extra_cost+c.holding_cost*inventory+c.backlog_cost*backlog,
    served,on_time:onTime,demand:e.demand,supply:e.supply,action:a,disrupted:e.disrupted};
}
if(typeof module!=="undefined")module.exports={transition};
if(typeof document!=="undefined"){
const data=JSON.parse(document.getElementById("data").textContent),c=data.config;
const el=id=>document.getElementById(id), money=n=>n.toLocaleString("es-CO",{style:"currency",currency:"COP",maximumFractionDigits:0});
let s,rows,events,level;
function start(){
  level=el("severity").value;events=data.demo_scenarios[level];rows=[];
  s={inventory:c.initial_inventory,backlog:0,incoming:0,spent:0,cost:0};
  el("reason").value="";el("message").textContent="";render();
}
function render(){
  const t=rows.length,e=events[t],done=!e;
  el("phase").textContent=done?"Ejercicio finalizado":("Día "+(t+1)+" / "+events.length+" · "+(t<2?"Preparación":e.disrupted?"Interrupción":"Recuperación"));
  el("inventory").textContent=s.inventory;el("backlog").textContent=s.backlog;el("budget").textContent=money(c.budget-s.spent);
  el("event").textContent=done?"Consulta y descarga el registro de decisiones.":"Demanda: "+e.demand+" · suministro normal recibido: "+e.supply+" · compra previa recibida: "+s.incoming;
  el("action").replaceChildren();
  for(const a of c.actions){
    const option=new Option(a+" unidades · "+money(a*c.unit_extra_cost),String(a));
    option.disabled=a*c.unit_extra_cost>c.budget-s.spent||(t===events.length-1&&a!==0);el("action").add(option);
  }
  el("apply").disabled=done;el("action").disabled=done;el("reason").disabled=done;el("export").disabled=!rows.length;

  const demand=rows.reduce((n,r)=>n+r.demand,0),served=rows.reduce((n,r)=>n+r.on_time,0);
  el("service").textContent=demand?(100*served/demand).toFixed(1)+" %":"—";
  el("cost").textContent=money(s.cost);
  el("ledger").replaceChildren(...rows.map(r=>{
    const tr=document.createElement("tr");
    for(const v of [r.day,r.demand,r.supply,r.action,r.on_time,r.backlog,money(r.spent),r.reason]){
      const td=document.createElement("td");td.textContent=v;tr.append(td);
    }return tr;
  }));
}
el("start").onclick=start;
el("apply").onclick=()=>{
  const t=rows.length,reason=el("reason").value.trim();
  if(!reason){el("message").textContent="Registra el motivo de la decisión.";return;}
  try{
    s=transition(c,s,events[t],Number(el("action").value),t===events.length-1);
    rows.push({...s,day:t+1,reason});el("reason").value="";el("message").textContent="Decisión registrada.";render();
  }catch(e){el("message").textContent=e.message;}
};
el("export").onclick=()=>{
  const blob=new Blob([JSON.stringify({synthetic:true,scenario:level,config:c,events,records:rows},null,2)],{type:"application/json"});
  const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="decision-log.json";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
for(const [key,metric] of Object.entries(data.metrics)){
 const tr=document.createElement("tr");
 for(const v of [{fixed:"Sin compra",threshold:"Umbral",robust:"Robusta"}[key],(metric.mean_service*100).toFixed(1)+" %",money(metric.mean_cost),money(metric.cvar90_cost),(metric.recovery_censored_rate*100).toFixed(1)+" %"]){
 const td=document.createElement("td");td.textContent=v;tr.append(td);}
 el("metrics").append(tr);
}
start();
}
