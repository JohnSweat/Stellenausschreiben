# >>> AGY [2026-12-18] Hausverwaltung & Immobilien-Quellen (IMV, Rustler, BWSG, Heimat Österreich, CA Immo)
"""Hausverwaltung & Immobilien-Quellen (Functional Core / Imperative Shell).

Quellen (alle robots.txt-konform, reines HTTP ohne Browser):
- IMV Immobilien Management (imv.bewerberportal.at)      – Große Hausverwaltung
- Rustler Gruppe            (rustler.eu)                 – Große Hausverwaltung
- BWSG (BWS-Gruppe)         (bwsg.at)                    – Gemeinnützige (GBV)
- Heimat Österreich         (heimat-oesterreich.at)      – Gemeinnützige (GBV)
- CA Immo                   (caimmo.onlyfy.jobs)         – Immobilien-Konzern

Architektur:
- Functional Core: reine, deterministische Parser-Funktionen (HTML -> dict/tuple) ohne I/O.
- Imperative Shell: dünne Fetch-Funktionen (ctx -> list[dict]) mit Fail-Fast via SourceError.
"""
from __future__ import annotations

import html
import re
import urllib.parse

from bs4 import BeautifulSoup

from .common import SourceError, clean, iso_vienna, parse_date, vollstaendig
from .traeger import INITIATIV, _ort, onlyfy_zahl, rec, slug

_NO_JOBS_RE = re.compile(
    r"derzeit keine offenen|aktuell keine offenen|keine offenen stellen|keine aktuellen stellen|no open positions|0 jobs found",
    re.I,
)
_SAL_UNIT_YEAR = re.compile(r"(?<!lehr)jahr|p\.?\s?a\.?|jährlich|bruttojahres|jahresbrutto", re.I)
_SAL_UNIT_MONTH = re.compile(r"monat|mtl\.?|monatlich|monatsbrutto|bruttomonats", re.I)
_SAL_RANGE_RE = re.compile(
    r"(?:€|EUR)\s*(\d{1,3}(?:\.\d{3})+(?:,\d{2})?|\d{3,6}(?:,\d{2})?)\s*(?:bis|und|–|-)\s*(?:(?:€|EUR)\s*)?(\d{1,3}(?:\.\d{3})+(?:,\d{2})?|\d{3,6}(?:,\d{2})?)",
    re.I,
)
_SAL_SINGLE_RE = re.compile(
    r"(?:€|EUR)\s*(\d{1,3}(?:\.\d{3})+(?:,\d{2})?|\d{3,6}(?:,\d{2})?)"
    r"|(\d{1,3}(?:\.\d{3})+(?:,\d{2})?|\d{3,6}(?:,\d{2})?)\s*(?:€|EUR)\b",
    re.I,
)
_EMP_MAP = {"FULL_TIME": "Vollzeit", "PART_TIME": "Teilzeit", "INTERN": "Praktikum"}


# ============================================================================
# Functional Core (Pure, deterministisch, kein I/O)
# ============================================================================

def _parse_num(raw: str) -> float | None:
    s = raw.strip().replace(".", "").replace(",", ".")
    try:
        val = float(s)
    except ValueError:
        return None
    return val if val >= 400 else None


def _fmt_eur(val: float) -> str:
    n = round(val)
    return f"{n:,}".replace(",", ".")


def _infer_period(val: float, context: str) -> str:
    if _SAL_UNIT_YEAR.search(context):
        return "/Jahr"
    if _SAL_UNIT_MONTH.search(context):
        return "/Monat"
    return "/Jahr" if val >= 12000 else "/Monat"


def extract_at_salary(text: str) -> str:
    """Extrahiert eine belastbare EUR-Gehaltsangabe (>= 400 EUR, mind. 3 Ziffern) aus Klartext."""
    plain = clean(text)
    if not plain:
        return ""
    m = _SAL_RANGE_RE.search(plain)
    if m:
        lo, hi = _parse_num(m.group(1)), _parse_num(m.group(2))
        if lo and hi and hi >= lo:
            ctx = plain[max(0, m.start() - 45):min(len(plain), m.end() + 45)]
            return f"€ {_fmt_eur(lo)}–{_fmt_eur(hi)}{_infer_period(hi, ctx)}"
    for m in _SAL_SINGLE_RE.finditer(plain):
        val = _parse_num(m.group(1) or m.group(2) or "")
        if not val:
            continue
        ctx = plain[max(0, m.start() - 45):min(len(plain), m.end() + 45)]
        return f"ab € {_fmt_eur(val)}{_infer_period(val, ctx)}"
    return ""


