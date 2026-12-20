const ROOM_TYPES = new Set(['bathroom', 'kitchen', 'bedroom', 'living', 'laundry']);
const AREA_UNITS = new Set(['sq_ft', 'linear_ft']);

function numeric(value, minimum, maximum, label) {
  if (String(value ?? '').trim() === '' || !Number.isFinite(Number(value)) ||
      Number(value) < minimum || Number(value) > maximum) {
    throw new RangeError(`${label} must be between ${minimum} and ${maximum}.`);
  }
  return Number(value);
}

function enabled(value) {
  return value === true || value === 'true' || value === 'on' || value === 'yes';
}

function rounded(value) {
  return Math.round((value + Number.EPSILON) * 100) / 100;
}

function requirement(id, trade, label, query, quantity, unit, note, required = true) {
  if (!id || !trade || !label || !query || !Number.isFinite(quantity) || quantity <= 0) {
    throw new RangeError('Invalid material requirement.');
  }
  if (!AREA_UNITS.has(unit) && !['each', 'bag', 'sheet', 'roll', 'tube', 'gallon', 'box'].includes(unit)) {
    throw new RangeError(`Unsupported material unit: ${unit}.`);
  }
  return { id, trade, label, query, quantity: rounded(quantity), unit, note, required };
}

function paintRequirements(add, perimeter, height, excludedWallArea = 0) {
  const paintable = Math.max(0, perimeter * height - excludedWallArea);
  add(requirement('wall_primer', 'finish', 'Interior primer', 'interior moisture resistant primer gallon',
    Math.max(1, Math.ceil(paintable / 300)), 'gallon', 'One coat at 300 sq ft per gallon. Confirm product coverage.'));
  add(requirement('wall_paint', 'finish', 'Interior finish paint', 'interior washable moisture resistant paint gallon',
    Math.max(1, Math.ceil(paintable * 2 / 350)), 'gallon', 'Two coats at 350 sq ft per gallon. Confirm product coverage.'));
}

function commonProtection(add, area) {
  add(requirement('floor_protection', 'site', 'Temporary floor protection', 'temporary floor protection roll',
    Math.max(1, Math.ceil(area / 200)), 'roll', 'Protect access paths and retained finishes.'));
  add(requirement('contractor_bags', 'site', 'Contractor cleanup bags', 'heavy duty contractor trash bags box',
    1, 'box', 'Disposal requirements depend on demolition and local rules.'));
  add(requirement('sealant', 'finish', 'Paintable sealant', 'paintable interior sealant tube',
    Math.max(2, Math.ceil(area / 100)), 'tube', 'For finish joints. Wet-area joints require a compatible sealant.'));
}

