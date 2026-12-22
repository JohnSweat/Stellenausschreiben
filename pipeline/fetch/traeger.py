"""Teil-Quellen mit fertigen Datensätzen (RUNBOOK 6, 7a, 8 Coinfinity, 11b): Konzerne, Sozialversicherung, Banken,
internationale Organisationen, EU-Einzelquellen, Wohnen & Immobilien.

Jede Funktion bekommt ctx (ctx.http, ctx.browser) und liefert eine Liste von Datensätzen.
Vertrag: eine leere Liste nur, wenn die Seite selbst „keine Stellen“ belegt; sonst SourceError.
Feld _neu_ausfiltern=True: Stelle passt nicht zum Filter der Quelle. Bekannte Stellen bleiben trotzdem
(gleiches Verhalten wie bisher), neue werden nicht aufgenommen.
"""
from __future__ import annotations

import html
import json
import re
import urllib.parse

from bs4 import BeautifulSoup

from .common import SourceError, clean, csb_jobs, dmy, iso_vienna, jsonld_jobposting, parse_date, successfactors, vollstaendig, warte_auf, zahl
from . import cat

INITIATIV = re.compile(r"Initiativ|Inititiativ|Unsolicited|Open Application|Spontaneous Application", re.I)


def rec(**kw):
    base = dict(id="", t="", d="", f="", o="", a="", m="", b="", s="", u="", bef=False, c="", g="", l="")
    base.update({k: v for k, v in kw.items() if v is not None})
    base["t"] = clean(base["t"])
    if not base["c"]:
        base["c"] = cat.guess(base["t"])
    if not base["bef"]:
        base["bef"] = bool(re.search(r"\bbefristet|Karenz|Praktik|Ferial|Studentenjob|Student Job|Summer Analyst|Internship|Trainee", base["t"] + " " + base["u"] + " " + base["m"], re.I))
    return base


def slug(s, n=60):
    s = s.lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:n]


def _sf(ctx, base, query, pre, **fields):
    """SuccessFactors-Liste -> Datensätze. fields: d, g, b, keep (Funktion für Filter), drop_initiativ."""
    keep = fields.pop("keep", None)
    fixed = set(fields)
    out = []
    for x in successfactors(ctx.http, base, query):
        r = rec(id=f"{pre}-{x['id']}", t=x["t"], l=x["l"], **dict(fields, o=fields["o"] if "o" in fixed else _ort(x["o"])))
        if x.get("date") and parse_date(x["date"]):
            r["pd"] = parse_date(x["date"]).isoformat()
        if (keep and not keep(x)) or INITIATIV.search(x["t"]):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


def _ort(o):
    o = clean(o)
    return "Wien" if re.fullmatch(r"(Wien|Vienna)(, (AT|Austria|Österreich))?(, \d{4})?", o) else o


# ---------- Internationale Organisationen Wien (11b.2) ----------
def un(ctx):
    body = {"filterConfig": {"ds": ["VIENNA"]}, "pagination": {"page": 0, "itemPerPage": 50, "sortBy": "startDate", "sortDirection": -1}}
    j = ctx.http.post("https://careers.un.org/api/public/opening/jo/list/filteredV2/en", json=body).json()
    lst, cnt = j["data"]["list"], j["data"]["count"]
    vollstaendig("UN", len(lst), cnt)
    out = []
    for x in lst:
        dept = clean(x.get("dept", {}).get("name") if isinstance(x.get("dept"), dict) else x.get("deptName") or x.get("dept") or "")
        lvl = clean(x.get("jobLevel") or x.get("level") or "")
        t = clean(x.get("postingTitle") or x.get("jobTitle"))
        r = rec(id=f"un-{x['jobId']}", t=t, d=" · ".join(v for v in [dept, lvl] if v) or "Vereinte Nationen (Wien)", o="Wien", b=dept,
                g="UN Wien / UNODC (UNO-City)", l=f"https://careers.un.org/jobSearchDescription/{x['jobId']}?language=en",
                f=dmy(parse_date(x.get("endDate"))), pd=iso_vienna(x.get("startDate")), u="befristet", bef=True)
        out.append(r)
    return out


def unido(ctx):
    return _sf(ctx, "https://careers.unido.org", "/search/?q=&locationsearch=Vienna", "unido", d="UNIDO (Wien)", b="UNIDO", g="UNIDO (UNO-City Wien)")


