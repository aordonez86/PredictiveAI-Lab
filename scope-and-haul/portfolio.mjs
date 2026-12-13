import { current } from './changes.mjs';

export function totals(job) {
  const revised = job.orders.reduce((base, order) => current({ ...order, base }), job.base);
  const paid = job.payments.reduce((sum, payment) => sum + payment.amount, 0);
  return { ...revised, paid, balance: revised.price - paid, contribution: revised.price - revised.cost };
}

export function receive(job, reference, amount) {
  const ref = reference.trim().toUpperCase();
  if (!ref || job.payments.some(payment => payment.ref === ref)) throw Error('Use a unique receipt ID.');
  if (!Number.isSafeInteger(amount) || amount <= 0 || amount > totals(job).balance) {
    throw Error('Payment must be positive and within the outstanding balance.');
  }
  job.payments.push({ ref, amount });
}

// Each observation is the lowest competing bid, as a percentage of list price.
export function bids(base, minimum, rivals) {
  if (!Number.isFinite(minimum) || minimum < 0 || minimum >= 100 ||
      !rivals.length || rivals.some(value => !Number.isFinite(value) || value <= 0)) {
    throw Error('Check margin floor and competing offers.');
  }
  const rows = [];
  for (let discount = 0; discount <= 30; discount++) {
    const price = Math.round(base.price * (100 - discount) / 100);
    if (price <= 0 || (price - base.cost) * 100 < price * minimum) continue;
    const wins = rivals.filter(value => price < Math.round(base.price * value / 100)).length;
    const probability = (wins + 1) / (rivals.length + 2);
    rows.push({ discount, price, probability, expected: Math.round((price - base.cost) * probability) });
  }
  return rows.sort((a, b) => b.expected - a.expected || a.discount - b.discount);
}

// With interchangeable boxes and zero transfer cost, fill highest replacement cost first.
export function reclaim(jobs) {
  const supply = jobs.filter(job => job.stock > 0).map(job => ({ ...job }));
  const demand = jobs.filter(job => job.need > 0).sort((a, b) => b.unit - a.unit);
  const transfers = [];
  for (const target of demand) {
    let remaining = target.need;
    for (const source of supply) {
      if (source.key !== target.key || source.id === target.id || !remaining || !source.stock) continue;
      const count = Math.min(remaining, source.stock);
      transfers.push({ from: source.id, to: target.id, count, value: count * target.unit });
      remaining -= count;
      source.stock -= count;
    }
  }
  return transfers;
}
