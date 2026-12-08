/* WS7a colour theme switch (Dark / Light, plus WS7b Starlight, opt-in only), ported from Dollar's 34 switch pattern:
   - follows the device setting (prefers-color-scheme: Dark or Light, never Starlight) until the visitor picks;
   - remembers the pick on this device (localStorage "aoe-theme"); the head script applies it before first paint;
   - one button per theme with aria-pressed; from 30rem to 48rem the pressed button is hidden; below 30rem a single
     cycling button shows the next theme (Dark > Light > Starlight), named "Colour theme: <current>. Switch to <next>."
     without aria-pressed; after a click, focus moves to the button that is now visible.
   Header, heroes, feature bands and footer stay dark in both themes (the emblem washes out on light). */
(function () {
  var root = document.documentElement;
  var KEY = 'aoe-theme';
  var group = document.querySelector('.theme-switch');
  if (!group) return;
  var buttons = Array.prototype.slice.call(group.querySelectorAll('button[data-theme-set]'));
  var os = window.matchMedia('(prefers-color-scheme: light)');
  var picked = false; // a click this page view counts as a choice even if storage is blocked (Quinn Q-1)

  // The themes on offer are the buttons the build put in (STARLIGHT "off" leaves out the star button).
  var THEMES = buttons.map(function (b) { return b.getAttribute('data-theme-set'); });
  function valid(t) { return THEMES.indexOf(t) !== -1; }
  function stored() {
    try { var t = localStorage.getItem(KEY); return valid(t) ? t : null; } catch (e) { return null; }
  }
  function current() { var t = root.getAttribute('data-theme'); return valid(t) ? t : 'dark'; }
  function sync() { label(); } // aria-pressed + names (label() is defined below)
  // Phones (below 30rem): one cycling button. Its name says the current theme and the next one (Leo, 2 Dec),
  // and it isn't a toggle, so it drops aria-pressed while it cycles. Wider screens get the plain labels back.
  var narrow = window.matchMedia('(max-width: 29.99rem)');
  var cycle = group.getAttribute('data-cycle-label') || '';
  buttons.forEach(function (b) { b.setAttribute('data-label', b.getAttribute('aria-label')); });
  function nameOf(t) { var b = buttons.filter(function (x) { return x.getAttribute('data-theme-set') === t; })[0]; return b ? b.getAttribute('data-name') : t; }
  function label() {
    var t = current(), next = THEMES[(THEMES.indexOf(t) + 1) % THEMES.length];
    buttons.forEach(function (b) {
      if (narrow.matches && b.getAttribute('data-theme-set') === next && cycle) {
        b.setAttribute('aria-label', cycle.replace('{current}', nameOf(t)).replace('{next}', nameOf(next)));
        b.removeAttribute('aria-pressed');
      } else {
        b.setAttribute('aria-label', b.getAttribute('data-label'));
        b.setAttribute('aria-pressed', String(b.getAttribute('data-theme-set') === t));
      }
    });
  }
  function apply(t) { root.setAttribute('data-theme', t); sync(); }

  buttons.forEach(function (b) {
    b.addEventListener('click', function () {
      var t = b.getAttribute('data-theme-set');
      picked = true;
      apply(t);
      try { localStorage.setItem(KEY, t); } catch (e) { /* storage blocked: the choice lasts for this page only */ }
      // Narrow screens hide the pressed button; hand focus to the one that replaced it.
      if (b.offsetWidth === 0) {
        var other = buttons.filter(function (x) { return x !== b && x.offsetWidth > 0; })[0];
        if (other) other.focus();
      }
    });
  });

  function onOs() { if (!picked && !stored()) apply(os.matches ? 'light' : 'dark'); }
  if (narrow.addEventListener) narrow.addEventListener('change', label); else if (narrow.addListener) narrow.addListener(label);
  if (os.addEventListener) os.addEventListener('change', onOs); else if (os.addListener) os.addListener(onOs);
  if (!root.hasAttribute('data-theme')) apply(stored() || (os.matches ? 'light' : 'dark'));
  sync();
})();
