# >>> AGY [2026-12-17] Paket 1: Internationale Organisationen Wien & EPO (IAEA, CTBTO, ICMPD, OPEC Sekretariat, EPO, IIASA)
"""Zusätzliche internationale Organisationen mit Standort Wien/Umgebung sowie EPO
für RecordGroup("int-org", "manual:Internationale Org.", [...]).

Jede Funktion bekommt ctx (ctx.http, ctx.browser) und liefert eine Liste von Datensätzen via traeger.rec(...).
Vertrag: eine leere Liste nur zurückgeben, wenn das Portal selbst 0 offene Stellen belegt; sonst SourceError.

Quellen & Hinweise zu robots.txt / WAF:
  - iaea:  Taleo REST POST API (iaea.taleo.net, robots.txt -> 404 / erlaubt); Filter auf Österreich (Wien/Seibersdorf) & Homebased.
  - ctbto: SAP SuccessFactors RCM (career2.successfactors.eu, company=ctbtoprepa). Liste über Playwright (JS/JUIC),
           Detailseiten (Frist, Division, Ref.) per HTTP mit check_robots=False (career2.successfactors.eu/robots.txt sperrt /,
           private Nutzung wie esma/oegk/deloitte).
  - icmpd: careers.icmpd.org über Playwright (reines HTTP/requests läuft in Read-Timeout); Filter auf Wien/Österreich/HQ,
           inkl. Detailabruf für Frist, Einheit, Dauer und offizielles Monats-Nettogehalt.
  - opec:  www.opec.org (vacancies-all-nationalities.html & vacancies-opec-nationals.html). Derzeit auf Cloud-/GitHub-Actions-IPs
           durch Cloudflare-WAF (HTTP 403) blockiert -> bricht sauber mit SourceError ab (kein WAF-/CAPTCHA-Bypass).
  - epo:   jobs.epo.org (SAP SuccessFactors CSB) über die JSON-API /services/recruiting/v1/jobs mit check_robots=False
           (robots.txt sperrt /services/, private Nutzung wie esma/oegk/deloitte). Behält Wien + alle europäischen Standorte.
  - iiasa: Offizielle onlyfy-Karriereportale (iiasa.onlyfy.jobs & iiasa-capacity-development.onlyfy.jobs, robots.txt erlaubt
           Crawling explizit). iiasa.ac.at/employment/job-openings selbst liegt hinter Cloudflare Turnstile und bindet genau
           diese onlyfy-Feeds ein.
"""
from __future__ import annotations

import datetime
import json
import math
import re
import urllib.parse

from bs4 import BeautifulSoup

from .common import VIE, SourceError, clean, dmy, parse_date, vollstaendig, warte_auf, zahl
from .traeger import INITIATIV, onlyfy_zahl, rec, slug

IAEA_DEFAULT_PORTAL = "8105100373"
IAEA_SEARCH_URL = "https://iaea.taleo.net/careersection/ex/jobsearch.ftl"
IAEA_API_URL = "https://iaea.taleo.net/careersection/rest/jobboard/searchjobs"

CTBTO_LIST_URL = (
    "https://career2.successfactors.eu/career"
    "?company=ctbtoprepa&career_ns=job_listing_summary&navBarLevel=JOB_SEARCH"
)
CTBTO_DETAIL_BASE = (
    "https://career2.successfactors.eu/career"
    "?career_ns=job_listing&company=ctbtoprepa&navBarLevel=JOB_SEARCH"
    "&rcm_site_locale=en_GB&career_job_req_id="
)

ICMPD_BASE = "https://careers.icmpd.org"

OPEC_URLS = (
    "https://www.opec.org/vacancies-all-nationalities.html",
    "https://www.opec.org/vacancies-opec-nationals.html",
)

EPO_API_URL = "https://jobs.epo.org/services/recruiting/v1/jobs"

IIASA_PORTALS = (
    ("https://iiasa.onlyfy.jobs", "IIASA"),
    ("https://iiasa-capacity-development.onlyfy.jobs", "IIASA Capacity Development"),
)