def ofid(ctx):
    return _sf(ctx, "https://careers.opecfund.org", "/go/VACANCIES/818602/", "ofid", d="OPEC Fund (OFID · Wien)", b="OPEC Fund",
               g="OPEC Fund – Entwicklungsbank (Wien)")


def osce(ctx):
    """OSZE: 10 Stellen je Seite. Die Suche bekommt beim ersten Aufruf eine Nummer (/jobs/search/<nr>), weitere Seiten: …/page2."""
    r = ctx.http.get("https://vacancies.osce.org/jobs/search/")
    out, total = {}, None
    for page in range(1, 40):
        if page > 1:
            r = ctx.http.get(f"{such_url}/page{page}")
        s = BeautifulSoup(r.content, "lxml")
        if page == 1:
            such_url = r.url.rstrip("/")
            n = s.select_one(".total_results")
            total = zahl(r"(\d+)", n.get_text()) if n else None
        rows = s.select('[id^="job_list_"]')
        before = len(out)
        for row in rows:
            a = row.select_one("a.job_link[href]")
            if not a:
                raise SourceError("OSZE: Zeile ohne Stellen-Link – Seite geändert")
            h = urllib.parse.urljoin("https://vacancies.osce.org/", a["href"])
            loc = row.select_one(".location")
            o = clean(loc.get_text(" ")) if loc else ""
            out[row["id"]] = rec(id="osce-" + urllib.parse.unquote(h.rsplit("/", 1)[-1])[:90], t=a.get_text(" "), d="OSZE / OSCE", b="OSCE",
                                 g="OSZE / OSCE (Wien & Missionen)", o=re.sub(r"\bVienna\b", "Wien", o), l=h, u="befristet", bef=True)
        if total is None or len(out) >= total or len(out) == before:
            break
    vollstaendig("OSZE", len(out), total)
    return list(out.values())


# ---------- EU-Einzelquellen (RUNBOOK 6, 11b.1) ----------
def europol(ctx):
    pg = ctx.browser.page("https://www.europol.europa.eu/work-with-us/careers/open-vacancies", 1000)
    try:
        warte_auf(pg, "() => document.querySelector('a[href*=\"open-vacancies/vacancy/\"]')")
        s = BeautifulSoup(pg.content(), "lxml")
    finally:
        pg.close()
    out = []
    for a in s.select('a[href*="open-vacancies/vacancy/"]'):
        p = a
        for _ in range(3):
            p = p.parent
        txt = p.get_text("\n", strip=True)
        g = lambda k: clean((re.search(k + r"\n([^\n]+)", txt) or [None, ""])[1])
        ref = g("Reference number")
        num = re.search(r"/vacancy/(\d+)", a["href"])[1]
        out.append(rec(id=f"europol-{num}", t=clean(a.get_text(" ")) or txt.split("\n")[0], d=" · ".join(v for v in ["Europol", g("Contract type"), ref] if v),
                       f=dmy(parse_date(g("Deadline"))), o="Den Haag, Niederlande", b=re.sub(r"^\d+\s+", "", g("Department")),
                       g="Europol (Den Haag)", l=urllib.parse.urljoin("https://www.europol.europa.eu/", a["href"]), bef=True))
    if not out and "Vacancy list" not in s.get_text():
        raise SourceError("Europol: keine Stellen und keine Liste gefunden")
    return out


def esm(ctx):
    s = ctx.http.soup("https://www.esm.europa.eu/careers/vacancies")
    out = []
    for a in s.select('a[href*="/careers/vacancies/"]'):
        m = re.search(r"/careers/vacancies/(\d+)$", a["href"])
        if not m:
            continue
        txt = a.get_text("\n", strip=True)
        lines = [l for l in txt.split("\n") if l.strip()]
        typ = lines[1] if len(lines) > 1 else ""
        f = parse_date((re.search(r"Deadline:\s*([^\n]+)", txt) or [None, ""])[1])
        out.append(rec(id=f"esm-{m[1]}", t=lines[0], d="ESM · Luxemburg", f=dmy(f), o="Luxemburg", a="Vollzeit" if "FULL TIME" in txt else "",
                       b="ESM", u="befristet" if re.search(r"INTERIM|TRAINEE|temporary", txt, re.I) else "", g="ESM – Stabilitätsmechanismus (Luxemburg)",
                       l=urllib.parse.urljoin("https://www.esm.europa.eu/", a["href"])))
        if typ == "TRAINEE":
            out[-1]["c"] = "Praktikum & Lehre"
    knopf = s.select_one(".load-more-elements[data-items-per-page]")  # „Show more vacancies“ steht auch bei 3 Stellen auf der Seite
    if knopf and len(out) >= int(knopf["data-items-per-page"]):
        raise SourceError(f"ESM: {len(out)} Stellen gelesen, die erste Seite ist voll – weitere Stellen möglich")
    if not out and not re.search(r"no (open )?vacanc|currently no", s.get_text(" "), re.I):
        raise SourceError("ESM: keine Stellen und kein Hinweis „no vacancies“")
    return out


