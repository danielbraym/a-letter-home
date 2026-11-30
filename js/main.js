/* A Letter Home · home interactions (vanilla, no build) */
(function () {
  "use strict";
  var root = document.documentElement;
  var C = window.ALH_CONTENT, SEALS = window.ALH_SEALS, ART = window.ALH_CENAS || {};
  var lang = root.dataset.lang || "en";
  var RM = root.classList.contains("rm");
  var scenes = [].slice.call(document.querySelectorAll(".scene"));
  var t = function (k) { return (C[lang] && C[lang][k]) || (C.en[k] || ""); };

  /* ---------- seals inside text ---------- */
  function sealHTML(level, id) {
    return '<button type="button" class="seal seal--' + level + '" data-level="' + level + '" data-seal="' + id +
      '" aria-haspopup="dialog" aria-expanded="false" aria-label="' + t("seal." + level) + ' · ' + t("pop.title") + '"></button>';
  }
  function render(str) {
    return str.replace(/\[\[seal:(doc|strong|trad):([a-z0-9]+)\]\]/g, function (_, l, id) { return sealHTML(l, id); });
  }

  /* ---------- language ---------- */
  function applyLang(l) {
    lang = l; root.dataset.lang = l; root.lang = l === "pt" ? "pt-BR" : "en";
    try { localStorage.setItem("alh-lang", l); } catch (e) {}
    document.title = t("meta.title");
    document.querySelectorAll("[data-i18n]").forEach(function (el) { el.textContent = t(el.dataset.i18n); });
    document.querySelectorAll("[data-i18n-html]").forEach(function (el) { el.innerHTML = render(t(el.dataset.i18nHtml)); });
    document.querySelectorAll("[data-i18n-alt]").forEach(function (el) { el.alt = t(el.dataset.i18nAlt); });
    document.querySelectorAll("[data-i18n-aria]").forEach(function (el) { el.setAttribute("aria-label", t(el.dataset.i18nAria)); });
    document.querySelectorAll("button.seal[data-level]").forEach(function (b) {
      b.setAttribute("aria-label", t("seal." + b.dataset.level) + " · " + t("pop.title"));
      b.setAttribute("aria-haspopup", "dialog"); if (!b.hasAttribute("aria-expanded")) b.setAttribute("aria-expanded", "false");
    });
    document.querySelectorAll("[data-set-lang]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.setLang === l)); });
    scenes.forEach(function (s) {
      var n = s.querySelector(".ph-note");
      if (n) n.textContent = s.classList.contains("has-art") ? t("credit.compose") : t("ph.note") + " · cena" + s.dataset.scene;
    });
    closePop();
  }
  document.querySelectorAll("[data-set-lang]").forEach(function (b) {
    b.addEventListener("click", function () { applyLang(b.dataset.setLang); });
  });

  /* ---------- scene art drop-in ----------
     layer key cenaNN_<layer>; fundo falls back to cenaNN_principal when no fundo exists.
     When a scene has art, layers without a file are hidden and stand-ins are hidden by CSS. */
  scenes.forEach(function (s) {
    var nn = s.dataset.scene, any = false;
    var hasFig = !!ART["cena" + nn + "_figura"];
    s.querySelectorAll("img.layer[data-art]").forEach(function (img) {
      var key = img.dataset.art, file = ART[key];
      // principal already contains the figure; only use it when there is no separate figura layer
      if (!file && /_fundo$/.test(key)) file = hasFig ? null : ART["cena" + nn + "_principal"];
      if (/_fundo$/.test(key) && !hasFig && ART["cena" + nn + "_principal"]) file = ART["cena" + nn + "_principal"];
      if (file) { img.src = "assets/img/cenas/" + file; img.classList.add("is-art"); any = true; }
      else img.classList.add("is-off");
    });
    if (any) s.classList.add("has-art");
    else s.querySelectorAll("img.layer").forEach(function (i) { i.classList.remove("is-off"); });
  });

  /* ---------- popover ---------- */
  var pop = document.getElementById("pop"), openBtn = null;
  function closePop() {
    if (pop.hidden) return;
    pop.hidden = true;
    if (openBtn) { openBtn.setAttribute("aria-expanded", "false"); }
    openBtn = null;
  }
  function openPop(btn) {
    if (openBtn === btn) { closePop(); return; }
    closePop();
    var lvl = btn.dataset.level, data = SEALS[btn.dataset.seal] || {};
    pop.querySelector(".pop__title").textContent = t("pop.title");
    var badge = pop.querySelector(".pop__level .seal");
    badge.className = "seal seal--static seal--" + lvl;
    pop.querySelector(".pop__level strong").textContent = t("seal." + lvl);
    pop.querySelector(".pop__desc").textContent = t("seal." + lvl + ".d");
    pop.querySelector(".pop__fact").textContent = data[lang] || "";
    pop.querySelector(".pop__src b").textContent = t("pop.source") + ":";
    pop.querySelector(".pop__src span").textContent = t("pop.source.tbd");
    pop.querySelector(".pop__more").textContent = t("pop.more") + " →";
    pop.querySelector(".pop__close").setAttribute("aria-label", t("pop.close"));
    pop.hidden = false; openBtn = btn; btn.setAttribute("aria-expanded", "true");
    var r = btn.getBoundingClientRect(), pw = pop.offsetWidth, ph = pop.offsetHeight, vw = innerWidth;
    var left = Math.min(Math.max(12, r.left + r.width / 2 - pw / 2), vw - pw - 12);
    var below = r.bottom + ph + 18 < innerHeight;
    pop.style.left = left + "px";
    pop.style.top = (below ? r.bottom + 12 : r.top - ph - 12) + "px";
    pop.classList.toggle("below", below); pop.classList.toggle("above", !below);
    pop.style.setProperty("--ax", (r.left + r.width / 2 - left) + "px");
    pop.querySelector(".pop__close").focus({ preventScroll: true });
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("button.seal[data-seal]");
    if (b) { e.preventDefault(); openPop(b); return; }
    if (e.target.closest(".pop__close")) { var ob = openBtn; closePop(); if (ob) ob.focus({ preventScroll: true }); return; }
    if (!e.target.closest(".pop")) closePop();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { var ob = openBtn; closePop(); closeDrawer(); if (ob) ob.focus({ preventScroll: true }); }
  });
  var lastY = scrollY;
  addEventListener("scroll", function () { if (Math.abs(scrollY - lastY) > 40) closePop(); }, { passive: true });

  /* ---------- drawer ---------- */
  var drawer = document.getElementById("drawer"), menuBtn = document.querySelector(".menu-btn");
  function closeDrawer() { if (drawer.hidden) return; drawer.hidden = true; menuBtn.setAttribute("aria-expanded", "false"); }
  menuBtn.addEventListener("click", function () {
    drawer.hidden = false; menuBtn.setAttribute("aria-expanded", "true"); drawer.querySelector(".drawer__close").focus();
  });
  drawer.addEventListener("click", function (e) { if (e.target === drawer || e.target.closest(".drawer__close") || e.target.closest("a")) closeDrawer(); });

  /* ---------- reveal on enter ---------- */
  if ("IntersectionObserver" in window && !RM) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) en.target.classList.add("is-in"); });
    }, { threshold: 0, rootMargin: "0px 0px -35% 0px" });
    scenes.forEach(function (s) { io.observe(s); });
  } else scenes.forEach(function (s) { s.classList.add("is-in"); });

  /* ---------- scroll-driven parallax ---------- */
  var top = document.querySelector(".top"), rail = document.querySelector(".rail");
  var railLinks = [].slice.call(document.querySelectorAll("[data-rail]"));
  var morphW = [].slice.call(document.querySelectorAll(".morph__w"));
  var routePath = document.querySelector(".route__path");
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  var ticking = false;
  function frame() {
    ticking = false;
    var vh = innerHeight, active = 0;
    top.classList.toggle("scrolled", scrollY > 40);
    scenes.forEach(function (s, i) {
      var r = s.getBoundingClientRect(), h = s.offsetHeight;
      if (r.bottom < -vh || r.top > vh * 2) return;
      var stage = s.firstElementChild;
      var pinned = getComputedStyle(stage).position === "sticky" && h > vh * 1.05;
      var p = pinned ? -r.top / (h - vh) : (vh - r.top) / (vh + h);
      var pr = clamp(p, -0.25, 1.25); p = clamp(p, 0, 1);
      s.style.setProperty("--p", p.toFixed(4));
      s.style.setProperty("--pr", pr.toFixed(4));
      if (r.top <= vh * 0.5 && r.bottom > vh * 0.5) active = i;
      if (s.id === "s1") {
        var a = clamp(p / 0.38, 0, 1), b = clamp((p - 0.3) / 0.32, 0, 1);
        s.style.setProperty("--a", a.toFixed(4)); s.style.setProperty("--b", b.toFixed(4));
        s.classList.toggle("is-read", b > 0.6);
      }
      if (s.id === "s4" && routePath) routePath.style.strokeDashoffset = (1 - clamp((p - 0.05) / 0.8, 0, 1)).toFixed(4);
      if (s.id === "s6" && morphW.length) {
        var k = Math.min(morphW.length - 1, Math.floor(clamp((p - 0.08) / 0.62, 0, 0.999) * morphW.length));
        morphW.forEach(function (w, j) { w.classList.toggle("is-on", j === k); });
      }
    });
    railLinks.forEach(function (a, j) { a.classList.toggle("is-on", j === active); });
    rail.classList.toggle("on-light", scenes[active] && scenes[active].id === "s7" && !scenes[active].classList.contains("has-art"));
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  if (RM) {
    scenes.forEach(function (s) { s.style.setProperty("--p", ".5"); s.style.setProperty("--pr", ".5"); s.style.setProperty("--a", "1"); s.style.setProperty("--b", "1"); });
    morphW.forEach(function (w) { w.classList.add("is-on"); });
  } else {
    addEventListener("scroll", onScroll, { passive: true });
    addEventListener("resize", onScroll);
  }

  /* "Begin reading" scrolls to the opened letter (end of the envelope animation) */
  document.querySelector(".hero__start").addEventListener("click", function (e) {
    var s1 = document.getElementById("s1");
    if (RM) return;
    e.preventDefault();
    scrollTo({ top: s1.offsetTop + (s1.offsetHeight - innerHeight) * 0.72, behavior: "smooth" });
  });
  /* placeholder links: keep the reader on the page */
  document.querySelectorAll('a[href="#"]').forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); }); });

  applyLang(lang);
  frame();
})();
