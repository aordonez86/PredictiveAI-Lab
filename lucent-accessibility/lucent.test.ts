import test from 'node:test';
import assert from 'node:assert/strict';
import {audit,contrast,luminance,recommend} from './lucent.ts';
test('WCAG extrema and symmetry',()=>{assert.equal(contrast('#ffffff','#000000'),21);assert.equal(contrast('#000000','#ffffff'),21);assert.equal(luminance('#000000'),0);});
test('equal color ratio',()=>assert.equal(contrast('#123456','#123456'),1));
test('threshold uses unrounded ratio',()=>assert.deepEqual(audit([{id:'a',foreground:'#777777',background:'#ffffff',kind:'text',colorOnly:false}])[0].issues,['insufficient-contrast']));
test('color-only semantics are independent of contrast',()=>assert.deepEqual(audit([{id:'a',foreground:'#ffffff',background:'#000000',kind:'graphic',colorOnly:true}])[0].issues,['color-only-meaning']));
test('invalid color rejected',()=>assert.throws(()=>contrast('#fff','#000000')));
test('replacement meets threshold or abstains',()=>{assert.equal(recommend('#ffffff','#777777',['#000000','#ffffff'],4.5),'#000000');assert.equal(recommend('#ffffff','#777777',['#ffffff'],4.5),null);});