def eppo(ctx):
    pg = ctx.browser.page("https://www.eppo.europa.eu/careers/vacancies_en", 1000)
    try:
        warte_auf(pg, "() => /Consultations \\(\\d+\\)|No results have been found/.test(document.body.innerText)")
        html, txt = pg.content(), pg.inner_text("body")
    finally:
        pg.close()
    s = BeautifulSoup(html, "lxml")
    out = []
    for a in s.select('main a[href*="/careers/"]'):
        h = a.get("href", "")
        if re.search(r"/careers/vacancies_[a-z]{2}$|/careers_[a-z]{2}$|/careers/?$", h):
            continue
        if re.search(r"vacanc|selection|/jobs?/", h):
            out.append(rec(id="eppo-" + slug(h.rsplit("/", 1)[-1]), t=a.get_text(" "), d="EPPO", o="Luxemburg",
                           g="EPPO – Europäische Staatsanwaltschaft (Luxemburg)", l=urllib.parse.urljoin("https://www.eppo.europa.eu/", h), bef=True))
    vollstaendig("EPPO", len({x["id"] for x in out}), 0 if "No results have been found" in txt else zahl(r"Consultations \((\d+)\)", txt))
    return out


def fra(ctx):
    pg = ctx.browser.page("https://fra.gestmax.eu/search", 1000)
    try:
        warte_auf(pg, "() => document.querySelector('#pager-total-results') || /No jobs match/.test(document.body.innerText)")
        html, txt = pg.content(), pg.inner_text("body")
    finally:
        pg.close()
    s = BeautifulSoup(html, "lxml")
    out = []
    for a in s.select('a[href*="/job"], a[href*="vacancy"]'):
        h = urllib.parse.urljoin("https://fra.gestmax.eu/", a["href"])
        if re.search(r"/search|alert|account", h):
            continue
        out.append(rec(id="fra-" + slug(h.rsplit("/", 2)[-2] + "-" + h.rsplit("/", 1)[-1], 50), t=a.get_text(" "), d="FRA", o="Wien",
                       g="FRA – Grundrechteagentur (Wien)", l=h, bef=True))
    n = s.select_one("#pager-total-results")
    vollstaendig("FRA", len({x["id"] for x in out}), 0 if "No jobs match" in txt else zahl(r"(\d+)", n.get_text()) if n else None)
    return out


# ---------- Wohnen & Immobilien (7a, 11b.5) – nur Dienstort Wien ----------
WIEN_ORT = re.compile(r"Wien|Vienna|\b1[0-2]\d0\b")


def wwhb(ctx):
    out = []
    for x in successfactors(ctx.http, "https://jobs.hausbetreuung-wien.at", "/search/?q="):
        out.append(rec(id=f"wwhb-{x['id']}", t=x["t"], d="Wiener Wohnen Hausbetreuung", o=_ort(x["o"]) or "Wien", b="Wohnen & Immobilien",
                       g="Wiener Wohnen Hausbetreuung GmbH (Wien)", l=x["l"]))
    return out


WRWKS_KEEP = re.compile(r"Bau|Sanierung|ÖBA|HKLS|Dekarbon|Brandschutz|Rechnungsprüf|Recht|Jurist|Bauherr|Techni", re.I)
WRWKS_DROP = re.compile(r"Software|DevOps|Product Owner|Digitalisier|Digital Office|Lehrlingsbetreu", re.I)


def wrwks(ctx):
    r = ctx.http.get("https://www.wrwks.at/wp-json/wp/v2/job?per_page=100")
    arr = r.json()
    vollstaendig("WrWKS", len(arr), zahl(r"(\d+)", r.headers.get("X-WP-Total")))
    out = []
    for x in arr:
        t = BeautifulSoup(x["title"]["rendered"], "lxml").get_text()
        r = rec(id=f"wrwks-{x['slug']}", t=t, d="Wiener Wohnen Kundenservice", o="Wien", b="Wohnen & Immobilien",
                g="Wiener Wohnen Kundenservice GmbH – WrWKS (Wien)", l=x.get("link") or f"https://www.wrwks.at/job/{x['slug']}/", pd=x["date"][:10])
        if not WRWKS_KEEP.search(t) or WRWKS_DROP.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


