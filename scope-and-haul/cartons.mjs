function hundredths(value, min, max, label) {
  if (!/^\d+(?:\.\d{1,2})?$/.test(String(value).trim())) {
    throw new RangeError(`${label}: use a number with up to two decimal places.`);
  }
  const n = Math.round(Number(value) * 100);
  if (n < min || n > max) throw new RangeError(`${label} is out of range.`);
  return n;
}

export function purchaseCartons(rooms, waste, coverage, cartonPrice) {
  if (rooms.length !== 3) throw new RangeError('Enter three room areas.');
  const areas = rooms.map(value => hundredths(value, 1, 10_000_000, 'Room area'));
  const area = areas.reduce((sum, value) => sum + value, 0);
  if (area > 10_000_000) throw new RangeError('Total area exceeds 100,000 sq ft.');
  const multiplier = 10000 + hundredths(waste, 0, 10000, 'Waste percentage');
  const box = hundredths(coverage, 1, 10_000_000, 'Coverage per carton');
  const price = hundredths(cartonPrice, 1, 100_000_000, 'Carton price');
  const demand = area * multiplier;
  const cartons = required => Math.ceil(required / (box * 10000));
  function option(count) {
    const purchased = count * box;
    return { count, cost: count * price, purchased: purchased / 100,
      surplus: (purchased * 10000 - demand) / 1_000_000 };
  }
  return { area: area / 100, required: demand / 1_000_000,
    pooled: option(cartons(demand)),
    separate: option(areas.reduce((sum, value) => sum + cartons(value * multiplier), 0)) };
}
