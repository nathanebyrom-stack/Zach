/* T5.1: check the enquiry form's file fields before sending (JPG, PNG or PDF; total under the Netlify limit).
   Only loaded while UPLOADS = "preview" in scripts/build-pages.py. Messages come from data- attributes (Zach's words). */
(function () {
  var group = document.getElementById("f-uploads");
  if (!group) return;
  var form = group.closest("form");
  var out = document.getElementById("f-upload-error");
  var max = Number(group.getAttribute("data-max-bytes")) || 7340032;
  var inputs = group.querySelectorAll('input[type="file"]');
  var okType = /\.(jpe?g|png|pdf)$/i;

  function problem() {
    var total = 0;
    for (var i = 0; i < inputs.length; i++) {
      var f = inputs[i].files && inputs[i].files[0];
      if (!f) continue;
      if (!okType.test(f.name)) return { msg: group.getAttribute("data-error-type"), el: inputs[i] };
      total += f.size;
    }
    if (total > max) return { msg: group.getAttribute("data-error-size"), el: inputs[0] };
    return null;
  }
  function show(p) {
    out.textContent = p ? p.msg : "";
    out.hidden = !p;
    for (var i = 0; i < inputs.length; i++) inputs[i].setAttribute("aria-invalid", p && p.el === inputs[i] ? "true" : "false");
  }
  for (var i = 0; i < inputs.length; i++) inputs[i].addEventListener("change", function () { show(problem()); });
  form.addEventListener("submit", function (ev) {
    var p = problem();
    show(p);
    if (p) { ev.preventDefault(); p.el.focus(); }
  });
})();
