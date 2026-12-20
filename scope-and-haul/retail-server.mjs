import { readFile } from 'node:fs/promises';

const PROVIDERS = new Set(['lowes', 'homedepot-feed', 'authorized-feed']);
const cache = new Map();

function text(value, maximum, label) {
  if (typeof value !== 'string' || !value.trim() || value.trim().length > maximum) {
    throw new RangeError(`${label} is invalid.`);
  }
  return value.trim();
}

function numeric(value) {
  if (typeof value === 'string') value = Number(value.replace(/[$,]/g, ''));
  return Number.isFinite(value) ? Number(value) : null;
}

function cents(value) {
  const amount = numeric(value);
  return amount !== null && amount > 0 ? Math.round(amount * 100) : null;
}

function tokens(value) {
  return new Set(String(value).toLowerCase().match(/[a-z0-9]+/g)?.filter(word => word.length > 2 &&
    !['the', 'with', 'for', 'and', 'kit'].includes(word)) ?? []);
}

function similarity(query, title) {
  const wanted = tokens(query);
  const found = tokens(title);
  if (!wanted.size) return 0;
  return [...wanted].filter(word => found.has(word)).length / wanted.size;
}

function first(...values) {
  return values.find(value => value !== undefined && value !== null && value !== '');
}

function httpsUrl(value, hostSuffix = null) {
  if (typeof value !== 'string' || !value.trim()) return null;
  try {
    const parsed = new URL(value.startsWith('/') && hostSuffix ? `https://www.${hostSuffix}${value}` : value);
    if (parsed.protocol !== 'https:') return null;
    if (hostSuffix && parsed.hostname !== hostSuffix && !parsed.hostname.endsWith(`.${hostSuffix}`)) return null;
    return parsed.toString();
  } catch {
    return null;
  }
}

function unit(value, fallback = null) {
  const normalized = String(value ?? '').trim().toLowerCase().replace(/[.\s-]+/g, '_');
  const mapping = {
    ea: 'each', each: 'each', unit: 'each', count: 'each',
    sq_ft: 'sq_ft', sqft: 'sq_ft', square_foot: 'sq_ft', square_feet: 'sq_ft',
    ft: 'linear_ft', lin_ft: 'linear_ft', linear_foot: 'linear_ft', linear_feet: 'linear_ft',
    bag: 'bag', sheet: 'sheet', roll: 'roll', tube: 'tube', gallon: 'gallon', box: 'box',
  };
  return mapping[normalized] ?? fallback;
}

function productArrays(value, depth = 0, found = []) {
  if (depth > 5 || value === null || typeof value !== 'object') return found;
  if (Array.isArray(value)) {
    if (value.some(item => item && typeof item === 'object' &&
      ['omniItemId', 'itemNumber', 'productId', 'title', 'description'].some(key => key in item))) found.push(value);
    for (const item of value) productArrays(item, depth + 1, found);
    return found;
  }
  for (const child of Object.values(value)) productArrays(child, depth + 1, found);
  return found;
}

function stockState(item) {
  const quantity = numeric(first(item.stockQuantity, item.inventoryQuantity, item.inventory?.quantity,
    item.inventory?.availableQuantity, item.availability?.quantity));
  const flag = first(item.inStock, item.inventory?.inStock, item.availability?.inStock,
    item.inventoryStatus, item.availabilityStatus);
  if (typeof flag === 'boolean') return { inStock: flag, stockQuantity: quantity };
  if (typeof flag === 'string') {
    const normalized = flag.toLowerCase();
    if (/(out|unavailable|zero)/.test(normalized)) return { inStock: false, stockQuantity: quantity };
    if (/(in.stock|available|limited)/.test(normalized)) return { inStock: true, stockQuantity: quantity };
  }
  return { inStock: quantity === null ? null : quantity > 0, stockQuantity: quantity };
}

