# >>> AGY [2026-12-17] Paket 4: Staatsnahe & große Wiener Leitbetriebe
"""Österreichische staatsnahe & große Wiener Leitbetriebe (Paket 4):
Flughafen Wien (VIE), OMV, A1 Telekom Austria, Österreichische Lotterien / Casinos Austria,
EVN, Österreichische Staatsdruckerei (OeSD), Münze Österreich.

Jede Funktion bekommt ctx (ctx.http, ctx.browser) und liefert eine Liste von Datensätzen via traeger.rec(...).
Vertrag: eine leere Liste nur, wenn das Portal/die API selbst 0 offene Stellen belegt; sonst SourceError.
"""
from __future__ import annotations

import html
import re
import urllib.parse

from bs4 import BeautifulSoup

from .common import SourceError, clean, dmy, iso_vienna, parse_date, successfactors
from .traeger import INITIATIV, rec, slug


# ---------- Gemeinsame Hilfen (Gehalt, Orte, Österreich-Filter) ----------

_SAL_POS = re.compile(
    r"brutto|gehalt|lohn|entgelt|entschädigung|mindest|kollektivvertrag|\bkv\b|"
    r"collective\s+agreement|salary|verdienst|vergütung",
    re.I,
)
_SAL_NEG = re.compile(
    r"prämie|bonus|führerschein|zuschuss|gutschein|essens|klimaticket|"
    r"mitarbeiterbeteiligung|empfehlungs|lehrabschlussprüfung",
    re.I,
)
_SAL_NUM = re.compile(
    r"(?:(?:€|EUR)\s*(\d{1,3}(?:\.\d{3})+(?:,\d{2})?|\d{1,6}(?:,\d{2})?)(?:,-{1,2})?|"
    r"(\d{1,3}(?:\.\d{3})+(?:,\d{2})?|\d{1,6}(?:,\d{2})?)(?:,-{1,2})?\s*(?:€|(?:EUR|Euro)\b))",
    re.I,
)
_SAL_HOUR = re.compile(r"stundenlohn|stundensatz|/\s*std\.?|pro\s+stunde|je\s+stunde|hourly|/\s*h\b", re.I)
_SAL_MONTH = re.compile(
    r"monat|monatlich|bruttomonat|monatsbrutto|pro\s+monat|/\s*monat|lehrjahr|\bp\.\s*m\.",
    re.I,
)
_SAL_YEAR = re.compile(
    r"jährlich|bruttojahres|jahresbrutto|jahresgehalt|pro\s+jahr|per\s+year|annual|\bp\.\s*a\.",
    re.I,
)

_AT_STATES = {
    "wien", "niederösterreich", "oberösterreich", "salzburg", "steiermark",
    "kärnten", "tirol", "vorarlberg", "burgenland", "österreich", "austria",
}
_DE_STATE_MAP = {
    "Vienna": "Wien",
    "Lower Austria": "Niederösterreich",
    "Upper Austria": "Oberösterreich",
    "Styria": "Steiermark",
    "Carinthia": "Kärnten",
    "Tyrol": "Tirol",
}


def _fmt_eur(raw_num: str) -> tuple[str, float]:
    """Formatiert eine österreichische Betragsangabe einheitlich (z. B. 5341,52 -> 5.341,52)."""
    s = raw_num.replace(".", "")
    if "," in s:
        whole, frac = s.split(",", 1)
    else:
        whole, frac = s, ""
    val = float(f"{whole}.{frac or '0'}")
    whole_fmt = f"{int(whole):,}".replace(",", ".")
    if frac and frac != "00":
        return f"€ {whole_fmt},{frac}", val
    return f"€ {whole_fmt}", val


def _extract_sal(text: str) -> str:
    """Österreichisches KV-Mindestgehalt deterministisch aus Text/HTML extrahieren; sonst ''."""
    plain = clean(BeautifulSoup(text, "lxml").get_text(" ") if "<" in (text or "") else text)
    if not plain:
        return ""
    for m in _SAL_NUM.finditer(plain):
        raw = m[1] or m[2]
        if not raw:
            continue
        start, end = m.span()
        ctx_win = plain[max(0, start - 90):min(len(plain), end + 70)]
        near_win = plain[max(0, start - 45):min(len(plain), end + 35)]
        if _SAL_NEG.search(near_win):
            continue
        fmt, val = _fmt_eur(raw)
        if val < 10:
            continue
        is_hour = val < 200 and bool(_SAL_HOUR.search(near_win))
        if not is_hour and val < 500:
            continue
        if not _SAL_POS.search(ctx_win):
            continue
        is_month = bool(_SAL_MONTH.search(ctx_win))
        is_year = (not is_hour) and (val >= 20_000 or (not is_month and bool(_SAL_YEAR.search(ctx_win))))
        suffix = " /Std." if is_hour else (" /Jahr" if is_year else "")
        return fmt + suffix
    return ""


