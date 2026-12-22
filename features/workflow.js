// >>> AGY [2026-12-18] Workflow Features: #1 Zero-Inbox Triage, #7 Last-Visit Briefing, #9 ICS & Shortlist Share
(function () {
  "use strict";
  const JF = window.JOB_FEATS;
  if (!JF) return;
  const { esc, loadJson, saveJson, toast, copyText, fmtDateDe, isSaved, viennaIso, ensureDialog } = JF;

  const VISIT_KEY = "jobs_last_visit_v1";
  let ctx = null, tr = null, trQueue = [], trIdx = 0, trOnlyOpen = false, trUndo = [], touchStart = null;
  let prevVisit = "", todayIso = "", briefDismissed = false, briefEl = null, shortlistIds = null, shareBtn = null;

  const icsEsc = s => String(s || "").replace(/\\/g, "\\\\").replace(/\r?\n/g, "\\n").replace(/([,;])/g, "\\$1");
  const icsDay = d => `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, "0")}${String(d.getDate()).padStart(2, "0")}`;
  const stOf = j => (ctx.getUserMap()[j.uk] || {}).st || "";
  const collarText = j => { const w = typeof j.wc === "number" ? j.wc : 100; return w >= 100 ? "White · Büro" : w <= 0 ? "Blue · Praxis" : `${w}% White · ${100 - w}% Blue`; };

  function fmtDeadline(j) {
    if (!j.f) return "keine Frist";
    if (j.left == null) return esc(j.f);
    if (j.left < 0) return `<span class="exp">${esc(j.f)}</span> (abgelaufen)`;
    return `${esc(j.f)} <span class="${j.left <= 3 ? "soon" : ""}">· ${j.left === 0 ? "heute" : j.left === 1 ? "morgen" : `noch ${j.left} Tage`}</span>`;
  }

  // ===== Feature #1: Zero-Inbox Triage =====
  function buildTriageQueue() {
    const base = ctx.getFiltered();
    trQueue = trOnlyOpen ? base.filter(j => !stOf(j)) : base.slice();
    trIdx = 0; trUndo = [];
  }

  function renderTriage() {
    if (!tr) return;
    const total = trQueue.length, j = trQueue[trIdx];
    tr.dlg.querySelector("#jfTrCnt").textContent = total ? `(${Math.min(trIdx + 1, total)} / ${total})` : "(0)";
    const pct = total ? Math.round((Math.min(trIdx + (j ? 1 : 0), total) / total) * 100) : 0;
    const foot = `<div class="jf-tr-foot"><button type="button" class="sw-btn" data-tr="undo"${trUndo.length ? "" : " disabled"}>↺ Rückgängig (Z)</button><label class="jf-tr-chk"><input type="checkbox" id="jfTrOpen"${trOnlyOpen ? " checked" : ""}> Nur offene</label><span>Tasten: J/K/L/O/Z · Swipe ←/→</span></div>`;
    if (!total) { tr.bodyEl.innerHTML = `<div class="empty">Keine passende Stelle für die Triage in dieser Auswahl.</div>${foot}`; return; }
    if (!j) {
      tr.bodyEl.innerHTML = `<div class="jf-tr-prog"><i style="width:100%"></i></div><div class="empty"><strong>✓ Alle ${total} Stellen durchgesehen</strong><div class="jf-tr-done"><button type="button" class="sw-btn" data-tr="close">Fertig &amp; Liste aktualisieren</button></div></div>${foot}`;
      return;
    }
    const st = stOf(j);
    const stBadge = st === "applied" ? `<span class="jf-b">✓ Beworben</span>` : st === "saved" ? `<span class="jf-b">★ Gemerkt</span>` : st === "hidden" ? `<span class="jf-b">Ausgeblendet</span>` : "";
    const summary = [j.a, j.m, j.u].filter(Boolean).join(" · ");
    tr.bodyEl.innerHTML = `<div class="jf-tr-prog"><i style="width:${pct}%"></i></div>
      <div class="jf-tr-card" id="jfTrCard">
        <div class="jf-tr-meta">${j.flags || ""}<strong>${esc(j.d)}</strong><span>· ${esc(j.c)}</span>${stBadge}</div>
        <h4 class="jf-tr-title"><a href="${esc(ctx.getUrl(j))}" target="_blank" rel="noopener">${esc(j.t)}</a></h4>
        <div class="jf-tr-meta"><span class="jf-b">${esc(collarText(j))}</span>${j.eaB || ""}${j.sal ? `<span class="sal-b">${esc(j.sal)}</span>` : ""}${JF.cardBadges(j, true).join("")}</div>
        <div class="jf-tr-facts">
          <div><span>Bewerbungsfrist</span>${fmtDeadline(j)}</div>
          <div><span>Ort</span>${esc(j.o || "k. A.")} ${j.ortB || ""}</div>
          <div><span>Gehalt</span>${esc(j.sal || "nicht angegeben")}</div>
          <div><span>Rahmen</span>${esc(summary || j.tr || "k. A.")}</div>
        </div>
      </div>
      <div class="jf-tr-actions">
        <button type="button" class="jf-tr-btn is-hide" data-tr="hide">× Ausblenden<small>J · Swipe ←</small></button>
        <button type="button" class="jf-tr-btn" data-tr="skip">→ Weiter<small>K</small></button>
        <button type="button" class="jf-tr-btn is-save" data-tr="save">★ Merken<small>L · Swipe →</small></button>
        <button type="button" class="jf-tr-btn" data-tr="open">↗ Öffnen<small>O</small></button>
      </div>${foot}`;
  }

  function triageAct(act) {
    if (act === "close") { tr.dlg.close(); return; }
    if (act === "undo") {
      const last = trUndo.pop();
      if (!last) return;
      if (last.changed) {
        const restore = last.prev || stOf(last.job);
        if (restore) ctx.setJobState(last.job, restore);
      }
      trIdx = last.idx; renderTriage(); return;
    }
    const j = trQueue[trIdx];
    if (!j) return;
    if (act === "open") { window.open(ctx.getUrl(j), "_blank", "noopener"); return; }
    const target = act === "hide" ? "hidden" : act === "save" ? "saved" : "";
    const prev = target ? stOf(j) : null;
    const changed = Boolean(target && prev !== target);
    if (changed) ctx.setJobState(j, target);
    trUndo.push({ idx: trIdx, job: j, prev, changed });
    trIdx++; renderTriage();
  }

  function openTriage() {
    if (!tr) {
      tr = ensureDialog("jfTriageDlg", "jf-triage-dlg", '⚡ Triage <small id="jfTrCnt"></small>');
      const { dlg } = tr;
      dlg.addEventListener("click", e => {
        const btn = e.target.closest("button[data-tr]");
        if (btn) triageAct(btn.dataset.tr);
      });
      dlg.addEventListener("change", e => {
        if (e.target.id === "jfTrOpen") { trOnlyOpen = e.target.checked; buildTriageQueue(); renderTriage(); e.target.blur(); }
      });
      dlg.addEventListener("keydown", e => {
        if (e.metaKey || e.ctrlKey || e.altKey) return;
        const t = e.target;
        if (t && (t.tagName === "TEXTAREA" || t.tagName === "SELECT" || (t.tagName === "INPUT" && t.type !== "checkbox"))) return;
        const act = { j: "hide", k: "skip", l: "save", o: "open", z: "undo" }[e.key.toLowerCase()];
        if (act) { e.preventDefault(); triageAct(act); }
      });
      dlg.addEventListener("touchstart", e => {
        if (e.touches.length === 1 && e.target.closest("#jfTrCard")) touchStart = { x: e.touches[0].clientX, y: e.touches[0].clientY };
      }, { passive: true });
      dlg.addEventListener("touchend", e => {
        if (!touchStart || !e.changedTouches.length) return;
        const dx = e.changedTouches[0].clientX - touchStart.x, dy = e.changedTouches[0].clientY - touchStart.y;
        touchStart = null;
        if (Math.abs(dx) >= 60 && Math.abs(dx) > Math.abs(dy) * 1.2) triageAct(dx < 0 ? "hide" : "save");
      }, { passive: true });
      dlg.addEventListener("close", () => ctx.render());
    }
    buildTriageQueue(); renderTriage(); tr.dlg.showModal();
  }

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
    const ids = [...new Set(ctx.getJobs().filter(j => isSaved(u[j.uk])).map(j => String(j.id || j.uk)))];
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
      injectBtn("btnTriage", "tool-pill", "Zero-Inbox Triage-Modus (J/K/L/O/Z oder Wischen)", "⚡ Triage", "btnChart", ".stage-tools", openTriage);
      shareBtn = injectBtn("btnShareShortlist", "u-btn", "Merkliste als Shortlist-Link teilen", "🔗 <span>Shortlist teilen</span>", "btnSaved", ".top-utils", shareShortlist);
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
    forceShow(j) { return !!shortlistIds && (shortlistIds.has(String(j.id)) || shortlistIds.has(j.uk)); },
    extraFilter(j) { return !shortlistIds || shortlistIds.has(String(j.id)) || shortlistIds.has(j.uk); },
    activeChips(chipFn) { return shortlistIds && shortlistIds.size ? chipFn(`Geteilte Shortlist (${shortlistIds.size})`, "shortlist") : ""; },
    clearChip(k) { if (k === "shortlist") { shortlistIds = null; return true; } return false; },
    onReset() { shortlistIds = null; },
    hasResettable() { return !!(shortlistIds && shortlistIds.size); }
  });
})();
// <<< AGY
