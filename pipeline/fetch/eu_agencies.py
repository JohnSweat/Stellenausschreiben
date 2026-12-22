# >>> AGY [2026-12-17] Paket 2: EU-Finanz- & Schlüsselagenturen (AMLA, EBA, EIOPA, SRB, ACER, ENISA, eu-LISA)
"""Live-Abrufe für sieben EU-Finanz- und Schlüsselagenturen (RecordGroup "eu-extra", tr="EU"):
  - amla   : AMLA – Anti-Money Laundering Authority (Frankfurt, Gestmax)
  - eba    : EBA – European Banking Authority (Paris, Adequasys Next.js + Drupal SNE/Trainees)
  - eiopa  : EIOPA – European Insurance and Occupational Pensions Authority (Frankfurt, Gestmax)
  - srb    : SRB – Single Resolution Board (Brüssel, Drupal Open-Vacancies-Block + Detailseiten)
  - acer   : ACER – EU Agency for the Cooperation of Energy Regulators (Ljubljana, Oracle HCM REST API)
  - enisa  : ENISA – EU Agency for Cybersecurity (Athen / Brüssel, Adequasys Next.js + Drupal Open-Tabelle)
  - eulisa : eu-LISA (Tallinn / Straßburg / St. Johann im Pongau, Adequasys Next.js)

Vertrag (wie traeger.py): jede Funktion bekommt ctx (ctx.http, ctx.browser) und liefert list[dict] via
traeger.rec(...). Eine leere Liste [] wird nur zurückgegeben, wenn das Portal selbst 0 offene Stellen belegt;
andernfalls wird SourceError ausgelöst. Geschlossene / abgelaufene / „under assessment“-Verfahren werden
konsequent ausgeschlossen. Gehaltsstufen (AD, AST, AST/SC, FG I–IV, SNE, Trainee) werden normiert in `d`
mitgeführt, damit pipeline/fetch/salary.py die tagesaktuellen EU-Statutsgehälter automatisch berechnet.
"""
from __future__ import annotations

import datetime
import json
import re
import urllib.parse

from bs4 import BeautifulSoup

from .common import SourceError, clean, dmy, parse_date, today, vollstaendig, zahl
from .traeger import rec, slug


# ---------- Gemeinsame Hilfsfunktionen ----------

_GRADE_RE = re.compile(
    r"\b(?:"
    r"AST[-/]SC\s*[1-6](?:\s*[-–]\s*(?:AST[-/]SC\s*)?[1-6])?|"
    r"(?:AD|AST)\s*\d{1,2}(?:\s*[-–]\s*(?:(?:AD|AST)\s*)?\d{1,2})?|"
    r"FG\s*(?:IV|III|II|I)"
    r")\b",
    re.I,
)


def _today_date() -> datetime.date:
    return datetime.date.fromisoformat(today())


def _parse_eu_date(s: str) -> datetime.date | None:
    """Parst EU-Datumsformate inkl. DD/MM/YYYY (mit oder ohne Uhrzeit)."""
    s = clean(s)
    if not s:
        return None
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s)
    if m:
        try:
            return datetime.date(int(m[3]), int(m[2]), int(m[1]))
        except ValueError:
            pass
    return parse_date(s)


def _is_expired(d: datetime.date | None) -> bool:
    return d is not None and d < _today_date()


def _norm_grade(raw: str) -> str:
    """Normiert EU-Besoldungsgruppen für Anzeige & salary.py (z. B. AD7-AD8 -> AD 7–AD 8, FGIII -> FG III)."""
    s = clean(raw)
    if not s:
        return ""
    m = _GRADE_RE.search(s)
    if not m:
        return ""
    g = m.group(0).upper()
    m_sc = re.fullmatch(r"AST[-/]SC\s*([1-6])(?:\s*[-–]\s*(?:AST[-/]SC\s*)?([1-6]))?", g)
    if m_sc:
        return f"AST/SC {m_sc[1]}–AST/SC {m_sc[2]}" if m_sc[2] else f"AST/SC {m_sc[1]}"
    m_ad = re.fullmatch(r"(AD|AST)\s*(\d{1,2})(?:\s*[-–]\s*(?:(?:AD|AST)\s*)?(\d{1,2}))?", g)
    if m_ad:
        return f"{m_ad[1]} {m_ad[2]}–{m_ad[1]} {m_ad[3]}" if m_ad[3] else f"{m_ad[1]} {m_ad[2]}"
    m_fg = re.fullmatch(r"FG\s*(IV|III|II|I)", g)
    if m_fg:
        return f"FG {m_fg[1]}"
    return g


