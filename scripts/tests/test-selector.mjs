// WS9c: the WS9b acceptance tests (content/selector/RULES-WS9b.md §8) run against the real engine and data.
// Run: node scripts/tests/test-selector.mjs   (exit 1 on any failure)
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const require = createRequire(import.meta.url);
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const S = require(path.join(ROOT, 'site/js/selector-engine.js'));
const data = JSON.parse(readFileSync(path.join(ROOT, 'content/selector/selector-data.json'), 'utf8'));

const base = { environment: 'standard', movement: 'lift', headroom: 'no', cog: 'centred' };
const run = (o) => S.evaluate(Object.assign({}, base, o), data);
const names = (r) => r.candidates.map((c) => c.model.replace('ATIS', '') + (c.near ? ' (near)' : ''));
let pass = 0, fail = 0;
function eq(id, got, want) {
  const g = JSON.stringify(got), w = JSON.stringify(want);
  if (g === w) { pass++; } else { fail++; console.log(`FAIL ${id}\n  got  ${g}\n  want ${w}`); }
}
const U = 'unknown';

let r = run({ load: '365', tooling: U, radius: '2.1', travel: '1.5', mounting: 'overhead', movement: 'rotate', cog: 'unknown' });
eq('T01 state', r.state, 'CONDITIONAL');
eq('T01 flags', r.flags, ['TOOLING_UNKNOWN', 'COG_UNKNOWN', 'MOVE_ROTATE']);
eq('T01 order', names(r), ['mirus 500', 'mirus 800', 'mirus 300 (near)']);
eq('T01 linear', r.linear && [r.linear.model, r.linear.flags], ['ATISlinear', ['TOOLING_UNKNOWN']]);

r = run({ load: '1050', tooling: '0', radius: '2.0', travel: '1.0', mounting: 'floor' });
eq('T02', [r.state, r.reasons, r.candidates.length], ['SPECIALIST', ['OVERLOAD'], 0]);
r = run({ load: '1000', tooling: '0', radius: '2.0', travel: '1.0', mounting: 'floor' });
eq('T03', [r.state, names(r)], ['CANDIDATES', ['mirus 800 (near)']]);
r = run({ load: '990', tooling: '20', radius: '2.0', travel: '1.0', mounting: 'floor' });
eq('T04', [r.state, r.reasons], ['SPECIALIST', ['OVERLOAD']]);
r = run({ load: '100', tooling: '10', radius: '5.2', travel: '1.0', mounting: 'floor' });
eq('T05', [r.state, r.reasons], ['SPECIALIST', ['BEYOND_REACH']]);
r = run({ load: '100', tooling: '10', radius: '5.0', travel: '1.0', mounting: 'floor' });
eq('T06', [r.state, names(r)], ['CANDIDATES', ['acer 150 (near)']]);
r = run({ load: '500', tooling: '0', radius: '4.5', travel: '1.0', mounting: 'floor' });
eq('T07', [r.state, r.reasons], ['SPECIALIST', ['NO_SINGLE_MATCH']]);
r = run({ load: '100', tooling: '0', radius: '2.0', travel: '2.5', mounting: 'floor' });
eq('T08', [r.state, r.reasons], ['SPECIALIST', ['TRAVEL_BEYOND']]);
r = run({ load: '150', tooling: '20', radius: '3.0', travel: '1.2', mounting: 'floor', cog: 'off' });
// Nathan R4 = A (REC-ALL 7 Dec 2026): off-centre goes straight to a specialist, no candidates.
eq('T09', [r.state, r.reasons, r.flags, r.candidates.length], ['SPECIALIST', ['COG_OFF_CENTRE'], [], 0]);
r = run({ load: '60', tooling: '5', radius: '2.5', travel: '1.0', mounting: 'overhead', headroom: 'yes' });
eq('T10', [r.state, r.flags, names(r), !!r.linear], ['CONDITIONAL', ['HEADROOM'],
  ['acer 80', 'mirus 80', 'acer 150', 'mirus 100', 'mirus 200', 'mirus 300', 'mirus 500', 'mirus 800', 'ferax (near)'], true]);
r = run({ load: '200', tooling: '20', radius: '2.0', travel: '1.0', mounting: 'floor', environment: 'atex' });
eq('T11', [r.state, r.reasons, r.linear], ['SPECIALIST', ['ENV_ATEX'], null]);
r = run({ load: '80', tooling: '0', radius: '2.0', travel: '1.0', mounting: 'floor', environment: 'other' });
eq('T12', [r.state, r.reasons], ['SPECIALIST', ['ENV_OTHER']]);
r = run({ load: '120', tooling: U, radius: U, travel: U, mounting: 'floor', cog: 'unknown' });
eq('T13', [r.state, r.flags, names(r)], ['CONDITIONAL', ['TOOLING_UNKNOWN', 'RADIUS_UNKNOWN', 'TRAVEL_UNKNOWN', 'COG_UNKNOWN'],
  ['acer 150', 'mirus 100', 'mirus 200', 'mirus 300', 'mirus 500', 'mirus 800']]);
