/* A Letter Home · internal pages (vanilla). Drawer, seal popover with sources, document filters, contact form with fallback. */
(function () {
  "use strict";
  var P = window.ALH_PAGE || { lang: "en", seal: {} }, SRC = window.ALH_SOURCES || {}, ST = (window.ALH_SRC_STATUS || {})[P.lang] || {};
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };

  function trap(panel, e) {
    var f = $$('a[href],button:not([disabled]),input,textarea,summary,[tabindex]:not([tabindex="-1"])', panel).filter(function (x) { return x.offsetParent !== null; });
    if (!f.length) return; var a = f[0], z = f[f.length - 1];
    if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
  }
  /* drawer */
  var drawer = $("#drawer"), mbtn = $(".menu-btn");
  function openDrawer() { drawer.hidden = false; mbtn.setAttribute("aria-expanded", "true"); $(".drawer__close").focus(); }
  function closeDrawer() { if (drawer.hidden) return; drawer.hidden = true; mbtn.setAttribute("aria-expanded", "false"); mbtn.focus(); }
  mbtn && mbtn.addEventListener("click", openDrawer);
  drawer && drawer.addEventListener("click", function (e) { if (e.target === drawer || e.target.closest(".drawer__close")) closeDrawer(); });

  /* seal popover */
  var pop = $("#pop"), openBtn = null;
  function closePop(refocus) { if (pop.hidden) return; pop.hidden = true; if (openBtn) { openBtn.setAttribute("aria-expanded", "false"); if (refocus) openBtn.focus(); } openBtn = null; }
  function openPop(btn) {
    var lvl = btn.dataset.level, s = P.seal[lvl] || {};
    var badge = $(".pop__level .seal", pop); badge.className = "seal seal--static seal--" + lvl;
    $(".pop__level strong", pop).textContent = s.name || lvl; $(".pop__desc", pop).textContent = s.d || "";
    var factEl = $(".pop__fact", pop); factEl.textContent = btn.dataset.fact || ""; factEl.style.whiteSpace = /\n/.test(btn.dataset.fact || "") ? "pre-wrap" : "";
    var ul = $(".pop__srcs", pop); ul.textContent = "";
    (btn.dataset.src || "").split(",").filter(Boolean).forEach(function (id) {   /* short title; full citation on expand */
      var src = SRC[id]; if (!src) return;
      var li = document.createElement("li"), d = document.createElement("details"), sm = document.createElement("summary"), p = document.createElement("p");
      sm.textContent = src.t; p.textContent = src.c + (src.st !== "confirmed" && ST[src.st] ? " [" + ST[src.st] + "]" : "");
      if (src.url) { var a = document.createElement("a"); a.href = src.url; a.target = "_blank"; a.rel = "noopener"; a.textContent = " ↗"; p.appendChild(a); }
      if (src.st === "placeholder") li.className = "src--placeholder";
      d.appendChild(sm); d.appendChild(p); li.appendChild(d); ul.appendChild(li);
    });
    var srcBox = $(".pop__src", pop); if (srcBox) srcBox.hidden = !ul.children.length;   /* level-only seals have no source list */
    var more = $(".pop__more", pop), first = (btn.dataset.src || "").split(",")[0];
    if (first) more.href = more.href.split("#")[0] + "#" + first;
    pop.hidden = false; openBtn = btn; btn.setAttribute("aria-expanded", "true"); lastY = scrollY;
    var r = btn.getBoundingClientRect(), pw = pop.offsetWidth, ph = pop.offsetHeight, vw = innerWidth;
    var left = Math.max(12, Math.min(vw - pw - 12, r.left + r.width / 2 - pw / 2)), below = r.top < ph + 24 && r.top < innerHeight - r.bottom;
    pop.style.left = left + "px"; pop.style.top = Math.max(12, Math.min(innerHeight - ph - 12, below ? r.bottom + 12 : r.top - ph - 12)) + "px";
    pop.classList.toggle("below", below); pop.classList.toggle("above", !below);
    pop.style.setProperty("--ax", (r.left + r.width / 2 - left) + "px");
    $(".pop__close", pop).focus({ preventScroll: true });
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("button.src-mark, button.seal[data-level]");
    if (b) { e.preventDefault(); if (openBtn === b) closePop(true); else { closePop(); openPop(b); } return; }
    if (e.target.closest(".pop__close")) { closePop(true); return; }
    if (!e.target.closest(".pop")) closePop();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { if (!pop.hidden) closePop(true); else closeDrawer(); }
    if (e.key === "Tab") { if (!pop.hidden) trap(pop, e); else if (drawer && !drawer.hidden) trap(drawer, e); }
  });
  var lastY = scrollY; addEventListener("scroll", function () { if (pop.hidden) { lastY = scrollY; return; } if (Math.abs(scrollY - lastY) > 120) closePop(); }, { passive: true });

  /* documents filter */
  $$(".filters:not(.cfilters) button").forEach(function (b) {
    b.addEventListener("click", function () {
      var f = b.dataset.filter;
      $$(".filters:not(.cfilters) button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      $$("#dgrid .dcard").forEach(function (c) { c.hidden = !(f === "all" || c.dataset.level === f); });
    });
  });

  /* cartas (letters) filter by category */
  $$(".cfilters button").forEach(function (b) {
    b.addEventListener("click", function () {
      var f = b.dataset.filter, shown = 0;
      $$(".cfilters button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
      $$(".cartas [data-cat]").forEach(function (c) { var on = f === "all" || c.dataset.cat === f; c.hidden = !on; if (on) shown++; });
      var lab = $(".cartas .section-label"), g = $("#cgrid"), em = $(".cempty");
      if (g && lab) lab.hidden = !$$("[data-cat]", g).some(function (c) { return !c.hidden; });
      if (em) em.hidden = shown > 0;
    });
  });

  /* contact form: POST (endpoint / Netlify / local server) -> on failure, mailto fallback */
  $$("form.cform").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (form.elements["bot-field"] && form.elements["bot-field"].value) return;
      var ok = $(".cform__ok", form), fail = $(".cform__fail", form), btn = $("button[type=submit]", form);
      ok.hidden = fail.hidden = true; btn.disabled = true;
      var data = new URLSearchParams(new FormData(form));
      var body = ["name", "email", "branch", "message"].filter(function (k) { return form.elements[k]; }).map(function (k) { return k + ": " + form.elements[k].value; }).join("\n");
      $(".cform__mail", form).href = "mailto:" + form.dataset.mailto + "?subject=" + encodeURIComponent("A Letter Home · " + form.getAttribute("name")) + "&body=" + encodeURIComponent(body);
      fetch(form.action, { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json" }, body: data.toString() })
        .then(function (r) { if (!r.ok) throw new Error(r.status); ok.hidden = false; form.reset(); })
        .catch(function () { fail.hidden = false; })
        .then(function () { btn.disabled = false; });
    });
  });
})();
