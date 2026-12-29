// >>> AGY [2026-12-18] Feature #8: Privater 100-%-Browser-Skill-Matcher & Skill-Gap-Radar
(function () {
  "use strict";
  const JF = window.JOB_FEATS;
  if (!JF) return;
  const { esc, escRe, loadJson, saveJson, toast } = JF;

  const STORE_KEY = "jobs_skills_v1";
  const SKILLS = [
    ["pm", "Projektmanagement", /projekt(?:manage|leit|steuer|koord)|project\s*manage|\bpmo\b|\bpmp\b|\bipma\b|prince2/i],
    ["proc", "Prozessmanagement", /prozess(?:manage|optim|design|model|automat)|\bbpmn\b|\blean\b|six\s*sigma|process\s*(?:manage|improv)/i],
    ["ctrl", "Controlling", /controlling|controller|budget(?:ier|plan)|forecast|\bkpi\b|reporting|kennzahlen|deckungsbeitrag/i],
    ["aml", "Compliance / AML", /compliance|\baml\b|\bkyc\b|geldwäsch|anti[- ]?money|sanktion|aufsichtsrecht|\bfma\b|\bbafin\b/i],
    ["risk", "Risikomanagement", /risiko(?:manage|analys|controll)|risk\s*(?:manage|analys|officer)|\biks\b|interne(?:s|n)?\s*kontroll|\baudit\b|revision/i],
    ["dsgvo", "Datenschutz / DSGVO", /datenschutz|\bdsgvo\b|\bgdpr\b|privacy|data\s*protection|informationssicherheit/i],
    ["procure", "Vergabe / Einkauf", /vergabe|beschaffung|einkauf|procurement|\bbverg\b|ausschreibung|supply\s*chain|lieferanten/i],
    ["pr", "Kommunikation / PR", /kommunikation|öffentlichkeitsarbeit|\bpr\b|presse|corporate\s*comm|redaktion|social\s*media|marketing|kampagne/i],
    ["excel", "Excel / BI", /\bexcel\b|power\s*bi|\btableau\b|\bqlik\b|business\s*intelligence|\bvba\b|pivot|\bdax\b/i],
    ["sql", "SQL / Daten", /\bsql\b|postgres|oracle\s*db|\bmysql\b|datenbank|data\s*(?:analy|scien|engineer|warehous)|\betl\b|\bdbt\b/i],
    ["python", "Python", /\bpython\b|\bpandas\b|\bnumpy\b|jupyter|scikit|pytorch|fastapi|django/i],
    ["sap", "SAP", /\bsap\b|s\/4hana|s4hana|\babap\b|\bfiori\b|\bsap[- ]?(?:fi|co|mm|sd|hr|hcm|bw|erp)\b/i],
    ["cloud", "Cloud / Azure / AWS", /\bcloud\b|\bazure\b|\baws\b|google\s*cloud|\bgcp\b|kubernetes|\bk8s\b|\bdocker\b|terraform|devops/i],
    ["sec", "Cybersecurity / NIS2", /cyber|security|it[- ]?sicherheit|\bnis2?\b|\biso\s*27001\b|\bsoc\b|pentest|\biam\b|zero\s*trust/i],
    ["ai", "AI / Automation", /\b(?:ki|ai)\b|künstliche\s*intelligenz|artificial\s*intelligence|machine\s*learning|\bllm\b|gen\s*ai|\brpa\b|power\s*automate|automatisier/i],
    ["itadm", "IT-Support / Admin", /it[- ]?(?:support|admin|betrieb|service)|systemadmin|helpdesk|servicedesk|active\s*directory|windows\s*server|\blinux\b|netzwerk|m365/i],
    ["dev", "Software / Dev", /software(?:entwickl|engineer|architekt)|\bdevelop(?:er|ment)\b|full[- ]?stack|backend|frontend|\bjava\b|typescript|javascript|\.net|c#|react|angular|\bgit\b/i],
    ["agile", "Jira / Agile", /\bjira\b|confluence|\bscrum\b|kanban|agil(?:e|es|er|en)?|product\s*owner|\bsafe\b/i],
    ["en", "Englisch", /englisch|\benglish\b/i],
    ["law", "Recht / Jur.", /jurist|rechtswissenschaft|rechtsabteilung|\blegal\b|vertragsrecht|arbeitsrecht|eu[- ]?recht|verwaltungsrecht|gesetz|bescheid/i],
    ["fin", "Buchhaltung / Finanzen", /buchhalt|bilanz|finanz(?:wesen|abteilung|buch)|rechnungswesen|accounting|\bifrs\b|\bugb\b|steuer|lohnverrechnung|treasury/i],
    ["cs", "Kundenservice", /kunden(?:service|betreuung|beratung|support)|customer\s*(?:service|care|support|success)|beschwerde|callcenter|front\s*office/i]
  ];
  const SKILL_MAP = new Map(SKILLS.map(s => [s[0], s]));
  const makeCustomRe = s => (s.length <= 3 && /^[a-z0-9]+$/i.test(s) ? new RegExp(`\\b${escRe(s)}\\b`, "i") : new RegExp(escRe(s), "i"));

  const saved = loadJson(STORE_KEY, null) || {};
  const state = {
    selected: Array.isArray(saved.selected) ? [...new Set(saved.selected.filter(id => SKILL_MAP.has(id)))] : [],
    custom: Array.isArray(saved.custom) ? [...new Set(saved.custom.map(s => String(s).trim()).filter(Boolean))] : [],
    open: !!saved.open,
    onlyMatch: !!saved.onlyMatch
  };

  let ctx = null, secEl = null, lastPool = [], activeRules = [], scoreCache = new WeakMap();
  const jobText = j => `${j.hay || ""} ${j.t || ""} ${j.d || ""} ${j.unit || ""}`;

  function rebuildRules() {
    scoreCache = new WeakMap();
    activeRules = [
      ...state.selected.map(id => { const s = SKILL_MAP.get(id); return [s[1], s[2]]; }),
      ...state.custom.map(lbl => [lbl, makeCustomRe(lbl)])
    ];
    if (!activeRules.length) state.onlyMatch = false;
  }
  rebuildRules();

  const save = () => { rebuildRules(); saveJson(STORE_KEY, state); };
  const commit = () => { save(); ctx.render(); };

  function scoreJob(j) {
    const total = activeRules.length;
    if (!j || !total) return { hits: [], pct: 0, count: 0, total };
    const cached = scoreCache.get(j);
    if (cached) return cached;
    const txt = jobText(j), hits = [];
    for (let i = 0; i < total; i++) if (activeRules[i][1].test(txt)) hits.push(activeRules[i][0]);
    const count = hits.length, res = { hits, pct: Math.round((count / total) * 100), count, total };
    scoreCache.set(j, res);
    return res;
  }

  function renderGap() {
    const box = secEl && secEl.querySelector("#jfGap");
    if (!box || !state.open) return;
    const selSet = new Set(state.selected);
    const cands = SKILLS.filter(s => !selSet.has(s[0]));
    if (!cands.length || !lastPool.length) { box.innerHTML = ""; box.hidden = true; return; }
    const counts = new Int32Array(cands.length);
    for (let i = 0; i < lastPool.length; i++) {
      const txt = jobText(lastPool[i]);
      for (let k = 0; k < cands.length; k++) if (cands[k][2].test(txt)) counts[k]++;
    }
    const top = cands.map((s, k) => [s[0], s[1], counts[k]]).filter(x => x[2] > 0).sort((a, b) => b[2] - a[2]).slice(0, 3);
    box.hidden = !top.length;
    box.innerHTML = top.length ? `<div class="jf-gap-lbl">Skill-Gap-Radar · 1-Klick ergänzen</div><div class="jf-gap-list">${
      top.map((g, i) => `<button type="button" class="jf-gap-btn" data-gap="${g[0]}" title="Zu deinem Profil hinzufügen">+${g[2]}${i === 0 ? " Stellen mit " : " mit "}${esc(g[1])}</button>`).join("")
    }</div>` : "";
  }

  function renderPanel() {
    if (!secEl) return;
    const total = activeRules.length;
    const meta = secEl.querySelector("#jfMatcherMeta");
    secEl.querySelector("#jfMatcherTog").setAttribute("aria-expanded", String(state.open));
    meta.textContent = total ? `${total} ${total === 1 ? "Skill" : "Skills"}` : "Profil wählen";
    meta.classList.toggle("has-act", total > 0);
    secEl.querySelector("#jfMatcherBody").hidden = !state.open;
    if (!state.open) return;

    const selSet = new Set(state.selected);
    secEl.querySelector("#jfSkList").innerHTML = SKILLS.map(([id, lbl]) =>
      `<button type="button" class="catpill" data-sk="${id}" aria-pressed="${selSet.has(id)}">${esc(lbl)}</button>`
    ).join("") + state.custom.map(lbl =>
      `<button type="button" class="catpill" data-rm="${esc(lbl)}" aria-pressed="true" title="Eigenen Skill entfernen">${esc(lbl)} <b>×</b></button>`
    ).join("");

    secEl.querySelector('[data-act="only"]').setAttribute("aria-pressed", String(state.onlyMatch && total > 0));
    secEl.querySelector('[data-act="sort"]').setAttribute("aria-pressed", String(!!(ctx && ctx.getState().sort === "match")));
    secEl.querySelector('[data-act="clear"]').hidden = total === 0;
    renderGap();
  }

  function addCustomSkill(rawVal) {
    const val = String(rawVal || "").trim();
    if (!val) return;
    const low = val.toLowerCase(), cur = SKILLS.find(s => s[0] === low || s[1].toLowerCase() === low);
    if (cur) { if (!state.selected.includes(cur[0])) state.selected.push(cur[0]); }
    else if (!state.custom.some(c => c.toLowerCase() === low)) state.custom.push(val);
    else { toast("Skill ist bereits im Profil"); return; }
    commit();
    toast(`Skill „${cur ? cur[1] : val}“ hinzugefügt`);
  }

  function onPanelClick(e) {
    const btn = e.target.closest("button");
    if (!btn || !secEl.contains(btn)) return;
    if (btn.id === "jfMatcherTog") { state.open = !state.open; save(); renderPanel(); return; }
    if (btn.dataset.sk) {
      const id = btn.dataset.sk, idx = state.selected.indexOf(id);
      idx >= 0 ? state.selected.splice(idx, 1) : state.selected.push(id);
      commit(); return;
    }
    if (btn.dataset.rm) { state.custom = state.custom.filter(c => c !== btn.dataset.rm); commit(); return; }
    if (btn.dataset.gap) {
      const s = SKILL_MAP.get(btn.dataset.gap);
      if (s && !state.selected.includes(s[0])) { state.selected.push(s[0]); commit(); toast(`Skill „${s[1]}“ hinzugefügt`); }
      return;
    }
    const act = btn.dataset.act;
    if (act === "only") {
      if (!activeRules.length) { toast("Bitte zuerst mind. 1 Skill wählen"); return; }
      state.onlyMatch = !state.onlyMatch; commit();
    } else if (act === "sort") {
      if (!activeRules.length) { toast("Bitte zuerst mind. 1 Skill wählen"); return; }
      ctx.getState().sort = "match"; ctx.render(); toast("Sortiert nach Skill-Match");
    } else if (act === "clear") {
      state.selected = []; state.custom = []; state.onlyMatch = false;
      commit(); toast("Skill-Profil geleert");
    }
  }

  JF.register({
    onInit(c) {
      ctx = c;
      const sortEl = document.getElementById("sort");
      if (sortEl && !sortEl.querySelector('option[value="match"]')) {
        const opt = document.createElement("option");
        opt.value = "match"; opt.textContent = "Sort: Skill-Match";
        sortEl.appendChild(opt);
      }
      const rail = document.querySelector(".rail");
      if (!rail || document.getElementById("jfMatcherSec")) return;
      secEl = document.createElement("section");
      secEl.className = "rail-sec";
      secEl.id = "jfMatcherSec";
      secEl.innerHTML = `<div class="rail-hd"><button type="button" class="emp-panel-tog" id="jfMatcherTog" aria-expanded="false" aria-controls="jfMatcherBody" title="100 % lokal im Browser gespeichert"><span class="rail-lbl">Skill-Matcher</span><span class="emp-panel-meta" id="jfMatcherMeta">Profil wählen</span><svg class="seg-chev" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg></button></div>`
        + `<div class="jf-m-body" id="jfMatcherBody" hidden><div class="catbar" id="jfSkList" role="group" aria-label="Skills auswählen"></div>`
        + `<form class="jf-m-form" id="jfSkForm"><input type="text" id="jfSkIn" placeholder="+ Eigenen Skill hinzufügen" maxlength="40" autocomplete="off" aria-label="Eigenen Skill hinzufügen"><button type="submit" class="mini-pill" aria-label="Skill hinzufügen">+</button></form>`
        + `<div class="jf-m-ctrl"><button type="button" class="mini-pill" data-act="only" aria-pressed="false">Nur passende Stellen</button><button type="button" class="mini-pill" data-act="sort" aria-pressed="false">Nach Match sortieren</button><button type="button" class="mini-pill" data-act="clear" hidden>Leeren</button></div>`
        + `<div class="jf-gap-box" id="jfGap" hidden></div></div>`;
      rail.appendChild(secEl);
      secEl.addEventListener("click", onPanelClick);
      secEl.querySelector("#jfSkForm").addEventListener("submit", e => {
        e.preventDefault();
        const inp = secEl.querySelector("#jfSkIn");
        addCustomSkill(inp.value); inp.value = "";
      });
      renderPanel();
    },
    cardBadges(j) {
      if (!activeRules.length) return "";
      const { hits, pct, count, total } = scoreJob(j);
      return count ? `<span class="jf-b jf-match${pct >= 60 ? " is-hi" : ""}" title="Treffer: ${esc(hits.join(", "))}">🎯 ${count}/${total} Skills</span>` : "";
    },
    extraFilter: j => !(state.onlyMatch && activeRules.length) || scoreJob(j).count > 0,
    sortScore: j => { if (!activeRules.length) return 0; const { count, pct } = scoreJob(j); return count * 1000 + pct; },
    activeChips: chipFn => (state.onlyMatch && activeRules.length ? chipFn(`Skill-Match (${activeRules.length} ${activeRules.length === 1 ? "Skill" : "Skills"})`, "skills") : null),
    clearChip: k => (k === "skills" && state.onlyMatch ? (state.onlyMatch = false, save(), renderPanel(), true) : false),
    onReset: () => {
      if (state.onlyMatch || state.selected.length || state.custom.length) {
        state.onlyMatch = false;
        state.selected = [];
        state.custom = [];
        save();
        renderPanel();
      }
    },
    hasResettable: () => !!(state.onlyMatch || state.selected.length || state.custom.length),
    onRender: L => { lastPool = Array.isArray(L) ? L : []; renderPanel(); }
  });
})();
// <<< AGY