def _de_state(s: str) -> str:
    for en, de in _DE_STATE_MAP.items():
        s = re.sub(rf"\b{re.escape(en)}\b", de, s)
    return clean(s)


def _omv_ort(raw: str) -> str:
    s = _de_state(raw)
    s = re.sub(r",\s*AT(?:,\s*\d{4})?\b", "", s)
    parts = [clean(p) for p in s.split(",") if clean(p)]
    dedup = []
    for p in parts:
        if p not in dedup:
            dedup.append(p)
    if dedup == ["Wien"]:
        return "Wien"
    return ", ".join(dedup) or "Österreich"


def _is_omv_austria(raw: str) -> bool:
    s = clean(raw)
    return bool(re.search(r",\s*AT\b|\bAustria\b|\bÖsterreich\b|\bVienna\b|\bWien\b", s, re.I))


def _a1_ort(raw: str) -> str:
    s = _de_state(raw)
    s = re.sub(r",\s*Austria\b", "", s, flags=re.I)
    s = clean(s).strip(",")
    if not s or s.lower() == "austria":
        return "Österreich"
    return s


def _lot_ort(loc: str, grp: str) -> str:
    loc, grp = clean(loc), clean(grp)
    if grp.lower() == "wien" and re.search(r"Zentrale|Rennweg 44", loc, re.I):
        return "Wien"
    if not loc:
        return grp or "Österreich"
    if not grp or grp.lower() in loc.lower():
        return loc
    return f"{loc}, {grp}"


# ---------- 1. Flughafen Wien (VIE) ----------

# Ausdrücklich genannter Arbeitsort einer Detailseite („Dienstort: 1010 Wien“), bis zum Zeilenende
_ARBEITSORT = re.compile(r"\b(?:dienst|arbeits|einsatz)ort\s*:\s*([^\n]{2,80})", re.I)


def _vie_ort(det) -> str:
    """Arbeitsort laut Detailseite. Das Portal hat kein Ortsfeld und nennt die Firmen „am Flughafen Wien“."""
    m = _ARBEITSORT.search(det.get_text("\n", strip=True))
    return clean(m[1]) if m else "Flughafen Wien / Schwechat"


def vie(ctx):
    """Flughafen Wien Gruppe (FWAG & Tochtergesellschaften) über karriere.viennaairport.com/jobboerse."""
    base = "https://karriere.viennaairport.com/jart/prj3/karriere/"
    list_url = "https://karriere.viennaairport.com/jobboerse"
    s = ctx.http.soup(list_url)
    page_txt = s.get_text(" ", strip=True)
    m_cnt = re.search(r"(\d+)\s+gefundene\s+Jobs", page_txt)
    if not m_cnt:
        raise SourceError("VIE: Trefferanzeige („N gefundene Jobs“) nicht gefunden")
    total_all = int(m_cnt[1])
    if total_all == 0:
        return []

    blocks = s.select("div.bg-odd, div.bg-even")
    if not blocks:
        raise SourceError("VIE: keine Stellenblöcke (.bg-odd/.bg-even) gefunden")

    out, seen = [], set()
    for b in blocks:
        # Nur interne Flughafen-Wien-Gruppe-Stellen (job_id=…); Drittanbieter am Standort (Shops/Gastro) auslassen
        a = b.select_one('a[href*="job_id="]')
        if not a:
            continue
        m_id = re.search(r"job_id=([0-9a-fA-F]+)", a["href"])
        if not m_id:
            continue
        jid = m_id[1]
        if jid in seen:
            continue
        seen.add(jid)

        h3 = b.select_one("h3")
        t = html.unescape(clean(h3.get_text(" ") if h3 else ""))
        if not t:
            continue
        firma_el = b.select_one(".firma")
        firma = html.unescape(clean(firma_el.get_text(" ") if firma_el else "")) or "Flughafen Wien AG"

        meta = {}
        for lbl in b.select(".color-green"):
            key = clean(lbl.get_text(" ")).rstrip(":").lower()
            val = clean(lbl.parent.get_text(" ").replace(lbl.get_text(" "), "", 1)) if lbl.parent else ""
            if key and val:
                meta[key] = val

        link = urllib.parse.urljoin(base, a["href"])
        sal, frist, ort = "", "", ""  # Detailseite nicht lesbar: Ort bleibt leer („Ort unklar“)
        try:
            det = ctx.http.soup(link)
            ort = _vie_ort(det)
            det_txt = clean(det.get_text(" "))
            sal = _extract_sal(det_txt)
            mf = re.search(r"(?:Bewerbungsfrist|Frist|bis\s+zum)\s*:?\s*(\d{1,2}\.\s*\d{1,2}\.\s*\d{4})", det_txt, re.I)
            if mf:
                frist = dmy(parse_date(mf[1]))
        except SourceError:
            pass

        r = rec(
            id=f"vie-{jid}",
            t=t,
            d=firma,
            f=frist,
            o=ort,
            a=meta.get("anstellungsart", ""),
            b=meta.get("kategorie", ""),
            g="Flughafen Wien (VIE)",
            l=link,
        )
        if sal:
            r["sal"] = sal
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)

    if not out:
        raise SourceError(f"VIE: 0 interne FWAG-Stellen aus {len(blocks)} Blöcken gelesen (Portal meldet {total_all})")
    return out


