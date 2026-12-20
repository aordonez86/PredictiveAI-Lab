function finiteInteger(value, label) {
  if (!Number.isSafeInteger(value) || value <= 0) throw new RangeError(`${label} must be a positive integer.`);
  return value;
}

function clean(value, label) {
  if (typeof value !== 'string' || !value.trim()) throw new RangeError(`${label} is required.`);
  return value.trim();
}

const SOURCE_KINDS = new Set(['live_partner_api', 'daily_affiliate_feed', 'manual_quote', 'synthetic']);

export function validateOffer(offer) {
  const normalized = {
    requirementId: clean(offer.requirementId, 'Requirement ID'),
    provider: clean(offer.provider, 'Provider'),
    retailer: clean(offer.retailer, 'Retailer'),
    productId: clean(offer.productId, 'Product ID'),
    title: clean(offer.title, 'Product title'),
    priceCents: finiteInteger(offer.priceCents, 'Price'),
    currency: offer.currency ?? 'USD',
    storeId: offer.storeId ? String(offer.storeId) : null,
    zipCode: offer.zipCode ? String(offer.zipCode) : null,
    inStock: offer.inStock === true ? true : offer.inStock === false ? false : null,
    stockQuantity: Number.isFinite(offer.stockQuantity) && offer.stockQuantity >= 0 ? offer.stockQuantity : null,
    coverageQuantity: Number.isFinite(offer.coverageQuantity) && offer.coverageQuantity > 0 ? offer.coverageQuantity : null,
    coverageUnit: offer.coverageUnit ?? null,
    packQuantity: Number.isFinite(offer.packQuantity) && offer.packQuantity > 0 ? offer.packQuantity : 1,
    soldUnit: offer.soldUnit ?? 'each',
    productUrl: typeof offer.productUrl === 'string' ? offer.productUrl : null,
    observedAt: clean(offer.observedAt, 'Observation time'),
    sourceKind: clean(offer.sourceKind, 'Source kind'),
    matchScore: Number.isFinite(offer.matchScore) ? Math.max(0, Math.min(1, offer.matchScore)) : 0,
  };
  if (normalized.currency !== 'USD') throw new RangeError('Only USD offers are supported.');
  if (!Number.isFinite(Date.parse(normalized.observedAt))) throw new RangeError('Invalid observation time.');
  if (!SOURCE_KINDS.has(normalized.sourceKind)) throw new RangeError('Unsupported source kind.');
  return normalized;
}

export function freshness(offer, now = new Date()) {
  const ageHours = (now.getTime() - Date.parse(offer.observedAt)) / 3_600_000;
  if (ageHours < -5 / 60) {
    return { ageHours: Math.round(ageHours * 10) / 10, state: 'future' };
  }
  const limit = offer.sourceKind === 'live_partner_api' ? 2 :
    offer.sourceKind === 'daily_affiliate_feed' ? 36 :
    offer.sourceKind === 'manual_quote' ? 168 : Infinity;
  return { ageHours: Math.max(0, Math.round(ageHours * 10) / 10), state: ageHours <= limit ? 'current' : 'stale' };
}

function purchaseUnits(requirement, offer) {
  if (offer.coverageQuantity && offer.coverageUnit === requirement.unit) {
    return Math.ceil(requirement.quantity / offer.coverageQuantity - 1e-9);
  }
  if (offer.soldUnit === requirement.unit) {
    return Math.ceil(requirement.quantity / offer.packQuantity - 1e-9);
  }
  if (requirement.unit === 'each' && offer.soldUnit === 'each') {
    return Math.ceil(requirement.quantity / offer.packQuantity - 1e-9);
  }
  return null;
}

export function quotePlan(plan, rawOffers, now = new Date()) {
  const offers = rawOffers.map(validateOffer);
  const lines = plan.requirements.map(requirement => {
    const candidates = offers.filter(offer => offer.requirementId === requirement.id &&
      offer.inStock !== false && offer.matchScore >= 0.25).map(offer => {
      const units = purchaseUnits(requirement, offer);
      return { ...offer, purchaseUnits: units,
        extendedCents: units === null ? null : units * offer.priceCents,
        freshness: freshness(offer, now) };
    }).filter(offer => offer.freshness.state !== 'future').sort((left, right) => {
      if (left.freshness.state !== right.freshness.state) return left.freshness.state === 'current' ? -1 : 1;
      if (left.extendedCents !== null && right.extendedCents === null) return -1;
      if (left.extendedCents === null && right.extendedCents !== null) return 1;
      return right.matchScore - left.matchScore ||
        (left.extendedCents ?? left.priceCents) - (right.extendedCents ?? right.priceCents);
    });
    return { requirement, selected: candidates[0] ?? null, alternatives: candidates.slice(1, 4) };
  });
  const priced = lines.filter(line => line.selected && line.selected.extendedCents !== null);
  return {
    lines,
    knownSubtotalCents: priced.reduce((sum, line) => sum + line.selected.extendedCents, 0),
    pricedLines: priced.length,
    missingLines: lines.filter(line => !line.selected).length,
    coverageUnknownLines: lines.filter(line => line.selected && line.selected.extendedCents === null).length,
  };
}

function hash(text) {
  let value = 2166136261;
  for (const character of text) value = Math.imul(value ^ character.charCodeAt(0), 16777619);
  return value >>> 0;
}

export function syntheticOffers(requirements, observedAt = '2026-12-20T12:00:00.000Z') {
  return requirements.map(item => {
    const seed = hash(item.id);
    const area = ['sq_ft', 'linear_ft'].includes(item.unit);
    return {
      requirementId: item.id,
      provider: 'synthetic-demo',
      retailer: 'DEMO SUPPLY',
      productId: `SYN-${seed.toString(16).toUpperCase()}`,
      title: `Synthetic candidate · ${item.label}`,
      priceCents: 499 + seed % 12_500,
      currency: 'USD',
      storeId: 'SYN-OCALA',
      zipCode: '34474',
      inStock: true,
      stockQuantity: 100,
      coverageQuantity: area ? (item.unit === 'sq_ft' ? 20 : 8) : null,
      coverageUnit: area ? item.unit : null,
      packQuantity: 1,
      soldUnit: area ? 'package' : item.unit,
      productUrl: null,
      observedAt,
      sourceKind: 'synthetic',
      matchScore: 1,
    };
  });
}
