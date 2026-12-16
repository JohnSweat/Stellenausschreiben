# >>> AGY [2026-12-16] Big 4 Österreich (Deloitte, EY, KPMG, PwC)
"""Big 4 Österreich (Deloitte, EY, KPMG, PwC) für RecordGroup("big4", "manual:Big 4", [...]).

Jede Funktion bekommt ctx (ctx.http, ctx.browser) und liefert eine Liste von Datensätzen via traeger.rec(...).
Vertrag: eine leere Liste nur, wenn das Portal/die API selbst 0 Stellen meldet; sonst SourceError.
SmartRecruiters (Deloitte): api.smartrecruiters.com/robots.txt sperrt Programme (Ausnahme wie firms.py:_sr,
Entscheidung des Nutzers am 15.12.2026 für private Nutzung -> check_robots=False).
"""
from __future__ import annotations

import datetime
import html
import json
import re

from .common import SourceError, clean, iso_vienna, parse_date, successfactors, today
from .traeger import INITIATIV, rec


def _de_city(s: str) -> str:
    s = clean(s)
    s = re.sub(r"\bVienna\b", "Wien", s)
    return s


def _ey_ort(o: str) -> str:
    o = _de_city(o)
    o = re.sub(r"\bWien,\s*Wien\b", "Wien", o)
    o = re.sub(r",\s*AT(?:,\s*\d{4})?\b", "", o)
    o = re.sub(r"\s*\+(\d+)\s*more…?", r" (+\1 weitere)", o)
    return clean(o) or "Österreich"


def _kpmg_ort(locs) -> str:
    seen, out = set(), []
    for raw in locs or []:
        s = re.sub(r"<[^>]+>", " ", str(raw or ""))
        s = re.sub(r",\s*AUT(?:,\s*\d{4})?\b", "", s)
        s = _de_city(s).strip(" ,")
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    return ", ".join(out) if out else "Österreich"


def _kpmg_date(s: str) -> str:
    s = clean(s)
    if not s:
        return ""
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{2})", s)
    if m:
        try:
            d = datetime.date(2000 + int(m[3]), int(m[2]), int(m[1])).isoformat()
            return d if d <= today() else ""
        except ValueError:
            return ""
    d = parse_date(s)
    return d.isoformat() if d and d.isoformat() <= today() else ""


def _pwc_ort(x: dict) -> str:
    seen, out = set(), []
    primary = clean(x.get("region") or "") or clean(str(x.get("location") or "").split(" - ", 1)[0])
    for part in [primary] + [p.split(" - ", 1)[0] for p in str(x.get("otherlocations") or "").split(",")]:
        c = _de_city(part).strip(" ,")
        if c and c not in seen:
            seen.add(c)
            out.append(c)
    return ", ".join(out) if out else "Österreich"


def deloitte(ctx):
    """Deloitte Österreich über SmartRecruiters-API (check_robots=False wie firms.py:_sr)."""
    raw, off, total = [], 0, None
    while total is None or off < total:
        j = ctx.http.json(
            f"https://api.smartrecruiters.com/v1/companies/DeloitteAT/postings?limit=100&offset={off}",
            check_robots=False,
        )
        if not isinstance(j, dict) or "totalFound" not in j or not isinstance(j.get("content"), list):
            raise SourceError("Deloitte: unerwartete SmartRecruiters-Antwort")
        total = int(j["totalFound"])
        batch = j["content"]
        if not batch:
            break
        raw.extend(batch)
        off += len(batch)
    if total is None:
        raise SourceError("Deloitte: totalFound fehlt")
    if len(raw) != total:
        raise SourceError(f"Deloitte: {len(raw)} gelesen, API meldet {total}")
    out = []
    for x in raw:
        jid = str(x.get("id") or "").strip()
        t = html.unescape(clean(x.get("name") or ""))
        if not jid or not t:
            continue
        loc = x.get("location") or {}
        city = _de_city(loc.get("city") or "") or "Österreich"
        mode = "Remote" if loc.get("remote") else ("Hybrid" if loc.get("hybrid") else "")
        dept = clean((x.get("department") or {}).get("label") or "")
        emp = clean((x.get("typeOfEmployment") or {}).get("label") or "")
        r = rec(
            id=f"deloitte-{jid}",
            t=t,
            d="Deloitte Österreich",
            o=city,
            a=emp,
            m=mode,
            b=dept,
            g="Deloitte Österreich",
            l=f"https://jobs.smartrecruiters.com/DeloitteAT/{jid}",
            bef=bool(re.search(r"Praktik|Intern|Trainee", emp, re.I)),
        )
        pd = iso_vienna(x.get("releasedDate"))
        if pd:
            r["pd"] = pd
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


def ey(ctx):
    """EY Österreich über SAP SuccessFactors (careers.ey.com, Land AT)."""
    rows = successfactors(ctx.http, "https://careers.ey.com", "/ey/search/?q=&optionsFacetsDD_country=AT")
    out = []
    for x in rows:
        t = html.unescape(clean(x["t"]))
        l = html.unescape(x["l"])
        b = clean(x.get("dept") or x.get("fac") or "")
        r = rec(
            id=f"ey-{x['id']}",
            t=t,
            d="EY Österreich",
            o=_ey_ort(x["o"]),
            b=b,
            g="EY Österreich",
            l=l,
        )
        if x.get("date") and parse_date(x["date"]):
            r["pd"] = parse_date(x["date"]).isoformat()
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


