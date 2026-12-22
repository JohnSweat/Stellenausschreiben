// >>> AGY [2026-12-18] Features #2 Effort-Badge, #3 KI-Briefing, #4 Öffi-Pendel-Check, #5 Such-Synonyme, #6 ÖD/EU/UN-Decoder
(function () {
  "use strict";
  const JF = window.JOB_FEATS;
  if (!JF) return;
  const { esc, escRe, loadJson, saveJson, toast, copyText, ensureDialog } = JF;
  const HOME_KEY = "jobs_home_v1", SYN_KEY = "jobs_syn_v1";
  let ctx = null, synOn = loadJson(SYN_KEY, true) !== false;

  // #2 Bewerbungs-Aufwand-Badge
  const FAST_TR = new Set(["AI-Unternehmen", "Krypto-Firmen", "FinTech & RegTech"]);
  const DOSSIER_TR = new Set(["EU", "Internationale Org."]);
  const FAST_URL = /greenhouse\.io|lever\.co|ashbyhq\.com|smartrecruiters\.com/i;
  const DOSSIER_URL = /careers\.un\.org|eu-careers|europa\.eu|eib\.org|iaea\.taleo|osce\.org|unido\.org|ctbto|icmpd|opecfund/i;
  function getEffort(j) {
    const u = ctx.getUrl(j);
    if (DOSSIER_TR.has(j.tr) || DOSSIER_URL.test(u)) return { lbl: "🏛️ ~1–2 Std.", tip: "Ausführliches EU-/UN-Dossier (Kompetenzprofil, Motivation, ggf. Auswahlverfahren)" };
    if (FAST_TR.has(j.tr) || FAST_URL.test(u)) return { lbl: "⚡ ~5 Min.", tip: "Schnelles ATS-Formular (CV-Upload, minimaler Aufwand)" };
    return { lbl: "📝 ~20 Min.", tip: "Standard-Bewerbungsportal (Formular/Profil + Lebenslauf & Anschreiben)" };
  }

  // #4 Öffi- & Pendel-Check (Wien)
  const WIEN_HUBS = [
    [/uno-city|\bun\s*wien|unodc|iaea|unido|ctbto/i, "U1 Kaisermühlen · VIC", "Vienna International Centre, 1220 Wien"],
    [/erste group|erste bank/i, "U1/S Hauptbahnhof", "Erste Campus, Am Belvedere 1, 1100 Wien"],
    [/öbb|rail cargo|öv ticketshop/i, "Hauptbahnhof", "ÖBB Am Hauptbahnhof 2, 1100 Wien"],
    [/wien energie/i, "U4/U6 Spittelau", "Spittelauer Lände 45, 1090 Wien"],
    [/wiener linien|wiener wohnen|wienit|wiener stadtwerke/i, "U3 Erdberg", "Erdbergstraße 202, 1030 Wien"],
    [/\bakh\b|allgemeines krankenhaus/i, "U6 Michelbeuern", "AKH Wien, Währinger Gürtel 18-20, 1090 Wien"],
    [/flughafen wien|\bvie\b|vienna airport/i, "S7/CAT Flughafen", "Flughafen Wien, 1300 Schwechat"],
    [/\boenb\b|nationalbank/i, "U2 Schottentor", "Oesterreichische Nationalbank, Otto-Wagner-Platz 3, 1090 Wien"],
    [/\bfma\b|finanzmarktaufsicht/i, "U1/U2 Praterstern", "Finanzmarktaufsicht FMA, Wien"],
    [/\bbrz\b|bundesrechenzentrum/i, "U3/U4 Landstraße", "BRZ, Hintere Zollamtsstraße 4, 1030 Wien"],
    [/\brbi\b|raiffeisen bank international/i, "U3/U4 Stadtpark", "Raiffeisen Bank International, Am Stadtpark 9, 1030 Wien"],
    [/\bpva\b|pensionsversicherung/i, "U2/S Handelskai", "PVA, Friedrich-Hillegeist-Straße 1, 1021 Wien"],
    [/ögk|gesundheitskasse/i, "U6/S Meidling", "ÖGK Wien, Wienerbergstraße 15-19, 1100 Wien"],
    [/\biiasa\b/i, "Laxenburg · Bus 200", "IIASA, Schlossplatz 1, 2361 Laxenburg"],
    [/\bbig\b|bundesimmobiliengesellschaft/i, "U3/U4 Landstraße", "BIG Bundesimmobiliengesellschaft, Wien"],
    [/\bimv\b|imv immobilien/i, "U1 Taubstummengasse", "IMV Immobilien Management, Paulanergasse, 1040 Wien"],
    [/\brustler\b/i, "U4/U6 Längenfeldgasse", "Rustler Gruppe, 1150 Wien"],
    [/\bbwsg\b|bws-gruppe/i, "U3/U4 Landstraße", "BWSG, 1030 Wien"],
    [/\bgesiba\b/i, "U2/U4 Schottenring", "GESIBA, Eßlinggasse 8-10, 1010 Wien"],
    [/\bösw\b|siedlungswerk/i, "U6 Alser Straße", "ÖSW, Feldgasse 6-8, 1080 Wien"],
    [/\bsozialbau\b/i, "U3 Neubaugasse", "SOZIALBAU AG, Lindengasse 55, 1070 Wien"],
    [/\bca immo\b/i, "U3/U4 Landstraße", "CA Immo, Mechelgasse 1, 1030 Wien"],
    [/\bimmoh\b/i, "U3 Erdberg", "immOH! Wiener Stadtwerke, 1030 Wien"],
    [/\borf\b|rundfunk/i, "Küniglberg · 60/56A", "ORF-Zentrum, Würzburggasse 30, 1136 Wien"],
    [/\bverbund\b/i, "U3 Herrengasse", "VERBUND, Am Hof 6a, 1010 Wien"],
    [/\bomv\b/i, "U2 Stadion", "OMV, Trabrennstraße 6-8, 1020 Wien"],
    [/österreichische post|\bpost\b|bank99/i, "U3 Rochusgasse", "Post am Rochus, Rochusplatz 1, 1030 Wien"],
    [/\ba1\b|a1 telekom/i, "U6/S Handelskai", "A1 Telekom Austria, Lassallestraße 9, 1020 Wien"],
    [/magistrat|stadt wien|^ma\s*\d/i, "U2/U3 Rathaus", "Rathaus, 1010 Wien"]
  ];
  function getTransit(j) {
    if (j.os && j.os !== "wien") return null; // Wien nicht belegt: keinen Pendelweg behaupten
    const o = j.o || "", meta = `${j.g || ""} ${j.d || ""} ${j.empLbl || ""} ${o}`;
    const inWien = (j.atRegs && j.atRegs.includes("Wien")) || /\b(wien|vienna|1[012]\d0|laxenburg|schwechat|flughafen)\b/i.test(o) || (!o && /wien|uno-city|laxenburg|flughafen/i.test(j.g || ""));
    if (!inWien) return null;
    const plz = /\b(1[012]\d0)\b/.exec(o)?.[1] || "";
    for (const [re, lbl, dest] of WIEN_HUBS) {
      if (re.test(meta)) return lbl === "U2/U3 Rathaus" && plz && plz !== "1010" ? { lbl: `${plz} Wien`, dest: o } : { lbl, dest: plz && o.length > 14 ? o : dest };
    }
    return plz ? { lbl: `${plz} Wien`, dest: o } : { lbl: "Wien · Öffi", dest: `${j.d || j.g || "Wien"}, Wien` };
  }

  // #5 Bürokratie ↔ Privatwirtschaft-Synonyme
  const SYN_GROUPS = [
    ["product manager", "produktmanager", "produktmanagement", "referent", "prozesssteuerung", "fachkoordinator"],
    ["project manager", "projektmanager", "projektmanagement", "projektkoordinator", "projektleitung", "referent"],
    ["operations", "betrieb", "sachbearbeiter", "sachbearbeitung", "abwicklung", "prozess", "backoffice"],
    ["business analyst", "grundsatzfragen", "fachreferent", "prozessanalyse", "controlling", "wirtschaftsanalyst"],
    ["data analyst", "datenanalyse", "statistik", "bi", "business intelligence", "reporting", "data science"],
    ["compliance", "aufsicht", "revision", "geldwäsche", "aml", "kyc", "kyb", "financial crime", "fincrime", "risiko", "risk", "governance", "audit"],
    ["hr", "personal", "recruiting", "human resources", "personalentwicklung", "people"],
    ["it", "informatik", "software", "system", "digitalisierung", "developer", "entwickler", "devops"],
    ["assistant", "assistenz", "sekretariat", "office", "kanzlei", "teamassistenz"],
    ["legal", "recht", "jurist", "vertrags", "vergabe", "beschaffung", "procurement"],
    ["finance", "finanz", "buchhaltung", "rechnungswesen", "accounting", "treasury", "steuer", "tax"],
    ["policy", "politik", "strategie", "strategy", "public affairs", "programm", "förderung"],
    ["quereinstieg", "quereinsteiger"],
    ["lehre", "lehrling", "lehrstelle", "lehrberuf", "lehrausbildung"],
    ["praktikum", "praktikant", "internship", "ferialjob"],
    ["hausverwaltung", "immobilienverwaltung", "objektverwaltung", "property management", "liegenschaftsverwaltung", "immobilienmanager", "immobilienverwalter", "hausverwalter"]
  ];
  const SYN_MAP = new Map(), SYN_RE = new Map();
  for (const g of SYN_GROUPS) for (const t of g) { if (!SYN_MAP.has(t)) SYN_MAP.set(t, new Set()); g.forEach(x => SYN_MAP.get(t).add(x)); }
  // Wer nach Geldwäsche sucht, meint nicht jede Audit-/Risk-Stelle: enge Gruppe. "compliance" & Co. finden AML weiterhin mit.
  const AML = ["geldwäsche", "aml", "kyc", "kyb", "money laundering", "financial crime", "fincrime", "finanzkriminalität"];
  for (const t of AML) SYN_MAP.set(t, new Set(AML));
  const termFn = (t, raw) => {
    if (t.length > 3 || (raw && !SYN_MAP.has(t))) return h => h.includes(t);
    let re = SYN_RE.get(t);
    // "aml" findet auch AMLA (Behörde) und AMLO (Officer), aber nicht "Teamleitung"
    if (!re) { re = new RegExp(`(?:^|[^a-zäöüß0-9])${escRe(t)}${t === "aml" ? "[ao]?" : ""}(?=$|[^a-zäöüß0-9])`); SYN_RE.set(t, re); }
    return h => re.test(h);
  };
  // Synonyme prüfen nur echten Stellentext – nicht Kategorie/Labels aus j.hay (sonst trifft "aufsicht" ganz "Finanz & Aufsicht")
  const SYN_NOISE = /(?:bau|schul)aufsicht|vertragsbedienstet|officer|systemic/g; // Fehltreffer für aufsicht, vertrags, office, system
  const synHays = new WeakMap();
  function synHay(j) {
    let h = synHays.get(j);
    if (h === undefined) synHays.set(j, h = [j.t, j.d, j.g, j.unit, j.b].filter(Boolean).join(" | ").toLowerCase().replace(SYN_NOISE, " "));
    return h;
  }
  let qKey = "", qPlan = null;
  function compileQuery(q) {
    if (q === qKey && qPlan) return qPlan;
    const excludes = [], pos = [], clauses = [];
    for (const t of q.toLowerCase().trim().split(/\s+/).filter(Boolean)) (t.startsWith("-") && t.length > 1) ? excludes.push(t.slice(1)) : pos.push(t);
    for (let i = 0; i < pos.length; i++) {
      const bi = i + 1 < pos.length ? `${pos[i]} ${pos[i + 1]}` : "";
      const k = bi && SYN_MAP.has(bi) ? (i++, bi) : pos[i];
      const alts = SYN_MAP.has(k) ? [...SYN_MAP.get(k)] : [k];
      // raw = getippte Wörter (voller Heuhaufen), syn = ergänzte Synonyme (nur Stellentext)
      clauses.push({ raw: k.split(" ").map(w => termFn(w, true)), syn: alts.filter(a => a !== k).map(a => termFn(a, false)) });
    }
    return (qKey = q, qPlan = { excludes, clauses });
  }

  // #6 ÖD / EU / UN Klartext-Decoder: [Bedeutung, Voraussetzung, Vertragstyp, Dauer, Staatsbürgerschaft/Besonderheit]
  const DEC = {
    AD_JR: ["EU-Administrator (Einstieg/Referent:in)", "Studium (Bachelor/Master); ab AD 6–7 meist 3–6 J. Praxis", "Temporary Agent (TA, 3–5 J.) oder Beamte:r", "3–9 Monate (EPSO teils 12+ Mo.)", "EU-Staatsbürgerschaft + 2 EU-Sprachen (C1 + B2); EU-Steuer"],
    AD_SR: ["EU-Administrator (Senior / Teamleitung)", "Studium + ca. 6–12 Jahre relevante Erfahrung", "Temporary Agent (TA) oder unbefristete Beamtenstelle", "4–9 Monate (Assessment & Panel)", "EU-Staatsbürgerschaft + 2 EU-Sprachen; EU-Steuer"],
    AD_MG: ["EU-Führungskraft (Referats-/Direktionsleitung)", "Studium + 12–15+ Jahre inkl. Führungspraxis", "Senior Temporary Agent oder Beamte:r", "6–12 Monate (Assessment Center)", "EU-Staatsbürgerschaft; hoch kompetitives Verfahren"],
    AST: ["EU-Assistent:in / Fachkraft (Technik, Finanz, Admin)", "Matura + Praxis oder postsekundärer Abschluss", "Temporary Agent (TA) oder Beamte:r (AST 1–11)", "3–8 Monate", "EU-Staatsbürgerschaft + 2 EU-Sprachen"],
    "AST/SC": ["EU-Sekretariat & Büroorganisation", "Matura bzw. kaufmännische Ausbildung", "Temporary Agent (TA) oder Beamte:r (SC 1–6)", "3–6 Monate", "EU-Staatsbürgerschaft + 2 EU-Sprachen"],
    "FG I": ["EU-Vertragsbedienstete (FG I · Support/Manuell)", "Pflichtschule / facheinschlägige Praxis", "Contract Agent (CA), befristet (max. 6 J. Kommission)", "2–5 Monate (CAST-Auswahl)", "EU-Staatsbürgerschaft; schneller als EPSO-Wettbewerb"],
    "FG II": ["EU-Vertragsbedienstete (FG II · Assistenz/Büro)", "Matura oder postsekundärer Abschluss + Praxis", "Contract Agent (CA), befristet (oft verlängerbar)", "2–5 Monate (CAST + Interview)", "EU-Staatsbürgerschaft + 2 EU-Sprachen"],
    "FG III": ["EU-Vertragsbedienstete (FG III · Fachkraft/Projekt)", "Bachelor/FH oder Matura + 3 Jahre Praxis", "Contract Agent (CA), bei Agenturen oft verlängerbar", "2–5 Monate (CAST + Interview)", "EU-Staatsbürgerschaft + 2 EU-Sprachen"],
    "FG IV": ["EU-Vertragsbedienstete (FG IV · Akademisch/Policy/IT)", "Abgeschlossenes Hochschulstudium (mind. 3 Jahre)", "Contract Agent (CA), 1–5 J. (Agenturen teils unbefristet)", "2–5 Monate (CAST + Fachinterview)", "EU-Staatsbürgerschaft + 2 EU-Sprachen; EU-Steuer"],
    CA: ["EU Contract Agent (Vertragsbedienstete:r)", "Je nach FG I–IV (Matura bis Master)", "Befristeter EU-Dienstvertrag (teils entfristbar)", "2–5 Monate", "EU-Staatsbürgerschaft + 2 EU-Sprachen"],
    TA: ["EU Temporary Agent (Zeitbedienstete:r)", "Je nach Grad (AST: Matura+Praxis, AD: Studium)", "Befristet (3–5 J.), bei Agenturen oft unbefristet verlängert", "3–8 Monate", "EU-Staatsbürgerschaft + 2 EU-Sprachen; volle EU-Besoldung"],
    SNE: ["Seconded National Expert (Abgeordnete:r Sachverständige:r)", "Aktives Dienstverhältnis im öffentlichen Sektor (AT)", "Entsendung (1–4 J.); Heimatdienstgeber zahlt + EU-Tagegeld", "2–4 Monate (über Ständige Vertretung AT / BMEIA)", "Nicht für externe Privatbewerber:innen offen!"],
    P: ["UN Professional Staff (Internationale Fachkraft)", "Master/Bachelor + 2–10+ J. Praxis (P-1/2 Jr, P-3 Mid, P-4/5 Sr)", "Fixed-Term oder Temporary Appointment (UN-Staff)", "3–9 Monate (Inspira, Test, Competency-Interview)", "Steuerbefreit (Netto); Englisch Pflicht, 2. UN-Sprache Plus"],
    D: ["UN Director (Höheres Management)", "Master + 15+ Jahre internationale Führungserfahrung", "Fixed-Term Appointment (Senior Staff)", "6–12 Monate", "Steuerbefreit (Netto); weltweite Ausschreibung"],
    G: ["UN General Service (Verwaltung, Assistenz, Technik)", "Matura / Fachausbildung + Praxis (G-4 bis G-7)", "Fixed-Term oder Temporary (Local Staff Wien)", "2–6 Monate (Inspira + Test + Interview)", "Steuerbefreit (Netto); Arbeitsbewilligung/Wohnsitz in AT nötig"],
    NO: ["UN National Professional Officer", "Studium + nationale Facherfahrung im Einsatzland", "Fixed-Term Appointment (National Staff)", "3–6 Monate", "Staatsbürgerschaft des Einsatzlandes erforderlich"],
    CON: ["UN Consultant / Individual Contractor", "Studium / Spezialisierung laut Ausschreibung", "Werk-/Honorarvertrag (befristet, kein UN-Staff)", "3–8 Wochen (deutlich schneller als Staff)", "Eigene Versteuerung/SV in AT beachten; guter UN-Einstieg"],
    v1: ["Bund · Höherer Dienst (v1 Vertragsbed. / A1 Beamte)", "Abgeschlossenes Universitätsstudium (Master/Diplom)", "Vertragsbedienstete:r (v1, VBG) – Standard extern", "6–14 Wochen", "AT/EU/EWR-Staatsbürgerschaft; 14 Gehälter/Jahr"],
    v2: ["Bund · Gehobener Dienst (v2 Vertragsbed. / A2 Beamte)", "Matura / Reife- & Diplomprüfung (oft auch FH/Bachelor)", "Vertragsbedienstete:r (v2, VBG)", "6–12 Wochen", "EU-/EWR-Staatsbürgerschaft (Hoheitsdienst teils AT); 14 Gehälter"],
    v3: ["Bund · Fachdienst (v3 Vertragsbed. / A3 Beamte)", "Lehre, BMS oder einschlägige Fachausbildung", "Vertragsbedienstete:r (v3, VBG)", "4–10 Wochen", "EU-/EWR-Staatsbürgerschaft; 14 Gehälter/Jahr"],
    v4: ["Bund · Mittlerer Dienst (v4 Vertragsbed.)", "Pflichtschule bzw. einschlägige Praxis", "Vertragsbedienstete:r (v4, VBG)", "4–8 Wochen", "14 Gehälter/Jahr"],
    W1: ["Stadt Wien · Besoldungsgruppe W1 (Akademisch/Spezial)", "Studium bzw. spezielle Qualifikation (W-BedG)", "Dienstvertrag Gemeinde Wien (meist unbefristet)", "6–12 Wochen", "Wiener Bedienstetengesetz (W-BedG); 14 Gehälter/Jahr"],
    W2: ["Stadt Wien · Besoldungsgruppe W2 (Fach-/Verwaltungsdienst)", "Matura, Lehre oder Fachausbildung (W-BedG)", "Dienstvertrag Gemeinde Wien", "4–10 Wochen", "Wiener Bedienstetengesetz (W-BedG); 14 Gehälter/Jahr"]
  };
  function decodeGrade(j) {
    const src = `${j.t || ""} ${j.d || ""} ${j.sal || ""} ${j.unit || ""}`;
    let m;
    if (j.tr === "EU") {
      if (/\bSNE\b|Seconded National/i.test(src)) return { code: "SNE", info: DEC.SNE };
      if (/\bAST\/SC\b/i.test(src)) return { code: "AST/SC", info: DEC["AST/SC"] };
      if ((m = /\bAD\s*[-]?\s*(\d{1,2})\b/i.exec(src)) && +m[1] >= 5 && +m[1] <= 16) return { code: `AD ${m[1]}`, info: DEC[+m[1] <= 7 ? "AD_JR" : +m[1] <= 10 ? "AD_SR" : "AD_MG"] };
      if ((m = /\bAST\s*[-]?\s*(\d{1,2})\b/i.exec(src)) && +m[1] >= 1 && +m[1] <= 11) return { code: `AST ${m[1]}`, info: DEC.AST };
      if ((m = /\bFG\s*(IV|III|II|I)\b/i.exec(src))) { const c = `FG ${m[1].toUpperCase()}`; return { code: c, info: DEC[c] }; }
      if (/\bTemporary Agent\b|\(TA\)|\bTA\b/.test(src)) return { code: "TA", info: DEC.TA };
      if (/\bContract Agent\b|\(CA\)|\bCA\b/.test(src)) return { code: "CA", info: DEC.CA };
    } else if (j.tr === "Internationale Org.") {
      if ((m = /\bD-?([12])\b/.exec(src))) return { code: `D-${m[1]}`, info: DEC.D };
      if ((m = /\bP-?([1-5])\b/.exec(src))) return { code: `P-${m[1]}`, info: DEC.P };
      if ((m = /\bG-?([4-7])\b/.exec(src))) return { code: `G-${m[1]}`, info: DEC.G };
      if ((m = /\bNO-?([A-D])\b/.exec(src))) return { code: `NO-${m[1]}`, info: DEC.NO };
      if (/\bCON\b|\bConsultant\b/i.test(src)) return { code: "CON", info: DEC.CON };
    } else if (j.tr === "Bund" || /^Wien\b/.test(j.tr || "")) {
      if ((m = /\b(v[1-4])(?:\/\d+)?\b(?!\.\d)/i.exec(src))) { const c = m[1].toLowerCase(); return { code: c, info: DEC[c] }; }
      if ((m = /\b(A[1-3])(?:\/\d+)?\b/.exec(src))) return { code: m[1], info: DEC["v" + m[1][1]] };
      if ((m = /\b(W[12])(?:\/\d+)?\b/.exec(src))) return { code: m[1], info: DEC[m[1]] };
    }
    return null;
  }

  // Shared Info Dialog (#4 + #6)
  function openDlg(title, html) {
    const { dlg, titleEl, bodyEl } = ensureDialog("jfInfoDlg", "jf-info-dlg");
    titleEl.textContent = title;
    bodyEl.innerHTML = html;
    if (!dlg.open) dlg.showModal();
    return bodyEl;
  }
  const normOrig = s => { s = String(s || "").trim(); return /^1[012]\d0$/.test(s) ? `${s} Wien, Österreich` : /^\d{4}$/.test(s) ? `${s}, Österreich` : s; };

  function openTransitDlg(j) {
    const tr = getTransit(j);
    if (!tr) return;
    const saved = String(loadJson(HOME_KEY, "") || "");
    const body = openDlg(`🚇 Öffi-Check · ${tr.lbl}`,
      `<p class="jf-dlg-p"><strong>Ziel:</strong> ${esc(j.d || j.g)}<br><small>${esc(tr.dest)}</small></p>` +
      `<form id="jfHomeForm" class="jf-home-row"><input id="jfHomeInp" type="text" maxlength="80" placeholder="Wohn-PLZ oder Adresse (z. B. 1070)" value="${esc(saved)}"><button type="submit" class="sw-btn">Speichern</button></form>` +
      `<div class="jf-links"><a id="jfGmaps" class="jf-link-btn" target="_blank" rel="noopener">🗺️ Google Maps Öffi ↗</a><a id="jfVor" class="jf-link-btn is-sec" target="_blank" rel="noopener">🚆 VOR AnachB ↗</a></div>` +
      `<p class="jf-dlg-note">Wird nur lokal gespeichert (<code>${HOME_KEY}</code>).</p>`);
    const inp = body.querySelector("#jfHomeInp"), gm = body.querySelector("#jfGmaps"), vor = body.querySelector("#jfVor");
    const sync = () => {
      const o = normOrig(inp.value);
      gm.href = `https://www.google.com/maps/dir/?api=1&travelmode=transit&destination=${encodeURIComponent(tr.dest)}${o ? `&origin=${encodeURIComponent(o)}` : ""}`;
      vor.href = `https://anachb.vor.at/bin/query.exe/dn?Z=${encodeURIComponent(tr.dest)}${o ? `&S=${encodeURIComponent(o)}&start=1` : ""}`;
    };
    sync();
    inp.addEventListener("input", sync);
    body.querySelector("#jfHomeForm").addEventListener("submit", e => { e.preventDefault(); saveJson(HOME_KEY, inp.value.trim()); sync(); toast(inp.value.trim() ? "Wohnort gespeichert" : "Wohnort gelöscht"); });
  }

  function openDecodeDlg(j) {
    const dec = decodeGrade(j);
    if (!dec) return;
    const lbls = ["Code & Bedeutung", "Formale Voraussetzung", "Vertragstyp", "Typische Verfahrensdauer", "Staatsbürgerschaft / Besonderheit"];
    openDlg(`ℹ️ Klartext: ${dec.code}`,
      `<dl class="jf-kv">${dec.info.map((v, i) => `<div><dt>${lbls[i]}</dt><dd>${esc(v)}</dd></div>`).join("")}</dl>` +
      `<p class="jf-dlg-note">Richtwerte für ${esc(j.tr)} – verbindlich ist das Originalinserat.</p>`);
  }

  // #3 1-Klick KI-Briefing
  function copyAiBriefing(j) {
    const dec = decodeGrade(j), dur = [j.a, j.u].filter(Boolean).join(" · ") || "k. A.";
    const sal = j.sal ? `${j.sal}${dec ? ` (${dec.code}: ${dec.info[0]})` : ""}` : (dec ? `${dec.code} (${dec.info[0]})` : "k. A.");
    copyText([
      "Analysiere folgende Stellenausschreibung als Karriere-Coach für den AT/EU-Arbeitsmarkt:", "",
      `- Titel: ${j.t || "k. A."}`, `- Arbeitgeber: ${j.d || j.g || "k. A."} (${j.tr || ""})`, `- Kategorie: ${j.c || "k. A."}`,
      `- Gehalt / Einstufung: ${sal}`, `- Ort: ${j.o || "k. A."}`, `- Modus: ${j.wmode || "k. A."}`,
      `- Dauer / Ausmaß: ${dur}`, `- Frist: ${j.f || "laufend / k. A."}`, `- Link: ${ctx.getUrl(j)}`, "",
      "Bitte liefere mir kompakt:",
      "1. Fit-Check: Welche 3–5 Kernkompetenzen & Nachweise zählen hier wirklich?",
      "2. Mögliche Dealbreaker: Formale Hürden (Einstufung, Staatsbürgerschaft, Befristung, Verfahren).",
      "3. 5 typische Interviewfragen für diesen Arbeitgebertyp inkl. kurzer Antwort-Strategie."
    ].join("\n"), "KI-Briefing kopiert — einfach in ChatGPT/Claude einfügen");
  }

  JF.register({
    onInit(c) {
      ctx = c;
      const qbox = document.querySelector(".qbox"), kbd = document.getElementById("qKbd");
      if (qbox && !document.getElementById("jfSyn")) {
        const b = document.createElement("button");
        b.type = "button"; b.id = "jfSyn"; b.className = "jf-syn"; b.textContent = "⇄ Syn";
        b.setAttribute("aria-pressed", String(synOn));
        b.title = "Bürokratie ↔ Privatwirtschaft-Synonyme in der Suche (z. B. Referent ↔ Product/Project Manager)";
        b.addEventListener("click", () => {
          synOn = !synOn; saveJson(SYN_KEY, synOn); b.setAttribute("aria-pressed", String(synOn));
          toast(synOn ? "Such-Synonyme an (Bürokratie ↔ Privat)" : "Such-Synonyme aus");
          ctx.render();
        });
        qbox.insertBefore(b, kbd || null);
      }
    },
    cardBadges(j, compact) {
      const out = [];
      if (!compact) {
        const ef = getEffort(j), tr = getTransit(j);
        out.push(`<span class="jf-b jf-eff" title="${esc(ef.tip)}">${esc(ef.lbl)}</span>`);
        if (tr) out.push(`<button type="button" class="jf-b jf-transit" data-act="jf-transit" title="Pendelzeit ab deiner Wohn-PLZ prüfen">🚇 ${esc(tr.lbl)}</button>`);
      }
      const dec = decodeGrade(j);
      if (dec) out.push(`<button type="button" class="jf-b jf-dec" data-act="jf-decode" title="Klartext zu ${esc(dec.code)} anzeigen">ℹ️ ${esc(dec.code)}</button>`);
      return out;
    },
    cardActions: () => `<button type="button" class="cb" data-act="jf-prompt" title="Strukturierte Eckdaten als KI-Prompt für ChatGPT/Claude kopieren">📋 KI-Briefing</button>`,
    matchQuery(j, q) {
      if (!q) return null;
      const { excludes, clauses } = compileQuery(q), hay = j.hay || "";
      for (const ex of excludes) if (hay.includes(ex)) return false;
      // Auch ohne Synonyme hier prüfen: gleiche Wortregel, daher ist "Syn an" immer Obermenge von "Syn aus"
      for (const { raw, syn } of clauses) if (!raw.every(fn => fn(hay)) && !(synOn && syn.some(fn => fn(synHay(j))))) return false;
      return true;
    },
    onCardClick(act, j) {
      if (act === "jf-prompt") { copyAiBriefing(j); return true; }
      if (act === "jf-transit") { openTransitDlg(j); return true; }
      if (act === "jf-decode") { openDecodeDlg(j); return true; }
      return false;
    }
  });
})();
// <<< AGY