def _ld_str(block: str, key: str) -> str:
    m = re.search(rf'"{re.escape(key)}"\s*:\s*"([^"]*)"', block)
    return html.unescape(clean(m.group(1))) if m else ""


def _ld_num(block: str, key: str) -> float | None:
    m = re.search(rf'"{re.escape(key)}"\s*:\s*"?(\d+(?:[.,]\d+)?)"?', block)
    return _parse_num(m.group(1)) if m else None


def _imv_salary_from_ld(block: str, fallback_text: str) -> str:
    bs = block.split('"baseSalary"', 1)[1] if '"baseSalary"' in block else ""
    if bs:
        unit = _ld_str(bs, "unitText").upper()
        suffix = "/Jahr" if unit == "YEAR" else "/Monat" if unit == "MONTH" else ""
        lo = _ld_num(bs, "minValue")
        hi = _ld_num(bs, "maxValue")
        if lo and hi and hi >= lo:
            return f"€ {_fmt_eur(lo)}–{_fmt_eur(hi)}{suffix or _infer_period(hi, '')}"
        val = lo or hi or _ld_num(bs, "value")
        if val:
            return f"ab € {_fmt_eur(val)}{suffix or _infer_period(val, '')}"
    return extract_at_salary(fallback_text)


def parse_imv_list(page_html: str, base_url: str = "https://imv.bewerberportal.at") -> tuple[tuple[str, str], ...]:
    """Liest eindeutige (job_id, detail_url)-Paare aus der IMV-eRecruiter-Übersicht."""
    seen: dict[str, str] = {}
    for path, jid in re.findall(r'href="(/de/Job/(\d+)/[^"]+)"', page_html):
        if jid not in seen:
            seen[jid] = urllib.parse.urljoin(base_url, html.unescape(path))
    return tuple(seen.items())


def parse_imv_detail(jid: str, url: str, page_html: str) -> dict | None:
    """Parst eine IMV-Detailseite (robust gegen unescaped Newlines/leere Felder im eRecruiter-JSON-LD)."""
    ld_m = re.search(r'<script[^>]+ld\+json[^>]*>(.*?)</script>', page_html, re.S | re.I)
    ld = ld_m.group(1) if ld_m else ""
    soup = BeautifulSoup(page_html, "lxml")
    h1 = soup.find("h1")
    title = _ld_str(ld, "title") or clean(h1.get_text(" ")) if h1 else _ld_str(ld, "title")
    if not title:
        raise SourceError(f"IMV: Detailseite ohne Titel – {url}")
    if INITIATIV.search(title):
        return None
    ort_raw = _ld_str(ld, "addressLocality")
    plz = _ld_str(ld, "postalCode")
    ort = _ort(ort_raw) or plz  # fehlender Ort bleibt leer („Ort unklar“)
    emp_type = _EMP_MAP.get(_ld_str(ld, "employmentType").upper(), "")
    pd_raw = _ld_str(ld, "datePosted")
    pd_iso = iso_vienna(pd_raw) if pd_raw else ""
    sal = _imv_salary_from_ld(ld, soup.get_text(" "))
    row = rec(
        id=f"imv-{jid}",
        t=title,
        d="IMV Immobilien · Große HV",
        o=ort,
        a=emp_type,
        b="Hausverwaltung & Immobilien",
        g="IMV Immobilien Management – Große Hausverwaltung (Wien)",
        l=url,
        pd=pd_iso or None,
    )
    if sal:
        row["sal"] = sal
    return row