def _join_d(*parts: str) -> str:
    out, seen = [], set()
    for p in parts:
        p = clean(p)
        if not p:
            continue
        k = p.lower()
        if k not in seen:
            seen.add(k)
            out.append(p)
    return " · ".join(out)


def _norm_eu_loc(raw: str, default: str = "") -> str:
    """Normiert häufige englische EU-Dienstort-Bezeichnungen auf konsistente deutsche Schreibweisen."""
    s = clean(raw)
    if not s:
        return default
    parts = [clean(p) for p in re.split(r"\s*/\s*|\s*;\s*", s) if clean(p)]
    mapped, seen = [], set()
    for p in parts:
        pl = p.lower()
        if "tallinn" in pl:
            loc = "Tallinn, Estland"
        elif "strasbourg" in pl or "straßburg" in pl:
            loc = "Straßburg, Frankreich"
        elif "st. johann" in pl or "sankt johann" in pl or "pongau" in pl:
            loc = "St. Johann im Pongau, Österreich"
        elif "athens" in pl or "athen" in pl or "marousi" in pl:
            loc = "Athen, Griechenland"
        elif "heraklion" in pl:
            loc = "Heraklion, Griechenland"
        elif "brussels" in pl or "brüssel" in pl or "bruxelles" in pl:
            loc = "Brüssel, Belgien"
        elif "frankfurt" in pl:
            loc = "Frankfurt, Deutschland"
        elif "paris" in pl or "courbevoie" in pl or "défense" in pl:
            loc = "Paris, Frankreich"
        elif "ljubljana" in pl:
            loc = "Ljubljana, Slowenien"
        else:
            loc = p
        if loc not in seen:
            seen.add(loc)
            mapped.append(loc)
    return " / ".join(mapped) if mapped else default


def _gestmax(ctx, base: str, agency: str) -> list[dict]:
    """Liest alle aktuell offenen Ausschreibungen aus einem Gestmax-Portal (AMLA, EIOPA).

    Liefert strukturierte Roh-Einträge {id, title, url, fields}.
    """
    url = base.rstrip("/") + "/search"
    seen_pages, out, seen_ids = set(), [], set()
    total = None

    while url and url not in seen_pages and len(seen_pages) < 20:
        seen_pages.add(url)
        s = ctx.http.soup(url)
        txt = s.get_text(" ", strip=True)
        items = s.select("a.list-group-item[href]")
        if len(seen_pages) == 1:
            n = s.select_one("#pager-total-results")
            total = zahl(r"(\d+)", n.get_text()) if n else (0 if re.search(r"No jobs match", txt, re.I) else None)
        for a in items:
            href = urllib.parse.urljoin(base, a["href"]).split("?")[0]
            m = re.search(r"/(\d+)/\d+/", href)
            if not m:
                continue
            jid = m[1]
            if jid in seen_ids:
                continue
            seen_ids.add(jid)
            h3 = a.select_one("h3.list-group-item-heading, h3, h2")
            if h3:
                for sr in h3.select(".sr-only"):
                    sr.decompose()
                title = clean(h3.get_text(" "))
            else:
                title = clean(a.get_text(" "))
            fields = {}
            for div in a.select(".listdiv-item"):
                lbl_el = div.select_one(".listdiv-label")
                val_el = div.select_one(".listdiv-value")
                lbl = clean(lbl_el.get_text(" ")).rstrip(":").strip().lower() if lbl_el else ""
                val = clean(val_el.get_text(" ")) if val_el else ""
                if lbl:
                    fields[lbl] = val
            out.append({"id": jid, "title": title, "url": href, "fields": fields})

        nxt = s.select_one('.pagination a[rel="next"][href], a.next[href]')
        url = urllib.parse.urljoin(base, nxt["href"]) if nxt else None

    vollstaendig(agency, len(out), total)
    return out