export function normalizeLowesPayload(payload, requirement, location, observedAt) {
  const products = productArrays(payload).flat();
  const seen = new Set();
  const offers = [];
  for (const item of products) {
    const productId = String(first(item.omniItemId, item.itemNumber, item.productId, item.id, '')).trim();
    const title = String(first(item.title, item.description, item.productDescription,
      item.productName, item.name, '')).trim();
    const priceCents = cents(first(item.price?.sellingPrice, item.price?.currentPrice, item.price?.price,
      item.pricing?.sellingPrice, item.pricing?.price, item.sellingPrice, item.currentPrice, item.price));
    if (!productId || !title || !priceCents || seen.has(productId)) continue;
    seen.add(productId);
    const inventory = stockState(item);
    const coverageQuantity = numeric(first(item.coverageQuantity, item.coverage?.quantity,
      item.specifications?.coverage, item.productDetails?.coverage));
    const productUrl = httpsUrl(first(item.productUrl, item.url, item.pdpUrl), 'lowes.com');
    offers.push({
      requirementId: requirement.id,
      provider: 'lowes',
      retailer: "Lowe's",
      productId,
      title,
      priceCents,
      currency: 'USD',
      storeId: location.storeId,
      zipCode: location.zipCode,
      ...inventory,
      coverageQuantity: coverageQuantity && coverageQuantity > 0 ? coverageQuantity : null,
      coverageUnit: unit(first(item.coverageUnit, item.coverage?.unit, item.specifications?.coverageUnit), null),
      packQuantity: numeric(first(item.packQuantity, item.packageQuantity, 1)) ?? 1,
      soldUnit: unit(first(item.soldUnit, item.unitOfMeasure), 'each'),
      productUrl,
      observedAt,
      sourceKind: 'live_partner_api',
      matchScore: similarity(requirement.query, title),
    });
  }
  return offers.sort((a, b) => b.matchScore - a.matchScore || a.priceCents - b.priceCents).slice(0, 8);
}

export function validateCatalogRequest(request) {
  if (!request || typeof request !== 'object') throw new RangeError('Catalog request is required.');
  const zipCode = text(request.zipCode, 10, 'ZIP code');
  if (!/^\d{5}(?:-\d{4})?$/.test(zipCode)) throw new RangeError('ZIP code is invalid.');
  if (!Array.isArray(request.providers) || !request.providers.length || request.providers.length > 3 ||
      request.providers.some(provider => !PROVIDERS.has(provider))) throw new RangeError('Catalog providers are invalid.');
  if (!Array.isArray(request.requirements) || !request.requirements.length || request.requirements.length > 40) {
    throw new RangeError('Submit between one and 40 material requirements.');
  }
  const ids = new Set();
  const requirements = request.requirements.map(item => {
    const id = text(item.id, 64, 'Requirement ID');
    if (ids.has(id)) throw new RangeError('Requirement IDs must be unique.');
    ids.add(id);
    const query = text(item.query, 160, 'Product query');
    const quantity = numeric(item.quantity);
    if (quantity === null || quantity <= 0 || quantity > 1_000_000) throw new RangeError('Requirement quantity is invalid.');
    return { id, query, quantity, unit: text(item.unit, 20, 'Requirement unit') };
  });
  const stores = {};
  for (const provider of request.providers) {
    const value = request.stores?.[provider];
    if (value !== undefined && value !== null && value !== '') {
      const storeId = text(String(value), 20, 'Store ID');
      if (!/^[A-Za-z0-9_-]+$/.test(storeId)) throw new RangeError('Store ID is invalid.');
      stores[provider] = storeId;
    }
  }
  return { zipCode, providers: [...new Set(request.providers)], requirements, stores };
}

async function lowesOffers(requirements, location, env, fetchFn, observedAt) {
  if (!env.LOWES_ACCESS_TOKEN || !env.LOWES_PARTNER_ID) {
    throw new Error('Lowe’s partner credentials are not configured.');
  }
  const endpoint = env.LOWES_SEARCH_URL ||
    'https://apis-b2b.lowes.com/lowesx-marketplace-gateway/api/v1/search/items';
  const parsed = new URL(endpoint);
  if (parsed.protocol !== 'https:' || parsed.hostname !== 'apis-b2b.lowes.com') {
    throw new Error('Lowe’s endpoint must use the official HTTPS host.');
  }
  const offers = [];
  for (let start = 0; start < requirements.length; start += 3) {
    const group = requirements.slice(start, start + 3);
    const responses = await Promise.all(group.map(async requirement => {
      const url = new URL(endpoint);
      url.searchParams.set('site', 'LOWES');
      url.searchParams.set('searchTerms', requirement.query);
      url.searchParams.set('maxResults', '8');
      url.searchParams.set('zipCode', location.zipCode);
      if (location.storeId) url.searchParams.set('storeNumber', location.storeId);
      const response = await fetchFn(url, {
        headers: { Authorization: `Bearer ${env.LOWES_ACCESS_TOKEN}`,
          'X-Partner-Id': env.LOWES_PARTNER_ID, Accept: 'application/json' },
        signal: AbortSignal.timeout(10_000),
      });
      if (!response.ok) throw new Error(`Lowe’s partner API returned ${response.status}.`);
      return normalizeLowesPayload(await response.json(), requirement, location, observedAt);
    }));
    offers.push(...responses.flat());
  }
  return offers;
}

