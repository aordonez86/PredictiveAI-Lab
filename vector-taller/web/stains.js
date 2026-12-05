const stainSources={
  aci:'https://www.cleaninginstitute.org/cleaning-tips/clothes/stain-removal-guide',
  dli:'https://dlionline.org/stains/',
  wool:'https://www.woolmark.com/care/removing-stains-from-wool',
  ikw:'https://www.ikw.org/haushaltspflege/services/haushaltstipps/flecken-entfernen-von-textilien-textilmoebeln-teppichen',
  kao:'https://www.kao.com/jp/qa/detail/28818/',
  cci:'https://www.canada.ca/en/conservation-institute/services/care-objects/textiles-costumes/basic-care-textiles.html',
  ginetex:'https://www.ginetex.es/etiquetado_productos_textiles/simbolos_de_cuidado/'
};
const stainForm=document.querySelector('#stain-form');
const stainOutput=document.querySelector('#stain-output');
const stainSelect=document.querySelector('#stain-type');
let stainCards=[];
function addText(parent,tag,value){const el=document.createElement(tag);el.textContent=value;parent.append(el);return el;}
function link(parent,label,url){const el=addText(parent,'a',label);el.href=url;el.target='_blank';el.rel='noopener noreferrer';}
function renderStain(card,fiber,age,condition){
  stainOutput.replaceChildren();
  addText(stainOutput,'h2',card.name);
  addText(stainOutput,'h3','Qué hacer');
  const delicate=['silk','unknown','dry'].includes(fiber)||condition==='sensitive';
  addText(stainOutput,'p',card.id==='M04'?'Si la sangre es ajena o de origen desconocido, evita contacto y sigue el protocolo de bioseguridad. '+(delicate?'Consulta limpieza profesional.':fiber==='wool'?card.wool_action:card.action):delicate?'Absorbe el exceso sin frotar con un paño blanco seco. Consulta un especialista y verifica la etiqueta antes de humedecer o aplicar productos.':fiber==='wool'?card.wool_action:card.action);
  addText(stainOutput,'h3','Qué evitar');
  addText(stainOutput,'p',card.avoid+' Nunca mezcles limpiadores. Antes de tratar, comprueba la etiqueta y prueba en una zona oculta.');
  if(delicate)addText(stainOutput,'p','La fibra, el acabado y la estabilidad del tinte condicionan la limpieza. No se recomienda un tratamiento químico sin confirmar compatibilidad.');
  if(age!=='fresh')addText(stainOutput,'p','La antigüedad o la exposición al calor pueden limitar la recuperación. Evita repetir tratamientos agresivos y deriva si persiste.');
  link(stainOutput,'Fuente de orientación',stainSources[card.source]);
  stainOutput.append(document.createTextNode(' · '));link(stainOutput,'Símbolos de cuidado',stainSources.ginetex);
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
  if(!card)return;
  const selection=document.querySelector('#fiber').selectedOptions[0];
  const permission=document.querySelector('#wash-permission').value;
  let care=selection.dataset.care;
  if(permission!=='wash')care=permission==='dry'?'dry':'unknown';
  renderStain(card,care,document.querySelector('#age').value,document.querySelector('#condition').value);
  stainOutput.prepend(Object.assign(document.createElement('small'),{textContent:selection.textContent}));
});
