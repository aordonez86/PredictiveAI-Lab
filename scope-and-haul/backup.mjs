import { estimate } from './estimator.mjs';
import { receive } from './portfolio.mjs';
import { propose } from './changes.mjs';

export function validate(data) {
  const invalid = () => { throw Error('Invalid backup / Copia inválida'); };
  if (data?.version !== 1 || !Array.isArray(data.jobs) || !data.jobs.length) invalid();
  const ids = new Set();
  for (const job of data.jobs) {
    if (typeof job.id !== 'string' || !/^[A-Za-z0-9_]{1,32}$/.test(job.id) || ids.has(job.id) ||
        !Number.isSafeInteger(job.revision) || job.revision < 1 ||
        ![job.client, job.supplier].every(x => typeof x === 'string' && x.trim()) ||
        !Array.isArray(job.orders) || !Array.isArray(job.payments)) invalid();
    ids.add(job.id);
    const fields = new Set(['area','material','labor','delivery','disposal','margin','waste','extraTrip',
      'extraLabor','purchaseMode','room1','room2','room3','coverage','cartonPrice']);
    if (Object.keys(job.input).some(key => !fields.has(key))) invalid();
    const quote = estimate(job.input);
    if (job.base.price !== quote.price || job.base.cost !== quote.cost ||
        !Number.isInteger(Number(job.delay)) || Number(job.delay) < 0 || Number(job.delay) > 365 ||
        job.base.finish !== 3 + Number(job.delay)) invalid();
    for (const [index, item] of job.orders.entries()) {
      propose(job.base, item.description, item.cost, item.price, item.days);
      if (!['approved','rejected','pending'].includes(item.state) ||
          (item.state === 'pending' && index !== job.orders.length - 1)) invalid();
    }
    const replay = { ...job, payments: [] };
    for (const payment of job.payments) receive(replay, payment.ref, payment.amount);
    if (job.stock !== undefined || job.need !== undefined) {
      if (!job.key || ![job.stock,job.need].every(v => Number.isInteger(v) && v >= 0 && v <= 10000) ||
          (job.stock && job.need) || !Number.isSafeInteger(job.unit) || job.unit <= 0 || job.unit > 10000000) invalid();
    }
  }
  return data.jobs;
}