def _adequasys_next(ctx, url: str, agency: str) -> list[dict]:
    """Liest alle offenen Ausschreibungen aus einem Adequasys Next.js-Portal (EBA, ENISA, eu-LISA)."""
    s = ctx.http.soup(url)
    nd = s.select_one("script#__NEXT_DATA__")
    if not nd or not nd.string:
        raise SourceError(f"{agency}: __NEXT_DATA__ auf {url} nicht gefunden")
    try:
        data = json.loads(nd.string)
    except json.JSONDecodeError as e:
        raise SourceError(f"{agency}: ungültiges __NEXT_DATA__ JSON auf {url}: {e}")
    pp = (data.get("props") or {}).get("pageProps")
    if not isinstance(pp, dict) or not isinstance(pp.get("offers"), list):
        raise SourceError(f"{agency}: pageProps.offers auf {url} fehlt")
    # Das Portal nennt keine Gesamtzahl. Genau eine volle Seite: nicht erkennbar, ob weitere Stellen folgen.
    if len(pp["offers"]) == pp.get("nbOfOffersPerPage"):
        raise SourceError(f"{agency}: genau {len(pp['offers'])} Stellen, so viele wie auf eine Seite passen – weitere Stellen möglich")
    return pp["offers"]


def _offer_info(offer: dict) -> dict[str, str]:
    """Extrahiert die `information`-Liste eines Adequasys-Next.js-Angebots nach ID und normalisiertem Label."""
    info = {}
    for item in offer.get("information") or []:
        val = clean(item.get("value"))
        if not val:
            continue
        iid = clean(item.get("id")).lower()
        lbl = clean(item.get("label")).lower()
        if iid:
            info[iid] = val
        if lbl and lbl not in info:
            info[lbl] = val
    return info


# ---------- 1. AMLA (Frankfurt) ----------

def amla(ctx) -> list[dict]:
    """AMLA – Anti-Money Laundering Authority (Frankfurt) über amla.gestmax.eu/search.

    Nur aktuell offene Ausschreibungen (geschlossene / „Applications under assessment“-Verfahren erscheinen
    nicht in Gestmax; abgelaufene Fristen werden zusätzlich ausgefiltert).
    """
    items = _gestmax(ctx, "https://amla.gestmax.eu", "AMLA")
    out = []
    for it in items:
        f = it["fields"]
        dl = _parse_eu_date(f.get("closing date for applications", "") or f.get("end of publication", ""))
        if _is_expired(dl):
            continue
        post_type = f.get("type of post", "")
        sel_type = f.get("type of selection", "")
        grade = _norm_grade(f.get("job grade", "") or f.get("function group", "") or it["title"])
        restricted = bool(sel_type) and "external" not in sel_type.lower()
        d = _join_d(
            "AMLA",
            post_type,
            grade,
            "restricted" if restricted else "",
        )
        r = rec(
            id=f"amla-{it['id']}",
            t=it["title"],
            d=d,
            f=dmy(dl),
            o="Frankfurt, Deutschland",
            b=post_type,
            g="AMLA (Frankfurt)",
            l=it["url"],
            bef=True,
        )
        if re.search(r"\btrainee|internship\b", it["title"] + " " + post_type, re.I):
            r["c"] = "Praktikum & Lehre"
        out.append(r)
    return out


# ---------- 2. EBA (Paris) ----------

