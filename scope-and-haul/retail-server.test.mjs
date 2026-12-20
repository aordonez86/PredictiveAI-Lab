import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { clearCatalogCache, normalizeLowesPayload, searchCatalog, validateCatalogRequest } from './retail-server.mjs';

const requirement = { id: 'toilet', query: 'WaterSense elongated toilet complete', quantity: 1, unit: 'each' };

test('normalizes Lowe’s partner products with local provenance', () => {
  const offers = normalizeLowesPayload({ data: { items: [{
    omniItemId: '123', title: 'WaterSense elongated complete toilet',
    price: { sellingPrice: 189.99 }, inventory: { quantity: 4 },
    productUrl: '/pd/example', packQuantity: 1, unitOfMeasure: 'EA',
  }] } }, requirement, { storeId: '0440', zipCode: '34474' }, '2026-12-20T12:00:00.000Z');
  assert.equal(offers.length, 1);
  assert.equal(offers[0].priceCents, 18999);
  assert.equal(offers[0].storeId, '0440');
  assert.equal(offers[0].inStock, true);
  assert.equal(offers[0].soldUnit, 'each');
  assert.equal(offers[0].sourceKind, 'live_partner_api');
});

test('retailer links accept HTTPS and reject unsafe schemes', () => {
  const payload = { products: [{ omniItemId: '1', title: 'WaterSense elongated complete toilet',
    sellingPrice: 9.5, productUrl: 'javascript:alert(1)', inStock: true }] };
  const [offer] = normalizeLowesPayload(payload, requirement,
    { storeId: '0440', zipCode: '34474' }, '2026-12-20T12:00:00.000Z');
  assert.equal(offer.productUrl, null);
});

test('validates provider, location and request limits', () => {
  const valid = validateCatalogRequest({ zipCode: '34474', providers: ['lowes'],
    stores: { lowes: '0440' }, requirements: [requirement] });
  assert.equal(valid.stores.lowes, '0440');
  assert.throws(() => validateCatalogRequest({ ...valid, zipCode: 'Ocala' }), RangeError);
  assert.throws(() => validateCatalogRequest({ ...valid, providers: ['scraper'] }), RangeError);
});

test('reads an authorized normalized feed and preserves its observation time', async () => {
  clearCatalogCache();
  const directory = await mkdtemp(join(tmpdir(), 'scope-feed-'));
  const path = join(directory, 'offers.json');
  await writeFile(path, JSON.stringify({ generatedAt: '2026-12-20T10:00:00.000Z', offers: [{
    productId: 'HD-1', title: 'WaterSense elongated toilet complete', price: 179.5,
    storeId: '0253', zipCode: '34474', inStock: true, soldUnit: 'each',
  }] }));
  const result = await searchCatalog({ zipCode: '34474', providers: ['homedepot-feed'],
    stores: { 'homedepot-feed': '0253' }, requirements: [requirement] },
    { HOME_DEPOT_FEED_PATH: path }, fetch, new Date('2026-12-20T12:00:00.000Z'));
  assert.equal(result.errors.length, 0);
  assert.equal(result.offers[0].priceCents, 17950);
  assert.equal(result.offers[0].observedAt, '2026-12-20T10:00:00.000Z');
  assert.equal(result.offers[0].sourceKind, 'daily_affiliate_feed');
});

test('a national feed does not inherit the requested store or ZIP', async () => {
  clearCatalogCache();
  const directory = await mkdtemp(join(tmpdir(), 'scope-feed-national-'));
  const path = join(directory, 'offers.json');
  await writeFile(path, JSON.stringify({ generatedAt: '2026-12-20T10:00:00.000Z', offers: [{
    productId: 'HD-NATIONAL', title: 'WaterSense elongated toilet complete', price: 159,
    inStock: true, soldUnit: 'each',
  }] }));
  const result = await searchCatalog({ zipCode: '34474', providers: ['homedepot-feed'],
    stores: { 'homedepot-feed': '0253' }, requirements: [requirement] },
    { HOME_DEPOT_FEED_PATH: path }, fetch, new Date('2026-12-20T12:00:00.000Z'));
  assert.equal(result.offers[0].storeId, null);
  assert.equal(result.offers[0].zipCode, null);
});

test('reports unavailable providers without inventing offers', async () => {
  clearCatalogCache();
  const result = await searchCatalog({ zipCode: '34474', providers: ['lowes'],
    stores: { lowes: '0440' }, requirements: [requirement] }, {}, fetch,
    new Date('2026-12-20T12:00:00.000Z'));
  assert.equal(result.offers.length, 0);
  assert.match(result.errors[0].message, /credentials/);
});
