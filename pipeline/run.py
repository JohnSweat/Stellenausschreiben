#!/usr/bin/env python3
"""Tageslauf ohne KI: alle Quellen abrufen, mit tool.py abgleichen, finalize ausführen.

Aufruf (im Repository-Wurzelverzeichnis):
    python pipeline/run.py                 # alle Quellen
    python pipeline/run.py bund eu         # nur diese Quellen (Namen siehe pipeline/fetch/registry.py)
    python pipeline/run.py --nachholen eu  # Quelle am selben Tag noch einmal holen (ersetzt in status.json das Ergebnis des Tages)
    python pipeline/run.py --dry-run ...   # kompletter Lauf auf Kopien der Daten; Repository bleibt unverändert

Ablauf je Quelle wie im RUNBOOK (diff -> Details nur für neue Stellen -> prune -> add -> update, bzw. replace).
Scheitert eine Quelle, bleiben ihre Daten unverändert; die anderen Quellen laufen weiter.
Am Ende: finalize. Schlägt finalize fehl, endet der Lauf mit Fehler und der Workflow schreibt nichts zurück.
Ergebnis: pipeline/last_run.md (Bericht; im Probelauf pipeline/probelauf.md) und Exit-Code 0 (alles gut), 1 (finalize fehlgeschlagen), 2 (mindestens eine Quelle übersprungen).
"""
from __future__ import annotations

import datetime
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import traceback

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

from fetch.common import VIE, Browser, Http, SourceError, today  # noqa: E402
from fetch import lehre_abruf, registry  # noqa: E402
from fetch.base import NO_RETRY, RecordGroup, mit_sperren  # noqa: E402
# >>> AGY [2026-12-17] Tagesaktuelle Gehaltsskalen & Gehaltsergänzung
from fetch import salary  # noqa: E402
# <<< AGY
import melden  # noqa: E402

RUNDATE = os.environ.get("RUNDATE") or today()
DATA = {"JOBS": "jobs.json", "INDEX": "index.html", "HISTORY": "pipeline/history.json", "EXCLUDED": "pipeline/excluded.json"}
BERICHT, PROBE_BERICHT = "pipeline/last_run.md", "pipeline/probelauf.md"  # der Probelauf überschreibt den Tagesbericht nicht
TOOL = [sys.executable, str(ROOT / "pipeline/tool.py")]


class Ctx:
    def __init__(self, work: pathlib.Path, dry: bool):
        # Probelauf: Kopien der Daten im Arbeitsverzeichnis bearbeiten, das Repository bleibt unverändert.
        self.data = work / "daten" if dry else ROOT
        if dry:
            for rel in DATA.values():
                (self.data / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / rel, self.data / rel)
            # >>> AGY [2026-12-17] Skalen-Cache auch im Probelauf kopieren
            sc = ROOT / "pipeline/salary_scales.json"
            if sc.exists():
                shutil.copy(sc, self.data / "pipeline/salary_scales.json")
            # <<< AGY
        self.env = dict(os.environ, RUNDATE=RUNDATE, **{k: str(self.data / v) for k, v in DATA.items()})
        self.http = Http()
        self.browser = Browser(self.http.robots)
        self.work = work
        self.dry = dry
        self.log: list[str] = []
        self.teile: dict[str, dict] = {}  # Ergebnis je Teil-Quelle/Firma, siehe fetch.base.merke

    def tool(self, *args) -> str:
        """tool.py aufrufen; bei Fehler SourceError mit der Meldung von tool.py."""
        r = subprocess.run(TOOL + [str(a) for a in args], env=self.env, cwd=self.work, capture_output=True, text=True)
        out = (r.stdout or "") + (r.stderr or "")
        if r.returncode != 0:
            raise SourceError(f"tool.py {' '.join(map(str, args))}: {out.strip()[-800:]}")
        return out

    def jobs(self) -> list[dict]:
        return json.loads((self.data / "jobs.json").read_text(encoding="utf-8"))

    def write(self, name: str, text: str) -> pathlib.Path:
        p = self.work / name
        p.write_text(text, encoding="utf-8")
        return p


