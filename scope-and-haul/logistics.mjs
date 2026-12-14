// Enumerate integer flows on a small network, charging once per active lane.
export function optimize(jobs, lanes) {
  const stock = new Map(jobs.map(j => [j.id, j.stock || 0]));
  const need = new Map(jobs.map(j => [j.id, j.need || 0]));
  const lookup = new Map(jobs.map(j => [j.id, j]));
  let states = 1;
  for (const lane of lanes) {
    const a = lookup.get(lane.from);
    const b = lookup.get(lane.to);
    if (!a?.stock || !b?.need || !a.key || a.key !== b.key ||
        ![lane.fixed, lane.handling, b.unit].every(n => Number.isSafeInteger(n) && n >= 0)) {
      throw Error('Invalid lane / Ruta inválida');
    }
    states *= 1 + Math.min(a.stock, b.need);
  }
  if (states > 1000000) throw Error('Reduce the selected routes / Reduce las rutas seleccionadas');
  let best = { net: 0, moves: [] };
  const path = [];
  function search(index, net) {
    if (index === lanes.length) {
      if (net > best.net) best = { net, moves: [...path] };
      return;
    }
    search(index + 1, net);
    const { from, to, fixed, handling } = lanes[index];
    const available = stock.get(from);
    const required = need.get(to);
    for (let count = 1; count <= Math.min(available, required); count++) {
      const gross = count * lookup.get(to).unit;
      const cost = fixed + count * handling;
      if (gross <= cost) continue;
      stock.set(from, available - count);
      need.set(to, required - count);
      path.push({ from, to, count, gross, cost });
      search(index + 1, net + gross - cost);
      path.pop();
    }
    stock.set(from, available);
    need.set(to, required);
  }
  search(0, 0);
  return best;
}
