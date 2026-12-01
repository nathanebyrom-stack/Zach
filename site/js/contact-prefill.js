/* WS9c prefill (selector preview only): if the visitor clicked "copy my answers" on /manipulators/selector/,
 * put that text into the enquiry message box once, show the note, and clear the stored copy.
 * Nothing is sent: the visitor reviews, edits and submits the form themselves. */
(function () {
  'use strict';
  var KEY = 'aoe-selector-prefill', text = null;
  try { text = sessionStorage.getItem(KEY); sessionStorage.removeItem(KEY); } catch (e) { return; }
  if (!text) return;
  var box = document.getElementById('f-load');
  var note = document.getElementById('f-prefill-note');
  if (!box || box.value.trim()) return;  // never overwrite what the visitor has typed
  box.value = text.slice(0, 4000);
  box.rows = Math.min(16, Math.max(5, box.value.split('\n').length + 1));
  if (note) note.hidden = false;
})();
