export function reconcile(base, local, remote) {
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const rows = jobs => new Map(jobs.map(job => [job.id, job]));
  const previous = rows(base);
  const result = rows(remote);
  for (const job of local) {
    const old = previous.get(job.id);
    const other = result.get(job.id);
    const conflict = () => { throw Error('Conflict / Conflicto · ' + job.id + ' · Export both copies / Exporta ambas copias'); };
    if (!other) {
      if (old) conflict();
      result.set(job.id, job);
      continue;
    }
    if (same(job, other)) continue;
    if (!old) conflict();
    if (same(job, old)) continue;
    if (same(other, old)) {
      result.set(job.id, job);
      continue;
    }
    const fields = ({revision, orders, payments, ...rest}) => rest;
    function choose(a, b, origin) {
      if (same(a, b) || same(b, origin)) return a;
      if (same(a, origin)) return b;
      conflict();
    }
    result.set(job.id, {
      ...choose(fields(job), fields(other), fields(old)),
      orders: choose(job.orders, other.orders, old.orders),
      payments: choose(job.payments, other.payments, old.payments),
      revision: Math.max(job.revision, other.revision) + 1
    });
  }
  return [...result.values()];
}

export function credentials(users, legacy) {
  const entries = users ? JSON.parse(users) : [{name:'owner', role:'editor', key:legacy}];
  const keys = new Map();
  for (const {name, role, key} of entries) {
    if (!name || !['editor','viewer'].includes(role) || typeof key !== 'string' ||
        key.length < 32 || keys.has(key)) throw Error('Check SCOPE_USERS or SCOPE_TOKEN');
    keys.set(key, {name, role});
  }
  return header => header?.startsWith('Bearer ') && keys.get(header.slice(7));
}