function bathroom(input, dimensions, add, flags) {
  const { area, perimeter, height, wasteFactor } = dimensions;
  const shower = enabled(input.includeShower);
  const toilet = enabled(input.includeToilet);
  const vanity = enabled(input.includeVanity);
  const showerWidth = numeric(input.showerWidth ?? 5, 2, 12, 'Shower width');
  const showerDepth = numeric(input.showerDepth ?? 3, 2, 8, 'Shower depth');
  const tileHeight = numeric(input.showerTileHeight ?? 7, 3, 12, 'Shower tile height');
  const floorTile = area * wasteFactor;

  add(requirement('bath_floor_tile', 'tile', 'Bathroom floor tile',
    'porcelain bathroom floor tile wet area slip resistant', floorTile, 'sq_ft',
    'Includes the selected waste factor. Confirm wet-area suitability and coefficient requirements.'));
  add(requirement('bath_floor_mortar', 'tile', 'Floor tile mortar',
    'polymer modified thinset mortar porcelain tile bag', Math.max(1, Math.ceil(floorTile / 50)), 'bag',
    'Assumes 50 sq ft per bag. Trowel, substrate and tile size change coverage.'));
  add(requirement('bath_floor_grout', 'tile', 'Floor tile grout',
    'stain resistant grout bathroom tile bag', Math.max(1, Math.ceil(floorTile / 150)), 'bag',
    'Coverage depends on tile dimensions, depth and joint width.'));

  let wetWallArea = 0;
  if (shower) {
    wetWallArea = (showerWidth + 2 * showerDepth) * tileHeight;
    const showerFloorArea = showerWidth * showerDepth;
    const showerTileArea = wetWallArea * wasteFactor;
    add(requirement('shower_wall_tile', 'tile', 'Shower wall tile',
      'porcelain shower wall tile wet area', showerTileArea, 'sq_ft',
      'Three shower walls with the selected waste factor.'));
    add(requirement('shower_floor_tile', 'tile', 'Shower floor mosaic',
      'shower floor mosaic tile wet area', showerFloorArea * 1.15, 'sq_ft',
      'Includes 15% waste for cuts and drain geometry.'));
    add(requirement('shower_backer', 'waterproofing', 'Wet-area tile backer',
      'shower tile backer board 3 ft x 5 ft', Math.ceil(wetWallArea / 15), 'sheet',
      'Select a backer approved for the chosen waterproofing system.'));
    add(requirement('shower_waterproofing', 'waterproofing', 'Shower waterproofing system',
      'shower waterproofing membrane system', (wetWallArea + showerFloorArea) * 1.15, 'sq_ft',
      'Includes overlaps. Use one complete compatible system and follow its installation instructions.'));
    add(requirement('shower_pan', 'plumbing', 'Shower base or pan system',
      `${showerWidth} ft shower base pan system`, 1, 'each',
      'Dimensions and drain location must match field conditions.'));
    add(requirement('shower_drain', 'plumbing', 'Compatible shower drain',
      'shower drain waterproofing compatible', 1, 'each',
      'Match the pan, waterproofing system and drain pipe.'));
    add(requirement('shower_mortar', 'tile', 'Shower tile mortar',
      'premium thinset mortar shower tile bag', Math.max(1, Math.ceil((showerTileArea + showerFloorArea) / 45)), 'bag',
      'Assumes 45 sq ft per bag. Confirm with the selected tile and trowel.'));
    add(requirement('shower_grout', 'tile', 'Shower grout',
      'stain resistant grout shower tile bag', Math.max(1, Math.ceil((showerTileArea + showerFloorArea) / 120)), 'bag',
      'Coverage requires confirmation after tile and joint selection.'));
    add(requirement('wet_area_sealant', 'waterproofing', 'Wet-area sealant',
      '100 percent silicone shower sealant tube', 3, 'tube',
      'Match the tile, grout and waterproofing manufacturer requirements.'));
    add(requirement('shower_valve', 'plumbing', 'Pressure-balancing shower valve',
      'pressure balancing shower valve rough in', 1, 'each',
      'Valve and trim must be compatible. Installation requires licensed review where applicable.'));
    add(requirement('shower_trim', 'plumbing', 'Shower trim and head',
      'shower valve trim kit shower head compatible', 1, 'each',
      'Match the selected rough-in valve brand and series.'));
    add(requirement('shower_door', 'finish', 'Shower enclosure',
      `${showerWidth} ft shower door enclosure`, 1, 'each',
      'Field-measure after finished tile when the enclosure requires exact dimensions.', false));
    flags.push('Confirm one complete shower waterproofing assembly, drain position and flood-test procedure with the responsible trade.');
  }

  if (toilet) {
    add(requirement('toilet', 'plumbing', 'WaterSense toilet',
      'WaterSense elongated toilet complete', 1, 'each', 'Confirm rough-in distance and bowl clearance.'));
    add(requirement('toilet_seal', 'plumbing', 'Toilet flange seal',
      'toilet flange wax free seal', 1, 'each', 'Select after inspecting flange height and condition.'));
    add(requirement('toilet_supply', 'plumbing', 'Toilet supply connector',
      'toilet braided supply line', 1, 'each', 'Confirm valve and toilet connection sizes.'));
  }

  if (vanity) {
    const vanityWidth = numeric(input.vanityWidth ?? 36, 18, 120, 'Vanity width');
    add(requirement('vanity', 'cabinetry', 'Bathroom vanity',
      `${vanityWidth} inch bathroom vanity with top`, 1, 'each', 'Confirm wall, door and plumbing clearances.'));
    add(requirement('vanity_faucet', 'plumbing', 'Bathroom faucet',
      'WaterSense bathroom vanity faucet', 1, 'each', 'Match the vanity top hole pattern.'));
    add(requirement('vanity_drain', 'plumbing', 'Vanity drain and trap',
      'bathroom sink drain p trap kit', 1, 'each', 'Confirm pipe material and wall connection size.'));
    add(requirement('vanity_supplies', 'plumbing', 'Vanity supply connectors',
      'bathroom faucet braided supply line', 2, 'each', 'Confirm shutoff and faucet connection sizes.'));
    add(requirement('bath_mirror', 'finish', 'Bathroom mirror',
      `${vanityWidth} inch bathroom mirror`, 1, 'each', 'Verify mounting and light clearances.'));
  }

  add(requirement('bath_fan', 'electrical', 'Bathroom exhaust fan',
    'bathroom exhaust fan humidity rated', 1, 'each', 'Size from room volume and duct conditions.'));
  add(requirement('bath_gfci', 'electrical', 'GFCI receptacle',
    '20 amp tamper resistant GFCI receptacle', 1, 'each', 'Electrical scope requires code and circuit verification.'));
  paintRequirements(add, perimeter, height, wetWallArea);
  commonProtection(add, area);
  flags.push('Verify plumbing, electrical, ventilation, structural and permit scope with the authority having jurisdiction before pricing labor.');
}

