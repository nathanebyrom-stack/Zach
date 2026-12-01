/* AOE manipulator selector: page behaviour (WS9c shell). Rules live in selector-engine.js;
 * every word comes from the page's #sel-data block (RULES-WS9b.md §7 + selector-page.md). */
(function () {
  'use strict';
  var form = document.getElementById('sel-form');
  var out = document.getElementById('sel-output');
  var blob = document.getElementById('sel-data');
  if (!form || !out || !blob || !window.AOESelector) return;
  var D = JSON.parse(blob.textContent);
  var P = D.page, R = D.rules, S = window.AOESelector;
  var checked = false, expanded = false, timer = null;
  form.hidden = false;
  document.getElementById('sel-results').hidden = false;

  var NUMS = ['load', 'tooling', 'radius', 'travel'];
  var CHOICES = ['mounting', 'movement', 'environment', 'headroom', 'cog'];
  var ERR = { NOT_NUMBER: 'Error NOT_NUMBER', NOT_POSITIVE: 'Error NOT_POSITIVE', NEGATIVE_TOOLING: 'Error NEGATIVE_TOOLING',
              COMMA: 'Error COMMA', TOO_LARGE: 'Error TOO_LARGE', REQUIRED: 'Error REQUIRED' };

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  var kg = function (n) { return n.toLocaleString('en-GB') + ' kg'; };
  var m = function (mm) { return mm == null ? P.not_held : (mm / 1000).toLocaleString('en-GB', { maximumFractionDigits: 3 }) + ' m'; };

  // "I don't know yet" boxes disable their number field.
  Array.prototype.forEach.call(form.querySelectorAll('[data-unknown-for]'), function (box) {
    box.addEventListener('change', function () {
      var input = document.getElementById(box.getAttribute('data-unknown-for'));
      input.disabled = box.checked;
      if (box.checked) input.value = '';
    });
  });

  function read() {
    var v = {};
    NUMS.forEach(function (k) {
      var unk = form.querySelector('[name="' + k + '-unknown"]');
      v[k] = unk && unk.checked ? 'unknown' : form.elements[k].value;
    });
    CHOICES.forEach(function (k) {
      var c = form.querySelector('input[name="' + k + '"]:checked');
      v[k] = c ? c.value : '';
    });
    return v;
  }

  function showErrors(errors) {
    NUMS.concat(CHOICES).forEach(function (k) {
      var p = document.getElementById('sel-' + k + '-error');
      var code = errors[k];
      p.hidden = !code;
      p.textContent = code ? R[ERR[code]] : '';
      var target = NUMS.indexOf(k) !== -1 ? [form.elements[k]] : form.querySelectorAll('input[name="' + k + '"]');
      Array.prototype.forEach.call(target, function (i) {
        if (code) i.setAttribute('aria-invalid', 'true'); else i.removeAttribute('aria-invalid');
      });
    });
  }

  function list(heading, keys) {
    var wrap = el('div', 'sel-list');
    wrap.appendChild(el('h3', null, heading));
    var ul = el('ul', 'tick-list');
    keys.forEach(function (k) { ul.appendChild(el('li', null, R[k])); });
    wrap.appendChild(ul);
    return wrap;
  }

  function table(cands) {
    var top = S.PARAMS.DISPLAY_TOP;
    var wrap = el('div', 'table-wrap');
    var t = el('table', 'sel-table');
    var hr = el('tr');
    ['col_model', 'col_capacity', 'col_radius', 'col_stroke'].forEach(function (k) {
      var th = el('th', null, P[k]); th.scope = 'col'; hr.appendChild(th);
    });
    var thead = el('thead'); thead.appendChild(hr); t.appendChild(thead);
    var tb = el('tbody');
    cands.forEach(function (c, i) {
      var tr = el('tr');
      if (i >= top) { tr.className = 'sel-extra'; tr.hidden = !expanded; }
      var th = el('th'); th.scope = 'row';
      th.appendChild(el('span', 'sel-model', c.model));
      if (c.near) th.appendChild(el('span', 'sel-near', R.NEAR_LIMIT));
      tr.appendChild(th);
      [kg(c.capacity), m(c.radius), m(c.stroke)].forEach(function (x) { tr.appendChild(el('td', null, x)); });
      tb.appendChild(tr);
    });
    t.appendChild(tb); wrap.appendChild(t);
    var box = el('div');
    box.appendChild(wrap);
    if (cands.length > top) {
      var btn = el('button', 'sel-toggle', expanded ? P.show_fewer : P.show_all.replace('{n}', cands.length));
      btn.type = 'button';
      btn.setAttribute('aria-expanded', String(expanded));
      btn.addEventListener('click', function () {
        var open = btn.getAttribute('aria-expanded') !== 'true';
        expanded = open;
        Array.prototype.forEach.call(tb.querySelectorAll('.sel-extra'), function (r) { r.hidden = !open; });
        btn.setAttribute('aria-expanded', String(open));
        btn.textContent = open ? P.show_fewer : P.show_all.replace('{n}', cands.length);
      });
      box.appendChild(btn);
    }
    return box;
  }

  function sources(urls) {
    var p = el('p', 'sel-sources');
    p.appendChild(document.createTextNode(P.figures_note + ' '));
    Object.keys(urls).forEach(function (name, i) {
      if (i) p.appendChild(document.createTextNode(' · '));
      var a = el('a', null, name); a.href = urls[name]; a.rel = 'noopener'; p.appendChild(a);
    });
    return p;
  }

  function render(r) {
    out.textContent = '';
    var box = el('div', 'sel-state sel-' + r.state.toLowerCase());
    box.appendChild(el('p', 'sel-label', R[r.state + ' label']));
    box.appendChild(el('p', 'sel-message', R[r.state + ' message']));
    out.appendChild(box);
    if (r.state === 'CHECK') return;
    var urls = {};
    if (r.state !== 'SPECIALIST') {
      var tpl = r.toolingKnown ? P.mass_known : P.mass_lower;
      out.appendChild(el('p', 'sel-mass', tpl.replace('{kg}', r.screeningMassKg.toLocaleString('en-GB'))));
    }
    if (r.reasons.length) out.appendChild(list(P.reasons_heading, r.reasons));
    if (r.flags.length) out.appendChild(list(P.missing_heading, r.flags));
    if (r.candidates.length) {
      out.appendChild(table(r.candidates));
      r.candidates.forEach(function (c) { urls[c.familyName] = c.sourceUrl; });
    }
    if (r.linear) {
      var panel = el('div', 'sel-linear');
      panel.appendChild(el('h3', null, R['Linear panel label']));
      panel.appendChild(el('p', null, R['Linear panel message']));
      r.linear.flags.forEach(function (f) { panel.appendChild(el('p', 'sel-flag', R[f])); });
      out.appendChild(panel);
      urls['ATISlinear'] = r.linear.sourceUrl;
    }
    if (Object.keys(urls).length) out.appendChild(sources(urls));
  }

  function run(focus) {
    var r = S.evaluate(read(), D.data);
    showErrors(r.errors);
    render(r);
    if (focus) {
      var bad = r.state === 'CHECK' && form.querySelector('[aria-invalid="true"]');
      if (bad) bad.focus(); else { document.getElementById('sel-results').scrollIntoView({ block: 'start' }); out.focus({ preventScroll: true }); }
    }
  }

  form.addEventListener('submit', function (ev) { ev.preventDefault(); checked = true; run(true); });
  // Live update after the first submit, debounced so typing doesn't rebuild the results on every key (Quinn Q-5).
  function later() { if (!checked) return; clearTimeout(timer); timer = setTimeout(function () { run(false); }, 400); }
  form.addEventListener('input', later);
  form.addEventListener('change', later);
})();