def main(argv):
    dry = "--dry-run" in argv
    want = [a for a in argv if not a.startswith("--")]
    sources = [s for s in registry.SOURCES if not want or s.name in want]
    unknown = set(want) - {s.name for s in registry.SOURCES}
    if unknown:
        raise SystemExit(f"unbekannte Quelle(n): {sorted(unknown)}; bekannt: {[s.name for s in registry.SOURCES]}")
    work = pathlib.Path(tempfile.mkdtemp(prefix="lauf-"))
    try:
        ctx = Ctx(work, dry)
        report = []  # (name, status, text, sekunden)
        try:
            for s in sources:
                t0, sperren = time.time(), len(ctx.browser.gesperrt)
                try:
                    msg = s.run(ctx)
                    report.append((s.name, "ok", msg, time.time() - t0))
                except SourceError as e:
                    report.append((s.name, "übersprungen", mit_sperren(e, ctx.browser.gesperrt[sperren:]), time.time() - t0))
                except Exception as e:  # unerwarteter Fehler im Skript: Quelle übersprungen, Lauf geht weiter
                    report.append((s.name, "übersprungen", f"Skriptfehler: {e!r}\n{traceback.format_exc()[-1500:]}", time.time() - t0))
                print(f"[{report[-1][1]:>12}] {s.name} ({report[-1][3]:.0f} s): {report[-1][2][:400]}", flush=True)
            # Zweiter Durchgang: vorübergehende Fehler (Netz, unvollständige Liste) einmal wiederholen.
            # RecordGroups wiederholen ihre Teil-Quellen schon selbst (base._fetch_retry).
            for i, (name, st, text, sec) in enumerate(report):
                s = next(x for x in sources if x.name == name)
                if st == "ok" or isinstance(s, RecordGroup) or NO_RETRY.search(text):
                    continue
                t0 = time.time()
                try:
                    msg = s.run(ctx)
                    report[i] = (name, "ok", f"(2. Versuch) {msg}\n1. Versuch: {text[:600]}", sec + time.time() - t0)
                except Exception as e:
                    report[i] = (name, st, f"{text}\n2. Versuch: {str(e)[:600]}", sec + time.time() - t0)
                print(f"[{report[i][1]:>12}] {name} 2. Versuch ({report[i][3]:.0f} s)", flush=True)
            report.append(lehrangaben(ctx))
            print(f"[{report[-1][1]:>12}] {report[-1][0]} ({report[-1][3]:.0f} s): {report[-1][2][:400]}", flush=True)
        finally:
            ctx.browser.close()
        for url in sorted(set(ctx.browser.gesperrt)):
            print(f"robots.txt sperrt (im Browser nicht geladen): {url}", flush=True)
        # >>> AGY [2026-12-17] Tagesaktuelle Gehaltsskalen (UN/ICSC, OneHR Wien, EU-Statut, EZB) & Detail-Gehälter aktualisieren
        t_sal = time.time()
        try:
            sal_msg, skalen_fehler = salary.run_enrichment(ctx.data / "jobs.json", ctx.data / "pipeline/salary_scales.json", ctx.http.robots)
            ctx.teile.update({f"gehaelter/{salary.SKALA_NAME[k]}": {"fehler": v, "warnung": ""} for k, v in skalen_fehler.items()})
            report.append(("gehaelter", "ok", sal_msg, time.time() - t_sal))
        except Exception as e:
            report.append(("gehaelter", "übersprungen", f"Gehalt-Aktualisierung: {e!r}", time.time() - t_sal))
        print(f"[{report[-1][1]:>12}] gehaelter ({report[-1][3]:.0f} s): {report[-1][2][:400]}", flush=True)
        # <<< AGY
        fin_ok, fin_out = True, ""
        try:
            fin_out = ctx.tool("finalize", RUNDATE)
        except SourceError as e:
            fin_ok, fin_out = False, str(e)
        print(fin_out)
        write_report(report, fin_ok, fin_out, dry)
        teile = melden.ergebnisse(report, ctx.teile)
        for name, t in sorted(teile.items()):
            if t["fehler"] or t["warnung"]:
                print(melden.warnung(name, t), flush=True)
        if fin_ok and not dry:
            melden.fortschreiben(ROOT / melden.STATUS, teile, RUNDATE, voll=not want, nachholen="--nachholen" in argv,
                                 zeit=datetime.datetime.now(VIE).isoformat(timespec="seconds"))
        if not fin_ok:
            return 1
        return 2 if any(r[1] != "ok" for r in report) else 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


def lehrangaben(ctx) -> tuple[str, str, str, float]:
    """Angaben der Lehr-, Ausbildungs- und Quereinstiegsstellen nachführen. Ein Fehler hier lässt die Stellen unverändert."""
    t0 = time.time()
    try:
        return lehre_abruf.NAME, "ok", lehre_abruf.lauf(ctx, ctx.data / "jobs.json"), time.time() - t0
    except Exception as e:
        return lehre_abruf.NAME, "übersprungen", f"Lehrangaben: {e!r}\n{traceback.format_exc()[-1500:]}", time.time() - t0


def write_report(report, fin_ok, fin_out, dry):
    skipped = [r for r in report if r[1] != "ok"]
    L = [f"# Tageslauf {RUNDATE}", ""]
    if dry:
        L.append("**Probelauf (--dry-run): Abgleich und finalize liefen auf Kopien, das Repository ist unverändert.**\n")
    L.append(f"- Quellen: {len(report)}, davon übersprungen: {len(skipped)}")
    L.append(f"- finalize: {'ok' if fin_ok else 'FEHLER – nichts gespeichert'}")
    L.append(f"- Dauer der Abrufe: {sum(r[3] for r in report):.0f} s\n")
    if skipped:
        L += ["## Übersprungene Quellen (Daten unverändert)", ""]
        for n, _, t, _ in skipped:
            L.append(f"### {n}\n```\n{t.strip()[:3000]}\n```")
        L.append("")
    L += ["## Quellen", "", "| Quelle | Status | Sekunden | Ergebnis |", "|---|---|---:|---|"]
    for n, st, t, sec in report:
        first = t.strip().splitlines()[0][:200] if t.strip() else ""
        L.append(f"| {n} | {st} | {sec:.0f} | {first.replace('|', '/')} |")
    L += ["", "## Details", ""]
    for n, st, t, _ in report:
        if st == "ok" and t.strip():
            L.append(f"### {n}\n```\n{t.strip()[:6000]}\n```")
    L += ["", "## finalize", "```", fin_out.strip()[:8000], "```", ""]
    (ROOT / (PROBE_BERICHT if dry else BERICHT)).write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