function kitchen(input, dimensions, add, flags) {
  const { area, perimeter, height, wasteFactor } = dimensions;
  const cabinetFeet = numeric(input.cabinetFeet ?? 12, 0, 80, 'Cabinet length');
  const cabinetCount = Math.ceil(numeric(input.cabinetCount ?? 10, 0, 80, 'Cabinet count'));
  const countertopArea = numeric(input.countertopArea ?? 30, 0, 300, 'Countertop area');
  const backsplashArea = numeric(input.backsplashArea ?? 30, 0, 300, 'Backsplash area');
  const floorArea = area * wasteFactor;
  add(requirement('kitchen_floor', 'flooring', 'Kitchen flooring',
    'waterproof kitchen flooring', floorArea, 'sq_ft', 'Includes the selected waste factor. Confirm substrate and wet-use suitability.'));
  add(requirement('kitchen_underlayment', 'flooring', 'Floor underlayment or setting system',
    'kitchen flooring underlayment moisture barrier', floorArea, 'sq_ft', 'Select for the chosen flooring and substrate.'));
  if (cabinetFeet > 0) add(requirement('kitchen_cabinets', 'cabinetry', 'Kitchen cabinets',
    'assembled kitchen base wall cabinets', cabinetFeet, 'linear_ft', 'Layout, fillers, panels and crown require a cabinet schedule.'));
  if (cabinetCount > 0) add(requirement('cabinet_hardware', 'cabinetry', 'Cabinet pulls and knobs',
    'kitchen cabinet pulls hardware', cabinetCount, 'each', 'Assumes one pull or knob per door or drawer.'));
  if (countertopArea > 0) add(requirement('countertop', 'countertop', 'Kitchen countertop',
    'kitchen countertop material installed', countertopArea * 1.1, 'sq_ft', 'Includes 10% planning allowance. Fabricator field measurements govern.'));
  if (backsplashArea > 0) {
    add(requirement('backsplash_tile', 'tile', 'Backsplash tile',
      'kitchen backsplash tile', backsplashArea * wasteFactor, 'sq_ft', 'Includes selected waste.'));
    add(requirement('backsplash_mortar', 'tile', 'Backsplash adhesive or mortar',
      'backsplash tile mortar adhesive', Math.max(1, Math.ceil(backsplashArea / 45)), 'bag', 'Confirm compatibility with tile and wall substrate.'));
    add(requirement('backsplash_grout', 'tile', 'Backsplash grout',
      'backsplash grout stain resistant', Math.max(1, Math.ceil(backsplashArea / 120)), 'bag', 'Coverage varies with joint and tile geometry.'));
  }
  add(requirement('kitchen_sink', 'plumbing', 'Kitchen sink', 'kitchen sink', 1, 'each', 'Match cabinet, countertop cutout and mounting method.'));
  add(requirement('kitchen_faucet', 'plumbing', 'Kitchen faucet', 'kitchen faucet pull down', 1, 'each', 'Match sink hole configuration.'));
  add(requirement('kitchen_drain', 'plumbing', 'Sink drain and trap', 'kitchen sink drain p trap kit', 1, 'each', 'Confirm disposal and dishwasher connections.'));
  add(requirement('kitchen_gfci', 'electrical', 'Kitchen GFCI receptacles', '20 amp tamper resistant GFCI receptacle', 2, 'each', 'Final count depends on circuit and countertop layout.'));
  paintRequirements(add, perimeter, height, backsplashArea);
  commonProtection(add, area);
  flags.push('Appliance circuits, plumbing, ventilation, cabinet anchorage and countertop fabrication require field verification.');
}