def eba(ctx) -> list[dict]:
    """EBA – European Banking Authority (Paris).

    Kombiniert:
      1. eRecruitment-Plattform (www.careers.eba.europa.eu/en, Adequasys Next.js) für TA/CA/Traineeships
      2. Offene Stellen auf eba.europa.eu/about-us/careers (Drupal-View) für SNE-/Traineeship-Calls,
         die nicht im eRecruitment-System stehen (dedupliziert).
    """
    offers = _adequasys_next(ctx, "https://www.careers.eba.europa.eu/en", "EBA")
    out, seen_refs, seen_titles = [], set(), set()

    for off in offers:
        info = _offer_info(off)
        dl = _parse_eu_date(info.get("deadline", ""))
        if _is_expired(dl):
            continue
        title = clean(off.get("title"))
        if not title:
            continue
        ref = info.get("reference", "")
        ctype = info.get("job", "") or info.get("contract type", "") or clean((off.get("job") or {}).get("title"))
        grade = _norm_grade(info.get("c-crg-idx", "") or info.get("grade", "") or title or ref)
        sel_type = info.get("eu-selection-proc-type", "")
        restricted = bool(sel_type and "internal" in sel_type.lower() and "public" not in sel_type.lower() and "external" not in sel_type.lower())
        uri = clean(off.get("uri")) or f"https://www.careers.eba.europa.eu/en/our-vacancies/{off.get('slug', '')}-{off['id']}"
        d = _join_d("EBA", ctype, grade, "restricted" if restricted else "", ref)
        r = rec(
            id=f"eba-{off['id']}",
            t=title,
            d=d,
            f=dmy(dl),
            o="Paris, Frankreich",
            b=ctype,
            g="EBA (Paris)",
            l=uri,
            bef=True,
        )
        if re.search(r"\btrainee|internship\b", title + " " + ctype, re.I):
            r["c"] = "Praktikum & Lehre"
        out.append(r)
        if ref:
            seen_refs.add(ref.lower())
        seen_titles.add(title.lower())

    # Ergänzung: offene SNE-/Traineeship-Calls auf der Drupal-Karriereseite (nicht im eRecruitment gelistet).
    # Ein Fehler hier lässt die ganze Teil-Quelle scheitern: Sonst fehlten diese Stellen, und der Lauf meldete „ok“.
    s = ctx.http.soup("https://www.eba.europa.eu/about-us/careers?f%5B0%5D=vacancy_status%3Aopen")
    arts = s.select("article.teaser-vacancy")
    n = zahl(r"(\d+)\s+vacanc(?:y|ies)\b", s.get_text(" "))
    if n != len(arts) and (n is not None or arts):
        raise SourceError(f"EBA (Karriereseite): {len(arts)} Stellen gelesen, Seite meldet {n}")
    for art in arts:
        txt = art.get_text("\n", strip=True)
        lines = [clean(x) for x in txt.splitlines() if clean(x)]
        if not any(x.lower() == "open" for x in lines):
            continue
        a = art.select_one('a[href*="/about-us/careers/vacancies/"]')
        if not a:
            continue
        title = clean(a.get_text(" "))
        href = urllib.parse.urljoin("https://www.eba.europa.eu", a["href"])
        dl_m = re.search(r"Deadline\s*\n\s*([^\n]+)", txt, re.I)
        dl = _parse_eu_date(dl_m[1]) if dl_m else None
        if _is_expired(dl):
            continue
        pub_m = re.search(r"Publication date\s*\n\s*([^\n]+)", txt, re.I)
        pub = _parse_eu_date(pub_m[1]) if pub_m else None
        typ_m = re.search(r"Type\s*\n\s*([^\n]+)", txt, re.I)
        ctype = clean(typ_m[1]) if typ_m else ""
        ref = lines[1] if len(lines) > 1 and lines[1].lower() != "open" else ""
        if (ref and ref.lower() in seen_refs) or title.lower() in seen_titles:
            continue
        grade = _norm_grade(title + " " + ref)
        if "seconded" in (title + " " + ctype).lower() or "sne" in (ref + " " + ctype).lower():
            ctype_d = "Seconded National Expert (SNE)"
        else:
            ctype_d = ctype
        r = rec(
            id="eba-" + slug(href.rstrip("/").rsplit("/", 1)[-1], 60),
            t=title,
            d=_join_d("EBA", ctype_d, grade, ref),
            f=dmy(dl),
            o="Paris, Frankreich",
            b=ctype or ctype_d,
            g="EBA (Paris)",
            l=href,
            bef=True,
            pd=pub.isoformat() if pub else "",
        )
        if re.search(r"\btrainee|internship\b", title + " " + ctype, re.I):
            r["c"] = "Praktikum & Lehre"
        out.append(r)
        if ref:
            seen_refs.add(ref.lower())
        seen_titles.add(title.lower())

    return out


# ---------- 3. EIOPA (Frankfurt) ----------

def eiopa(ctx) -> list[dict]:
    """EIOPA – European Insurance and Occupational Pensions Authority (Frankfurt) über eiopa.gestmax.eu/search."""
    items = _gestmax(ctx, "https://eiopa.gestmax.eu", "EIOPA")
    out = []
    for it in items:
        f = it["fields"]
        dl = _parse_eu_date(f.get("end of publication", "") or f.get("closing date for applications", ""))
        if _is_expired(dl):
            continue
        pub = _parse_eu_date(f.get("publication start", ""))
        ref = f.get("ref.", "") or f.get("ref", "")
        post_type = f.get("type of post", "")
        grade = _norm_grade(f.get("category and grade", "") or f.get("job grade", "") or it["title"])
        sel_type = f.get("type of selection", "")
        restricted = bool(sel_type) and "external" not in sel_type.lower()
        loc = _norm_eu_loc(f.get("place of employment", ""), "Frankfurt, Deutschland")
        d = _join_d(
            "EIOPA",
            post_type,
            grade,
            "restricted" if restricted else "",
            f"Ref. {ref}" if ref else "",
        )
        r = rec(
            id=f"eiopa-{it['id']}",
            t=it["title"],
            d=d,
            f=dmy(dl),
            o=loc,
            b=post_type,
            g="EIOPA (Frankfurt)",
            l=it["url"],
            bef=True,
            pd=pub.isoformat() if pub else "",
        )
        if re.search(r"\btrainee|internship\b", it["title"] + " " + post_type, re.I):
            r["c"] = "Praktikum & Lehre"
        out.append(r)
    return out