def kpmg(ctx):
    """KPMG Österreich über SuccessFactors CSB im Browser (Antworten von /services/recruiting/v1/jobs mitschneiden)."""
    base = "https://bewerbung.kpmg.at/go/Alle-Stellen/9402055/"
    pg = ctx.browser.page("about:blank", 100)
    pages = []

    def on_resp(resp):
        if "/services/recruiting/v1/jobs" in resp.url and resp.status == 200:
            try:
                pages.append(resp.json())
            except Exception:
                pass

    pg.on("response", on_resp)
    by_id, total, page_size = {}, None, None
    try:
        for pn in range(40):
            before = len(pages)
            pg.goto(f"{base}?pageNumber={pn}&sortBy=date", wait_until="domcontentloaded", timeout=90_000)
            for _ in range(40):
                if len(pages) > before:
                    break
                pg.wait_for_timeout(400)
            if len(pages) == before:
                raise SourceError(f"KPMG: Seite {pn} lieferte keine Job-Antwort")
            j = pages[-1]
            if not isinstance(j, dict) or j.get("totalJobs") is None:
                raise SourceError(f"KPMG: totalJobs fehlt auf Seite {pn}")
            total = int(j["totalJobs"])
            if total == 0:
                return []
            batch = j.get("jobSearchResult") or []
            if not batch:
                break
            if page_size is None:
                page_size = len(batch)
            for item in batch:
                row = item.get("response") if isinstance(item, dict) else None
                if isinstance(row, dict) and row.get("id") is not None:
                    by_id[str(row["id"])] = row
            if (pn + 1) * page_size >= total or len(by_id) >= total:
                break
    finally:
        pg.close()
    if total is None:
        raise SourceError("KPMG: Gesamtzahl nicht lesbar")
    if len(by_id) != total:
        raise SourceError(f"KPMG: {len(by_id)} Stellen gelesen, Portal meldet {total}")
    out = []
    for jid, row in by_id.items():
        t = html.unescape(clean(row.get("unifiedStandardTitle") or ""))
        if not t:
            continue
        loc_code = (row.get("supportedLocales") or ["de_DE"])[0]
        ut = html.unescape(str(row.get("urlTitle") or row.get("unifiedUrlTitle") or "")).strip("/")
        link = f"https://bewerbung.kpmg.at/job/{ut}/{jid}-{loc_code}" if ut else base
        b = ", ".join(clean(v) for v in (row.get("cust_function") or []) if clean(v))
        r = rec(
            id=f"kpmg-{jid}",
            t=t,
            d="KPMG Österreich",
            o=_kpmg_ort(row.get("jobLocationShort")),
            b=b,
            g="KPMG Österreich",
            l=link,
        )
        pd = _kpmg_date(row.get("unifiedStandardStart") or "")
        if pd:
            r["pd"] = pd
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


def pwc(ctx):
    """PwC Österreich: eingebettetes var jsondata = [...] aus der Suchergebnisseite per HTTP."""
    url = "https://www.pwc.at/de/karriere/jobsuche/suchergebnisse.html"
    txt = ctx.http.get(url).text
    m = re.search(r"var\s+jsondata\s*=\s*(\[.*?\])\s*;", txt, re.S)
    if not m:
        raise SourceError("PwC: jsondata im HTML nicht gefunden")
    try:
        arr = json.loads(m[1])
    except json.JSONDecodeError as e:
        raise SourceError(f"PwC: jsondata ungültiges JSON: {e}") from e
    if not isinstance(arr, list) or not arr:
        raise SourceError("PwC: jsondata ist leer")
    seen, out = set(), []
    for x in arr:
        if not isinstance(x, dict):
            continue
        req_id = clean(x.get("jobreqid") or "")
        jid = req_id or clean(x.get("id") or "")
        t = html.unescape(clean(x.get("title") or ""))
        if not jid or not t or jid in seen:
            continue
        seen.add(jid)
        tt = clean(x.get("timetype") or "")
        a = {"Full time": "Vollzeit", "Part time": "Teilzeit"}.get(tt, tt)
        b = clean(x.get("tlos") or x.get("los") or "")
        apply_url = html.unescape(clean(x.get("apply") or "")).removesuffix("/apply")
        link = f"https://www.pwc.at/de/karriere/jobsuche/stellenbeschreibung.html?wdjobreqid={req_id}" if req_id else apply_url
        bef = bool(re.search(r"Intern|Trainee|Praktik", f"{x.get('jobtype') or ''} {x.get('grade') or ''}", re.I))
        r = rec(
            id=f"pwc-{jid}",
            t=t,
            d="PwC Österreich",
            o=_pwc_ort(x),
            a=a,
            b=b,
            g="PwC Österreich",
            l=link,
            bef=bef,
        )
        d = parse_date(x.get("date"))
        if d:
            r["pd"] = d.isoformat()
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)
    if not out:
        raise SourceError("PwC: keine verwertbaren Stellen in jsondata")
    return out
# <<< AGY
