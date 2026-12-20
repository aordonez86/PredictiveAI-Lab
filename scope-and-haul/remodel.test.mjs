import test from 'node:test';
import assert from 'node:assert/strict';
import { buildRemodelPlan } from './remodel.mjs';

const bathroom = {
  roomType: 'bathroom', length: 10, width: 8, height: 8, waste: 10,
  includeShower: true, includeToilet: true, includeVanity: true,
  showerWidth: 5, showerDepth: 3, showerTileHeight: 7, vanityWidth: 36,
};

test('bathroom plan covers finishes, waterproofing, plumbing and electrical review', () => {
  const plan = buildRemodelPlan(bathroom);
  const ids = new Set(plan.requirements.map(item => item.id));
  for (const id of ['bath_floor_tile', 'shower_waterproofing', 'shower_drain', 'toilet',
    'vanity', 'bath_fan', 'bath_gfci', 'wall_paint']) assert(ids.has(id), id);
  assert.equal(plan.dimensions.areaSqFt, 80);
  assert.equal(plan.requirements.find(item => item.id === 'bath_floor_tile').quantity, 88);
  assert.equal(ids.size, plan.requirements.length);
  assert(plan.reviewFlags.some(item => item.includes('permit')));
});

test('room choice changes the material schedule without duplicate identifiers', () => {
  for (const roomType of ['kitchen', 'bedroom', 'living', 'laundry']) {
    const plan = buildRemodelPlan({ roomType, length: 12, width: 10, height: 8, waste: 8,
      cabinetFeet: 14, cabinetCount: 12, countertopArea: 32, backsplashArea: 28,
      floorFinish: 'vinyl' });
    assert(plan.requirements.length >= 9, roomType);
    assert.equal(new Set(plan.requirements.map(item => item.id)).size, plan.requirements.length);
    assert(plan.requirements.every(item => item.quantity > 0));
  }
});

test('invalid dimensions and unsupported room types are rejected', () => {
  assert.throws(() => buildRemodelPlan({ ...bathroom, length: 0 }), RangeError);
  assert.throws(() => buildRemodelPlan({ ...bathroom, waste: 31 }), RangeError);
  assert.throws(() => buildRemodelPlan({ ...bathroom, roomType: 'roof' }), RangeError);
});