function normalizeFeed(payload, provider, requirements, location, observedAt) {
  const rows = Array.isArray(payload) ? payload : payload?.offers;
  if (!Array.isArray(rows)) throw new Error('Authorized feed must contain an offers array.');
  const retailerDefault = provider === 'homedepot-feed' ? 'The Home Depot' : 'Authorized retailer';
  const sourceKind = provider === 'homedepot-feed' ? 'daily_affiliate_feed' : 'manual_quote';
  const output = [];
  for (const requirement of requirements) {
    for (const row of rows) {
      if (row.storeId && location.storeId && String(row.storeId) !== String(location.storeId)) continue;
      const title = String(first(row.title, row.description, '')).trim();
      const productId = String(first(row.productId, row.sku, row.id, '')).trim();
      const priceCents = Number.isSafeInteger(row.priceCents) ? row.priceCents : cents(row.price);
      const matchScore = similarity(requirement.query, `${title} ${row.searchText ?? ''}`);
      if (!title || !productId || !priceCents || matchScore < 0.15) continue;
      output.push({
        requirementId: requirement.id,
        provider,
        retailer: String(row.retailer ?? retailerDefault),
        productId,
        title,
        priceCents,
        currency: 'USD',
        storeId: first(row.storeId, payload?.storeId) ? String(first(row.storeId, payload.storeId)) : null,
        zipCode: first(row.zipCode, payload?.zipCode) ? String(first(row.zipCode, payload.zipCode)) : null,
        inStock: row.inStock === true ? true : row.inStock === false ? false : null,
        stockQuantity: numeric(row.stockQuantity),
        coverageQuantity: numeric(row.coverageQuantity),
        coverageUnit: unit(row.coverageUnit, null),
        packQuantity: numeric(row.packQuantity) ?? 1,
        soldUnit: unit(row.soldUnit, 'each'),
        productUrl: httpsUrl(row.productUrl),
        observedAt: row.observedAt ?? payload.generatedAt ?? observedAt,
        sourceKind,
        matchScore,
      });
    }
  }
  return output.sort((a, b) => b.matchScore - a.matchScore || a.priceCents - b.priceCents);
}

async function feedOffers(provider, requirements, location, env, observedAt) {
  const path = provider === 'homedepot-feed' ? env.HOME_DEPOT_FEED_PATH : env.AUTHORIZED_RETAIL_FEED_PATH;
  if (!path) throw new Error(`${provider} is not configured.`);
  const raw = await readFile(path, 'utf8');
  if (raw.length > 10_000_000) throw new Error('Authorized feed exceeds 10 MB.');
  return normalizeFeed(JSON.parse(raw), provider, requirements, location, observedAt);
}

export function clearCatalogCache() {
  cache.clear();
}

export async function searchCatalog(rawRequest, env = process.env, fetchFn = fetch, now = new Date()) {
  const request = validateCatalogRequest(rawRequest);
  const cacheKey = JSON.stringify(request);
  const cached = cache.get(cacheKey);
  if (cached && now.getTime() - cached.time < 300_000) return { ...cached.value, cache: 'hit' };
  const observedAt = now.toISOString();
  const offers = [];
  const errors = [];
  for (const provider of request.providers) {
    const location = { zipCode: request.zipCode, storeId: request.stores[provider] ?? null };
    try {
      if (provider === 'lowes') offers.push(...await lowesOffers(request.requirements, location, env, fetchFn, observedAt));
      else offers.push(...await feedOffers(provider, request.requirements, location, env, observedAt));
    } catch (error) {
      errors.push({ provider, message: error.message });
    }
  }
  const value = { observedAt, zipCode: request.zipCode, offers, errors, cache: 'miss' };
  cache.set(cacheKey, { time: now.getTime(), value });
  return value;
}