function dryRoom(input, dimensions, add, flags, roomType) {
  const { area, perimeter, height, wasteFactor } = dimensions;
  const finish = input.floorFinish === 'tile' ? 'porcelain interior floor tile' :
    input.floorFinish === 'laminate' ? 'water resistant laminate flooring' : 'luxury vinyl plank flooring';
  const floorArea = area * wasteFactor;
  add(requirement(`${roomType}_floor`, 'flooring', 'Finished flooring', finish, floorArea, 'sq_ft',
    'Includes the selected waste factor. Confirm transitions and lot compatibility.'));
  add(requirement(`${roomType}_underlayment`, 'flooring', 'Compatible underlayment',
    `${finish} compatible underlayment`, floorArea, 'sq_ft', 'May be integrated into the selected flooring. Avoid duplicate layers.'));
  add(requirement(`${roomType}_transitions`, 'flooring', 'Doorway transitions',
    'floor transition molding', Math.max(1, Math.ceil(perimeter / 30)), 'each', 'Final count depends on adjoining surfaces and doorways.'));
  add(requirement(`${roomType}_baseboard`, 'finish', 'Baseboard or shoe molding',
    'interior baseboard molding', perimeter * 1.1, 'linear_ft', 'Includes 10% waste. Subtract retained millwork after field measure.'));
  paintRequirements(add, perimeter, height);
  commonProtection(add, area);
  flags.push('Confirm moisture conditions, substrate flatness, transitions and manufacturer installation requirements.');
}

function laundry(input, dimensions, add, flags) {
  const { area, perimeter, height, wasteFactor } = dimensions;
  const floorArea = area * wasteFactor;
  add(requirement('laundry_floor', 'flooring', 'Water-resistant laundry flooring',
    'waterproof laundry room flooring', floorArea, 'sq_ft', 'Includes the selected waste factor.'));
  add(requirement('laundry_underlayment', 'flooring', 'Compatible floor underlayment',
    'waterproof flooring underlayment moisture barrier', floorArea, 'sq_ft', 'Confirm with flooring and substrate.'));
  add(requirement('washer_pan', 'plumbing', 'Washing machine drain pan',
    'washing machine drain pan', 1, 'each', 'Size for the appliance and planned drain arrangement.'));
  add(requirement('washer_hoses', 'plumbing', 'Washing machine supply hoses',
    'stainless steel washing machine hoses pair', 1, 'each', 'Confirm length and valve connections.'));
  add(requirement('washer_box', 'plumbing', 'Washer outlet box',
    'washing machine outlet box hot cold drain', 1, 'each', 'Required only when replacing or relocating rough plumbing.', false));
  add(requirement('dryer_duct', 'mechanical', 'Dryer transition duct',
    'UL listed dryer transition duct', 1, 'each', 'Confirm appliance instructions and complete exhaust route.'));
  add(requirement('laundry_gfci', 'electrical', 'Laundry GFCI receptacle',
    '20 amp tamper resistant GFCI receptacle', 1, 'each', 'Circuit and appliance requirements need licensed review.'));
  paintRequirements(add, perimeter, height);
  commonProtection(add, area);
  flags.push('Verify appliance circuits, dryer exhaust, water shutoffs, drain capacity and permit scope before work.');
}

export function buildRemodelPlan(input) {
  const roomType = String(input.roomType ?? 'bathroom');
  if (!ROOM_TYPES.has(roomType)) throw new RangeError('Unsupported room type.');
  const length = numeric(input.length, 2, 100, 'Room length');
  const width = numeric(input.width, 2, 100, 'Room width');
  const height = numeric(input.height, 6, 20, 'Ceiling height');
  const waste = numeric(input.waste ?? 10, 0, 30, 'Material waste');
  const dimensions = {
    length, width, height, area: length * width,
    perimeter: 2 * (length + width), wasteFactor: 1 + waste / 100,
  };
  const requirements = [];
  const ids = new Set();
  const add = item => {
    if (ids.has(item.id)) throw new Error(`Duplicate material requirement: ${item.id}`);
    ids.add(item.id);
    requirements.push(item);
  };
  const reviewFlags = [];
  if (roomType === 'bathroom') bathroom(input, dimensions, add, reviewFlags);
  else if (roomType === 'kitchen') kitchen(input, dimensions, add, reviewFlags);
  else if (roomType === 'laundry') laundry(input, dimensions, add, reviewFlags);
  else dryRoom(input, dimensions, add, reviewFlags, roomType);
  return {
    version: 1,
    roomType,
    dimensions: { length, width, height, areaSqFt: rounded(dimensions.area), wastePercent: waste },
    requirements,
    reviewFlags,
    evidence: 'calculation_template',
    limitations: [
      'Quantities are planning allowances derived from user dimensions and declared coverage assumptions.',
      'Concealed conditions, substrate repair, code corrections and product compatibility require site review.',
      'A product search result is a candidate and does not establish suitability for the project.',
    ],
  };
}