def umantis(ctx, start_url, link_re=r"/Vacancies/(\d+)/Description/"):
    """Umantis-Stellenliste über alle Seiten (data-pagination-next-href). -> [(nr, titel, kontexttext, link)]"""
    out, url, seen_pages = {}, start_url, set()
    while url and url not in seen_pages and len(seen_pages) < 30:
        seen_pages.add(url)
        r = ctx.http.get(url)
        s = BeautifulSoup(r.content, "lxml")
        for a in s.select('a[href*="/Vacancies/"]'):
            m = re.search(link_re, a.get("href", ""))
            if not m or m[1] in out:
                continue
            p = a
            for _ in range(4):
                p = p.parent
            out[m[1]] = (m[1], clean(a.get_text(" ")), p.get_text("\n", strip=True), urllib.parse.urljoin(start_url, a["href"]))
        nxt = s.select_one("[data-pagination-next-href]")
        url = urllib.parse.urljoin(start_url, nxt["data-pagination-next-href"].replace("&amp;", "&")) if nxt else None
    return list(out.values())


def big(ctx):
    out = []
    for nr, t, txt, l in umantis(ctx, "https://jobs.big.at/Jobs/1?lang=ger&Reset=G"):
        r = rec(id=f"big-{nr}", t=t, d=f"BIG · Ref. {nr}", o="Wien", b="Wohnen & Immobilien", g="BIG – Bundesimmobiliengesellschaft (Wien)",
                l=f"https://jobs.big.at/Vacancies/{nr}/Description/1")
        ok = WIEN_ORT.search(txt) and re.search(r"Objekt|Facility|Hausverwalt|Immobilien|Bau|Sanier|Kundenbetreu|Recht|Finanz", t + " " + txt, re.I) \
            and not re.search(r"\bIT\b|Informationssicherheit|Konzernstrategie|Initiativ", t)
        if not ok:
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


def sozialbau(ctx):
    s = ctx.http.soup("https://www.sozialbau.at/unternehmen/karriere-bei-uns")
    out = []
    for a in s.select('a[href*="karriere-bei-uns/"]'):
        h = urllib.parse.urljoin("https://www.sozialbau.at/", a["href"])
        out.append(rec(id="sozialbau-" + h.rstrip("/").rsplit("/", 1)[-1], t=a.get_text(" "), d="SOZIALBAU AG", o="Wien", b="Wohnen & Immobilien",
                       g="SOZIALBAU AG – GBV (Wien)", l=h))
    if not out and not re.search(r"keine offene|derzeit keine", s.get_text(" "), re.I):
        raise SourceError("SOZIALBAU: keine Stellen-Links und kein Hinweis „keine offenen Stellen“")
    return out


def onlyfy_zahl(s) -> int | None:
    """„5 Stellen gefunden“ / „2 jobs found“; 0, wenn das Portal selbst „keine Stellen“ sagt."""
    txt = s.get_text(" ")
    n = zahl(r"(\d+)\s+(?:Stellen?\s+gefunden|jobs?\s+found)", txt)
    return 0 if n is None and re.search(r"keine offene|keine Stellen|no open", txt, re.I) else n


def onlyfy(ctx, base, pre, **fields):
    s = ctx.http.soup(base + "/de")
    vollstaendig(base, len({a["href"] for a in s.select('a[href*="/job/"]')}), onlyfy_zahl(s))
    out = []
    for a in s.select('a[href*="/job/"]'):
        parts = [clean(x) for x in a.get_text("|", strip=True).split("|") if clean(x) and clean(x) != "Details"]
        if not parts or INITIATIV.search(parts[0]):
            continue
        jid = a["href"].rstrip("/").rsplit("/", 1)[-1]
        out.append(rec(id=f"{pre}-{jid[:10]}", t=parts[0], o=parts[1] if len(parts) > 1 else "", a=parts[2] if len(parts) > 2 else "",
                       l=f"{base}/en/job/{jid}", **fields))
    return out


def oesw(ctx):
    return onlyfy(ctx, "https://oesw-gruppe.onlyfy.jobs", "oesw", d="ÖSW Konzern", b="Wohnen & Immobilien",
                  g="ÖSW – Österreichisches Siedlungswerk (Wien)")