TALENT_POOL_RE = re.compile(r"Talent\s+Pool|Expression\s+of\s+Interest", re.I)
AT_OR_HOME_RE = re.compile(r"\b(?:Austria|Österreich|Vienna|Wien|Seibersdorf|Laxenburg)\b", re.I)
HOMEBASED_RE = re.compile(r"\b(?:home[-\s]?based|remote)\b", re.I)
ICMPD_HQ_RE = re.compile(r"\b(?:Vienna|Wien|Austria|Österreich|HQ|Headquarters|Remote|Home[-\s]?based)\b", re.I)
CF_BLOCK_RE = re.compile(
    r"Attention Required!\s*\|\s*Cloudflare|Sorry,\s*you have been blocked|"
    r"challenges\.cloudflare\.com|Just a moment\.\.\.|Nur einen Moment",
    re.I,
)


def _norm_grade(s: str) -> str:
    """Normalisiert UN-Stufen wie '(P4)' oder 'G5' -> 'P-4', 'G-5' für salary.py."""
    m = re.search(r"\b(USG|ASG|D-[12]|P-[1-5]|G-[1-7]|L-[1-5]|NO-[A-D])\b", s or "")
    if m:
        return m.group(1)
    m2 = re.search(r"(?<![A-Za-z0-9])([PGDL])([1-7])(?![A-Za-z0-9])", s or "")
    if m2:
        return f"{m2.group(1)}-{m2.group(2)}"
    return ""


def _parse_slash_date(s: str) -> datetime.date | None:
    """Parst Datumsangaben inkl. DD/MM/YYYY und fehlender Leerzeichen wie '17January 2027'."""
    s = clean(s)
    if not s:
        return None
    s = re.sub(r"(\d)([A-Za-z])", r"\1 \2", s)
    if re.search(r"\b\d{1,2}/\d{1,2}/\d{4}\b", s):
        return parse_date(s.replace("/", "."))
    return parse_date(s)


def _parse_day_month(day_s: str, mon_s: str) -> str:
    """Parst Tag + engl. Monatskürzel (z. B. '11', 'Dec') relativ zum Wiener Tagesdatum -> YYYY-MM-DD."""
    now = datetime.datetime.now(VIE).date()
    d = parse_date(f"{day_s} {mon_s} {now.year}")
    if not d:
        return ""
    if (d - now).days > 45:
        d = parse_date(f"{day_s} {mon_s} {now.year - 1}")
    return d.isoformat() if d else ""


def _fmt_eur(val: float) -> str:
    return f"{int(round(val)):,}".replace(",", ".")


# ---------- 1. IAEA (Taleo REST API) ----------

def _iaea_portal_id(ctx) -> str:
    try:
        r = ctx.http.get(IAEA_SEARCH_URL, tries=2)
        m = re.search(r"portal=(\d{6,12})", r.text)
        if m:
            return m.group(1)
    except SourceError:
        pass
    return IAEA_DEFAULT_PORTAL


def _iaea_loc_list(raw) -> list[str]:
    if not raw:
        return []
    if isinstance(raw, list):
        return [clean(x) for x in raw if clean(x)]
    s = str(raw).strip()
    if s.startswith("["):
        try:
            arr = json.loads(s)
            if isinstance(arr, list):
                return [clean(x) for x in arr if clean(x)]
        except json.JSONDecodeError:
            pass
    return [clean(s)] if clean(s) else []


def _iaea_ort(locs: list[str], title: str) -> str | None:
    """Gibt normalisierten Dienstort zurück oder None, wenn weder Österreich noch Homebased."""
    joined = " | ".join(locs)
    if re.search(r"Vienna|Wien", joined, re.I):
        return "Wien"
    if re.search(r"Seibersdorf", joined, re.I):
        return "Seibersdorf bei Wien"
    if re.search(r"Austria|Österreich", joined, re.I):
        return "Österreich"
    if HOMEBASED_RE.search(title) or HOMEBASED_RE.search(joined):
        return "Homebased / Remote"
    return None


