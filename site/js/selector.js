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
  var checked = false, expanded = false, timer = null, last = null;
  var KEY = 'aoe-selector-prefill';  // sessionStorage; read once and removed by contact-prefill.js
  var KEY_KG = 'aoe-selector-prefill-kg';  // load (kg) for the contact form's optional weight field (Echo, 2 Dec)
  var KEY_ANS = 'aoe-selector-answers';    // this tab only: answers kept so Back from /contact/ restores them (Echo, 2 Dec)
  var NARROW = window.matchMedia ? window.matchMedia('(max-width: 63.99rem)') : null;  // results sit below the form
  var lastLoad = '';
  var prefill = document.getElementById('sel-prefill');
  var copyBox = document.getElementById('sel-copy');
  var copyStatus = document.getElementById('sel-copy-status');
  var copyText = document.getElementById('sel-copy-text');
  var book = document.querySelector('#sel-results .sel-cta a[href="/contact/#consultation"]');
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

  // Echo 3.4: metre fields and the tooling field get their own wording (selector-page.md); the rest use RULES §7.
  function errText(k, code) {
    if ((k === 'radius' || k === 'travel') && code === 'NOT_NUMBER') return P.error_m_number;
    if ((k === 'radius' || k === 'travel') && code === 'NOT_POSITIVE') return P.error_m_positive;
    if (k === 'tooling' && code === 'NOT_NUMBER') return P.error_tooling_number;
    return R[ERR[code]];
  }

  function showErrors(errors) {
    NUMS.concat(CHOICES).forEach(function (k) {
      var p = document.getElementById('sel-' + k + '-error');
      var code = errors[k];
      p.hidden = !code;
      p.textContent = code ? errText(k, code) : '';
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

  function table(cands, job) {
    var top = S.PARAMS.DISPLAY_TOP;
    var wrap = el('div', 'table-wrap');
    var t = el('table', 'sel-table');
    var hr = el('tr');
    ['col_model', 'col_capacity', 'col_radius', 'col_stroke'].forEach(function (k) {
      var th = el('th', null, P[k]); th.scope = 'col'; hr.appendChild(th);
    });
    var thead = el('thead'); thead.appendChild(hr); t.appendChild(thead);
    var tb = el('tbody');
    // Echo 2d: the visitor's own figures first, for comparison only (no capacity-at-radius figure).
    var jr = el('tr', 'sel-job');
    var jh = el('th', null, P.job_row); jh.scope = 'row'; jr.appendChild(jh);
    job.forEach(function (x) { jr.appendChild(el('td', null, x)); });
    tb.appendChild(jr);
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

  function jobCells(v, r) {
    var metres = function (k) {
      if (v[k] === 'unknown') return P.job_unknown;
      var n = parseFloat(String(v[k]).replace(/\s/g, ''));
      return isFinite(n) ? n.toLocaleString('en-GB', { maximumFractionDigits: 3 }) + ' m' : P.job_unknown;
    };
    return [kg(r.screeningMassKg), metres('radius'), metres('travel')];
  }

  function empty() {
    out.textContent = '';
    out.appendChild(el('p', 'sel-empty', P.empty_state));
  }

  function render(r, v) {
    out.textContent = '';
    var box = el('div', 'sel-state sel-' + r.state.toLowerCase());
    box.appendChild(el('p', 'sel-label', R[r.state + ' label']));
    box.appendChild(el('p', 'sel-message', R[r.state + ' message']));
    if (r.state === 'CONDITIONAL') box.appendChild(el('p', 'sel-message', P.conditional_note));  // Echo 3.5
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
      out.appendChild(el('p', 'sel-count', r.candidates.length === 1 ? P.count_one : P.count_many.replace('{n}', r.candidates.length)));
      out.appendChild(table(r.candidates, jobCells(v, r)));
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

  // WS9c prefill: plain-text summary of the visitor's answers and the guide's result, built from page words only.
  function summary(v, r) {
    var lines = [P.prefill_intro];
    var pair = function (label, value) { lines.push(label + (/[?]$/.test(label) ? ' ' : ': ') + value); };
    NUMS.forEach(function (k) {
      var x = v[k] === 'unknown' ? P.unknown_label : String(v[k]).trim();
      if (x) pair(P[k + '_label'], x);
    });
    CHOICES.forEach(function (k) { if (v[k]) pair(P[k + '_label'], P[k + '_' + v[k]]); });
    lines.push('');
    pair(P.results_heading, R[r.state + ' label']);
    if (r.candidates.length) pair(P.col_model, r.candidates.map(function (c) { return c.model + (c.near ? ' (' + R.NEAR_LIMIT.replace(/\.$/, '').replace(/^./, function (x) { return x.toLowerCase(); }) + ')' : ''); }).join(', '));
    if (r.linear) lines.push(R['Linear panel label']);
    // Echo 2 Dec: one reason / missing item per line, so the message stays readable.
    var block = function (label, keys) {
      lines.push(label + (/[?:]$/.test(label) ? '' : ':'));
      keys.forEach(function (k) { lines.push('- ' + R[k]); });
    };
    if (r.reasons.length) block(P.reasons_heading, r.reasons);
    if (r.flags.length) block(P.missing_heading, r.flags);
    return lines.join('\n');
  }

  function run(focus) {
    var v = read();
    var r = S.evaluate(v, D.data);
    showErrors(r.errors);
    render(r, v);
    last = r.state === 'CHECK' ? null : summary(v, r);
    lastLoad = last && /^\d+(\.\d+)?$/.test(String(v.load).replace(/\s/g, '')) ? String(v.load).replace(/\s/g, '') : '';
    if (copyBox) { copyBox.hidden = !last; copyStatus.textContent = ''; copyText.hidden = true; }
    if (prefill) {
      prefill.hidden = !last;
      // Echo 2 Dec: with a result, the button that keeps the answers is the main one; the plain link steps back.
      document.getElementById('sel-prefill-button').className = last ? 'home-button' : 'sel-toggle';
      if (book) book.className = last ? 'sel-toggle sel-cta-quiet' : 'home-button';
    }
    if (focus) {
      var bad = r.state === 'CHECK' && form.querySelector('[aria-invalid="true"]');
      if (bad) bad.focus(); else { document.getElementById('sel-results').scrollIntoView({ block: 'start' }); out.focus({ preventScroll: true }); }
    }
  }

  if (prefill) document.getElementById('sel-prefill-button').addEventListener('click', function () {
    clearTimeout(timer); run(false);  // Quinn Q-1: copy the answers as they are now, not as of the last debounce
    if (!last) return;
    try {
      sessionStorage.setItem(KEY, last);
      if (lastLoad) sessionStorage.setItem(KEY_KG, lastLoad); else sessionStorage.removeItem(KEY_KG);
    } catch (e) { /* storage blocked: go to the form anyway */ }
    window.location.href = '/contact/#consultation';
  });

  // Echo 2c: copy a plain-text summary; if the browser blocks it, show the text to copy by hand.
  if (copyBox) document.getElementById('sel-copy-button').addEventListener('click', function () {
    clearTimeout(timer); run(false);
    if (!last) return;
    var text = last;
    var failed = function () {
      copyText.value = text; copyText.hidden = false; copyStatus.textContent = P.copy_failed;
      copyText.focus(); copyText.select();
    };
    try {
      if (!navigator.clipboard || !window.isSecureContext) return failed();
      navigator.clipboard.writeText(text).then(function () { copyText.hidden = true; copyStatus.textContent = P.copy_done; }, failed);
    } catch (e) { failed(); }
  });

  // Echo 2a: "Start again" clears every answer, the results and this tab's saved answers.
  form.addEventListener('reset', function () {
    setTimeout(function () {
      Array.prototype.forEach.call(form.querySelectorAll('[data-unknown-for]'), function (box) {
        document.getElementById(box.getAttribute('data-unknown-for')).disabled = false;
      });
      clearTimeout(timer); checked = false; expanded = false; last = null; lastLoad = '';
      showErrors({}); empty();
      if (copyBox) { copyBox.hidden = true; copyStatus.textContent = ''; copyText.hidden = true; copyText.value = ''; }
      if (prefill) {
        prefill.hidden = true;
        document.getElementById('sel-prefill-button').className = 'sel-toggle';
        if (book) book.className = 'home-button';
      }
      try { sessionStorage.removeItem(KEY_ANS); } catch (e) { /* storage blocked */ }
      form.elements.load.focus();
    }, 0);
  });

  // Echo 2 Dec: keep the answers for this tab so Back from the contact page brings them back.
  function save() {
    try { sessionStorage.setItem(KEY_ANS, JSON.stringify({ v: read(), checked: checked })); } catch (e) { /* storage blocked */ }
  }
  function restore() {
    var saved = null;
    try { saved = JSON.parse(sessionStorage.getItem(KEY_ANS) || 'null'); } catch (e) { return; }
    if (!saved || !saved.v) return;
    NUMS.forEach(function (k) {
      var unk = form.querySelector('[name="' + k + '-unknown"]');
      var input = form.elements[k];
      if (saved.v[k] === 'unknown' && unk) { unk.checked = true; input.value = ''; input.disabled = true; }
      else if (typeof saved.v[k] === 'string') input.value = saved.v[k];
    });
    CHOICES.forEach(function (k) {
      var c = saved.v[k] && form.querySelector('input[name="' + k + '"][value="' + String(saved.v[k]).replace(/["\\]/g, '') + '"]');
      if (c) c.checked = true;
    });
    if (saved.checked) { checked = true; run(false); }
  }

  form.addEventListener('submit', function (ev) { ev.preventDefault(); checked = true; expanded = false; run(true); save(); });
  // Live update after the first submit, debounced so typing doesn't rebuild the results on every key (Quinn Q-5).
  // Echo 2 Dec: not on narrow screens, where the results sit below the form and a change would happen out of sight;
  // there the results update when the visitor presses the check button again.
  function later() {
    save();
    if (!checked || (NARROW && NARROW.matches)) return;
    clearTimeout(timer); timer = setTimeout(function () { run(false); }, 400);
  }
  form.addEventListener('input', later);
  form.addEventListener('change', later);
  empty();  // Echo 3.6: say what to do before the first check
  restore();
  window.addEventListener('pageshow', function (ev) { if (ev.persisted) restore(); });
})();
