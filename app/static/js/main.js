/* Eliant Food Court · tiny vanilla JS (no libraries) */
(function () {
  "use strict";
  var d = document, $ = function (s, r) { return (r || d).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); };
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* header turns solid on scroll + back-to-top */
  var nav = $("#nav"), top = $("#to-top"), bar = $("#progress");
  function onScroll() {
    var y = window.scrollY || 0, max = d.documentElement.scrollHeight - innerHeight;
    nav.classList.toggle("solid", y > 24);
    if (top) top.classList.toggle("show", y > 700);
    if (bar) bar.style.transform = "scaleX(" + (max > 0 ? Math.min(y / max, 1) : 0) + ")";
  }
  onScroll(); window.addEventListener("scroll", onScroll, { passive: true });
  if (top) top.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: "smooth" }); });

  /* mobile drawer */
  var burger = $("#burger"), drawer = $("#drawer");
  function setMenu(open) {
    d.body.classList.toggle("menu-open", open);
    burger.setAttribute("aria-expanded", open);
    drawer.setAttribute("aria-hidden", !open);
  }
  if (burger) {
    burger.addEventListener("click", function () { setMenu(!d.body.classList.contains("menu-open")); });
    $$("a", drawer).forEach(function (a) { a.addEventListener("click", function () { setMenu(false); }); });
    d.addEventListener("keydown", function (e) { if (e.key === "Escape") setMenu(false); });
  }

  /* reveal on scroll */
  var io = "IntersectionObserver" in window && new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
  }, { threshold: .12, rootMargin: "0px 0px -40px 0px" });
  $$(".reveal").forEach(function (el) { io ? io.observe(el) : el.classList.add("in"); });

  /* lazy images: fade in when loaded */
  $$("img[loading=lazy]").forEach(function (img) {
    if (img.complete) img.classList.add("loaded");
    else img.addEventListener("load", function () { img.classList.add("loaded"); }, { once: true });
  });

  /* animated counters */
  var cio = "IntersectionObserver" in window && new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      cio.unobserve(e.target);
      var el = e.target, end = +el.dataset.count || 0, suf = el.dataset.suffix || "", t0 = null;
      if (reduce || end === 0) { el.textContent = end + suf; return; }
      (function step(t) {
        t0 = t0 || t;
        var p = Math.min((t - t0) / 1400, 1), v = Math.round(end * (1 - Math.pow(1 - p, 3)));
        el.textContent = v + suf;
        if (p < 1) requestAnimationFrame(step);
      })(performance.now());
    });
  }, { threshold: .5 });
  $$("[data-count]").forEach(function (el) { cio ? cio.observe(el) : (el.textContent = el.dataset.count + (el.dataset.suffix || "")); });

  /* offer countdown to midnight, Sri Lanka time (UTC+5:30) */
  var timers = $$("[data-countdown]"), parts = $$("[data-cd]");
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function tick() {
    var now = Date.now(), off = 5.5 * 3600e3, dayMs = 86400e3;
    var left = dayMs - ((now + off) % dayMs);
    var v = { h: Math.floor(left / 3600e3), m: Math.floor(left % 3600e3 / 60e3), s: Math.floor(left % 60e3 / 1e3) };
    var txt = pad(v.h) + ":" + pad(v.m) + ":" + pad(v.s);
    timers.forEach(function (t) { t.textContent = txt; });
    parts.forEach(function (p) { p.textContent = pad(v[p.dataset.cd]); });
  }
  if (timers.length || parts.length) { tick(); setInterval(tick, 1000); }

  /* hero parallax (pointer devices only) */
  var floats = $$(".hero-art .ha");
  if (floats.length && !reduce && window.matchMedia("(pointer:fine)").matches) {
    var hero = $(".hero"), raf = 0;
    hero.addEventListener("mousemove", function (e) {
      var x = e.clientX / innerWidth - .5, y = e.clientY / innerHeight - .5;
      if (raf) return;
      raf = requestAnimationFrame(function () {
        floats.forEach(function (f) { var k = +f.dataset.depth || 20; f.style.transform = "translate(" + x * k + "px," + y * k + "px)"; });
        raf = 0;
      });
    });
  }

  /* menu page: search + category tabs with scroll-spy */
  var search = $("#menu-search");
  if (search) {
    var cats = $$(".menu-cat"), tabs = $$("[data-tab]"), empty = $("#no-results");
    search.addEventListener("input", function () {
      var q = search.value.trim().toLowerCase(), shown = 0;
      cats.forEach(function (c) {
        var vis = 0;
        $$(".dish", c).forEach(function (r) {
          var ok = !q || r.dataset.name.indexOf(q) > -1;
          r.hidden = !ok; if (ok) { vis++; r.classList.add("in"); }
        });
        c.hidden = vis === 0; shown += vis;
      });
      empty.hidden = shown !== 0;
    });
    var spy = "IntersectionObserver" in window && new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        tabs.forEach(function (t) {
          var on = t.dataset.tab === e.target.id;
          t.classList.toggle("on", on);
          if (on) { var bar = t.parentNode; bar.scrollTo({ left: t.offsetLeft - bar.clientWidth / 2 + t.clientWidth / 2, behavior: "smooth" }); }
        });
      });
    }, { rootMargin: "-35% 0px -60% 0px" });
    cats.forEach(function (c) { spy && spy.observe(c); });
  }

  /* toasts auto-hide */
  $$(".toast").forEach(function (t, i) {
    setTimeout(function () { t.classList.add("out"); setTimeout(function () { t.remove(); }, 450); }, 5200 + i * 600);
  });
})();