# ---------- 4. SRB (Brüssel) ----------

def srb(ctx) -> list[dict]:
    """SRB – Single Resolution Board (Brüssel) über srb.europa.eu/en/vacancies (nur Open-Vacancies-Block)."""
    base = "https://www.srb.europa.eu"
    s = ctx.http.soup(base + "/en/vacancies")
    blk = s.select_one("#block-views-block-srb-vacancy-open-vacancies")
    if blk is None:
        # Falls der Open-Block bei 0 offenen Stellen ausgeblendet wird, Seite über Überschriften verifizieren
        txt = s.get_text(" ", strip=True)
        if "Reserve lists" not in txt and "Come work with us" not in txt:
            raise SourceError("SRB: weder Open-Vacancies-Block noch erwartete Karriereseite gefunden")
        return []

    if blk.select_one('[rel="next"]'):
        raise SourceError("SRB: Block mit offenen Stellen hat eine weitere Seite")
    out, seen = [], set()
    for art in blk.select("article.srb-vacancy, article"):
        a = art.select_one("h3 a[href], h2 a[href], a[href*='/en/content/']")
        if not a:
            continue
        href = urllib.parse.urljoin(base, a["href"])
        if href in seen:
            continue
        seen.add(href)
        title = clean(a.get_text(" "))
        lvl_el = art.select_one(".field-name-srb-vacancy-function-group")
        lvl_raw = re.sub(r"^Level:\s*", "", clean(lvl_el.get_text(" ")), flags=re.I) if lvl_el else ""
        t_el = art.select_one("time[datetime]")
        dl = _parse_eu_date(t_el["datetime"] if t_el and t_el.get("datetime") else (t_el.get_text(" ") if t_el else ""))
        if dl is None:
            dm = re.search(r"Deadline:\s*([^\n|]+)", art.get_text("\n", strip=True), re.I)
            dl = _parse_eu_date(dm[1]) if dm else None
        if _is_expired(dl):
            continue

        # Detailseite nachladen für Vertragstyp (TA/CA/SNE/Trainee), Bereich und genaue Stufe
        ctype, area, loc_raw = "", "", ""
        try:
            ds = ctx.http.soup(href)
            main_txt = (ds.select_one("main") or ds).get_text("\n", strip=True)
            m_ct = re.search(r"Type of contract\s*\n\s*([^\n]+)", main_txt, re.I)
            if m_ct:
                ctype = clean(m_ct[1])
            m_ar = re.search(r"Area\s*\n\s*([^\n]+)", main_txt, re.I)
            if m_ar:
                area = clean(m_ar[1])
            m_loc = re.search(r"Place of employment\s*\n\s*([^\n]+)", main_txt, re.I)
            if m_loc:
                loc_raw = clean(m_loc[1])
            if not lvl_raw:
                m_fg = re.search(r"Function group and grade\s*\n\s*([^\n]+)", main_txt, re.I)
                if m_fg:
                    lvl_raw = clean(m_fg[1])
        except SourceError:
            pass

        ref_m = re.search(r"\b(SRB/[A-Z0-9/\-]+)\b", title)
        ref = ref_m[1] if ref_m else ""
        grade = _norm_grade(lvl_raw or title)
        if not grade and re.search(r"\bSNE\b|Seconded National", lvl_raw + " " + ctype + " " + title, re.I):
            ctype = ctype or "Seconded National Expert (SNE)"
        restricted = bool(re.search(r"\binternal\b|\binter-?agency\b", title + " " + ctype, re.I) and "external" not in (title + " " + ctype).lower())
        d = _join_d("SRB", ctype, grade, "restricted" if restricted else "", ref)
        r = rec(
            id="srb-" + slug(href.rstrip("/").rsplit("/", 1)[-1], 60),
            t=title,
            d=d,
            f=dmy(dl),
            o=_norm_eu_loc(loc_raw, "Brüssel, Belgien"),
            b=area or ctype,
            g="SRB (Brüssel)",
            l=href,
            bef=True,
        )
        if re.search(r"\btrainee|internship|blue book\b", title + " " + ctype + " " + lvl_raw, re.I):
            r["c"] = "Praktikum & Lehre"
        out.append(r)
    return out


# ---------- 5. ACER (Ljubljana) ----------

