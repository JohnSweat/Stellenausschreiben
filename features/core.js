// >>> AGY [2026-12-18] Shared Feature Foundation (KISS/DRY/YAGNI) for Leverage Features 1-9
(function () {
  "use strict";

  const ESC_MAP = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ESC_MAP[c]);
  const escRe = s => String(s ?? "").replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const isSaved = entry => !!(entry && (entry.st === "saved" || entry.st === "applied"));
  const viennaIso = (d = new Date()) => new Intl.DateTimeFormat("sv-SE", { timeZone: "Europe/Vienna" }).format(d);
  const fmtDateDe = iso => {
    const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(iso || "");
    return m ? `${m[3]}.${m[2]}.${m[1]}` : "";
  };

  function loadJson(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw === null ? fallback : JSON.parse(raw);
    } catch {
      return fallback;
    }
  }

  function saveJson(key, val) {
    try {
      localStorage.setItem(key, JSON.stringify(val));
    } catch { /* storage unavailable */ }
  }

  let toastTimer = 0;
  function toast(msg) {
    let el = document.getElementById("jfToast");
    if (!el) {
      el = document.createElement("div");
      el.id = "jfToast";
      el.className = "jf-toast";
      el.setAttribute("role", "status");
      el.setAttribute("aria-live", "polite");
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.classList.add("is-show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("is-show"), 2600);
  }

  function fallbackCopy(text, done) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.cssText = "position:fixed;opacity:0;pointer-events:none";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); } catch { /* noop */ }
    ta.remove();
    done();
  }

  function copyText(text, okMsg) {
    const done = () => toast(okMsg || "In Zwischenablage kopiert");
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
    } else {
      fallbackCopy(text, done);
    }
  }

  function ensureDialog(id, cls, title) {
    let dlg = document.getElementById(id);
    if (!dlg) {
      dlg = document.createElement("dialog");
      dlg.id = id;
      dlg.className = `modal${cls ? ` ${cls}` : ""}`;
      dlg.innerHTML = `<div class="md-hd"><h3 id="${esc(id)}Title"></h3><button type="button" class="sw-btn">Schließen</button></div><div class="md-bd"></div>`;
      dlg.setAttribute("aria-labelledby", `${id}Title`);
      document.body.appendChild(dlg);
      dlg.querySelector(".md-hd .sw-btn").addEventListener("click", () => dlg.close());
      dlg.addEventListener("click", e => { if (e.target === dlg) dlg.close(); });
    }
    const titleEl = dlg.querySelector(".md-hd h3");
    const bodyEl = dlg.querySelector(".md-bd");
    if (title !== undefined) titleEl.textContent = String(title);
    return { dlg, titleEl, bodyEl };
  }

  const modules = [];
  const each = (fn, ...args) => { for (const m of modules) if (typeof m[fn] === "function") m[fn](...args); };
  const some = (fn, ...args) => modules.some(m => typeof m[fn] === "function" && m[fn](...args));
  const collect = (fn, ...args) => {
    const out = [];
    for (const m of modules) {
      if (typeof m[fn] === "function") {
        const res = m[fn](...args);
        if (res) out.push(...(Array.isArray(res) ? res : [res]));
      }
    }
    return out.filter(Boolean);
  };
  const first = (fn, fallback, ...args) => {
    for (const m of modules) {
      if (typeof m[fn] === "function") {
        const res = m[fn](...args);
        if (res !== null && res !== undefined) return res;
      }
    }
    return fallback;
  };

  const api = {
    ctx: null,
    esc,
    escRe,
    isSaved,
    viennaIso,
    fmtDateDe,
    loadJson,
    saveJson,
    toast,
    copyText,
    ensureDialog,
    register(mod) { if (mod) modules.push(mod); },
    init(ctx) { api.ctx = ctx; each("onInit", ctx); },
    cardBadges: (j, compact) => collect("cardBadges", j, compact),
    cardActions: j => collect("cardActions", j),
    matchQuery: (j, q) => first("matchQuery", null, j, q),
    forceShow: j => some("forceShow", j),
    extraFilter: j => modules.every(m => typeof m.extraFilter !== "function" || m.extraFilter(j)),
    activeChips: chipFn => collect("activeChips", chipFn),
    clearChip: (k, val) => some("clearChip", k, val),
    onReset: () => each("onReset"),
    hasResettable: () => some("hasResettable"),
    sortScore: j => first("sortScore", 0, j),
    onRender: L => each("onRender", L),
    onCardClick: (act, j, btn) => some("onCardClick", act, j, btn),
    onHashRead: params => each("onHashRead", params),
    onHashWrite: params => each("onHashWrite", params)
  };

  window.JOB_FEATS = api;
})();
// <<< AGY
