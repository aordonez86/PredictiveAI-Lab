export function propose(base, description, cost, price, days) {
  if (!description.trim() || ![cost, price, days].every(Number.isSafeInteger) ||
      Math.min(cost, price, days) < 0 || days > 365 ||
      !Number.isSafeInteger(base.cost + cost) || !Number.isSafeInteger(base.price + price)) {
    throw new RangeError('Check description, amounts and added days.');
  }
  return Object.freeze({ base: Object.freeze({ ...base }), description: description.trim(),
    cost, price, days, state: 'pending' });
}

export function decide(order, state) {
  if (order.state !== 'pending' || !['approved', 'rejected'].includes(state)) return order;
  return Object.freeze({ ...order, state });
}

export function current(order) {
  const { base } = order;
  if (order.state !== 'approved') return base;
  return { price: base.price + order.price, cost: base.cost + order.cost,
    finish: base.finish + order.days };
}
