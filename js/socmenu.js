/* A Letter Home · footer "X / Redes" menu (<details>). Works without JS; JS adds Esc + outside-click close. */
(function () {
  "use strict";
  var menus = [].slice.call(document.querySelectorAll("details.socmenu"));
  if (!menus.length) return;
  function closeAll(except) {
    menus.forEach(function (d) { if (d !== except && d.open) d.open = false; });
  }
  document.addEventListener("click", function (ev) {
    var inside = menus.some(function (d) { return d.contains(ev.target); });
    if (!inside) closeAll(null);
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape" && ev.key !== "Esc") return;
    var open = menus.filter(function (d) { return d.open; });
    if (!open.length) return;
    closeAll(null);
    var s = open[0].querySelector("summary"); if (s) s.focus();
  });
})();