def parse_rustler_list(page_html: str) -> tuple[dict, ...]:
    """Liest Stellenkarten (url, slug, title, ort, art) aus rustler.eu/karriere/offene-stellen/."""
    soup = BeautifulSoup(page_html, "lxml")
    seen: set[str] = set()
    rows: list[dict] = []
    for a in soup.select('a[href*="rustler.eu/jobs/"]'):
        url = clean(a.get("href", ""))
        m = re.search(r"rustler\.eu/jobs/([^/\"?#]+)/?", url)
        if not m or url in seen:
            continue
        seen.add(url)
        job_slug = m.group(1)
        title = clean(a.get_text(" "))
        if not title or "initiativ" in job_slug.lower() or INITIATIV.search(title):
            continue
        card = a.parent.parent if a.parent and a.parent.parent else a.parent
        parts = [clean(x) for x in card.get_text("|", strip=True).split("|") if clean(x)] if card else []
        ort = _ort(parts[1]) if len(parts) >= 2 else ""
        art = parts[2] if len(parts) >= 3 else ""
        rows.append({"slug": job_slug, "url": url, "t": title, "o": ort, "a": art})
    return tuple(rows)


def parse_rustler_detail(item: dict, page_html: str) -> dict:
    """Ergänzt einen Rustler-Listeneintrag um Veröffentlichungsdatum und Gehalt aus der Detailseite."""
    soup = BeautifulSoup(page_html, "lxml")
    pd_m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', page_html)
    pd_iso = iso_vienna(pd_m.group(1)) if pd_m else ""
    sal = extract_at_salary(soup.get_text(" "))
    row = rec(
        id=f"rustler-{slug(item['slug'], 70)}",
        t=item["t"],
        d="Rustler Gruppe · Große HV",
        o=item["o"],
        a=item["a"],
        b="Hausverwaltung & Immobilien",
        g="Rustler Gruppe – Große Hausverwaltung (Wien)",
        l=item["url"],
        pd=pd_iso or None,
    )
    if sal:
        row["sal"] = sal
    return row


def parse_bwsg_list(page_html: str) -> tuple[str, ...]:
    """Liest eindeutige BWSG-Job-Detail-URLs ohne Initiativbewerbungen."""
    seen: list[str] = []
    for url in re.findall(r'href="(https://www\.bwsg\.at/job/[^/"]+/?)"', page_html):
        if "initiativ" in url.lower() or url in seen:
            continue
        seen.append(url)
    return tuple(seen)


def _split_bwsg_heading(raw_h1: str) -> tuple[str, str, str]:
    """Zerlegt 'Titel (m/w/d) 20 Wochenstunden | Standort Salzburg' in (titel, art, ort)."""
    h1 = clean(raw_h1)
    ort = ""
    ort_m = re.search(r"\|\s*Standort\s+(.+)$", h1, re.I)
    if ort_m:
        ort = _ort(ort_m.group(1))
        h1 = h1[:ort_m.start()].strip()
    art = ""
    hrs_m = re.search(r"(\d{1,2})\s*Wochenstunden", h1, re.I)
    if hrs_m:
        hrs = int(hrs_m.group(1))
        art = f"{'Vollzeit' if hrs >= 35 else 'Teilzeit'} · {hrs} Std."
        h1 = clean(h1[:hrs_m.start()] + " " + h1[hrs_m.end():]).strip(" |-–")
    return h1, art, ort


def parse_bwsg_detail(url: str, page_html: str) -> dict | None:
    """Parst eine BWSG-Detailseite in einen standardisierten Datensatz."""
    soup = BeautifulSoup(page_html, "lxml")
    h1_el = soup.find("h1")
    title, art, ort = _split_bwsg_heading(h1_el.get_text(" ") if h1_el else "")
    if not title:
        raise SourceError(f"BWSG: Detailseite ohne Titel – {url}")
    if INITIATIV.search(title):
        return None
    job_slug = url.rstrip("/").rsplit("/", 1)[-1]
    pd_m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', page_html)
    pd_iso = iso_vienna(pd_m.group(1)) if pd_m else ""
    sal = extract_at_salary(soup.get_text(" "))
    row = rec(
        id=f"bwsg-{slug(job_slug, 70)}",
        t=title,
        d="BWSG · Gemeinnützige (GBV)",
        o=ort,
        a=art,
        b="Hausverwaltung & Immobilien",
        g="BWSG (BWS-Gruppe) – Gemeinnützige (GBV)",
        l=url,
        pd=pd_iso or None,
    )
    if sal:
        row["sal"] = sal
    return row