# ---------- Konzerne & Stadt (11b.4) ----------
def _sal(html):
    m = re.search(r"(?:€|EUR)\s?(\d{1,3}(?:\.\d{3})*,\d{2})", BeautifulSoup(html or "", "lxml").get_text(" "))
    return f"€ {m[1]}" if m else ""


def wstw(ctx):
    out = {}
    for url in ("https://jobs.wienerstadtwerke.at/jobPublication/list.json",
                "https://jobs.wienerstadtwerke.at/de/p/WienerNetze/jobPublication/list.json"):
        for x in ctx.http.json(url):
            jo = x.get("jobOpening") or {}
            comp = clean((jo.get("company") or {}).get("name") or (jo.get("orgUnit") or {}).get("name"))
            wt = ", ".join(clean(w.get("name")) for w in jo.get("workingTimes") or [] if isinstance(w, dict) and w.get("name"))
            cats = ", ".join(clean(c.get("name")) for c in jo.get("categories") or [] if isinstance(c, dict) and c.get("name"))
            loc = clean(jo.get("location"))
            cp = (jo.get("contractPeriod") or {}).get("name") or ""
            rc = x.get("renderedContent") or {}
            sal = _sal(" ".join((rc.get(k) or {}).get("body") or "" for k in ("weOffer", "position", "additionalInformation")))
            r = rec(id=f"wstw-{x['id']}", t=x.get("position") or jo.get("name"), d=comp, o=f"Wien ({loc})" if loc else "Wien", m=wt, b=cats,
                    u="" if cp in ("", "unbefristet") else cp, bef=cp not in ("", "unbefristet"), g=comp, l=x.get("jobPublicationURL"),
                    f=dmy(parse_date(x.get("endDate"))) if x.get("endDate") else "", pd=iso_vienna(jo.get("createdDate")))
            if sal:
                r["sal"] = sal
            out[r["id"]] = r
    if not out:
        raise SourceError("Wiener Stadtwerke: leere Liste")
    return list(out.values())


def wienholding(ctx):
    s = ctx.http.soup("https://who-rexx.wienholding.at/de/")
    out = {}
    for a in s.select('a[href*="yid="]'):
        y = re.search(r"yid=(\d+)", a["href"])[1]
        if y in out or INITIATIV.search(a.get_text()):
            continue
        row = a.find_parent("tr") or a.parent
        cells = [clean(c.get_text(" ")) for c in row.find_all("td")] if row.name == "tr" else []
        out[y] = rec(id=f"wh-{y}", t=a.get_text(" "), d=cells[1] if len(cells) > 1 else "Wien Holding", o="Wien",
                     g=cells[1] if len(cells) > 1 else "Wien Holding", l=f"https://www.wienholding.at/Karriere/Stellenangebote?sel_language=de&yid={y}")
    if not out:
        raise SourceError("Wien Holding: keine Stellen-Links (yid=) gefunden")
    return list(out.values())


def brz(ctx):
    from .aufsicht import erecruiter_list
    out = []
    for x in erecruiter_list(ctx.http, "https://www.brz-jobs.at/Jobs"):
        out.append(rec(id=f"brz-{x['Id']}", t=x["Title"], d="BRZ – Bundesrechenzentrum", o=clean(x.get("Location")) or "Wien", b="IT",
                       g="BRZ – Bundesrechenzentrum", l=f"https://www.brz-jobs.at/Job/{x['Id']}/{x.get('UrlEncodedTitle', '')}",
                       pd=iso_vienna((x.get("OnlineDateCorrected") or "").strip("/Date()"))))
    return out


def oebb(ctx):
    html = ctx.http.get("https://jobfeed.oebb.at/?language=de").text
    # Die Stellen stehen in <template>-Elementen; deren Text liefert BeautifulSoup sonst nicht.
    s = BeautifulSoup(re.sub(r"<(/?)template\b", r"<\1div", html), "lxml")
    out = []
    for p in s.select("[data-posting]"):
        a = p.select_one("a[href]")
        h = urllib.parse.urljoin("https://jobfeed.oebb.at/", a["href"])
        uid = re.search(r"/([0-9a-f\-]{36})", h)[1]
        t = p.select_one(".posting-title")
        out.append(rec(id=f"oebb-{uid}", t=t.get_text(" ") if t else a.get_text(" "), d="ÖBB", o=clean((p.select_one("span.me-2") or a).get_text(" ")),
                       g="ÖBB", l=h))
    vollstaendig("ÖBB", len({x["id"] for x in out}), zahl(r"(\d[\d.]*)\s+Stellen\b", s.get_text(" ")))
    return out


