/* AOE manipulator selector: rules engine (WS9c shell).
 * Implements content/selector/RULES-WS9b.md (Nathan's answers, REC-ALL 7 Dec 2026) against
 * content/selector/selector-data.json. Pure functions, no DOM: the page (selector.js) and the
 * tests (scripts/tests/test-selector.mjs) both use it. Screens on published peak capacity,
 * maximum radius and vertical stroke only. No interpolation, no capacity-at-radius figure.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.AOESelector = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  // Parameters (RULES §2, §3, §5). Accepted by Nathan as proposed, no extra margin (R3 = A, REC-ALL 7 Dec 2026).
  var PARAMS = { INPUT_MAX_KG: 50000, INPUT_MAX_M: 50, NEAR_CAP: 0.80, NEAR_RAD: 0.90, DISPLAY_TOP: 3, LINEAR_PANEL: true };

  var OPTIONS = {
    mounting: ['floor', 'overhead', 'rail', 'mobile'],
    movement: ['lift', 'rotate', 'tilt'],
    environment: ['standard', 'atex', 'other'],
    headroom: ['yes', 'no'],
    cog: ['centred', 'off', 'unknown']
  };

  // RULES §2 number parsing. Digits with at most one full stop (".5", "2.1" and, since Nathan's R7 = A, "2." accepted).
  // A leading minus is parsed and then fails the range check. Commas give COMMA. Everything else NOT_NUMBER.
  function parseNumber(raw) {
    var s = String(raw == null ? '' : raw).trim();
    if (s === '') return { error: 'NOT_NUMBER' };
    if (s.indexOf(',') !== -1) return { error: 'COMMA' };
    if (!/^-?(?:\d+(?:\.\d*)?|\.\d+)$/.test(s)) return { error: 'NOT_NUMBER' };
    return { value: Number(s) };
  }

  // Metres to millimetres, halves rounded up (RULES §2).
  function toMm(m) { return Math.floor(m * 1000 + 0.5 + 1e-9); }

  function models(data) {
    var out = [];
    data.families.forEach(function (f) {
      f.models.forEach(function (m) {
        out.push({
          model: m.model, family: f.id, familyName: f.name, rangeType: f.range_type,
          capacity: m.capacity_kg,
          radius: m.other.radius_mm_as_published,
          stroke: m.other.vertical_stroke_mm_as_published,
          sourceUrl: m.source_url, confidence: m.confidence
        });
      });
    });
    return out;
  }

  function limits(all) {
    var max = function (k) { return all.reduce(function (a, m) { return m[k] != null && m[k] > a ? m[k] : a; }, 0); };
    return { MAX_CAP: max('capacity'), MAX_R: max('radius'), MAX_V: max('stroke') };
  }

  // Inputs: { load, tooling, radius, travel } as strings (or the string 'unknown' for I2–I4),
  // { mounting, movement, environment, headroom, cog } as option keys or '' when not chosen.
  function validate(input, p) {
    var errors = {}, v = {};
    function num(key, opts) {
      var raw = input[key];
      if (opts.unknown && raw === 'unknown') { v[key] = null; return; }
      var r = parseNumber(raw);
      if (r.error) { errors[key] = r.error; return; }
      var n = r.value, max = opts.unit === 'kg' ? p.INPUT_MAX_KG : p.INPUT_MAX_M;
      if (opts.zeroOk) {
        if (n < 0) { errors[key] = 'NEGATIVE_TOOLING'; return; }
      } else if (n <= 0) { errors[key] = 'NOT_POSITIVE'; return; }
      if (n > max) { errors[key] = 'TOO_LARGE'; return; }
      v[key] = n;
    }
    num('load', { unit: 'kg' });
    num('tooling', { unit: 'kg', unknown: true, zeroOk: true });
    num('radius', { unit: 'm', unknown: true });
    num('travel', { unit: 'm', unknown: true });
    // Quinn Q-3: a distance that rounds to 0 mm is not above zero.
    ['radius', 'travel'].forEach(function (k) { if (v[k] != null && toMm(v[k]) < 1) { delete v[k]; errors[k] = 'NOT_POSITIVE'; } });
    Object.keys(OPTIONS).forEach(function (k) {
      if (OPTIONS[k].indexOf(input[k]) === -1) errors[k] = 'REQUIRED';
      else v[k] = input[k];
    });
    return { errors: errors, values: v };
  }

  function evaluate(input, data, params) {
    var p = Object.assign({}, PARAMS, params || {});
    var all = models(data);
    var lim = limits(all);
    var checked = validate(input, p);
    if (Object.keys(checked.errors).length) {
      return { state: 'CHECK', errors: checked.errors, reasons: [], flags: [], candidates: [], linear: null, limits: lim };
    }
    var v = checked.values;
    var M = v.load + (v.tooling == null ? 0 : v.tooling);
    var R = v.radius == null ? null : toMm(v.radius);
    var V = v.travel == null ? null : toMm(v.travel);

    var flags = [];
    if (v.tooling == null) flags.push('TOOLING_UNKNOWN');
    if (R == null) flags.push('RADIUS_UNKNOWN');
    if (V == null) flags.push('TRAVEL_UNKNOWN');
    if (v.cog === 'unknown') flags.push('COG_UNKNOWN');
    if (v.headroom === 'yes') flags.push('HEADROOM');
    if (v.movement === 'rotate') flags.push('MOVE_ROTATE');
    if (v.movement === 'tilt') flags.push('MOVE_TILT');

    var pool = all.filter(function (m) { return m.radius != null && m.stroke != null; });
    var passing = pool.filter(function (m) {
      return m.capacity >= M && (R == null || m.radius >= R) && (V == null || m.stroke >= V);
    }).map(function (m) {
      var near = M > p.NEAR_CAP * m.capacity || (R != null && R > p.NEAR_RAD * m.radius);
      return Object.assign({}, m, { near: near });
    });
    passing.sort(function (a, b) {
      if (a.near !== b.near) return a.near ? 1 : -1;
      if (a.capacity !== b.capacity) return a.capacity - b.capacity;
      return a.model < b.model ? -1 : a.model > b.model ? 1 : 0;
    });

    var reasons = [];
    if (v.environment === 'atex') reasons.push('ENV_ATEX');
    if (v.environment === 'other') reasons.push('ENV_OTHER');
    if (v.mounting === 'rail') reasons.push('MOUNT_RAIL');
    if (v.mounting === 'mobile') reasons.push('MOUNT_MOBILE');
    // Nathan R4 = A (REC-ALL 7 Dec 2026): off-centre loads go straight to a specialist.
    if (v.cog === 'off') reasons.push('COG_OFF_CENTRE');
    if (M > lim.MAX_CAP) reasons.push('OVERLOAD');
    if (R != null && R > lim.MAX_R) reasons.push('BEYOND_REACH');
    if (V != null && V > lim.MAX_V) reasons.push('TRAVEL_BEYOND');
    if (!reasons.length && !passing.length) reasons.push('NO_SINGLE_MATCH');

    // RULES §6: ATISlinear panel. Never a candidate; never shows a radius or stroke.
    var linearModel = all.filter(function (m) { return m.radius == null && m.stroke == null; })[0] || null;
    var linear = null;
    if (p.LINEAR_PANEL && linearModel && v.environment === 'standard' &&
        (v.mounting === 'overhead' || v.mounting === 'rail') && M <= linearModel.capacity) {
      linear = { model: linearModel.model, capacity: linearModel.capacity, sourceUrl: linearModel.sourceUrl,
                 flags: v.tooling == null ? ['TOOLING_UNKNOWN'] : [] };
    }

    var state = reasons.length ? 'SPECIALIST' : flags.length ? 'CONDITIONAL' : 'CANDIDATES';
    return {
      state: state, errors: {}, reasons: reasons, flags: flags,
      candidates: state === 'SPECIALIST' ? [] : passing,
      linear: linear, limits: lim, screeningMassKg: M, toolingKnown: v.tooling != null
    };
  }

  return { evaluate: evaluate, parseNumber: parseNumber, toMm: toMm, PARAMS: PARAMS, OPTIONS: OPTIONS };
});
