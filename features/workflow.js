// >>> AGY [2026-12-18] Workflow Features: #7 Last-Visit Briefing, #9 ICS & Shortlist Share
(function () {
  "use strict";
  const JF = window.JOB_FEATS;
  if (!JF) return;
  const { esc, loadJson, saveJson, toast, copyText, fmtDateDe, isSaved, viennaIso } = JF;

  const VISIT_KEY = "jobs_last_visit_v1";
  let ctx = null;
  let prevVisit = "", todayIso = "", briefDismissed = false, briefEl = null, shortlistIds = null, shareBtn = null;

  const icsEsc = s => String(s || "").replace(/\\/g, "\\\\").replace(/\r?\n/g, "\\n").replace(/([,;])/g, "\\$1");
  const icsDay = d => `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, "0")}${String(d.getDate()).padStart(2, "0")}`;

  // ===== Feature #7: Since-Last-Visit Briefing =====
  function applyBriefFilter(kind) {
    ctx.resetFilters();
    const S = ctx.getState();
    S.tr = kind === "new" ? "Neu" : "Alle";
    S.st = kind === "new" ? "" : "sb";
    S.fr = kind === "urgent" ? "7" : "";
    ctx.render();
  }

  function renderBriefing() {
    if (!briefEl || !ctx) return;
    if (briefDismissed) { briefEl.hidden = true; return; }
    const jobs = ctx.getJobs(), u = ctx.getUserMap();
    const live = new Set(ctx.getAllJobs().map(j => j.uk));
    const newSince = prevVisit ? (prevVisit < todayIso ? jobs.filter(j => j.os !== "aus" && j.fs && j.fs >= prevVisit).length : jobs.filter(j => j.os !== "aus" && ctx.isFreshNew(j)).length) : 0;
    const urgentSaved = jobs.filter(j => isSaved(u[j.uk]) && j.left !== null && j.left >= 0 && j.left <= 2).length;
    const goneSaved = Object.entries(u).filter(([k, v]) => isSaved(v) && !live.has(k)).length;
    const btns = [];
    if (newSince > 0) {
      const since = fmtDateDe(prevVisit).slice(0, 6);
      btns.push(`<button type="button" class="jf-brief-btn" data-bf="new">✨ ${newSince} neue ${newSince === 1 ? "Stelle" : "Stellen"}${since ? ` seit ${esc(since)}` : ""}</button>`);
    }
    if (urgentSaved > 0) btns.push(`<button type="button" class="jf-brief-btn is-hot" data-bf="urgent">⏰ ${urgentSaved} gemerkte ${urgentSaved === 1 ? "Frist" : "Fristen"} ≤ 48h</button>`);
    if (goneSaved > 0) btns.push(`<button type="button" class="jf-brief-btn" data-bf="gone">⚠ ${goneSaved} gemerkte ${goneSaved === 1 ? "Stelle" : "Stellen"} weggefallen</button>`);
    briefEl.hidden = !btns.length;
    if (btns.length) briefEl.innerHTML = `<span class="jf-brief-lbl">Briefing</span>${btns.join("")}<button type="button" class="jf-brief-x" data-bf="close" aria-label="Briefing ausblenden" title="Ausblenden">×</button>`;
  }

  // ===== Feature #9: .ics Export & Shortlist Share =====
  function downloadIcs(j) {
    const start = j.fd, end = new Date(start.getFullYear(), start.getMonth(), start.getDate() + 1);
    const stamp = new Date().toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z";
    const jobUrl = ctx.getUrl(j), uid = String(j.id || j.uk || Date.now()).replace(/[^a-zA-Z0-9._-]/g, "_") + "@stellen";
    const ics = [
      "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Stellenausschreiben//DE", "CALSCALE:GREGORIAN",
      "BEGIN:VEVENT", `UID:${uid}`, `DTSTAMP:${stamp}`, `DTSTART;VALUE=DATE:${icsDay(start)}`, `DTEND;VALUE=DATE:${icsDay(end)}`,
      `SUMMARY:Bewerbungsfrist: ${icsEsc(j.t)}`, `DESCRIPTION:${icsEsc([j.d, j.o, j.sal, jobUrl].filter(Boolean).join(" | "))}`, `URL:${jobUrl}`,
      "BEGIN:VALARM", "TRIGGER:-P3D", "ACTION:DISPLAY", `DESCRIPTION:Bewerbungsfrist in 3 Tagen: ${icsEsc(j.t)}`, "END:VALARM",
      "END:VEVENT", "END:VCALENDAR"
    ].join("\r\n") + "\r\n";
    const slug = String(j.t || "frist").toLowerCase().replace(/[^a-z0-9äöüß]+/g, "-").replace(/^-|-$/g, "").slice(0, 40) || "frist";
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([ics], { type: "text/calendar;charset=utf-8" }));
    a.download = `frist-${slug}.ics`; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    toast("Kalendertermin (.ics) geladen");
  }

  function shareShortlist() {
    const u = ctx.getUserMap();
    const ids = [...new Set(ctx.getJobs().filter(j => isSaved(u[j.uk])).map(j => j.uk))];
    if (!ids.length) { toast("Erst mindestens 1 Stelle merken"); return; }
    const base = location.origin && location.origin !== "null" ? location.origin + location.pathname : location.href.split("#")[0];
    copyText(`${base}#shortlist=${ids.map(encodeURIComponent).join(",")}`, `Shortlist-Link (${ids.length} ${ids.length === 1 ? "Stelle" : "Stellen"}) kopiert`);
  }

  function updateShareBtn() {
    if (!shareBtn || !ctx) return;
    shareBtn.style.opacity = Object.values(ctx.getUserMap()).some(isSaved) ? "" : ".65";
  }

  function injectBtn(id, cls, title, html, anchorId, parentSel, onClick) {
    const parent = document.querySelector(parentSel);
    if (!parent || document.getElementById(id)) return document.getElementById(id);
    const b = document.createElement("button");
    b.type = "button"; b.id = id; b.className = cls; b.title = title; b.innerHTML = html;
    b.addEventListener("click", onClick);
    const anchor = document.getElementById(anchorId);
    if (anchor && anchor.parentNode === parent) anchor.insertAdjacentElement("afterend", b);
    else parent.appendChild(b);
    return b;
  }

  JF.register({
    onInit(c) {
      ctx = c; todayIso = viennaIso();
      const prev = loadJson(VISIT_KEY, null);
      prevVisit = prev && typeof prev.date === "string" ? prev.date : "";
      saveJson(VISIT_KEY, { date: todayIso, ts: Date.now() });
      shareBtn = injectBtn("btnShareShortlist", "u-btn", "Merkliste als Shortlist-Link teilen", "🔗 <span>Shortlist teilen</span>", "btnSaved", ".top-utils", shareShortlist);
      if (shareBtn) shareBtn.setAttribute("aria-label", "Merkliste als Shortlist-Link teilen");
      const radar = document.getElementById("radar");
      if (radar && !document.getElementById("jfBrief")) {
        briefEl = document.createElement("div");
        briefEl.className = "jf-brief"; briefEl.id = "jfBrief"; briefEl.hidden = true;
        briefEl.setAttribute("role", "region"); briefEl.setAttribute("aria-label", "Briefing seit letztem Besuch");
        briefEl.addEventListener("click", e => {
          const b = e.target.closest("button[data-bf]");
          if (!b) return;
          if (b.dataset.bf === "close") { briefDismissed = true; briefEl.hidden = true; }
          else applyBriefFilter(b.dataset.bf);
        });
        radar.parentNode.insertBefore(briefEl, radar);
      }
      renderBriefing(); updateShareBtn();
    },
    onRender() { renderBriefing(); updateShareBtn(); },
    cardActions(j) {
      return j.f && j.fd ? `<button type="button" class="cb" data-act="jf-ics" title="Bewerbungsfrist inkl. Erinnerung (3 Tage vorher) als Kalendertermin (.ics) laden">📅 Frist</button>` : "";
    },
    onCardClick(act, j) { if (act !== "jf-ics" || !j || !j.fd) return false; downloadIcs(j); return true; },
    onHashRead(params) {
      const raw = (params.get("shortlist") || "").trim();
      shortlistIds = raw ? new Set(raw.split(",").map(s => s.trim()).filter(Boolean)) : null;
    },
    onHashWrite(params) { if (shortlistIds && shortlistIds.size) params.set("shortlist", [...shortlistIds].join(",")); },
    forceShow(j) { return !!shortlistIds && ctx.inShortlist(j, shortlistIds); },
    extraFilter(j) { return !shortlistIds || ctx.inShortlist(j, shortlistIds); },
    activeChips(chipFn) { return shortlistIds && shortlistIds.size ? chipFn(`Geteilte Shortlist (${shortlistIds.size})`, "shortlist") : ""; },
    clearChip(k) { if (k === "shortlist") { shortlistIds = null; return true; } return false; },
    onReset() { shortlistIds = null; },
    hasResettable() { return !!(shortlistIds && shortlistIds.size); }
  });
})();
// <<< AGY