def _split_ho_title(raw_text: str) -> tuple[str, str]:
    txt = clean(raw_text)
    m = re.search(r"\s*[-–]\s*(Vollzeit|Teilzeit(?:\s*\([^)]*\))?)\s*$", txt, re.I)
    if not m:
        return txt, ""
    return clean(txt[:m.start()]), clean(m.group(1))


def parse_heimat_oe_list(page_html: str, base_url: str = "https://www.heimat-oesterreich.at") -> tuple[dict, ...]:
    """Parst PDF-Stelleninserate auf heimat-oesterreich.at/de/Unternehmen/Jobs-Karriere."""
    soup = BeautifulSoup(page_html, "lxml")
    seen: set[str] = set()
    rows: list[dict] = []
    for a in soup.select('a[href*=".pdf"]'):
        href = clean(a.get("href", ""))
        if "jobs-karriere" not in href.lower() and "stelleninserat" not in href.lower():
            continue
        url = urllib.parse.urljoin(base_url, href)
        if url in seen:
            continue
        seen.add(url)
        title, art = _split_ho_title(a.get_text(" "))
        if not title or INITIATIV.search(title):
            continue
        loc_m = re.search(r"/Jobs-Karriere/([^/]+)/", href, re.I)
        ort = _ort(urllib.parse.unquote(loc_m.group(1))) if loc_m else "Österreich"
        fname = urllib.parse.unquote(href.rsplit("/", 1)[-1]).removesuffix(".pdf")
        rows.append(
            rec(
                id=f"ho-{slug(fname, 70)}",
                t=title,
                d="Heimat Österreich · Gemeinnützige (GBV)",
                o=ort,
                a=art,
                b="Hausverwaltung & Immobilien",
                g="Heimat Österreich – Gemeinnützige (GBV)",
                l=url,
            )
        )
    return tuple(rows)


def _clean_caimmo_parts(parts: list[str]) -> tuple[str, str, str]:
    """Trennt Onlyfy-Linktext ('Titel | ab sofort | VZ | Frankfurt am Main | Vollzeit') sauber auf."""
    if not parts:
        return "", "", ""
    title = parts[0]
    art = ""
    ort = ""
    rest = parts[1:]
    if rest and re.search(r"Vollzeit|Teilzeit|Full-time|Part-time|Praktikum|Werkstudent", rest[-1], re.I):
        art = rest.pop()
    # Metadaten-Tokens wie 'ab sofort', 'VZ', 'TZ' überspringen, um den echten Standort zu treffen
    loc_candidates = [p for p in rest if not re.fullmatch(r"ab sofort|VZ|TZ|Vollzeit|Teilzeit", p, re.I)]
    if loc_candidates:
        ort = _ort(loc_candidates[-1])
    return title, ort, art


def parse_caimmo_list(page_html: str, base_url: str = "https://caimmo.onlyfy.jobs") -> tuple[dict, ...]:
    """Parst offene Positionen aus dem Onlyfy-Portal der CA Immo."""
    soup = BeautifulSoup(page_html, "lxml")
    seen: set[str] = set()
    rows: list[dict] = []
    for a in soup.select('a[href*="/job/"]'):
        href = clean(a.get("href", ""))
        jid = href.rstrip("/").rsplit("/", 1)[-1]
        if not jid or jid in seen:
            continue
        seen.add(jid)
        raw_parts = [clean(x) for x in a.get_text("|", strip=True).split("|") if clean(x) and clean(x) != "Details"]
        title, ort, art = _clean_caimmo_parts(raw_parts)
        if not title or INITIATIV.search(title):
            continue
        rows.append(
            rec(
                id=f"caimmo-{jid[:12]}",
                t=title,
                d="CA Immo · Immobilien-Konzern",
                o=ort,
                a=art,
                b="Hausverwaltung & Immobilien",
                g="CA Immo – Immobilien-Konzern",
                l=urllib.parse.urljoin(base_url, href),
            )
        )
    return tuple(rows)


# >>> AGY [2026-12-23] CA Immo nur Österreich (der Konzern listet auch Stellen in DE/CZ/PL)
_AT_ORT_RE = re.compile(
    r"\b(Wien|Vienna|Österreich|Austria|Graz|Linz|Salzburg|Innsbruck|Klagenfurt|"
    r"St\.?\s*Pölten|Bregenz|Eisenstadt|Wels|Villach|Dornbirn|Leoben|Krems)\b",
    re.I,
)