def oebb_details(ctx, recs):
    """Für neue ÖBB-Stellen: Gesellschaft und KV-Jahresgehalt von der Detailseite (wie AGY-Erfassung)."""
    for r in recs:
        try:
            html = ctx.http.get(r["l"]).text
        except SourceError:
            continue
        txt = BeautifulSoup(html, "lxml").get_text("\n", strip=True)
        m = re.search(r"\b(ÖBB[- ][A-Za-zÄÖÜäöü.\- ]+?(?:AG|GmbH|Holding AG))\b", txt)
        if m:
            r["d"] = r["g"] = clean(m[1])
        m = re.search(r"(?:€|EUR)\s?(\d{1,3}(?:\.\d{3})*,\d{2})[^\n]{0,40}(?:jährlich|Jahr|brutto pro Jahr)", txt)
        if m:
            r["sal"] = f"€ {m[1]} /Jahr"
    return recs


def oebb_orte(ctx, recs):
    """Bei „N Standorte verfügbar“ die Einzelorte von der Detailseite holen (Feld orte, liest die Ortsregel).
    Nur bei genau N gefundenen Orten übernehmen; sonst bleibt der Ort ungenau und die Ortsregel meldet „unklar“."""
    for r in recs:
        m = re.match(r"(\d+)\s+Standorte\s+verfügbar", r["o"])
        if not m:
            continue
        try:
            html = ctx.http.get(r["l"]).text
        except SourceError:
            continue
        zeilen = BeautifulSoup(html, "lxml").get_text("\n", strip=True).splitlines()
        orte = list(dict.fromkeys(x[1] for z in zeilen if (x := re.fullmatch(r"([^,]{2,60}, [^,]{2,40}), Österreich", z.strip()))))
        if len(orte) == int(m[1]):
            r["orte"] = "; ".join(orte)
    return recs


def verbund(ctx):
    out, page, pages = [], 1, 1
    while page <= pages and page <= 20:
        j = ctx.http.json(f"https://jobs.verbund.com/api/joblist/GetJobs?culture=de-AT&currentPage={page}")["data"]
        pages, total = int(j["pages"]), int(j["resultsCount"])
        for x in j["jobs"]:
            sl = x["link"].rstrip("/").rsplit("/", 1)[-1]
            out.append(rec(id="verbund-" + sl[:60], t=x["title"], d="VERBUND", o=", ".join(x.get("locations") or []), b=x.get("type") or "",
                           g="VERBUND", l=x["link"]))
        page += 1
    vollstaendig("VERBUND", len({x["l"] for x in out}), total)
    return out


def csb(ctx, url, pre, **fields):
    """SAP SuccessFactors Career Site Builder -> Datensätze."""
    out = []
    for x in csb_jobs(ctx, url):
        t = html.unescape(clean(x.get("unifiedStandardTitle")))
        if not t:
            raise SourceError(f"{url}: Stelle {x['id']} ohne Titel")
        pfad = html.unescape(x.get("urlTitle") or x.get("unifiedUrlTitle") or slug(t)).strip("/")
        r = rec(id=f"{pre}-{x['id']}", t=t, o="; ".join(clean(o).strip(" ,") for o in x.get("jobLocationShort") or []),
                l=urllib.parse.urljoin(url, f"/job/{pfad}/{x['id']}-{(x.get('supportedLocales') or ['de_DE'])[0]}"), **fields)
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


def asfinag(ctx):
    return csb(ctx, "https://karriere.asfinag.at/go/Alle-Stellenangebote/5055101/", "asfinag", d="ASFINAG", g="ASFINAG")


def orf(ctx):
    return csb(ctx, "https://jobs.orf.at/search/?q=&searchResultView=LIST", "orf", d="ORF", g="ORF")


# Post: reine Zustell-, Sortier-, Lager- und Filial-Hilfsjobs nicht neu aufnehmen (RUNBOOK 11b.4)
POST_HILF = re.compile(r"Zusteller|Zustellverst|Sortier|Lager|Logistik|Fahrer|Lenker|Kommissionier|Verlad|Paket|Filiale|Filialleit|Hilfsdienst|"
                       r"Verkaufsberater|Verkaufsexpert|Springer|Housekeeping|Standortleiter|Briefzentrum|Verteilung|Samstag", re.I)
POST_KEEP = re.compile(r"Architekt|Engineer|Entwickler|Developer|IT-|Controller|Finanz|Recht|Compliance|Risk|Revision|Lehrling|Lehre\b", re.I)


