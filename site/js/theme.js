/* WS7a colour theme switch (Dark / Light), ported from Dollar's 34 switch pattern:
   - follows the device setting (prefers-color-scheme) until the visitor picks, including a live change;
   - remembers the pick on this device (localStorage "aoe-theme"); the head script applies it before first paint;
   - two buttons with aria-pressed; on narrow screens only the other mode's button shows (one-button carousel),
     so focus moves to the button that replaces the one just pressed.
   Header, heroes, feature bands and footer stay dark in both themes (the emblem washes out on light). */
(function () {
  var root = document.documentElement;
  var KEY = 'aoe-theme';
  var group = document.querySelector('.theme-switch');
  if (!group) return;
  var buttons = Array.prototype.slice.call(group.querySelectorAll('button[data-theme-set]'));
  var os = window.matchMedia('(prefers-color-scheme: light)');
  var picked = false; // a click this page view counts as a choice even if storage is blocked (Quinn Q-1)

  function stored() {
    try { var t = localStorage.getItem(KEY); return t === 'light' || t === 'dark' ? t : null; } catch (e) { return null; }
  }
  function current() { return root.getAttribute('data-theme') === 'light' ? 'light' : 'dark'; }
  function sync() {
    var t = current();
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-theme-set') === t)); });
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
  if (os.addEventListener) os.addEventListener('change', onOs); else if (os.addListener) os.addListener(onOs);
  if (!root.hasAttribute('data-theme')) apply(stored() || (os.matches ? 'light' : 'dark'));
  sync();
})();