# ---------- 2. OMV (Wien & Österreich) ----------

def omv(ctx):
    """OMV Österreich (Wien, Schwechat, Gänserndorf) über SAP SuccessFactors (careers.omv.com, Land AT)."""
    rows = successfactors(
        ctx.http,
        "https://careers.omv.com",
        "/search/?q=&locale=de_DE&optionsFacetsDD_country=AT",
    )
    out = []
    for x in rows:
        if not _is_omv_austria(x.get("o") or ""):
            continue
        t = html.unescape(clean(x["t"]))
        if not t:
            continue
        link = html.unescape(x["l"])
        sal = ""
        try:
            sal = _extract_sal(ctx.http.soup(link).get_text(" "))
        except SourceError:
            pass
        r = rec(
            id=f"omv-{x['id']}",
            t=t,
            d="OMV",
            o=_omv_ort(x.get("o") or ""),
            b=clean(x.get("dept") or x.get("fac") or ""),
            g="OMV (Wien & Österreich)",
            l=link,
        )
        if x.get("date") and parse_date(x["date"]):
            r["pd"] = parse_date(x["date"]).isoformat()
        if sal:
            r["sal"] = sal
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


# ---------- 3. A1 Telekom Austria ----------

def a1(ctx):
    """A1 Telekom Austria (strikt Österreich) über WordPress-REST-API von jobs.a1.com."""
    base_api = "https://jobs.a1.com/de/wp-json/a1-group/v1/filter-jobs"
    items, total, max_pages = [], None, 1
    page = 1
    while page <= max_pages and page <= 30:
        j = ctx.http.json(f"{base_api}?per-page=100&country=austria&page={page}")
        if not isinstance(j, dict) or not isinstance(j.get("items"), list) or j.get("totalItems") is None:
            raise SourceError(f"A1: unerwartete API-Antwort auf Seite {page}")
        total = int(j["totalItems"])
        max_pages = max(1, int(j.get("maxPages") or 1))
        if total == 0:
            return []
        batch = j["items"]
        if not batch:
            break
        items.extend(batch)
        page += 1

    if total is None:
        raise SourceError("A1: totalItems fehlt")
    by_id, out = set(), []
    for x in items:
        if not isinstance(x, dict):
            continue
        jid = clean(x.get("id") or "")
        t = html.unescape(clean(x.get("title") or ""))
        if not jid or not t or jid in by_id:
            continue
        by_id.add(jid)
        tp = x.get("type") if isinstance(x.get("type"), dict) else {}
        comp = html.unescape(clean(x.get("company") or x.get("dataCompany") or "")) or "A1 Telekom Austria AG"
        loc = _a1_ort(html.unescape(clean(x.get("location") or x.get("dataLocation") or "")))
        cat_lbl = html.unescape(clean(tp.get("category") or ""))
        r = rec(
            id=f"a1-{jid}",
            t=t,
            d=comp,
            o=loc,
            a=html.unescape(clean(tp.get("timeType") or "")),
            m=html.unescape(clean(tp.get("remoteType") or "")),
            b=cat_lbl,
            g="A1 Telekom Austria",
            l=clean(x.get("url") or "https://jobs.a1.com/de/job-suche/"),
        )
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)

    if len(out) != total:
        raise SourceError(f"A1: {len(out)} Stellen gelesen, API meldet {total}")
    return out