def acer(ctx) -> list[dict]:
    """ACER – EU Agency for the Cooperation of Energy Regulators (Ljubljana) über Oracle HCM Recruiting API."""
    vanity = "https://careers.acer.europa.eu"
    html = ctx.http.get(vanity + "/en/sites/CX_1/jobs").text
    m_api = re.search(r'data-apibaseurl="([^"]+)"', html)
    api_base = (m_api[1] if m_api else "https://iaaltu.fa.ocs.oraclecloud.eu").rstrip("/").removesuffix(":443")

    reqs, total, offset, limit = [], None, 0, 50
    for _ in range(20):
        u = (
            f"{api_base}/hcmRestApi/resources/latest/recruitingCEJobRequisitions"
            f"?onlyData=true&expand=requisitionList.secondaryLocations,flexFieldsFacet.values"
            f"&finder=findReqs;siteNumber=CX_1,"
            f"facetsList=LOCATIONS%3BWORK_LOCATIONS%3BWORKPLACE_TYPES%3BTITLES%3BCATEGORIES%3BORGANIZATIONS%3BPOSTING_DATES%3BFLEX_FIELDS,"
            f"limit={limit},offset={offset},sortBy=POSTING_DATES_DESC"
        )
        data = ctx.http.json(u)
        items = data.get("items") or []
        if not items or "TotalJobsCount" not in items[0]:
            raise SourceError("ACER: Oracle HCM API ohne TotalJobsCount")
        total = int(items[0]["TotalJobsCount"])
        batch = items[0].get("requisitionList") or []
        reqs.extend(batch)
        offset += len(batch)
        if not batch or offset >= total:
            break

    vollstaendig("ACER", len({x.get("Id") for x in reqs}), total)

    out = []
    for job in reqs:
        jid = clean(job.get("Id"))
        if not jid:
            continue
        title = clean(job.get("Title"))
        posted = _parse_eu_date(job.get("PostedDate", ""))
        loc_raw = clean(job.get("PrimaryLocation"))

        # Detailabruf für Grade, Frist, Abteilung & Flex-Felder (Vertragstyp / Dauer)
        grade_raw, dept, dl, flex_grade, duration = "", "", None, "", ""
        try:
            du = (
                f"{api_base}/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails"
                f"?expand=all&onlyData=true&finder=ById;Id=%22{urllib.parse.quote(jid, safe='')}%22,siteNumber=CX_1"
            )
            dd_items = ctx.http.json(du).get("items") or []
            if dd_items:
                dd = dd_items[0]
                grade_raw = clean(dd.get("JobGrade"))
                dept = clean(dd.get("Department"))
                dl = _parse_eu_date(dd.get("ExternalPostedEndDate", ""))
                loc_raw = clean(dd.get("PrimaryLocation")) or loc_raw
                for fl in dd.get("requisitionFlexFields") or []:
                    pr = clean(fl.get("Prompt")).lower()
                    val = clean(fl.get("Value"))
                    if "function group" in pr or "grade" in pr:
                        flex_grade = val
                    elif "duration" in pr:
                        duration = val
        except SourceError:
            pass

        if _is_expired(dl):
            continue

        grade = _norm_grade(grade_raw or flex_grade or title)
        ctype = ""
        if re.search(r"contract staff|contract agent|\bCA\b", flex_grade, re.I) or grade.startswith("FG "):
            ctype = "Contract Agent (CA)"
        elif re.search(r"temporary staff|temporary agent|\bTA\b", flex_grade, re.I) or grade.startswith(("AD ", "AST")):
            ctype = "Temporary Agent (TA)"
        elif re.search(r"\bSNE\b|Seconded National", title + " " + jid, re.I):
            ctype = "Seconded National Expert (SNE)"
        elif re.search(r"trainee", title + " " + jid, re.I):
            ctype = "Traineeship"
        elif re.search(r"graduate", title + " " + jid, re.I):
            ctype = "Graduate Programme"

        sl = slug(jid, 60)
        rid = sl if sl.startswith("acer-") else f"acer-{sl}"
        d = _join_d("ACER", ctype, grade, jid)
        r = rec(
            id=rid,
            t=title,
            d=d,
            f=dmy(dl),
            o=_norm_eu_loc(loc_raw, "Ljubljana, Slowenien"),
            b=dept or ctype,
            u=duration or "befristet",
            g="ACER (Ljubljana)",
            l=f"{vanity}/en/sites/CX_1/job/{urllib.parse.quote(jid, safe='')}",
            bef=True,
            pd=posted.isoformat() if posted else "",
        )
        if re.search(r"\btrainee|internship|graduate programme\b", title + " " + ctype, re.I):
            r["c"] = "Praktikum & Lehre"
        out.append(r)
    return out