r = run({ load: '300', tooling: '30', radius: '2.0', travel: '1.5', mounting: 'rail' });
eq('T14', [r.state, r.reasons, !!r.linear], ['SPECIALIST', ['MOUNT_RAIL'], true]);
r = run({ load: '50', tooling: '5', radius: '2.0', travel: '1.0', mounting: 'mobile' });
eq('T15', [r.state, r.reasons, r.linear], ['SPECIALIST', ['MOUNT_MOBILE'], null]);
r = run({ load: '700', tooling: U, radius: '4.3', travel: '1.5', mounting: 'overhead' });
eq('T16', [r.state, r.reasons, r.linear && r.linear.flags], ['SPECIALIST', ['NO_SINGLE_MATCH'], ['TOOLING_UNKNOWN']]);
r = run({ load: '40', tooling: '10', radius: '3.5', travel: '1.0', mounting: 'floor', movement: 'tilt' });
eq('T17', [r.state, r.flags, names(r)], ['CONDITIONAL', ['MOVE_TILT'],
  ['ferax', 'acer 80', 'acer 150', 'mirus 100', 'mirus 300', 'mirus 500', 'mirus 800', 'acer 55 (near)']]);
r = run({ load: '200', tooling: '30', radius: '3.0', travel: '2.0', mounting: 'floor' });
eq('T18', [r.state, names(r)], ['CANDIDATES', ['mirus 300', 'mirus 500', 'mirus 800', 'mirus 200 (near)']]);

const ok = { load: '100', tooling: '0', radius: '2.0', travel: '1.0', mounting: 'floor' };
const err = (o, k) => { const x = run(Object.assign({}, ok, o)); return [x.state, x.errors[k]]; };
eq('T19', err({ load: '-5' }, 'load'), ['CHECK', 'NOT_POSITIVE']);
eq('T20 load', err({ load: '0' }, 'load'), ['CHECK', 'NOT_POSITIVE']);
eq('T20 radius', err({ radius: '0' }, 'radius'), ['CHECK', 'NOT_POSITIVE']);
eq('T20 travel', err({ travel: '0' }, 'travel'), ['CHECK', 'NOT_POSITIVE']);
for (const bad of ['abc', '', 'NaN', '1e3', 'Infinity', '+5', '2.1.1']) eq(`T21 "${bad}"`, err({ load: bad }, 'load'), ['CHECK', 'NOT_NUMBER']);
eq('T22 radius', err({ radius: '2,1' }, 'radius'), ['CHECK', 'COMMA']);
eq('T22 load', err({ load: '1,000' }, 'load'), ['CHECK', 'COMMA']);
eq('T23 load', err({ load: '999999' }, 'load'), ['CHECK', 'TOO_LARGE']);
eq('T23 radius', err({ radius: '100' }, 'radius'), ['CHECK', 'TOO_LARGE']);
r = run(Object.assign({}, ok, { load: '5000' }));
eq('T24', [r.state, r.reasons], ['SPECIALIST', ['OVERLOAD']]);
eq('T25', err({ tooling: '-10' }, 'tooling'), ['CHECK', 'NEGATIVE_TOOLING']);
eq('T26', err({ mounting: '' }, 'mounting'), ['CHECK', 'REQUIRED']);
r = run({ load: '1200', tooling: '0', radius: '6.0', travel: '1.0', mounting: 'mobile', environment: 'atex' });
eq('T27', [r.state, r.reasons], ['SPECIALIST', ['ENV_ATEX', 'MOUNT_MOBILE', 'OVERLOAD', 'BEYOND_REACH']]);

// Extra (WS9c): ".5" parses (Quinn Q-4); "2." does not; trims spaces; halves round up; tooling 0 is known.
eq('X1 .5', S.parseNumber('.5'), { value: 0.5 });
// Nathan R7 = A (REC-ALL 7 Dec 2026): "2." (phone keyboards) is accepted as 2.
eq('X2 2.', S.parseNumber('2.'), { value: 2 });
r = run({ load: '200.', tooling: '30', radius: '3.', travel: '2.', mounting: 'floor' });
eq('X2b 2. in the form', [r.state, names(r)], ['CANDIDATES', ['mirus 300', 'mirus 500', 'mirus 800', 'mirus 200 (near)']]);
eq('X2c lone full stop', S.parseNumber('.'), { error: 'NOT_NUMBER' });
eq('X3 trim', S.parseNumber('  365 '), { value: 365 });
eq('X4 mm', [S.toMm(2.1), S.toMm(4.0005), S.toMm(0.0015)], [2100, 4001, 2]);
r = run(Object.assign({}, ok, { tooling: '0' }));
eq('X5 tooling 0 known', r.flags, []);
eq('X8 rounds to 0 mm', err({ radius: '0.0004' }, 'radius'), ['CHECK', 'NOT_POSITIVE']);
eq('X9 1 mm ok', run(Object.assign({}, ok, { travel: '0.001' })).state, 'CANDIDATES');
// Limits come from the data, not hard-coded (RULES §3.2).
eq('X6 limits', r.limits, { MAX_CAP: 1000, MAX_R: 5000, MAX_V: 2250 });
// Linear never a candidate, at any load.
for (const L of ['10', '365', '800']) {
  r = run({ load: L, tooling: '0', radius: U, travel: U, mounting: 'overhead' });
  eq(`X7 linear not candidate ${L}`, r.candidates.some((c) => c.family === 'linear'), false);
}

console.log(`selector tests: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
