/* Joe's Conduction — day / night toggle.
   Progressive enhancement: without JS the button stays invisible (its space is
   kept, so nothing shifts) and the page simply follows the system setting.
   A saved choice is applied before first paint by a one-line script in <head>. */
(function () {
  var b = document.querySelector(".theme-toggle");
  if (!b) return;
  var r = document.documentElement;
  var m = window.matchMedia("(prefers-color-scheme: dark)");
  var tints = document.querySelectorAll('meta[name="theme-color"]');
  function cur() { return r.getAttribute("data-theme") || (m.matches ? "dark" : "light"); }
  function sync() { b.setAttribute("aria-pressed", cur() === "dark" ? "true" : "false"); }
  function tint(t) {   /* the browser's toolbar follows the chosen paper, not the system */
    for (var i = 0; i < tints.length; i++) tints[i].setAttribute("content", t === "dark" ? "#0C1B33" : "#F4EDE1");
  }
  b.classList.add("is-ready");
  sync();
  b.addEventListener("click", function () {
    var n = cur() === "dark" ? "light" : "dark";
    r.setAttribute("data-theme", n);
    tint(n);
    try { localStorage.setItem("jc-theme", n); } catch (e) {}
    sync();
  });
  if (m.addEventListener) m.addEventListener("change", sync);
})();
