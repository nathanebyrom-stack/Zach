/* WS9c prefill (selector preview only): if the visitor clicked "copy my answers" on /manipulators/selector/,
 * put that text into the enquiry message box once, show the note, and clear the stored copy.
 * Nothing is sent: the visitor reviews, edits and submits the form themselves. */
(function () {
  'use strict';
  var KEY = 'aoe-selector-prefill', KEY_KG = 'aoe-selector-prefill-kg', text = null, kg = null;
  try {
    text = sessionStorage.getItem(KEY); kg = sessionStorage.getItem(KEY_KG);
    sessionStorage.removeItem(KEY); sessionStorage.removeItem(KEY_KG);
  } catch (e) { return; }
  if (!text) return;
  var box = document.getElementById('f-load');
  var note = document.getElementById('f-prefill-note');
  if (!box || box.value.trim()) return;  // never overwrite what the visitor has typed
  box.value = text.slice(0, 4000);
  box.rows = Math.min(16, Math.max(5, box.value.split('\n').length + 1));
  // Echo 2 Dec: the load from the guide goes into the optional weight field too, only if it's empty.
  var weight = document.getElementById('f-weight');
  if (weight && !weight.value.trim() && kg && /^\d+(\.\d+)?$/.test(kg)) weight.value = kg;
  if (note) {
    note.hidden = false;
    // Echo 2 Dec: move focus to the note so screen readers announce it on arrival.
    // After load, because the browser's own jump to #consultation would otherwise take focus back.
    note.setAttribute('tabindex', '-1');
    var focusNote = function () { requestAnimationFrame(function () { requestAnimationFrame(function () { note.focus({ preventScroll: true }); }); }); };
    if (document.readyState === 'complete') focusNote(); else window.addEventListener('load', focusNote);
  }
})();