def is_at_ort(ort: str) -> bool:
    """True, wenn der Standort in Österreich liegt (Whitelist österreichischer Orte)."""
    return bool(_AT_ORT_RE.search(ort or ""))


def only_austria(rows: tuple[dict, ...]) -> tuple[dict, ...]:
    """Behält nur Stellen mit österreichischem Standort (pure, immutable)."""
    return tuple(r for r in rows if is_at_ort(r["o"]))
# <<< AGY


def _has_empty_notice(page_html: str) -> bool:
    return bool(_NO_JOBS_RE.search(BeautifulSoup(page_html, "lxml").get_text(" ")))


# ============================================================================
# Imperative Shell (HTTP I/O + Fail-Fast Vertrag)
# ============================================================================

def imv(ctx) -> list[dict]:
    """IMV Immobilien Management (eRecruiter, imv.bewerberportal.at)."""
    list_html = ctx.http.get("https://imv.bewerberportal.at/Jobs").text
    pairs = parse_imv_list(list_html)
    if not pairs:
        if _has_empty_notice(list_html):
            return []
        raise SourceError("IMV: keine Stellen-Links (/de/Job/) und kein Hinweis auf leere Liste")
    out = []
    for jid, url in pairs:
        det_html = ctx.http.get(url).text
        row = parse_imv_detail(jid, url, det_html)
        if row:
            out.append(row)
    return out


def rustler(ctx) -> list[dict]:
    """Rustler Gruppe (rustler.eu/karriere/offene-stellen/)."""
    list_html = ctx.http.get("https://rustler.eu/karriere/offene-stellen/").text
    items = parse_rustler_list(list_html)
    if not items:
        if _has_empty_notice(list_html):
            return []
        raise SourceError("Rustler: keine Stellen-Links und kein Hinweis auf leere Liste")
    return [parse_rustler_detail(item, ctx.http.get(item["url"]).text) for item in items]


def bwsg(ctx) -> list[dict]:
    """BWSG / BWS-Gruppe (bwsg.at/unternehmen/offene-stellen/)."""
    list_html = ctx.http.get("https://www.bwsg.at/unternehmen/offene-stellen/").text
    urls = parse_bwsg_list(list_html)
    if not urls:
        if _has_empty_notice(list_html):
            return []
        raise SourceError("BWSG: keine Stellen-Links und kein Hinweis auf leere Liste")
    out = []
    for url in urls:
        row = parse_bwsg_detail(url, ctx.http.get(url).text)
        if row:
            out.append(row)
    return out


def heimat_oe(ctx) -> list[dict]:
    """Heimat Österreich (heimat-oesterreich.at/de/Unternehmen/Jobs-Karriere)."""
    list_html = ctx.http.get("https://www.heimat-oesterreich.at/de/Unternehmen/Jobs-Karriere").text
    rows = list(parse_heimat_oe_list(list_html))
    if not rows and not _has_empty_notice(list_html):
        raise SourceError("Heimat Österreich: keine PDF-Stelleninserate und kein Hinweis auf leere Liste")
    return rows


def caimmo(ctx) -> list[dict]:
    """CA Immo (Onlyfy, caimmo.onlyfy.jobs/de)."""
    list_html = ctx.http.get("https://caimmo.onlyfy.jobs/de").text
    rows = parse_caimmo_list(list_html)
    if not rows and not _has_empty_notice(list_html):
        raise SourceError("CA Immo: keine Stellen-Links und kein Hinweis auf leere Liste")
    soup = BeautifulSoup(list_html, "lxml")
    vollstaendig("CA Immo", len({x["href"].rstrip("/") for x in soup.select('a[href*="/job/"]')}), onlyfy_zahl(soup))
    at_rows = [r for r in rows if not r["o"] or is_at_ort(r["o"])]  # ohne Ortsangabe: „Ort unklar“, nicht verwerfen
    print(f"CA Immo: {len(rows)} Stellen gesamt, davon {len(at_rows)} in Österreich oder ohne Ortsangabe (Rest ausgefiltert)")
    return at_rows
# <<< AGY
