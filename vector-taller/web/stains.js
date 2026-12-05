const stainSources={
  aci:'https://www.cleaninginstitute.org/cleaning-tips/clothes/stain-removal-guide',
  dli:'https://dlionline.org/stains/',
  wool:'https://www.woolmark.com/care/removing-stains-from-wool'
};
const stainForm=document.querySelector('#stain-form');
const stainOutput=document.querySelector('#stain-output');
const stainSelect=document.querySelector('#stain-type');
let stainCards=[];
function addText(parent,tag,value){const el=document.createElement(tag);el.textContent=value;parent.append(el);return el;}
function link(parent,label,url){const el=addText(parent,'a',label);el.href=url;el.target='_blank';el.rel='noopener noreferrer';}
function renderStain(card,fiber){
  stainOutput.replaceChildren();
  addText(stainOutput,'h2',card.name);
  addText(stainOutput,'h3','Qué hacer');
  const delicate=['silk','wool','unknown','dry'].includes(fiber);
  addText(stainOutput,'p',delicate?'Absorbe el exceso sin frotar con un paño blanco seco. Consulta un especialista y verifica la etiqueta antes de humedecer o aplicar productos.':card.action);
  addText(stainOutput,'h3','Qué evitar');
  addText(stainOutput,'p',card.avoid+' Nunca mezcles limpiadores. Antes de tratar, comprueba la etiqueta y prueba en una zona oculta.');
  if(delicate)addText(stainOutput,'p','La fibra, el acabado y la estabilidad del tinte condicionan la limpieza. No se recomienda un tratamiento químico sin confirmar compatibilidad.');
  link(stainOutput,'Fuente de orientación',stainSources[card.source]);
  if(fiber==='wool'){stainOutput.append(document.createTextNode(' · '));link(stainOutput,'Cuidados de lana',stainSources.wool);}
}
fetch('/stains.json').then(r=>{if(!r.ok)throw Error();return r.json()}).then(cards=>{
  stainCards=cards;
  for(const card of cards){const option=document.createElement('option');option.value=card.id;option.textContent=card.name;stainSelect.append(option);}
  stainForm.querySelector('button').disabled=false;
}).catch(()=>{stainOutput.textContent='No se pudo cargar el catálogo de manchas.';});
stainForm.addEventListener('submit',event=>{
  event.preventDefault();
  const card=stainCards.find(c=>c.id===stainSelect.value);
  if(card)renderStain(card,document.querySelector('#fiber').value);
});