def post(ctx):
    out = []
    for r in _sf(ctx, "https://karriere.post.at", "/search/?q=", "post", d="Österreichische Post AG", g="Österreichische Post AG"):
        if "bank99" in r["t"]:
            r["d"] = r["g"] = "bank99"
        if POST_HILF.search(r["t"]) and not POST_KEEP.search(r["t"]):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


def akwien(ctx):
    return _sf(ctx, "https://jobs.akwien.at", "/search/?q=", "akwien", d="Arbeiterkammer Wien", b="AK Wien", g="Arbeiterkammer Wien (AK Wien)")


# ---------- Sozialversicherung (11b.4) ----------
def pva(ctx):
    out = []
    for nr, t, txt, l in umantis(ctx, "https://karriere.pv.at/Jobs/All"):
        out.append(rec(id=f"pva-{nr}", t=t, d="PVA – Pensionsversicherung", o=txt.split("\n")[0], g="PVA – Pensionsversicherung",
                       l=f"https://karriere.pv.at/Vacancies/{nr}/Description/1",
                       u="befristet" if re.search(r"Befristung: Befristet", txt) else "", bef=bool(re.search(r"Befristung: Befristet", txt))))
    return out


def auva(ctx):
    out = []
    for nr, t, txt, l in umantis(ctx, "https://recruitingapp-5637.de.umantis.com/Jobs/All"):
        r = rec(id=f"auva-{nr}", t=t, d="AUVA", o="Österreich", g="AUVA", l=f"https://recruitingapp-5637.de.umantis.com/Vacancies/{nr}/Description/1",
                bef=bool(re.search(r"Befristung: Befristet", txt)))
        m = re.search(r"Online seit:\s*([\d.]+)", txt)
        if m and parse_date(m[1]):
            r["pd"] = parse_date(m[1]).isoformat()
        out.append(r)
    return out


def bvaeb(ctx):
    return _sf(ctx, "https://karriere.bvaeb.at", "/search/?q=", "bvaeb", d="BVAEB", g="BVAEB")


def svs(ctx):
    return _sf(ctx, "https://karriere.svs.at", "/search/?q=", "svs", d="SVS", g="SVS")


def itsv(ctx):
    return _sf(ctx, "https://karriere.itsv.at", "/search/?q=", "itsv", d="ITSV – IT der Sozialversicherung", g="ITSV – IT der Sozialversicherung")


# ---------- AT-Banken (11b.6) ----------
BANK_KEEP = re.compile(r"AML|KYC|Compliance|Risk|Risiko|Audit|Revision|Finan|Accounting|Controll|Tax|Steuer|Treasury|Credit|Kredit|Fraud|"
                       r"\bIT\b|Software|Engineer|Developer|Data|Security|Solution|SAP|Architect|Analyst", re.I)


def erste(ctx):
    return _sf(ctx, "https://erstegroup-careers.com", "/erste-group-austria/search/?q=&locationsearch=Wien", "erste", d="Erste Group", o="Wien",
               b="AT-Banken", g="Erste Group (Wien)", keep=lambda x: BANK_KEEP.search(x["t"] + " " + x["fac"] + " " + x["dept"]))


def rbi(ctx):
    return _sf(ctx, "https://jobs.rbinternational.com", "/search/?q=&locationsearch=Vienna", "rbi", d="RBI – Raiffeisen Bank International", o="Wien",
               b="AT-Banken", g="RBI – Raiffeisen Bank International (Wien)", keep=lambda x: BANK_KEEP.search(x["t"] + " " + x["fac"] + " " + x["dept"]))


# ---------- Coinfinity (RUNBOOK 8) ----------
def coinfinity(ctx):
    s = ctx.http.soup("https://coinfinity.co/karriere")
    out = []
    for h in s.select("h3.careers"):
        t = clean(h.get_text(" "))
        sl = slug(re.sub(r"\s*\((m/w/d|w/m/d)\)", "", t, flags=re.I))
        nxt = h.find_next(string=re.compile(r"Vollzeit|Teilzeit"))
        out.append(rec(id=f"coinfinity-{sl}", t=t, d="Coinfinity (Graz)", o="Graz oder remote", a=clean(nxt) if nxt else "", b="Krypto",
                       g="Coinfinity (Graz)", l="https://coinfinity.co/karriere/"))
    if not out:
        raise SourceError("Coinfinity: keine Stellen (h3.careers) gefunden")
    return out


