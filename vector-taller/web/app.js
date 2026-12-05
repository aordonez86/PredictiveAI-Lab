const form = document.querySelector('#search');
const status = document.querySelector('#status');
const results = document.querySelector('#results');
const evidence = document.querySelector('#evidence');
function item(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}
form.addEventListener('submit', async event => {
  event.preventDefault();
  const button = form.querySelector('button');
  button.disabled = true;
  results.replaceChildren();
  evidence.replaceChildren();
  status.textContent = 'Buscando…';
  try {
    const params = new URLSearchParams({q: document.querySelector('#q').value, mode: document.querySelector('#mode').value});
    const response = await fetch('/api/search?' + params);
    if (!response.ok) throw new Error('Consulta inválida');
    const data = await response.json();
    status.textContent = data.results.length + ' resultados · ' + data.candidates + ' candidatos';
    evidence.append(item('h2', 'Evidencia documental'));
    evidence.append(item('p', data.answer ? '[' + data.evidence[0].id + '] ' + data.answer : 'Sin evidencia suficiente según el umbral experimental.'));
    for (const hit of data.results) {
      const article = document.createElement('article');
      article.append(item('small', hit.id + ' / similitud ' + hit.score.toFixed(3)), item('h2', hit.title), item('p', hit.text));
      results.append(article);
    }
  } catch (error) {
    status.textContent = error.message;
  } finally { button.disabled = false; }
});
