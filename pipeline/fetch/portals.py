"""Bund, Stadt Wien, EU-Portal, EZB, EIB: die JavaScript-Snippets aus dem RUNBOOK laufen unverändert
in einem Headless-Chromium (Playwright), im Tab der jeweiligen Domain – genau wie bisher im Browser der Desktop-App."""
from __future__ import annotations

import json

from .common import SourceError, js, poll, vollstaendig, zahl

BUND_URL = "https://bund.jobboerse.gv.at/sap/bc/jobs/#/"
WIEN_URL = "https://jobs.wien.gv.at/stellenangebote/"
EU_URL = "https://eu-careers.europa.eu/jobs_en"
ECB_URL = "https://talent.ecb.europa.eu/careers/SearchJobs"
EIB_URL = "https://erecruitment.eib.org/psc/hr/EIBJOBS/CAREERS/c/HRS_HRAM_FL.HRS_CG_SEARCH_FL.GBL?Page=HRS_APP_SCHJOB_FL&Action=U"

_pages = {}


def _page(ctx, url, wait_ms):
    if url not in _pages:
        _pages[url] = ctx.browser.page(url, wait_ms)
    return _pages[url]


def _count_rows(tsv):
    return len([l for l in tsv.splitlines() if l.strip() and not l.startswith("#")])


# ---------- Bund (RUNBOOK 1) ----------
def bund_list(ctx):
    pg = _page(ctx, BUND_URL, 5000)
    tsv = pg.evaluate(js("bund_list"), None)
    return tsv, f"Liste: {_count_rows(tsv)} Stellen, {tsv.splitlines()[0]}", []


def bund_details(ctx, new):
    return _page(ctx, BUND_URL, 5000).evaluate(js("bund_detail"), new)


# ---------- Stadt Wien (RUNBOOK 2) ----------
def wien_list(ctx):
    pg = _page(ctx, WIEN_URL, 4000)
    for attempt in range(2):
        pg.evaluate(js("wien_list"), None)
        st = poll(pg, "({done:window.SWdone,n:Object.keys(window.SW||{}).length,total:window.SWtotal,log:(window.SWlog||[]).filter(x=>/kein|ende/.test(x))})", timeout_s=900)
        if st["n"] and str(st["n"]) == str(st.get("total")):
            break
        if attempt == 0:  # RUNBOOK: Seite neu laden und erneut starten
            pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(4000)
    else:
        raise SourceError(f"Wien-Liste unvollständig: {st}")
    tsv = pg.evaluate("'#total\\t'+window.SWtotal+'\\n'+Object.values(SW).map(r=>r.id+'\\t'+(r.td[1]||'').trim()).join('\\n')")
    return tsv, f"Liste: {st['n']} von {st['total']} Stellen", []


def wien_details(ctx, new):
    pg = _page(ctx, WIEN_URL, 4000)
    pg.evaluate(js("wien_detail"), [str(x) for x in new])
    poll(pg, "({done:!!window.SWDdone,n:Object.keys(window.SWD||{}).length})", timeout_s=60 + 20 * len(new))
    rows = pg.evaluate("Object.values(SWD).map(r=>JSON.stringify(r))")
    bad = [json.loads(r)["id"] for r in rows if not json.loads(r).get("t")]
    if bad:
        raise SourceError(f"Wien-Details ohne Titel: {bad}")
    return "\n".join(rows)


# ---------- EU-Portal (RUNBOOK 3) ----------
def eu_list(ctx):
    pg = _page(ctx, EU_URL, 3000)
    try:
        tsv = pg.evaluate(js("eu_list"), None)
    except Exception as e:
        raise SourceError(f"EU-Liste: {e}")
    info = [l for l in tsv.splitlines() if l.startswith("#")]
    return tsv, f"Liste: {_count_rows(tsv)} Stellen; " + " | ".join(info), []


def eu_details(ctx, new):
    pg = _page(ctx, EU_URL, 3000)
    try:
        rows = pg.evaluate(js("eu_detail"), new)
    except Exception as e:
        raise SourceError(f"EU-Details: {e}") from e
    bad = [json.loads(r)[9] for r in rows.splitlines() if r.strip() and not json.loads(r)[0]]
    if bad:
        raise SourceError(f"EU-Details ohne Titel: {bad}")
    return rows


# ---------- EZB (RUNBOOK 4) und EIB (RUNBOOK 5) ----------
def ecb(ctx):
    kopf, tsv = _page(ctx, ECB_URL, 3000).evaluate(js("ecb_list"), None).split("\n", 1)
    vollstaendig("EZB", _count_rows(tsv), zahl(r"#total\t(\d+)", kopf))
    return tsv


def eib(ctx):
    pg = _page(ctx, EIB_URL, 6000)
    try:
        pg.wait_for_function("document.body.innerText.includes('jobs found')", timeout=60_000)
    except Exception:
        raise SourceError("EIB: Text 'jobs found' erscheint nicht – Seite geändert oder gesperrt")
    tsv = pg.evaluate(js("eib_list"), None)
    vollstaendig("EIB", _count_rows(tsv), zahl(r"(\d+)\s+jobs found", pg.inner_text("body")))
    return tsv
