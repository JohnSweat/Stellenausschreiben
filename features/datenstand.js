// Warnung über der Stellenliste, wenn die Daten zu alt sind oder eine Quelle wiederholt ausfällt.
// Läuft im Browser, meldet sich also auch, wenn GitHub den Tageslauf gar nicht startet oder diese Kopie nicht erneuert wurde.
// Daten: jobs.json (Feld ls) und, falls vorhanden, pipeline/status.json (schreibt pipeline/melden.py):
//   {"lauf": "2026-12-22T13:47:00+01:00", "quellen": {"asfinag/ASFINAG": {"letzter_erfolg": "2026-12-22", "verlauf": "ooFoo"}}}
//   lauf = letzter gespeicherter voller Lauf (kann leer sein); verlauf = letzte Läufe, ältester zuerst (o = ok, F = Ausfall).
(function () {
  "use strict";

  const MAX_ALTER_TAGE = 1;   // gestern ist normal, weil der Lauf erst im Laufe des Tages kommt
  const MIN_AUSFAELLE = 2;    // in den letzten Läufen, wie bei der Meldung im GitHub-Issue
  const ISO = /^\d{4}-\d\d-\d\d/;

  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const tag = s => (ISO.test(s || "") ? s.slice(0, 10) : "");
  const dmy = iso => iso.split("-").reverse().join(".");
  const tage = (von, bis) => Math.round((Date.parse(bis) - Date.parse(von)) / 864e5);

  // Lief die Quelle zuletzt wieder, sind ihre Stellen aktuell: dann keine Warnung.
  const faelltAus = q => {
    const v = String((q && q.verlauf) || "");
    return v.endsWith("F") && v.split("F").length > MIN_AUSFAELLE;
  };

  // Rein: Stellen, Status (oder null), heutiger Wiener Tag -> { stand, alter, zuAlt, ausfaelle }
  function pruefe(jobs, status, heute) {
    const stand = tag(status && status.lauf) || jobs.reduce((m, j) => (tag(j.ls) > m ? tag(j.ls) : m), "");
    const alter = stand ? tage(stand, heute) : null;
    const ausfaelle = Object.entries((status && status.quellen) || {})
      .filter(([, q]) => faelltAus(q))
      .map(([key, q]) => ({ name: key.slice(key.indexOf("/") + 1), erfolg: tag(q.letzter_erfolg) }))
      .sort((a, b) => a.name.localeCompare(b.name, "de"));
    return { stand, alter, zuAlt: alter === null || alter > MAX_ALTER_TAGE, ausfaelle };
  }

  function html(r) {
    const teile = [];
    if (r.zuAlt) {
      teile.push(r.stand
        ? `<p><strong>Die Daten sind ${r.alter} Tage alt.</strong> Letzter Abruf: ${dmy(r.stand)}. Neue Stellen können fehlen.</p>`
        : "<p><strong>Das Alter der Daten ist nicht bekannt.</strong></p>");
    }
    if (r.ausfaelle.length) {
      const n = r.ausfaelle.length;
      teile.push(`<details><summary>${n === 1 ? "1 Quelle fällt" : `${n} Quellen fallen`} zurzeit ganz oder teilweise aus. Die Stellen dort können veraltet sein oder fehlen.</summary><ul>`
        + r.ausfaelle.map(a => `<li>${esc(a.name)}: ${a.erfolg ? `letzter Erfolg am ${dmy(a.erfolg)}` : "letzter Erfolg nicht erfasst"}</li>`).join("")
        + "</ul></details>");
    }
    return teile.join("");
  }

  function zeige(jobs, status) {
    const el = document.getElementById("datenstand");
    if (!el) return;
    const heute = new Intl.DateTimeFormat("sv-SE", { timeZone: "Europe/Vienna" }).format(new Date());
    el.innerHTML = html(pruefe(jobs, status, heute));
    el.hidden = !el.innerHTML;
  }

  function start(jobs) {
    zeige(jobs, null);
    // Ohne status.json (oder lokal per file://) bleibt es bei der Prüfung des Alters.
    fetch("pipeline/status.json", { cache: "no-cache" })
      .then(r => (r.ok ? r.json() : null))
      .then(s => { if (s) zeige(jobs, s); })
      .catch(() => {});
  }

  window.Datenstand = { pruefe, html, start };
})();