# ---------- 4. Österreichische Lotterien / Casinos Austria ----------

def lotterien(ctx):
    """Casinos Austria & Österreichische Lotterien Gruppe über glueckimjob.cal-group.at/api/jobs."""
    j = ctx.http.json("https://www.glueckimjob.cal-group.at/api/jobs")
    if not isinstance(j, dict) or not isinstance(j.get("data"), list):
        raise SourceError("Lotterien/Casinos: unerwartete API-Antwort (data fehlt)")
    raw = j["data"]
    if not raw:
        return []

    out, seen = [], set()
    for x in raw:
        if not isinstance(x, dict):
            continue
        jid = clean(x.get("id") or "")
        t = html.unescape(clean(x.get("title") or ""))
        if not jid or not t or jid in seen:
            continue
        seen.add(jid)

        grp = clean(x.get("locationGroup") or "")
        loc = clean(x.get("location") or "")
        # Nur Österreich (falls Casinos Austria International Auslandsstellen ausschreibt)
        if grp and grp.lower() not in _AT_STATES:
            continue

        brands = [clean(b.get("label")) for b in (x.get("brand") or []) if isinstance(b, dict) and b.get("label")]
        jtypes = [clean(b.get("label")) for b in (x.get("jobType") or []) if isinstance(b, dict) and b.get("label")]
        cats = [clean(b.get("label")) for b in (x.get("jobCategory") or []) if isinstance(b, dict) and b.get("label")]
        ho = [
            clean(b.get("label"))
            for b in (x.get("homeoffice") or [])
            if isinstance(b, dict) and b.get("label") and clean(b.get("label")).lower() != "nicht möglich"
        ]

        r = rec(
            id=f"lot-{jid}",
            t=t,
            d=", ".join(brands) or "Casinos Austria / Österreichische Lotterien",
            o=_lot_ort(loc, grp),
            a=", ".join(jtypes),
            m=", ".join(ho),
            b=", ".join(cats),
            g="Österreichische Lotterien / Casinos Austria",
            l=clean(x.get("url") or "https://www.glueckimjob.cal-group.at/jobs"),
        )
        pd = iso_vienna(x.get("postDate"))
        if pd:
            r["pd"] = pd
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)

    if not out:
        raise SourceError("Lotterien/Casinos: keine verwertbaren Österreich-Stellen in API-Daten")
    return out


# ---------- 5. EVN (NÖ & Wien) ----------

def evn(ctx):
    """EVN Gruppe über JSON-API karriere.evn.at/api/v1/jobs (inkl. KV-Gehalt im Beschreibungstext)."""
    arr = ctx.http.json("https://karriere.evn.at/api/v1/jobs")
    if not isinstance(arr, list):
        raise SourceError("EVN: unerwartete API-Antwort (keine Liste)")
    if not arr:
        return []

    out, seen = [], set()
    for x in arr:
        if not isinstance(x, dict):
            continue
        jid = clean(x.get("id") or "")
        t = html.unescape(clean(x.get("name") or ""))
        if not jid or not t or jid in seen:
            continue
        seen.add(jid)

        sub = clean(x.get("subTitle") or "")
        occ = clean(x.get("occupationType") or "")
        if not occ:
            m_occ = re.search(r"\b(Vollzeit|Teilzeit|Lehre|Praktikum|Geringfügig)\b", sub, re.I)
            occ = m_occ[1] if m_occ else ""
        start_txt = "ab sofort" if re.search(r"ab\s+sofort", sub, re.I) else ""
        loc = clean(x.get("location") or "")  # fehlt der Ort, bleibt er leer („Ort unklar“)
        sal = _extract_sal((x.get("additionalText") or "") + " " + (x.get("content") or ""))
        raw_url = clean(x.get("url") or "")
        link = re.sub(r"\?referrer=XML$", "", raw_url) if raw_url else f"https://evn.bewerberportal.at/job/{jid}"

        r = rec(
            id=f"evn-{jid}",
            t=t,
            d="EVN",
            o=loc,
            a=occ,
            b=clean(x.get("jobProfile") or ""),
            s=start_txt,
            g="EVN (NÖ & Wien)",
            l=link,
        )
        pd = iso_vienna(x.get("dateSinceOnline") or x.get("dateOfCreation"))
        if pd:
            r["pd"] = pd
        if sal:
            r["sal"] = sal
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)

    if not out:
        raise SourceError("EVN: keine verwertbaren Stellen in API-Liste")
    return out