def iaea(ctx):
    """IAEA (Internationale Atomenergie-Organisation, UNO-City Wien & Seibersdorf) via Taleo REST API."""
    portal = _iaea_portal_id(ctx)
    headers = {
        "tz": "GMT+01:00",
        "tzname": "Europe/Vienna",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    def seite(nr: int, sortierung: str = "3") -> tuple[dict[str, dict], int, int]:
        """-> (Stellen je jobId, gemeldete Gesamtzahl, Seitengröße)"""
        body = {
            "multilineEnabled": False,
            "sortingSelection": {"sortBySelectionParam": sortierung, "ascendingSortingOrder": "false"},
            "fieldData": {"fields": {"KEYWORD": "", "LOCATION": ""}, "valid": True},
            "filterSelectionParam": {
                "searchFilterSelections": [
                    {"id": i, "selectedValues": []}
                    for i in ("POSTING_DATE", "LOCATION", "JOB_FIELD", "JOB_TYPE", "JOB_SCHEDULE", "JOB_LEVEL")
                ]
            },
            "advancedSearchFiltersSelectionParam": {"searchFilterSelections": []},
            "pageNo": nr,
        }
        j = ctx.http.post(f"{IAEA_API_URL}?lang=en&portal={portal}", json=body, headers=headers).json()
        if not isinstance(j, dict) or j.get("careerSectionUnAvailable"):
            raise SourceError(f"IAEA: Taleo Career Section nicht verfügbar (portal={portal})")
        paging = j.get("pagingData") or {}
        if "totalCount" not in paging or "pageSize" not in paging:
            raise SourceError("IAEA: pagingData.totalCount/pageSize fehlt in Taleo-Antwort")
        stellen = {str(x["jobId"]): x for x in j.get("requisitionList") or []}
        return stellen, int(paging["totalCount"]), int(paging["pageSize"])

    seen, total, groesse = seite(1)
    for page_no in range(2, 30):
        if page_no > math.ceil(total / groesse):
            break
        weitere, total, _ = seite(page_no)
        seen.update(weitere)
    # Der Server zählt mehr Stellen, als er liefert (22.12.2026: 19 gemeldet, 18 geliefert, in jeder Sortierung, auf einer Seite
    # mit Platz für 25). Welche Stelle er meint, sagt er nicht. Nur dieser eine Fall gilt nicht als Abbruch: alles passt auf eine
    # Seite, mindestens eine Stelle ist da, und eine andere Sortierung liefert dieselben Stellen. Er zählt aber nicht als Beleg:
    # Fehlende Stellen verschwinden dann erst nach zwei Tagen.
    if 0 < len(seen) < total <= groesse and seite(1, "2")[0].keys() == seen.keys():
        print(f"  IAEA: Server meldet {total} Stellen, liefert aber in zwei Sortierungen nur {len(seen)}", flush=True)
    else:
        vollstaendig("IAEA", len(seen), total)

    out = []
    for jid, item in seen.items():
        cols = item.get("column") or []
        title = clean(cols[0] if len(cols) > 0 else "")
        locs = _iaea_loc_list(cols[1] if len(cols) > 1 else "")
        dl_raw = clean(cols[2] if len(cols) > 2 else "")
        if not title:
            continue
        ort = _iaea_ort(locs, title)
        if ort is None:
            continue
        cno = clean(item.get("contestNo") or "")
        grade = _norm_grade(title)
        if not grade and re.search(r"\bIntern(?:ship)?\b", title, re.I):
            grade = "I-1"
        elif not grade and re.search(r"\bConsultant\b|\bConsultancy\b", title, re.I):
            grade = "CON"
        d_parts = ["IAEA"]
        if ort == "Seibersdorf bei Wien":
            d_parts.append("Seibersdorf")
        if grade:
            d_parts.append(grade)
        if cno:
            d_parts.append(cno)
        u = "Consultant (befristet)" if grade == "CON" else "befristet"
        out.append(
            rec(
                id=f"iaea-{jid}",
                t=title,
                d=" · ".join(d_parts),
                f=dmy(parse_date(dl_raw)),
                o=ort,
                b="IAEA",
                u=u,
                bef=True,
                g="IAEA (UNO-City Wien)",
                l=f"https://iaea.taleo.net/careersection/ex/jobdetail.ftl?job={jid}&lang=en",
            )
        )
    return out


# ---------- 2. CTBTO (SAP SuccessFactors RCM) ----------

def _ctbto_detail(ctx, req_id: str) -> dict:
    """Liest Frist, Grade, Division und Vacancy Reference von der CTBTO-Detailseite (check_robots=False, s. Modul-Docstring)."""
    url = CTBTO_DETAIL_BASE + req_id
    try:
        r = ctx.http.get(url, check_robots=False, tries=2, timeout=25)
    except SourceError:
        return {}
    soup = BeautifulSoup(r.content, "lxml")
    meta = {}
    for tr in soup.select("tr"):
        cells = [clean(c.get_text(" ")) for c in tr.find_all(["th", "td"], recursive=False)]
        if len(cells) >= 2:
            k = cells[0].rstrip(":").strip().lower()
            v = cells[1].strip()
            if k and v and k not in meta:
                meta[k] = v
    if "deadline for applications" not in meta:
        txt = soup.get_text("\n", strip=True)
        for label in ("Deadline for Applications", "Grade Level", "Division", "Vacancy Reference", "Date of Issuance"):
            m = re.search(rf"{re.escape(label)}\s*:?\s*\n?\s*([^\n]+)", txt)
            if m and label.lower() not in meta:
                meta[label.lower()] = clean(m.group(1))
    return meta


def ctbto(ctx):
    """CTBTO (UNO-City Wien) via SAP SuccessFactors RCM (career2.successfactors.eu, company=ctbtoprepa)."""
    zaehler = r"() => /\d+\s+Jobs?\s+match|no jobs?\s+found|no openings/i.test(document.body.innerText)"
    pg = ctx.browser.page(CTBTO_LIST_URL, 1000)
    try:
        warte_auf(pg, "() => /Search Jobs/.test(document.body.innerText) || document.querySelector(\"input[value='Search Jobs']\")")
        btn = pg.locator("button:has-text('Search Jobs'), input[value='Search Jobs']").first
        if btn.count() > 0:
            btn.click()
            warte_auf(pg, zaehler)

        body_txt = pg.inner_text("body")
        m_tot = re.search(r"(\d+)\s+Jobs?\s+matched your search", body_txt, re.I)
        if not m_tot:
            if re.search(r"0\s+Jobs?\s+match|no jobs?\s+found|no openings", body_txt, re.I):
                return []
            raise SourceError("CTBTO: Suchergebnis-Zähler nicht gefunden (Portal ggf. geändert)")
        total = int(m_tot.group(1))
        if total == 0:
            return []

        found: dict[str, dict] = {}
        for _ in range(25):
            rows = pg.evaluate(
                r"""() => {
                    const out = [];
                    for (const a of document.querySelectorAll('a.jobTitle')) {
                        const tr = a.closest('tr') || a.parentElement;
                        out.push({
                            title: (a.innerText || '').trim(),
                            href: a.href || '',
                            rowText: tr ? (tr.innerText || '').trim() : '',
                        });
                    }
                    return out;
                }"""
            )
            before = len(found)
            for rw in rows:
                m_id = re.search(r"career_job_req_id=(\d+)", rw["href"]) or re.search(r"Requisition ID:\s*(\d+)", rw["rowText"])
                if not m_id:
                    continue
                rid = m_id.group(1)
                found[rid] = rw
            if len(found) >= total or len(found) == before:
                break
            nxt = pg.locator("a[title*='Next Page']:not([aria-disabled='true']), button[title*='Next Page']:not([disabled])").first
            if nxt.count() == 0:
                break
            alt = [rw["href"] for rw in rows]
            nxt.click()  # warten, bis die Liste andere Stellen zeigt
            warte_auf(pg, "() => { const h = [...document.querySelectorAll('a.jobTitle')].map(a => a.href);"
                          f" return h.length && h.join() !== {json.dumps(alt)}.join() }}")
    finally:
        pg.close()

    vollstaendig("CTBTO", len(found), total)

    out = []
    for rid, rw in found.items():
        title = clean(rw["title"])
        row_txt = clean(rw["rowText"])
        m_pd = re.search(r"Posted on\s+(\d{1,2}/\d{1,2}/\d{4})", row_txt)
        pd_date = _parse_slash_date(m_pd.group(1)) if m_pd else None
        m_emp = re.search(r"Posted on\s+\d{1,2}/\d{1,2}/\d{4}\s*-\s*([^\n]+?)(?:\s+Select Action|$)", row_txt)
        emp = clean(m_emp.group(1)) if m_emp else ""

        det = _ctbto_detail(ctx, rid)
        grade = _norm_grade(det.get("grade level") or title)
        if not grade and (det.get("grade level", "").upper() == "INT" or re.search(r"\bIntern(?:ship)?\b", title + " " + emp, re.I)):
            grade = "I-1"
        div = clean(det.get("division") or "")
        if div.startswith("(") and div.endswith(")"):
            div = ""
        va_ref = clean(det.get("vacancy reference") or "")
        dl_date = _parse_slash_date(det.get("deadline for applications") or "")
        if not pd_date and det.get("date of issuance"):
            pd_date = _parse_slash_date(det["date of issuance"])

        d_parts = ["CTBTO"]
        if grade:
            d_parts.append(grade)
        if div:
            d_parts.append(div)
        if va_ref:
            d_parts.append(va_ref)

        r = rec(
            id=f"ctbto-{rid}",
            t=title,
            d=" · ".join(d_parts),
            f=dmy(dl_date),
            o="Wien",
            b=div or "CTBTO",
            u=emp or "befristet",
            bef=True,
            g="CTBTO (UNO-City Wien)",
            l=CTBTO_DETAIL_BASE + rid,
        )
        if pd_date:
            r["pd"] = pd_date.isoformat()
        if grade == "I-1" or re.search(r"\bIntern(?:ship)?\b", title + " " + emp, re.I):
            r["c"] = "Praktikum & Lehre"
        out.append(r)
    return out


# ---------- 3. ICMPD (careers.icmpd.org, Playwright) ----------

def _icmpd_parse_salary(raw: str, grade: str) -> tuple[str, str]:
    m = re.search(r"([\d,]+(?:\.\d{1,2})?)\s*EUR", raw or "", re.I)
    if not m:
        return "", ""
    try:
        val = float(m.group(1).replace(",", ""))
    except ValueError:
        return "", ""
    if val < 300:
        return "", ""
    sal = f"€ {_fmt_eur(val)} /Mo. netto · {grade}" if grade else f"€ {_fmt_eur(val)} /Mo. netto"
    info = f"ICMPD Wien · offizielles monatliches Nettogrundgehalt lt. Ausschreibung ({clean(raw)})"
    return sal, info


def icmpd(ctx):
    """ICMPD (Wien / HQ) via https://careers.icmpd.org/ (Playwright; HTTP-requests läuft in Read-Timeout)."""
    pg = ctx.browser.page(ICMPD_BASE + "/", 1000)
    try:
        warte_auf(pg, "() => document.querySelector('a[href*=\"JobOpeningDetails\"]')")
        body_txt = pg.inner_text("body")
        cards = pg.evaluate(
            r"""() => {
                const out = [];
                const seen = new Set();
                for (const a of document.querySelectorAll('a[href*="JobOpeningDetails"]')) {
                    const h = a.href;
                    if (seen.has(h)) continue;
                    seen.add(h);
                    const box = a.closest('.jobs-item') || a.parentElement.parentElement;
                    const lines = (box ? box.innerText : '').split('\n').map(s => s.trim()).filter(Boolean);
                    out.push({
                        title: (a.innerText || '').trim(),
                        href: h,
                        lines,
                    });
                }
                return out;
            }"""
        )
        # Am 22.12.2026 standen alle Stellen auf einer Seite; das Portal nennt keine Gesamtzahl, hat aber eine Seitenleiste.
        if pg.query_selector(".paginationjs-next:not(.disabled)"):
            raise SourceError(f"ICMPD: {len(cards)} Stellen gelesen, das Portal hat eine weitere Seite")
        if not cards:
            if re.search(r"no (?:current |open )?vacanc|no job openings|currently no", body_txt, re.I):
                return []
            raise SourceError("ICMPD: keine Stellenkarten auf careers.icmpd.org gefunden")

        # Filter auf Wien / Österreich / HQ / Remote
        vienna_cards = []
        for c in cards:
            lines = c["lines"]
            day_s = lines[0] if len(lines) > 0 and re.fullmatch(r"\d{1,2}", lines[0]) else ""
            mon_s = lines[1] if day_s and len(lines) > 1 and re.fullmatch(r"[A-Za-z]{3,9}", lines[1]) else ""
            # Zeile direkt nach dem Titel ist der Dienstort
            t_idx = next((i for i, l in enumerate(lines) if l == c["title"]), -1)
            loc = lines[t_idx + 1] if t_idx >= 0 and t_idx + 1 < len(lines) else ""
            if ICMPD_HQ_RE.search(loc):
                vienna_cards.append((c["title"], c["href"], loc, day_s, mon_s))

        if not vienna_cards:
            return []

        detail_urls = [href for _, href, _, _, _ in vienna_cards]
        detail_htmls = pg.evaluate(
            r"""async (urls) => {
                return await Promise.all(urls.map(async (u) => {
                    try {
                        const r = await fetch(u);
                        return r.ok ? await r.text() : "";
                    } catch (e) {
                        return "";
                    }
                }));
            }""",
            detail_urls,
        )

        out = []
        for (raw_title, href, list_loc, day_s, mon_s), det_html in zip(vienna_cards, detail_htmls):
            m_id = re.search(r"jobOpeningId=(\d+)", href, re.I)
            if not m_id:
                continue
            jid = m_id.group(1)

            det = {}
            if det_html:
                dsoup = BeautifulSoup(det_html, "lxml")
                for tr in dsoup.select("tr"):
                    cells = [clean(c.get_text(" ")) for c in tr.find_all(["th", "td"])]
                    if len(cells) >= 2 and cells[0] and cells[1]:
                        det[cells[0].rstrip(":").strip().lower()] = cells[1]
                if not det:
                    for dt_el in dsoup.select("dt"):
                        dd_el = dt_el.find_next_sibling("dd")
                        if dd_el:
                            k = clean(dt_el.get_text(" ")).rstrip(":").lower()
                            v = clean(dd_el.get_text(" "))
                            if k and v:
                                det[k] = v
                if not det:
                    # Fallback: <div class="row"> / Label-Wert-Paare im JOB DETAILS-Block
                    dtxt = dsoup.get_text("\n", strip=True)
                    for label in ("Vacancy Number", "Organizational Unit", "Location(s)", "Grade", "Compensation From", "Duration of Assignment", "Closing Date"):
                        m_kv = re.search(rf"{re.escape(label)}\s*\n\s*([^\n]+)", dtxt)
                        if m_kv:
                            det[label.lower()] = clean(m_kv.group(1))

            va_num = clean(det.get("vacancy number") or "")
            if not va_num:
                m_va = re.match(r"^(VA\w+)\s+", raw_title)
                va_num = m_va.group(1) if m_va else ""
            title = re.sub(r"^VA\w+\s+", "", clean(raw_title)).strip() or clean(raw_title)
            grade = clean(det.get("grade") or "")
            if not grade:
                m_gr = re.search(r"\(([A-Z]{1,3}\d)\)", title)
                grade = m_gr.group(1) if m_gr else ""
            unit = clean(det.get("organizational unit") or "")
            dur = clean(det.get("duration of assignment") or "")
            dl = _parse_slash_date(det.get("closing date") or "")
            loc_raw = clean(det.get("location(s)") or list_loc)
            ort = "Wien" if re.search(r"Vienna|Wien", loc_raw, re.I) else loc_raw
            pd = _parse_day_month(day_s, mon_s) if day_s and mon_s else ""

            d_parts = ["ICMPD"]
            if grade:
                d_parts.append(grade)
            if unit:
                d_parts.append(unit)
            if va_num:
                d_parts.append(va_num)

            r = rec(
                id=f"icmpd-{jid}",
                t=title,
                d=" · ".join(d_parts),
                f=dmy(dl),
                o=ort,
                b=unit or "ICMPD",
                u=dur or "befristet",
                bef=bool(re.search(r"month|year|befristet|fixed|staff contract|intern|consult", dur or "fixed", re.I)),
                g="ICMPD (Wien)",
                l=f"{ICMPD_BASE}/Home/JobOpeningDetails?jobOpeningId={jid}",
            )
            if pd:
                r["pd"] = pd
            sal, sal_info = _icmpd_parse_salary(det.get("compensation from") or "", grade)
            if sal:
                r["sal"] = sal
                r["salInfo"] = sal_info
            out.append(r)
        return out
    finally:
        pg.close()


# ---------- 4. OPEC Sekretariat (www.opec.org) ----------

def opec(ctx):
    """OPEC Sekretariat (Helferstorferstraße 17, Wien; separat vom OPEC Fund/OFID).

    Hinweis: www.opec.org ist auf Cloud-/Datacenter-IPs (inkl. GitHub Actions) durch eine Cloudflare-WAF
    mit HTTP 403 blockiert ('Sorry, you have been blocked'). Kein WAF-/CAPTCHA-Bypass; meldet SourceError.
    Auf erreichbaren IPs werden vacancies-all-nationalities.html und vacancies-opec-nationals.html geparst.
    """
    out: dict[str, dict] = {}
    empty_pages = 0
    for url in OPEC_URLS:
        # robots.txt liefert auf Cloud-IPs ebenfalls Cloudflare-403 -> direkt prüfen und Block sauber melden
        try:
            r = ctx.http.get(url, check_robots=False, tries=1, timeout=25)
        except SourceError as e:
            if "HTTP 403" in str(e):
                raise SourceError(f"OPEC Sekretariat: durch Cloudflare-WAF blockiert ({e})") from e
            raise
        if CF_BLOCK_RE.search(r.text):
            raise SourceError("OPEC Sekretariat: Cloudflare-WAF blockiert Abruf auf dieser IP")

        soup = BeautifulSoup(r.content, "lxml")
        scope = "All Nationalities" if "all-nationalities" in url else "OPEC Nationals"
        main = soup.select_one("main, #content, .content, article") or soup.body
        txt = clean(main.get_text(" ")) if main else ""
        if re.search(r"No vacancies are available at the moment|currently no vacancies", txt, re.I):
            empty_pages += 1
            continue

        skip_re = re.compile(
            r"vacancies-|working-for-opec|employment-overview|disclaimer|application-form|"
            r"short-term-employment|privacy|contact|index\.html|#$|^mailto:|^javascript:",
            re.I,
        )
        for a in (main.select("a[href]") if main else []):
            href = (a.get("href") or "").strip()
            title = clean(a.get_text(" "))
            if not href or not title or len(title) < 4 or skip_re.search(href):
                continue
            full = urllib.parse.urljoin(url, href)
            if not full.startswith("https://www.opec.org/") or not full.endswith(".html"):
                continue
            sl = slug(full.rsplit("/", 1)[-1].removesuffix(".html"), 60)
            if not sl or sl in out:
                continue
            out[sl] = rec(
                id=f"opec-{sl}",
                t=title,
                d=f"OPEC Sekretariat · {scope}",
                o="Wien",
                b="OPEC Sekretariat",
                g="OPEC Sekretariat (Wien)",
                l=full,
            )

    if not out and empty_pages < len(OPEC_URLS):
        raise SourceError("OPEC Sekretariat: weder Stellen noch Hinweis „No vacancies are available“ gefunden")
    return list(out.values())


# ---------- 5. EPO – Europäisches Patentamt (SuccessFactors CSB API) ----------

EPO_CITY_MAP = {
    "vienna": "Wien",
    "wien": "Wien",
    "munich": "München, DE",
    "münchen": "München, DE",
    "the hague": "Den Haag, NL",
    "den haag": "Den Haag, NL",
    "rijswijk": "Den Haag, NL",
    "berlin": "Berlin, DE",
    "brussels": "Brüssel, BE",
    "brüssel": "Brüssel, BE",
}


def _epo_ort(locs: list[str]) -> str:
    seen, out = set(), []
    for raw in locs or []:
        s = clean(raw).strip(" ,")
        if not s:
            continue
        city = s.split(",", 1)[0].strip()
        mapped = EPO_CITY_MAP.get(city.lower(), s)
        if mapped not in seen:
            seen.add(mapped)
            out.append(mapped)
    return ", ".join(out) or "Europa"


def epo(ctx):
    """EPO – Europäisches Patentamt (jobs.epo.org) über die SuccessFactors-CSB-JSON-API.

    Hinweis: jobs.epo.org/robots.txt sperrt /services/ (private Nutzung -> check_robots=False).
    Behält Wien sowie alle europäischen EPO-Standorte (München, Den Haag, Berlin, Brüssel).
    """
    seen: dict[str, dict] = {}
    total: int | None = None

    for page_num in range(0, 30):
        body = {
            "locale": "en_GB",
            "pageNumber": page_num,
            "sortBy": "",
            "keywords": "",
            "location": "",
            "facetFilters": {},
            "brand": "",
            "skills": [],
            "categoryId": 0,
            "alertId": "",
            "rcmCandidateId": "",
        }
        r = ctx.http.post(EPO_API_URL, json=body, check_robots=False)
        j = r.json()
        if not isinstance(j, dict) or "totalJobs" not in j:
            raise SourceError("EPO: unerwartete Antwort von /services/recruiting/v1/jobs")
        total = int(j["totalJobs"])
        if total == 0:
            return []
        batch = j.get("jobSearchResult") or []
        before = len(seen)
        for item in batch:
            resp = item.get("response") or {}
            jid = str(resp.get("id") or "").strip()
            if jid:
                seen[jid] = resp
        if not batch or len(seen) >= total or len(seen) == before:
            break

    vollstaendig("EPO", len(seen), total)

    out = []
    for jid, resp in seen.items():
        title = clean(resp.get("unifiedStandardTitle") or resp.get("title") or "")
        if not title:
            continue
        url_title = resp.get("unifiedUrlTitle") or resp.get("urlTitle") or slug(title)
        locales = resp.get("supportedLocales") or ["en_GB"]
        loc_code = "en_GB" if "en_GB" in locales else locales[0]
        ort = _epo_ort(resp.get("jobLocationShort") or [])
        pd_date = _parse_slash_date(resp.get("unifiedStandardStart") or "")

        r = rec(
            id=f"epo-{jid}",
            t=title,
            d="EPO – Europäisches Patentamt",
            o=ort,
            b="EPO",
            g="EPO – Europäisches Patentamt",
            l=f"https://jobs.epo.org/job/{url_title}/{jid}-{loc_code}",
        )
        if pd_date:
            r["pd"] = pd_date.isoformat()
        if INITIATIV.search(title):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


# ---------- 6. IIASA (Laxenburg bei Wien, onlyfy.jobs) ----------

def _iiasa_ort(raw: str) -> str:
    s = clean(raw)
    if not s or re.fullmatch(r"Laxenburg(?:,\s*(?:AT|Austria|Österreich))?", s, re.I):
        return "Laxenburg bei Wien"
    return re.sub(r"\bVienna\b", "Wien", s)


def iiasa(ctx):
    """IIASA (Laxenburg bei Wien) über die offiziellen onlyfy-Karriereportale
    (iiasa.onlyfy.jobs & iiasa-capacity-development.onlyfy.jobs; robots.txt erlaubt Crawling explizit)."""
    out: dict[str, dict] = {}
    gelesen = gemeldet = 0

    for base, label in IIASA_PORTALS:
        s = ctx.http.soup(base + "/en")
        links = s.select('a[href*="/job/"]')
        n = onlyfy_zahl(s)
        if n is None:
            raise SourceError(f"IIASA: {base} nennt keine Gesamtzahl")
        gelesen, gemeldet = gelesen + len({a["href"] for a in links}), gemeldet + n

        for a in links:
            parts = [clean(x) for x in a.get_text("|", strip=True).split("|") if clean(x) and clean(x) != "Details"]
            if not parts:
                continue
            title = parts[0]
            if INITIATIV.search(title) or TALENT_POOL_RE.search(title):
                continue
            jid = a["href"].rstrip("/").rsplit("/", 1)[-1]
            if not jid or jid in out:
                continue
            loc = _iiasa_ort(parts[1] if len(parts) > 1 else "")
            emp = parts[2] if len(parts) > 2 else ""
            note = parts[3] if len(parts) > 3 else ""
            dl = parse_date(note) if note else None

            r = rec(
                id=f"iiasa-{jid[:12]}",
                t=title,
                d=label,
                f=dmy(dl),
                o=loc,
                a="Vollzeit" if re.search(r"full[-\s]?time", emp, re.I) else ("Teilzeit" if re.search(r"part[-\s]?time", emp, re.I) else emp),
                b="IIASA",
                g="IIASA (Laxenburg bei Wien)",
                l=f"{base}/en/job/{jid}",
            )
            if re.search(r"Summer Program|YSSP|Fellowship|PhD|Postdoc", title, re.I):
                r["bef"] = True
                if not r["u"]:
                    r["u"] = "befristet"
            out[jid] = r

    vollstaendig("IIASA", gelesen, gemeldet)
    return list(out.values())
# <<< AGY