# ---------- 6. ENISA (Athen / Heraklion / Brüssel) ----------

def _enisa_zeilen(ctx) -> list:
    """Zeilen der Ausschreibungstabelle, 10 je Seite, nach Frist absteigend. Weiterblättern, bis eine Frist abgelaufen ist.
    Danach folgen nur ältere. Stimmt die Reihenfolge nicht oder fehlt ein Datum: weiter, bis eine ganze Seite abgelaufen ist.
    So kommt das Skript meist mit Seite 1 aus; Seite 2 zeigte in manchen Läufen (22.12.2026) noch einmal Seite 1."""
    zeilen = []
    for page in range(20):
        neu = (s := ctx.http.soup(f"https://www.enisa.europa.eu/careers?page={page}")).select("table tbody tr")
        if not neu:
            raise SourceError(f"ENISA: Seite {page + 1} der Ausschreibungstabelle auf enisa.europa.eu/careers ist leer oder fehlt")
        if page and [str(tr) for tr in neu] == [str(tr) for tr in zeilen[-len(neu):]]:
            raise SourceError(f"ENISA: Seite {page + 1} der Ausschreibungstabelle zeigt dieselben Zeilen wie Seite {page}")
        zeilen += neu
        fristen = [_parse_eu_date(clean(td[3].get_text(" "))) for tr in neu if len(td := tr.select("td")) >= 5]
        if not s.select_one('a[rel="next"]') or all(d and _is_expired(d) for d in fristen):
            return zeilen
        if all(fristen) and fristen == sorted(fristen, reverse=True) and _is_expired(fristen[-1]):
            return zeilen
    raise SourceError("ENISA: Ausschreibungstabelle hat mehr als 20 Seiten")


def enisa(ctx) -> list[dict]:
    """ENISA – EU Agency for Cybersecurity (Athen / Heraklion / Brüssel).

    Kombiniert:
      1. Neue eRecruitment-Plattform (opportunities.enisa.europa.eu/en, Adequasys Next.js)
      2. Offene Zeilen (Status == "Open") in der Drupal-Ausschreibungstabelle (www.enisa.europa.eu/careers),
         z. B. laufende SNE-Calls (dedupliziert nach Referenz & Titel).
    """
    offers = _adequasys_next(ctx, "https://opportunities.enisa.europa.eu/en", "ENISA")
    out, seen_refs, seen_titles = [], set(), set()

    for off in offers:
        info = _offer_info(off)
        dl = _parse_eu_date(info.get("deadline", ""))
        if _is_expired(dl):
            continue
        title = clean(off.get("title"))
        if not title:
            continue
        ref = info.get("reference", "")
        ctype = info.get("job", "") or info.get("open opportunities", "") or info.get("contract type", "") or clean((off.get("job") or {}).get("title"))
        grade = _norm_grade(info.get("grade", "") or info.get("c-crg-idx", "") or title or ref)
        loc = _norm_eu_loc(info.get("lieu-travail", "") or info.get("location", ""), "Athen / Brüssel")
        sel_type = info.get("eu-selection-proc-type", "")
        restricted = bool(sel_type and "internal" in sel_type.lower() and "public" not in sel_type.lower() and "external" not in sel_type.lower())
        uri = clean(off.get("uri")) or f"https://opportunities.enisa.europa.eu/en/our-offers/{off.get('slug', '')}-{off['id']}"
        d = _join_d("ENISA", ctype, grade, "restricted" if restricted else "", ref)
        r = rec(
            id=f"enisa-{off['id']}",
            t=title,
            d=d,
            f=dmy(dl),
            o=loc,
            b=ctype,
            g="ENISA (Athen / Brüssel)",
            l=uri,
            bef=True,
        )
        if re.search(r"\btrainee|internship\b", title + " " + ctype, re.I):
            r["c"] = "Praktikum & Lehre"
        out.append(r)
        if ref:
            seen_refs.add(ref.lower())
        seen_titles.add(title.lower())

    # Ergänzung: offene Stellen (Status == "Open") aus der Drupal-Tabelle auf enisa.europa.eu/careers
    for tr in _enisa_zeilen(ctx):
        tds = tr.select("td")
        if len(tds) < 5:
            continue
        status = clean(tds[4].get_text(" "))
        if status.lower() != "open":
            continue
        a = tds[0].select_one("a[href]")
        title = clean(a.get_text(" ")) if a else clean(tds[0].get_text(" "))
        href = urllib.parse.urljoin("https://www.enisa.europa.eu", a["href"]) if a else "https://www.enisa.europa.eu/careers"
        ref = clean(tds[1].get_text(" "))
        ctype_raw = clean(tds[2].get_text(" "))
        dl = _parse_eu_date(clean(tds[3].get_text(" ")))
        if _is_expired(dl):
            continue
        if (ref and ref.lower() in seen_refs) or title.lower() in seen_titles:
            continue
        ctype_map = {
            "Temp Agent": "Temporary Agent (TA)",
            "Temp Agents I-A": "Temporary Agent (TA · Inter-Agency)",
            "Contract Agent": "Contract Agent (CA)",
            "SNE": "Seconded National Expert (SNE)",
            "Trainee": "Traineeship",
        }
        ctype = ctype_map.get(ctype_raw, ctype_raw)
        grade = _norm_grade(ref + " " + title)
        restricted = ctype_raw == "Temp Agents I-A" or bool(re.search(r"\binternal\b|inter-?agency", title, re.I))
        sl = slug(ref or href.rstrip("/").rsplit("/", 1)[-1], 60)
        rid = sl if sl.startswith("enisa-") else f"enisa-{sl}"
        r = rec(
            id=rid,
            t=title,
            d=_join_d("ENISA", ctype, grade, "restricted" if restricted else "", ref),
            f=dmy(dl),
            o="Athen / Brüssel",
            b=ctype,
            g="ENISA (Athen / Brüssel)",
            l=href,
            bef=True,
        )
        if re.search(r"\btrainee|internship\b", title + " " + ctype_raw, re.I):
            r["c"] = "Praktikum & Lehre"
        out.append(r)
        if ref:
            seen_refs.add(ref.lower())
        seen_titles.add(title.lower())

    return out