# ---------- 6. Österreichische Staatsdruckerei (OeSD) ----------

def oesd(ctx):
    """Österreichische Staatsdruckerei (OeSD) über WP-Job-Manager-AJAX auf staatsdruckerei.at."""
    ajax_url = "https://www.staatsdruckerei.at/jm-ajax/get_listings/"
    out, seen = [], set()
    page, max_pages = 1, 1

    while page <= max_pages and page <= 20:
        r = ctx.http.post(
            ajax_url,
            data={"per_page": 50, "page": page, "orderby": "featured", "order": "DESC"},
        )
        try:
            j = r.json()
        except ValueError as e:
            raise SourceError(f"OeSD: ungültiges JSON von jm-ajax: {e}") from e
        if not isinstance(j, dict) or "found_jobs" not in j or "html" not in j:
            raise SourceError("OeSD: unerwartete WP-Job-Manager-Antwort")

        if not j["found_jobs"]:
            if page == 1 and ("no_job_listings_found" in j["html"] or int(j.get("max_num_pages") or 0) == 0):
                return []
            break

        max_pages = max(1, int(j.get("max_num_pages") or 1))
        sp = BeautifulSoup(j["html"], "lxml")
        for li in sp.select("li.job_listing"):
            a = li.select_one("a[href]")
            if not a:
                continue
            link = urllib.parse.urljoin("https://www.staatsdruckerei.at/", a["href"])
            h = li.select_one("h3") or a
            t = html.unescape(clean(h.get_text(" ")))
            if not t:
                continue
            jid = slug(link.rstrip("/").rsplit("/", 1)[-1] or t, 60)
            if jid in seen:
                continue
            seen.add(jid)

            loc_el = li.select_one(".location")
            type_el = li.select_one(".job-type")
            time_el = li.select_one("time[datetime]")
            rec_item = rec(
                id=f"oesd-{jid}",
                t=t,
                d="Österreichische Staatsdruckerei (OeSD)",
                o=clean(loc_el.get_text(" ")) if loc_el else "Wien",
                a=clean(type_el.get_text(" ")) if type_el else "",
                g="Österreichische Staatsdruckerei (OeSD)",
                l=link,
            )
            if time_el and time_el.get("datetime"):
                pd = iso_vienna(time_el["datetime"])
                if pd:
                    rec_item["pd"] = pd
            if INITIATIV.search(t):
                rec_item["_neu_ausfiltern"] = True
            out.append(rec_item)
        page += 1

    if not out:
        raise SourceError("OeSD: found_jobs=true, aber keine Stellen in HTML-Liste gefunden")
    return out


# ---------- 7. Münze Österreich (Wien) ----------

def muenze(ctx):
    """Münze Österreich AG über muenzeoesterreich.at/ueber-uns/offene-stellen."""
    url = "https://www.muenzeoesterreich.at/ueber-uns/offene-stellen"
    s = ctx.http.soup(url)
    main = s.select_one("main") or s
    area = main.select_one(".content-area") or main
    txt = clean(main.get_text(" "))

    out, seen = [], set()
    for a in area.select("a[href]"):
        href = urllib.parse.urljoin(url, a["href"])
        t = html.unescape(clean(a.get_text(" ")))
        if not t or href in seen:
            continue
        is_job = (
            "/ueber-uns/offene-stellen/" in href
            or href.lower().endswith(".pdf")
            or bool(re.search(r"karriere|job|stelle|bewerb|vacanc|onlyfy|prescreen|personio|rexx|umantis", href, re.I))
        )
        if not is_job or href.rstrip("/") == url.rstrip("/"):
            continue
        seen.add(href)
        jid = slug(href.rstrip("/").rsplit("/", 1)[-1] or t, 60)
        r = rec(
            id=f"muenze-{jid}",
            t=t,
            d="Münze Österreich AG",
            o="Wien",
            g="Münze Österreich (Wien)",
            l=href,
        )
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)

    if not out:
        if re.search(r"(?:aktuell|derzeit)\s+keine\s+offenen?\s+Stellen", txt, re.I):
            return []
        raise SourceError("Münze Österreich: keine Stellen-Links und kein Hinweis „Aktuell keine offenen Stellen“")
    return out
# <<< AGY
