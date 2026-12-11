import { purchaseCartons } from './cartons.mjs';

const MAX = 100_000_000;

function numeric(value, maximum, label) {
  if (!String(value).trim() || !Number.isFinite(Number(value)) ||
      Number(value) < 0 || Number(value) > maximum) {
    throw new RangeError(`${label} must be between 0 and ${maximum}.`);
  }
  return Number(value);
}

export function estimate(input) {
  const mode = input.purchaseMode ?? 'area';
  if (!['area', 'pooled', 'separate'].includes(mode)) throw new RangeError('Invalid purchase mode.');
  const purchase = mode === 'area' ? null : purchaseCartons(
    input.rooms ?? [input.room1, input.room2, input.room3], input.waste, input.coverage, input.cartonPrice);
  const area = purchase?.area ?? numeric(input.area, 100000, 'Floor area');
  if (area === 0) throw new RangeError('Floor area must be positive.');
  const margin = numeric(input.margin, 99, 'Target margin') / 100;
  const waste = numeric(input.waste, 100, 'Material waste') / 100;
  const rate = key => numeric(input[key], MAX, key);
  const money = value => Math.round(value * 100);
  const units = purchase ? purchase[mode].purchased : Math.ceil(area * (1 + waste) - 1e-9);
  const materials = purchase ? purchase[mode].cost : money(units * rate('material'));
  const labor = money(area * rate('labor'));
  const delivery = money(rate('delivery'));
  const disposal = money(rate('disposal'));
  const extraTrip = money(rate('extraTrip'));
  const extraLabor = money(rate('extraLabor'));
  const cost = materials + labor + delivery + disposal;
  if (cost === 0) throw new RangeError('Enter at least one positive cost.');
  const price = Math.ceil(cost / (1 - margin) - 1e-8);
  return {
    area, units, purchase, materials, labor, delivery, disposal, cost, price,
    scenarios: [
      ['Base estimate', cost],
      ['Extra trip', cost + extraTrip],
      ['Extra trip + labor overrun', cost + extraTrip + extraLabor],
    ].map(([name, scenarioCost]) => ({
      name, cost: scenarioCost, contribution: price - scenarioCost,
      margin: (price - scenarioCost) / price,
    })),
  };
}