# ---------- 7. eu-LISA (Tallinn / Straßburg / St. Johann im Pongau) ----------

def eulisa(ctx) -> list[dict]:
    """eu-LISA (Tallinn / Straßburg / St. Johann im Pongau) über erecruitment.eulisa.europa.eu/en (Adequasys Next.js).

    Interne / nicht-öffentliche Verfahren (`Selection procedure type` != Public oder „Internal for …“)
    werden mit `restricted` in `d` markiert, sodass der UI-Filter (SNE & restricted) sie sauber trennt.
    """
    offers = _adequasys_next(ctx, "https://erecruitment.eulisa.europa.eu/en", "eu-LISA")
    out = []

    for off in offers:
        info = _offer_info(off)
        dl = _parse_eu_date(info.get("deadline", ""))
        if _is_expired(dl):
            continue
        title = clean(off.get("title"))
        if not title:
            continue
        ref = info.get("reference", "")
        ctype = info.get("job", "") or info.get("contract type", "") or clean((off.get("job") or {}).get("title"))
        # Bereichsstufen (z. B. AD5-AD7, AD9-AD14) aus Titel/Ref bevorzugen vor verkürzter Einzelstufe im Grade-Feld
        grade = _norm_grade(title) or _norm_grade(ref) or _norm_grade(info.get("grade", ""))
        sel_type = info.get("eu-selection-proc-type", "") or info.get("selection procedure type", "")
        restricted = (
            (bool(sel_type) and "public" not in sel_type.lower() and "external" not in sel_type.lower())
            or bool(re.search(r"\binternal\s+for\b|\binternal\s+only\b|inter-?agency\s+only", title, re.I))
        )
        loc = _norm_eu_loc(info.get("lieu-travail", "") or info.get("job location", ""), "Tallinn, Estland")
        uri = clean(off.get("uri")) or f"https://erecruitment.eulisa.europa.eu/en/our-jobs/{off.get('slug', '')}-{off['id']}"
        d = _join_d(
            "eu-LISA",
            ctype,
            grade,
            "restricted" if restricted else "",
            f"Ref. {ref}" if ref else "",
        )
        r = rec(
            id=f"eulisa-{off['id']}",
            t=title,
            d=d,
            f=dmy(dl),
            o=loc,
            b=ctype,
            g="eu-LISA",
            l=uri,
            bef=True,
        )
        if re.search(r"\btrainee|internship\b", title + " " + ctype, re.I):
            r["c"] = "Praktikum & Lehre"
        out.append(r)
    return out
# <<< AGY
