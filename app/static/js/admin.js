/* Eliant Admin · vanilla JS (no libraries) */
(function () {
  "use strict";
  var d = document;
  function $(s, r) { return (r || d).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); }

  /* ---------- repeating rows (price options, offer items) ---------- */
  d.addEventListener("click", function (e) {
    var add = e.target.closest("[data-add]");
    if (add) {
      var tpl = $(add.dataset.add), target = $(add.dataset.target);
      target.appendChild(tpl.content.cloneNode(true));
      var first = target.lastElementChild && target.lastElementChild.querySelector("input,select");
      if (first) first.focus();
      markDirty(add.closest("form"));
      return;
    }
    var rm = e.target.closest(".rm");
    if (rm) {
      var row = rm.closest(".row-line"), holder = row.parentElement;
      if (holder.children.length > 1) row.remove();
      else $$("input,select", row).forEach(function (i) { i.value = ""; });
      markDirty(holder.closest("form"));
    }
  });

  /* offer rows: picking a menu item fills the name */
  d.addEventListener("change", function (e) {
    if (!e.target.matches("select[name=oi_item]")) return;
    var row = e.target.closest(".row-line"), nameInput = row.querySelector("[name=oi_name]");
    var opt = e.target.options[e.target.selectedIndex];
    if (e.target.value && nameInput && !nameInput.value) nameInput.value = opt.dataset.name || "";
  });

  /* ---------- price list: live filter (hides empty categories too) ---------- */
  var pf = $("#price-filter");
  if (pf) pf.addEventListener("input", function () {
    var q = pf.value.trim().toLowerCase();
    $$("tr[data-name]").forEach(function (r) { r.hidden = !!q && r.dataset.name.indexOf(q) === -1; });
    $$("[data-cat]").forEach(function (c) { c.hidden = !$$("tr[data-name]", c).some(function (r) { return !r.hidden; }); });
  });

  /* ---------- unsaved-changes guard ---------- */
  var dirtyForms = [];
  function markDirty(form) {
    if (!form || !form.hasAttribute("data-dirty-guard") || dirtyForms.indexOf(form) > -1) return;
    dirtyForms.push(form);
    var note = $("#dirty-note"); if (note) note.hidden = false;
  }
  $$("form[data-dirty-guard]").forEach(function (form) {
    form.addEventListener("input", function (e) {
      markDirty(form);
      var t = e.target;
      if (form.id === "price-form" && t.matches("input:not([type=checkbox])")) t.classList.toggle("changed", t.value !== t.defaultValue);
    });
    form.addEventListener("change", function () { markDirty(form); });
    form.addEventListener("submit", function () { dirtyForms = []; });
  });
  window.addEventListener("beforeunload", function (e) {
    if (dirtyForms.length) { e.preventDefault(); e.returnValue = ""; }
  });

  /* ---------- confirm dialog for destructive actions ---------- */
  var modal = $("#confirm-modal");
  d.addEventListener("submit", function (e) {
    var form = e.target;
    if (!form.hasAttribute("data-confirm") || form.dataset.confirmed) return;
    e.preventDefault();
    var msg = form.getAttribute("data-confirm");
    if (!modal || typeof modal.showModal !== "function") {
      if (window.confirm(msg)) { form.dataset.confirmed = "1"; form.submit(); }
      return;
    }
    $("#confirm-text").textContent = msg;
    modal.returnValue = "";
    modal.showModal();
    $("#confirm-ok").focus();
    modal.addEventListener("close", function onClose() {
      modal.removeEventListener("close", onClose);
      if (modal.returnValue === "ok") { form.dataset.confirmed = "1"; form.submit(); }
    });
  }, true);
  if (modal) modal.addEventListener("click", function (e) { if (e.target === modal) modal.close("cancel"); });

  /* ---------- sidebar (mobile) ---------- */
  var btn = $("#menu-btn"), side = $("#side"), scrim = $("#scrim");
  function setSide(open) {
    if (!side) return;
    side.classList.toggle("open", open); scrim.classList.toggle("show", open);
    if (btn) btn.setAttribute("aria-expanded", open);
  }
  if (btn) btn.addEventListener("click", function () { setSide(!side.classList.contains("open")); });
  if (scrim) scrim.addEventListener("click", function () { setSide(false); });

  /* ---------- dropdowns: close on outside click / Escape ---------- */
  d.addEventListener("click", function (e) {
    $$("details.dd[open]").forEach(function (dd) { if (!dd.contains(e.target)) dd.removeAttribute("open"); });
  });

  /* ---------- keyboard: "/" focuses search, Esc closes things ---------- */
  d.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { setSide(false); $$("details.dd[open]").forEach(function (dd) { dd.removeAttribute("open"); }); }
    if (e.key !== "/" || e.ctrlKey || e.metaKey) return;
    var tag = (d.activeElement && d.activeElement.tagName) || "";
    if (/INPUT|TEXTAREA|SELECT/.test(tag)) return;
    var s = $("#price-filter") || $(".toolbar input[name=q]") || $("#global-search");
    if (s) { e.preventDefault(); s.focus(); s.select(); }
  });

  /* ---------- toasts ---------- */
  function dismiss(t) { t.classList.add("out"); setTimeout(function () { t.remove(); }, 320); }
  d.addEventListener("click", function (e) { var x = e.target.closest(".t-x"); if (x) dismiss(x.closest(".toast")); });
  $$(".toast").forEach(function (t, i) { setTimeout(function () { if (t.isConnected) dismiss(t); }, 5000 + i * 700); });

  /* ---------- password: show/hide + strength ---------- */
  $$(".pw-eye").forEach(function (b) {
    b.addEventListener("click", function () {
      var inp = b.parentElement.querySelector("input");
      var show = inp.type === "password";
      inp.type = show ? "text" : "password";
      b.setAttribute("aria-label", show ? "Hide password" : "Show password");
      b.style.color = show ? "var(--text)" : "";
    });
  });
  var pw = $("[data-strength]");
  if (pw) pw.addEventListener("input", function () {
    var v = pw.value, s = 0;
    if (v.length >= 8) s++; if (v.length >= 12) s++;
    if (/[A-Z]/.test(v) && /[a-z]/.test(v)) s++; if (/\d/.test(v)) s++; if (/[^A-Za-z0-9]/.test(v)) s++;
    var bar = $(".meter i"), hint = $("#pw-hint");
    var lvl = v.length < 8 ? 0 : Math.min(s, 4);
    var names = ["Too short", "Weak", "Okay", "Good", "Strong"], colors = ["#dc2626", "#ea580c", "#d97706", "#65a30d", "#16a34a"];
    bar.style.width = (v ? Math.max(lvl, .4) * 25 : 0) + "%";
    bar.style.background = colors[lvl];
    hint.textContent = v ? names[lvl] + (v.length < 8 ? ": use at least 8 characters." : "") : "Minimum 8 characters.";
  });

  /* ---------- image uploader: click / drop, live preview, size hint ---------- */
  $$("[data-uploader]").forEach(function (box) {
    var input = box.querySelector("input[type=file]"), prev = box.querySelector(".up-prev"),
        warn = box.querySelector(".up-warn"), minW = +box.dataset.minW, minH = +box.dataset.minH;
    function pick() { input.click(); }
    box.querySelector(".up-pick").addEventListener("click", pick);
    prev.addEventListener("click", pick);
    prev.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
    ["dragenter", "dragover"].forEach(function (ev) { prev.addEventListener(ev, function (e) { e.preventDefault(); prev.classList.add("drag"); }); });
    ["dragleave", "drop"].forEach(function (ev) { prev.addEventListener(ev, function (e) { e.preventDefault(); prev.classList.remove("drag"); }); });
    prev.addEventListener("drop", function (e) { if (e.dataTransfer.files.length) { input.files = e.dataTransfer.files; show(); markDirty(box.closest("form")); } });
    input.addEventListener("change", show);
    function show() {
      var f = input.files[0];
      if (!f) return;
      var im = new Image();
      im.onload = function () {
        prev.innerHTML = ""; prev.appendChild(im);
        warn.hidden = !(im.naturalWidth < minW || im.naturalHeight < minH);
        warn.textContent = warn.hidden ? "" : "This image is " + im.naturalWidth + "×" + im.naturalHeight + " px, smaller than " + minW + "×" + minH + ". It may look soft.";
      };
      im.onerror = function () { warn.hidden = false; warn.textContent = "That file doesn't look like an image."; };
      im.src = URL.createObjectURL(f);
    }
  });

  /* ---------- emoji icon pack for category icons ---------- */
  var PACK = [
    ["Meals", "🍔 🍟 🍕 🌭 🥪 🌮 🌯 🥙 🧆 🍗 🍖 🥩 🥓 🍳 🥞 🧇"],
    ["Rice & noodles", "🍛 🍚 🍜 🍝 🍲 🥘 🍱 🍣 🍤 🥟 🍙 🍘 🍢 🥡 🦐 🦀"],
    ["Snacks & bakery", "🥗 🥐 🥖 🍞 🥯 🧀 🥚 🥨 🍿 🧂 🥫 🫓"],
    ["Drinks", "☕ 🍵 🧃 🥤 🧋 🍹 🍸 🥛 🧉 🍺 🥂 🍾"],
    ["Desserts", "🍦 🍨 🍧 🍰 🎂 🧁 🍩 🍪 🍫 🍬 🍭 🍮 🥧"],
    ["Fruit & veg", "🍎 🍉 🍓 🍍 🥭 🍌 🍇 🥥 🥑 🥕 🌽 🌶️ 🥦 🍄 🥔 🍋"],
    ["Other", "🍽️ 🔥 ⭐ 🎉 🆕 💯 ❤️ 👨‍🍳 🌿 🐔 🐟 🥬"]
  ];
  var emojiInputs = $$("input[data-emoji]");
  if (emojiInputs.length) {
    var pop = d.createElement("div"), cur = null;
    pop.className = "emoji-pop"; pop.hidden = true;
    pop.setAttribute("role", "dialog"); pop.setAttribute("aria-label", "Choose an icon");
    PACK.forEach(function (g) {
      var h = d.createElement("p"); h.className = "ep-h"; h.textContent = g[0]; pop.appendChild(h);
      var grid = d.createElement("div"); grid.className = "ep-grid";
      g[1].split(" ").forEach(function (e) {
        var b = d.createElement("button"); b.type = "button"; b.textContent = e; b.title = e; grid.appendChild(b);
      });
      pop.appendChild(grid);
    });
    d.body.appendChild(pop);
    function place() {
      var r = cur.getBoundingClientRect(), w = pop.offsetWidth, h = pop.offsetHeight;
      var left = Math.max(8, Math.min(r.left, innerWidth - w - 8));
      var top = r.bottom + 6 + h > innerHeight && r.top - h - 6 > 0 ? r.top - h - 6 : r.bottom + 6;
      pop.style.left = left + "px"; pop.style.top = top + "px";
    }
    function openPop(inp) {
      cur = inp; pop.hidden = false; place();
      $$("button", pop).forEach(function (b) { b.classList.toggle("on", b.textContent === inp.value); });
    }
    function closePop() { pop.hidden = true; cur = null; }
    emojiInputs.forEach(function (inp) {
      inp.addEventListener("focus", function () { openPop(inp); });
      inp.addEventListener("click", function () { openPop(inp); });
    });
    pop.addEventListener("mousedown", function (e) { e.preventDefault(); }); /* keep focus on the input */
    pop.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b || !cur) return;
      cur.value = b.textContent;
      cur.dispatchEvent(new Event("input", { bubbles: true }));
      var c = cur; c.classList.add("picked"); setTimeout(function () { c.classList.toggle("picked", false); }, 400);
      closePop();
    });
    d.addEventListener("click", function (e) { if (cur && e.target !== cur && !pop.contains(e.target)) closePop(); });
    d.addEventListener("keydown", function (e) { if (e.key === "Escape" && cur) closePop(); });
    window.addEventListener("resize", function () { if (cur) place(); });
    window.addEventListener("scroll", function () { if (cur) place(); }, true);
  }

  /* ---------- new bookings: check every 15s and alert without a manual refresh ---------- */
  var main = $("main[data-poll]");
  if (!main || !window.fetch) return;
  var last = parseInt(main.dataset.lastBooking, 10) || 0;
  var badge = $("#nav-pending"), box = $(".toasts");

  function beep() {
    try {
      var ctx = new (window.AudioContext || window.webkitAudioContext)();
      var o = ctx.createOscillator(), g = ctx.createGain();
      o.connect(g); g.connect(ctx.destination);
      o.frequency.value = 880; g.gain.value = 0.15;
      o.start(); o.stop(ctx.currentTime + 0.25);
    } catch (e) {}
  }
  function toast(b) {
    var a = d.createElement("a");
    a.className = "toast info";
    a.href = main.dataset.bookingsUrl + "?status=pending";
    var ic = d.createElement("span"); ic.className = "t-ic"; ic.textContent = "!";
    var msg = d.createElement("span"); msg.className = "t-msg";
    msg.textContent = "New " + (b.kind === "catering" ? "catering request" : "table booking") + " #" + b.id + " from " + b.name + " · " + b.guests + " guests · " + b.date;
    a.appendChild(ic); a.appendChild(msg);
    box.appendChild(a);
  }
  function check() {
    if (d.hidden) return;
    fetch(main.dataset.poll + "?since=" + last, { credentials: "same-origin", headers: { Accept: "application/json" } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (data) {
        if (!data) return;
        if (badge) { badge.textContent = data.pending; badge.hidden = !data.pending; }
        if (!data.new.length) return;
        last = data.last;
        data.new.forEach(toast);
        beep();
        d.title = "(" + data.new.length + ") New booking · " + d.title.replace(/^\(\d+\) New booking · /, "");
        if ((main.dataset.page === "admin.dashboard" || main.dataset.page === "admin.bookings") && !dirtyForms.length) {
          setTimeout(function () { location.reload(); }, 4000);
        }
      })
      .catch(function () {});
  }
  setInterval(check, 15000);
  d.addEventListener("visibilitychange", function () { if (!d.hidden) check(); });
})();