# ---------- Quellen, deren robots.txt Programme sperrt ----------
# Entscheidung des Nutzers am 15.12.2026: trotzdem abrufen (private Nutzung). Darum hier check_robots=False.

def esma(ctx):
    base = "https://esmacareers.adequasys.com/"
    s = ctx.http.soup(base, check_robots=False)
    out = []
    for a in s.select('a[href*="advertisement_display"]'):
        tr = a.find_parent("tr")
        c = [clean(td.get_text(" ")) for td in tr.find_all("td")]
        nr = re.search(r"id=(\d+)", a["href"])[1]
        t, ct, ref, dl = (c + [""] * 5)[0], (c + [""] * 5)[1], (c + [""] * 5)[2], (c + [""] * 5)[3]
        d = parse_date(dl.replace("/", "."))
        out.append(rec(id=f"esma-{nr}", t=t, d=" · ".join(v for v in ["ESMA", ct, ref] if v), f=dmy(d), o="Paris, Frankreich", b=ct,
                       g="ESMA – Wertpapieraufsicht (Paris)", l=urllib.parse.urljoin(base, a["href"]), bef=True))
    if not out and "Deadline for applications" not in s.get_text():
        raise SourceError("ESMA: Tabelle „Vacancy announcements“ nicht gefunden")
    return out


def oegk(ctx):
    import xml.etree.ElementTree as ET
    r = ctx.http.get("https://recruitingapp-5692.de.umantis.com/XMLExport/180?Key=fbc5aef3-be5f-4726-9e0d-25f122eee1d9", check_robots=False)
    root = ET.fromstring(r.content)
    out = []
    for j in root.findall("job"):
        g = lambda k: clean(j.findtext(k) or "")
        t = g("Jobtitel")
        ct = g("ContractType")
        r = rec(id=f"oegk-{g('StellenID')}", t=t, d="ÖGK", o=g("PlaceOfWork"), m=", ".join(v for v in [g("Employment"), ct] if v), b=g("AreaOfActivity"),
                s=g("StartingDate"), bef=ct.lower() == "befristet", g="ÖGK", l=g("PublicationURL"))
        d = parse_date(g("OnlineSince"))
        if d:
            r["pd"] = d.isoformat()
        out.append(r)
    if not out:
        raise SourceError("ÖGK: XML-Export ohne Stellen")
    return out


def gesiba(ctx):
    """GWT-App: Liste im Browser lesen. Spalten Titel, Ort, Veröffentlicht (yyyy/m/d). Für neue Stellen die UUID
    über einen Klick auf die Zeile aus der Adresse (#position,id=…) lesen."""
    url = "https://gesiba.pi-asp.de/bewerber-web/?companyEid=1&tenant=&lang=AT#positions"
    pg = ctx.browser.page(url, 4000)
    try:
        txt = ""
        for _ in range(45):  # RUNBOOK: anfangs steht kurz „Keine Stellen vorhanden“
            txt = pg.inner_text("body")
            if re.search(r"\d{4}/\d{1,2}/\d{1,2}", txt):
                break
            pg.wait_for_timeout(2000)
        rows = re.findall(r"\n([^\n]+)\n+\s*(Wien[^\n]*|[^\n]+)\n+\s*(\d{4})/(\d{1,2})/(\d{1,2})", "\n" + txt)
        if not rows:
            raise SourceError("GESIBA: keine Stellenzeilen gelesen (Seite leer oder geändert) – nichts geändert")
        out = []
        for t, o, y, m, d in rows:
            t = clean(t)
            if INITIATIV.search(t):
                continue
            uid = ""
            try:
                pg.get_by_text(t, exact=True).first.click()
                pg.wait_for_timeout(1500)
                mm = re.search(r"#position,id=([0-9a-f\-]{36})", pg.url)
                uid = mm[1] if mm else ""
                pg.goto(url); pg.wait_for_timeout(3000)
            except Exception:
                pass
            if not uid:
                raise SourceError(f"GESIBA: Kennung für „{t}“ nicht lesbar")
            out.append(rec(id=f"gesiba-{uid[:8]}", t=t, d="GESIBA", o=clean(o), b="Wohnen & Immobilien",
                           g="GESIBA – Gemeinnützige Siedlungs- und Baugesellschaft (Wien)",
                           l=f"https://gesiba.pi-asp.de/bewerber-web/?companyEid=1&tenant=&lang=AT#position,id={uid}",
                           pd=f"{int(y):04d}-{int(m):02d}-{int(d):02d}"))
        return out
    finally:
        pg.close()
