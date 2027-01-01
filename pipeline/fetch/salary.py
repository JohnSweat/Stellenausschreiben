# >>> AGY [2026-12-17] Tagesaktuelle Gehaltstabellen (UN/ICSC, OneHR Wien GS, EU-Statut, EZB) & Detail-Gehaltsextraktion
"""Tagesaktuelle Gehälter für internationale Organisationen (UN/UNODC, UNIDO, OSZE), EU-Institutionen & Agenturen
(inkl. EZB) sowie österreichische Arbeitgeber mit gesetzlicher Mindestgehaltsangabe.

Quellen für offizielle, tagesaktuell automatisch nachgeladene Gehaltstabellen (gespeichert in pipeline/salary_scales.json):
  1. EZB-Referenzkurs EUR/USD: https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml
  2. UN ICSC Professional & Higher Base Salary Scale (P-1..P-5, D-1..D-2): https://icsc.un.org/Home/DataSalaryScales
  3. UN ICSC Consolidated Post Adjustment Circular (monatlicher Wien-Multiplikator): https://icsc.un.org/Home/DataPostAdjustment
  4. UN OneHR General Service Scale Wien (G-1..G-7 in EUR): https://onehr.un.org/salary_survey/api/site/getSalaryScaleWithDutyStationId/...
  5. EU-Beamtenstatut Art. 66 (AD/AST/AST-SC), Art. 93 (FG I–IV) & Art. 64 Korrekturkoeffizienten: EU Publications Office Cellar API
  6. EZB Minimum Net Salary Table (Band A–K): https://www.ecb.europa.eu/careers/what-we-offer/contract/html/minimum_net_salary.en.html

Alles rein deterministisch (Standardbibliothek + requests/BeautifulSoup, keine KI, keine Schätzwerte).
Bei vorübergehenden Störungen einer Upstream-Skala greift der letzte verifizierte Stand aus pipeline/salary_scales.json.
"""
from __future__ import annotations

import collections
import concurrent.futures
import datetime
import io
import json
import os
import pathlib
import re
import time
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

from .common import UA, Browser, GepruefteSitzung, Robots, SourceError, clean, jsonld_jobposting, today, warte_auf, wartezeit
from .gehaltsangabe import lies_gehalt

VIENNA_ONEHR_DS_ID = "636b9e0899530c554d34b247"
CELLAR_2026_COM = "52026DC0653"
CELLAR_2025_OJ = "52025XC06564"

# Zuordnung EU-Dienstort -> Land/Stadt-Schlüssel in der offiziellen Art.-64-Korrekturkoeffizienten-Tabelle
EU_CC_MATCH = [
    ("Münich", re.compile(r"\bmünchen\b|\bmunich\b", re.I)),
    ("Varese", re.compile(r"\bvarese\b|\bispra\b", re.I)),
    ("Austria", re.compile(r"\bwien\b|\bvienna\b|\bösterreich\b|\baustria\b", re.I)),
    ("Germany", re.compile(r"\bfrankfurt\b|\bberlin\b|\bdeutschland\b|\bgermany\b|\bköln\b|\bcologne\b|\bkarlsruhe\b|\bbonn\b|\bleipzig\b", re.I)),
    ("France", re.compile(r"\bparis\b|\bstrasbourg\b|\bstraßburg\b|\bangers\b|\blille\b|\bfrankreich\b|\bfrance\b", re.I)),
    ("Netherlands", re.compile(r"\bden haag\b|\bthe hague\b|\bamsterdam\b|\bniederlande\b|\bnetherlands\b|\bpetten\b", re.I)),
    ("Poland", re.compile(r"\bwarschau\b|\bwarsaw\b|\bpolen\b|\bpoland\b", re.I)),
    ("Slovakia", re.compile(r"\bbratislava\b|\bslowakei\b|\bslovakia\b", re.I)),
    ("Slovenia", re.compile(r"\bljubljana\b|\bslowenien\b|\bslovenia\b", re.I)),
    ("Greece", re.compile(r"\bathen\b|\bathens\b|\bthessaloniki\b|\bheraklion\b|\bgriechenland\b|\bgreece\b", re.I)),
    ("Malta", re.compile(r"\bvalletta\b|\bmalta\b", re.I)),
    ("Ireland", re.compile(r"\bdublin\b|\bgrange\b|\birland\b|\bireland\b", re.I)),
    ("Spain", re.compile(r"\bbarcelona\b|\bmadrid\b|\balicante\b|\bbilbao\b|\bsevilla\b|\bseville\b|\bvigo\b|\bspanien\b|\bspain\b", re.I)),
    ("Italy", re.compile(r"\bparma\b|\brom\b|\brome\b|\bturin\b|\btorino\b|\bitalien\b|\bitaly\b", re.I)),
    ("Estonia", re.compile(r"\btallinn\b|\bestland\b|\bestonia\b", re.I)),
    ("Hungary", re.compile(r"\bbudapest\b|\bungarn\b|\bhungary\b", re.I)),
    ("Czechia", re.compile(r"\bprag\b|\bprague\b|\btschechien\b|\bczech", re.I)),
    ("Denmark", re.compile(r"\bkopenhagen\b|\bcopenhagen\b|\bdänemark\b|\bdenmark\b", re.I)),
    ("Sweden", re.compile(r"\bstockholm\b|\bschweden\b|\bsweden\b", re.I)),
    ("Finland", re.compile(r"\bhelsinki\b|\bfinnland\b|\bfinland\b", re.I)),
    ("Portugal", re.compile(r"\blissabon\b|\blisbon\b|\bportugal\b", re.I)),
    ("Latvia", re.compile(r"\briga\b|\blettland\b|\blatvia\b", re.I)),
    ("Lithuania", re.compile(r"\bvilnius\b|\blitauen\b|\blithuania\b", re.I)),
    ("Romania", re.compile(r"\bbukarest\b|\bbucharest\b|\brumänien\b|\bromania\b", re.I)),
    ("Bulgaria", re.compile(r"\bsofia\b|\bbulgarien\b|\bbulgaria\b", re.I)),
    ("Croatia", re.compile(r"\bzagreb\b|\bkroatien\b|\bcroatia\b", re.I)),
    ("Cyprus", re.compile(r"\bnikosia\b|\bnicosia\b|\bzypern\b|\bcyprus\b", re.I)),
]

CC_SHORT = {
    "Austria": "AT", "Germany": "DE", "Münich": "DE-M", "France": "FR", "Netherlands": "NL",
    "Poland": "PL", "Slovakia": "SK", "Slovenia": "SI", "Greece": "GR", "Malta": "MT",
    "Ireland": "IE", "Spain": "ES", "Italy": "IT", "Varese": "IT-V", "Estonia": "EE",
    "Hungary": "HU", "Czechia": "CZ", "Denmark": "DK", "Sweden": "SE", "Finland": "FI",
    "Portugal": "PT", "Latvia": "LV", "Lithuania": "LT", "Romania": "RO", "Bulgaria": "BG",
    "Croatia": "HR", "Cyprus": "CY",
}


def _fmt_eur(val: float, decimals: int = 0) -> str:
    if decimals == 0:
        n = int(round(val))
        return f"{n:,}".replace(",", ".")
    s = f"{val:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s[:-3] if s.endswith(",00") else s


def _parse_eu_num(s: str) -> float | None:
    s = clean(s).replace("\xa0", "").replace(" ", "")
    if not s:
        return None
    m = re.search(r"\d+(?:,\d+)?", s)
    if not m:
        return None
    try:
        return float(m.group(0).replace(",", "."))
    except ValueError:
        return None


def _read_xlsx_rows(data: bytes) -> list[list[str]]:
    """Liest das erste Arbeitsblatt einer .xlsx-Datei mit der Python-Standardbibliothek."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(io.BytesIO(data)) as xz:
        ss = []
        if "xl/sharedStrings.xml" in xz.namelist():
            root = ET.fromstring(xz.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", ns):
                ss.append("".join(t.text or "" for t in si.findall(".//m:t", ns)))
        sheets = sorted(n for n in xz.namelist() if n.startswith("xl/worksheets/sheet"))
        if not sheets:
            return []
        root = ET.fromstring(xz.read(sheets[0]))
        rows = []
        for row in root.findall(".//m:row", ns):
            vals = []
            for c in row.findall("m:c", ns):
                t = c.attrib.get("t")
                v = c.find("m:v", ns)
                if v is None:
                    vals.append("")
                elif t == "s":
                    idx = int(v.text)
                    vals.append(ss[idx] if 0 <= idx < len(ss) else "")
                else:
                    vals.append(v.text or "")
            rows.append(vals)
        return rows


# ---------- 1. Live-Abruf offizieller Gehaltstabellen ----------

def fetch_ecb_fx(sess: requests.Session) -> dict:
    r = sess.get("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml", timeout=20)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    date_str, usd = "", None
    for el in root.iter():
        if el.tag.endswith("Cube"):
            if "time" in el.attrib:
                date_str = el.attrib["time"]
            if el.attrib.get("currency") == "USD":
                usd = float(el.attrib["rate"])
    if not usd or usd <= 0:
        raise RuntimeError("EZB-FX: USD-Kurs fehlt")
    return {"usd_per_eur": round(usd, 6), "date": date_str or today(), "source": "ECB eurofxref"}


# Namen für die Meldung eines Ausfalls (GitHub-Issue und Warnung auf der Seite)
SKALA_NAME = {
    "fx": "EZB-Wechselkurs", "un_pd": "Gehaltstabelle UN (Grundgehalt)", "un_pa": "Gehaltstabelle UN (Wien-Zuschlag)",
    "un_gs_vienna": "Gehaltstabelle UN Wien (G-Stufen)", "eu": "Gehaltstabelle EU", "ecb": "Gehaltstabelle EZB",
}

UN_STUFEN = ("USG", "ASG", "D-2", "D-1", "P-5", "P-4", "P-3", "P-2", "P-1")


def lies_un_grundgehaelter(text: str) -> dict:
    """Text der ICSC-Tabelle -> Jahresgehalt in USD je Stufe (Schritt I). Tausender mit Komma (bis 2026) oder Leerzeichen (ab 2027)."""
    tabelle = text.split("Pay points")[0]  # darunter stehen dieselben Stufen noch einmal mit höheren Beträgen
    betrag = r"(\d{2,3})[,\s](\d{3})\b"
    grades = {}
    for stufe in UN_STUFEN:
        m = re.search(rf"^\s*{stufe}\s+Gross\s+{betrag}[^\n]*\n\s*Net\s+{betrag}", tabelle, re.M)
        if m:
            grades[stufe] = {"gross_usd": int(m[1] + m[2]), "net_usd": int(m[3] + m[4])}
    return grades


def _jahr(text: str) -> int:
    """Jahr aus einer Angabe wie „January 2027“ oder „Effective 1 December 2026“, 0 = keines genannt."""
    m = re.search(r"\b20\d\d\b", text or "")
    return int(m[0]) if m else 0


def fetch_un_pd_base(sess: requests.Session, zuschlag_jahr: int) -> dict:
    """Holt die UN ICSC Professional & Higher Base Salary Scale (PDF), die im Jahr des Wien-Zuschlags gilt.

    Neue Tabellen gelten ab 1. Jänner und stehen oft vor dem ersten Zuschlag des Jahres im Netz. Die UN stimmt beide
    aufeinander ab, darum zählt die neue Tabelle erst mit dem Zuschlag desselben Jahres."""
    if not zuschlag_jahr:
        raise RuntimeError("ICSC Base Scale: Jahr des Wien-Zuschlags unbekannt")
    r = sess.get("https://icsc.un.org/Home/DataSalaryScales", timeout=25)
    r.raise_for_status()
    links = [(clean(a.get_text(" ")), a["href"]) for a in BeautifulSoup(r.text, "lxml").select("a[href*='GetDataFile']")]
    passend = [(label, href) for label, href in links if 0 < _jahr(label) <= zuschlag_jahr]
    if not passend:
        raise RuntimeError(f"ICSC: kein Base-Scale-Link bis {zuschlag_jahr} gefunden")
    label, href = max(passend, key=lambda x: _jahr(x[0]))
    pdf_url = urllib.parse.urljoin("https://icsc.un.org", href)
    rpdf = sess.get(pdf_url, timeout=30)
    rpdf.raise_for_status()
    text = "\n".join(seite.extract_text() for seite in PdfReader(io.BytesIO(rpdf.content)).pages)
    grades = lies_un_grundgehaelter(text)
    if len(grades) < len(UN_STUFEN):
        raise RuntimeError(f"ICSC Base Scale: nur {len(grades)} Stufen erkannt")
    return {"effective": label, "url": pdf_url, "zuschlag_jahr": zuschlag_jahr, "grades": grades}


def un_staende_passen(pd_data: dict, pa_data: dict) -> bool:
    """Grundgehalt und Wien-Zuschlag nur aus demselben Jahr verrechnen. Ohne das Feld zuschlag_jahr (alter Speicher) zählt das Jahr der Tabelle."""
    jahr = pd_data.get("zuschlag_jahr") or _jahr(pd_data.get("effective", ""))
    return bool(jahr) and jahr == _jahr(pa_data.get("effective", ""))


def fetch_un_post_adjustment(sess: requests.Session) -> dict:
    """Holt den neuesten monatlichen UN ICSC Consolidated Post Adjustment Circular (ZIP -> XLSX)."""
    r = sess.get("https://icsc.un.org/Home/DataPostAdjustment", timeout=25)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "lxml")
    # Suche den neuesten CIRC/PAC-Link, der ein ZIP (mit .xlsx) liefert
    cands = []
    for a in soup.select("a[href*='GetDataFile']"):
        t = clean(a.get_text(" "))
        if re.search(r"CIRC/PAC/\d+", t, re.I):
            cands.append((t, urllib.parse.urljoin("https://icsc.un.org", a["href"])))
    zip_bytes, label, url = None, "", ""
    # Im ICSC-Portal stehen erst PDFs, weiter unten die ZIPs mit denselben CIRC/PAC-Nummern
    # Daher nach höchster CIRC/PAC-Nummer sortieren und die ZIP-Variante nehmen.
    def pac_num(item):
        m = re.search(r"CIRC/PAC/(\d+)", item[0], re.I)
        return int(m.group(1)) if m else 0
    top_num = max((pac_num(c) for c in cands), default=0)
    top_cands = [c for c in cands if pac_num(c) >= top_num - 1]
    top_cands.sort(key=lambda c: (pac_num(c), int(c[1].rsplit("/", 1)[-1])), reverse=True)
    for t, u in top_cands[:6]:
        resp = sess.get(u, timeout=30)
        if resp.status_code == 200 and resp.content[:2] == b"PK":
            zip_bytes, label, url = resp.content, t, u
            break
    if not zip_bytes:
        raise RuntimeError("ICSC PA: keine aktuelle CIRC/PAC-ZIP gefunden")
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        xlsx_names = [n for n in zf.namelist() if n.lower().endswith(".xlsx")]
        if not xlsx_names:
            raise RuntimeError("ICSC PA: keine .xlsx in ZIP")
        rows = _read_xlsx_rows(zf.read(xlsx_names[0]))
    effective = ""
    stations = {}
    for rw in rows:
        nonempty = [clean(x) for x in rw if clean(x)]
        if not nonempty:
            continue
        if not effective and re.search(r"Effective\s+\d+\s+[A-Za-z]+\s+20\d\d", nonempty[0], re.I):
            effective = nonempty[0]
        country = clean(rw[0]) if rw else ""
        if country in ("Austria", "United States (New York)", "Switzerland", "Italy", "Kenya", "Thailand", "France", "Germany", "Netherlands", "Denmark"):
            try:
                fx_un = float(rw[1]) if len(rw) > 1 and rw[1] else None
                mult = float(rw[3]) if len(rw) > 3 and rw[3] else None
                if mult is not None:
                    stations[country] = {"multiplier": round(mult, 2), "un_fx": round(fx_un, 4) if fx_un else None}
            except ValueError:
                pass
    if "Austria" not in stations:
        raise RuntimeError("ICSC PA: Austria-Zeile nicht gefunden")
    return {"label": label, "effective": effective or label, "url": url, "stations": stations}


def fetch_un_gs_vienna(sess: requests.Session) -> dict:
    """Holt die neueste UN General Service Scale für Wien (G-1..G-7 in EUR) direkt von OneHR."""
    api = f"https://onehr.un.org/salary_survey/api/site/getSalaryScaleWithDutyStationId/{VIENNA_ONEHR_DS_ID}"
    js = sess.get(api, timeout=25).json()
    docs = js["data"]["result"][0]["salaryscalecategorydocs"]
    docs = [d for d in docs if str(d.get("filePath") or "").lower().endswith(".xlsx")]
    docs.sort(key=lambda d: (d.get("effective") or "", d.get("promulgated") or ""), reverse=True)
    if not docs:
        raise RuntimeError("OneHR Wien: keine .xlsx-Skala gefunden")
    doc = docs[0]
    url = "https://onehr.un.org" + doc["filePath"]
    r = sess.get(url, timeout=30)
    r.raise_for_status()
    if r.content[:2] != b"PK":
        raise RuntimeError("OneHR Wien: ungültige XLSX-Antwort")
    rows = _read_xlsx_rows(r.content)
    grades = {}
    cur_g = None
    for rw in rows:
        vals = [clean(x) for x in rw if clean(x)]
        if len(vals) >= 3 and re.fullmatch(r"[1-7]", vals[0]) and "(Gross)" in vals[1]:
            cur_g = f"G-{vals[0]}"
            nums = [float(x) for x in vals[2:] if re.fullmatch(r"\d+(?:\.\d+)?", x)]
            if nums:
                grades[cur_g] = {"gross_eur": round(nums[0]), "gross_max_eur": round(nums[-1])}
        elif cur_g and len(vals) >= 2 and "(Total Net)" in vals[0]:
            nums = [float(x) for x in vals[1:] if re.fullmatch(r"\d+(?:\.\d+)?", x)]
            if nums:
                grades[cur_g]["net_eur"] = round(nums[0])
                grades[cur_g]["net_max_eur"] = round(nums[-1])
    if len(grades) < 7 or any("net_eur" not in v for v in grades.values()):
        raise RuntimeError(f"OneHR Wien GS: unvollständig ({len(grades)} Stufen)")
    return {
        "revision": doc.get("fileName") or "",
        "effective": doc.get("effective") or "",
        "url": url,
        "grades": grades,
    }


def _fetch_cellar_xhtml(sess: requests.Session, celex: str) -> tuple[str, str]:
    """Lädt den XHTML-Inhalt (ggf. Annex bei HTTP 300 Multiple Choices) eines CELEX-Dokuments via EU Cellar."""
    url = f"https://publications.europa.eu/resource/celex/{celex}"
    hdrs = {"Accept": "application/xhtml+xml,text/html", "Accept-Language": "en"}
    r = sess.get(url, headers=hdrs, timeout=25)
    if r.status_code == 200 and len(r.text) > 10000:
        return r.text, url
    if r.status_code == 300:
        # Wähle Annex-Dokument (enthält die Gehaltstabellen)
        soup = BeautifulSoup(r.text, "lxml")
        annex_url, fallback_url = "", ""
        for li in soup.select("li[title='item']"):
            a = li.select_one("a[href]")
            sname = li.get_text(" ", strip=True).lower()
            if not a:
                continue
            href = a["href"].replace("http://", "https://")
            if "annex" in sname:
                annex_url = href
            elif not fallback_url:
                fallback_url = href
        target = annex_url or fallback_url
        if target:
            r2 = sess.get(target, headers=hdrs, timeout=25)
            r2.raise_for_status()
            return r2.text, target
    raise RuntimeError(f"EU Cellar {celex}: HTTP {r.status_code}")


def _parse_eu_tables(xhtml: str) -> dict:
    soup = BeautifulSoup(xhtml, "xml")
    ad_ast, ast_sc, fg, cc = {}, {}, {}, {}
    effective = ""
    for tb in soup.find_all("table"):
        rows = [[clean(c.get_text(" ")) for c in tr.find_all(["th", "td"])] for tr in tb.find_all("tr")]
        rows = [r for r in rows if any(r)]
        if len(rows) < 5:
            continue
        hdr_txt = " ".join(" ".join(r) for r in rows[:2])
        # 1. Art. 66 AD/AST (16 Zeilen: Grades 16..1)
        if not ad_ast and len(rows) in (17, 18, 19) and any(r and r[0] == "16" for r in rows) and any(r and r[0] == "1" for r in rows):
            dm = re.search(r"(\d{1,2}[./]\d{1,2}[./]20\d\d)", hdr_txt)
            if dm and not effective:
                effective = dm.group(1)
            for r in rows:
                if r and re.fullmatch(r"(?:1[0-6]|[1-9])", r[0]) and len(r) >= 2:
                    v = _parse_eu_num(r[1])
                    if v and v > 2000:
                        ad_ast[int(r[0])] = round(v, 2)
        # 2. Art. 66 AST/SC (6 Zeilen: Grades 6..1)
        elif not ast_sc and len(rows) in (7, 8, 9) and any(r and r[0] == "6" for r in rows) and any(r and r[0] == "1" for r in rows) and "STEPS" in hdr_txt.upper():
            for r in rows:
                if r and re.fullmatch(r"[1-6]", r[0]) and len(r) >= 2:
                    v = _parse_eu_num(r[1])
                    if v and 2500 < v < 9000:
                        ast_sc[int(r[0])] = round(v, 2)
        # 3. Art. 64 Correction Coefficients (Remuneration column)
        elif not cc and "Country" in hdr_txt and "Remuneration" in hdr_txt:
            for r in rows[2:]:
                if len(r) >= 2 and r[0] and r[1]:
                    v = _parse_eu_num(r[1])
                    if v and 40 < v < 200:
                        cc[r[0]] = round(v, 1)
        # 4. Art. 93 Contract Agents FG I–IV (Grades 18..1)
        elif not fg and "FUNCTION GROUPS" in hdr_txt.upper():
            cur_fg = ""
            for r in rows[2:]:
                if len(r) < 3:
                    continue
                if r[0] in ("IV", "III", "II", "I"):
                    cur_fg = f"FG {r[0]}"
                if cur_fg and re.fullmatch(r"\d{1,2}", r[1]):
                    v = _parse_eu_num(r[2])
                    if v and v > 1500:
                        fg.setdefault(cur_fg, {})[int(r[1])] = round(v, 2)
    if len(ad_ast) < 16 or len(ast_sc) < 6 or len(fg) < 4 or len(cc) < 20:
        raise RuntimeError(f"EU-Statut unvollständig: AD/AST={len(ad_ast)}, AST-SC={len(ast_sc)}, FG={len(fg)}, CC={len(cc)}")
    # Normiere FG auf min/max (Step 1 des niedrigsten und höchsten Grades der jeweiligen Funktionsgruppe)
    fg_bounds = {k: {"min": min(v.values()), "max": max(v.values())} for k, v in fg.items()}
    return {
        "effective": effective,
        "ad_ast": {str(k): v for k, v in sorted(ad_ast.items())},
        "ast_sc": {str(k): v for k, v in sorted(ast_sc.items())},
        "fg": fg_bounds,
        "cc": cc,
    }


def _eu_eff_key(eff: str) -> tuple[int, int, int]:
    m = re.search(r"(\d{1,2})[./](\d{1,2})[./](20\d\d)", eff or "")
    return (int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else (0, 0, 0)


def fetch_eu_staff_regulations(sess: requests.Session) -> dict:
    """Auto-Entdeckung des neuesten EU-Jahresupdates (Amtsblatt C / COM-Update) via Cellar API."""
    celex_cands = []
    # Schnelle SPARQL-Abfrage für künftige Jahresupdates (2026, 2027, 2028 …)
    yr = max(2026, datetime.date.today().year)
    sparql = f"""
PREFIX cdm: <http://publications.europa.eu/ontology/cdm#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?celex ?date WHERE {{
  ?work cdm:work_date_document ?date .
  FILTER(?date >= "{yr - 1}-10-01"^^xsd:date)
  ?work cdm:resource_legal_id_celex ?celex .
  FILTER(REGEX(STR(?celex), "^520[2-9][0-9](XC|DC)"))
  ?exp cdm:expression_belongs_to_work ?work .
  ?exp cdm:expression_uses_language <http://publications.europa.eu/resource/authority/language/ENG> .
  ?exp cdm:expression_title ?title .
  FILTER(CONTAINS(LCASE(STR(?title)), "annual update of the remuneration") || CONTAINS(LCASE(STR(?title)), "updates of the remuneration and pensions"))
}}
ORDER BY DESC(?date)
LIMIT 5
"""
    try:
        rs = sess.post("https://publications.europa.eu/webapi/rdf/sparql",
                       data={"query": sparql},
                       headers={"Accept": "application/sparql-results+json"}, timeout=15)
        if rs.status_code == 200:
            for b in rs.json().get("results", {}).get("bindings", []):
                cx = b["celex"]["value"]
                if cx not in celex_cands:
                    celex_cands.append(cx)
    except Exception:
        pass
    for fb in (CELLAR_2026_COM, CELLAR_2025_OJ):
        if fb not in celex_cands:
            celex_cands.append(fb)
    best, best_key, last_err = None, ((0, 0, 0), 0), None
    for cx in celex_cands[:4]:
        try:
            xhtml, src_url = _fetch_cellar_xhtml(sess, cx)
            parsed = _parse_eu_tables(xhtml)
            parsed["celex"] = cx
            parsed["url"] = src_url
            # Neuestes Gültigkeitsdatum gewinnt; bei Gleichstand offizielles Amtsblatt (XC) vor COM (DC)
            k = (_eu_eff_key(parsed.get("effective", "")), 1 if "XC" in cx else 0)
            if k > best_key:
                best, best_key = parsed, k
        except Exception as e:
            last_err = e
    if best:
        return best
    raise RuntimeError(f"EU-Statut fehlgeschlagen: {last_err}")


def fetch_ecb_bands(sess: requests.Session) -> dict:
    """Holt die offizielle EZB Minimum Net Salary Table (Band A–K, monatlich netto in EUR)."""
    url = "https://www.ecb.europa.eu/careers/what-we-offer/contract/html/minimum_net_salary.en.html"
    r = sess.get(url, timeout=20)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "lxml")
    bands = {}
    for tr in soup.select("table tr"):
        cells = [clean(c.get_text(" ")) for c in tr.select("th,td")]
        if len(cells) >= 2 and re.fullmatch(r"[A-M](?:/[A-M])?", cells[0]):
            m = re.search(r"([\d,]+)", cells[1])
            if m:
                ft = int(m.group(1).replace(",", ""))
                st_m = re.search(r"([\d,]+)", cells[2]) if len(cells) >= 3 else None
                bands[cells[0]] = {"fixed_net": ft, "short_net": int(st_m.group(1).replace(",", "")) if st_m else None}
    if len(bands) < 8:
        raise RuntimeError(f"EZB-Tabelle unvollständig: {len(bands)} Bänder")
    return {"url": url, "bands": bands}


def refresh_scales(cache_path: pathlib.Path, robots: Robots) -> tuple[dict, dict[str, str]]:
    """Lädt alle offiziellen Gehaltstabellen live neu; bei Einzelfehlern bleibt der Cache-Stand erhalten.
    Zweiter Wert: Fehler je Tabelle, leer = geladen."""
    cached = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
    out = dict(cached)
    out["updated"] = today()
    fehler = {}
    sess = GepruefteSitzung(robots)
    tasks = [
        ("fx", fetch_ecb_fx),
        ("un_pa", fetch_un_post_adjustment),  # vor un_pd: sein Jahr bestimmt die Tabelle
        ("un_pd", lambda s: fetch_un_pd_base(s, _jahr((out.get("un_pa") or {}).get("effective", "")))),
        ("un_gs_vienna", fetch_un_gs_vienna),
        ("eu", fetch_eu_staff_regulations),
        ("ecb", fetch_ecb_bands),
    ]
    for key, fn in tasks:
        try:
            out[key] = fn(sess)
            fehler[key] = ""
        except Exception as e:
            fehler[key] = f"{'Cache' if key in cached else 'FEHLER'} ({e})"
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out, fehler


# ---------- 2. Skalenzuordnung für UN, UNIDO, EU, EZB, OSZE ----------

def _un_grade_from_job(j: dict) -> str:
    txt = f"{j.get('d', '')} | {j.get('t', '')}"
    m = re.search(r"\b(USG|ASG|D-[12]|P-[1-5]|G-[1-7]|L-[1-5]|NO-[A-D]|I-1|CON)\b", txt)
    if m:
        return m.group(1)
    m2 = re.search(r"\b([PGDL])([1-7])\b", txt)
    if m2:
        return f"{m2.group(1)}-{m2.group(2)}"
    if re.search(r"\bIntern(?:ship)?\b", j.get("t", ""), re.I):
        return "I-1"
    if re.search(r"\bConsultant\b|\bIndividual Contractor\b", j.get("t", ""), re.I):
        return "CON"
    return ""


def _eu_cc_for_location(loc: str, cc_map: dict) -> tuple[str, float]:
    loc = loc or ""
    if re.search(r"\bbrüssel\b|\bbrussels\b|\bluxemburg\b|\bluxembourg\b", loc, re.I):
        return "", 100.0
    for key, rx in EU_CC_MATCH:
        if rx.search(loc) and key in cc_map:
            return key, float(cc_map[key])
    return "", 100.0


def _apply_un_scale(j: dict, scales: dict, grade: str, *, prefix: str = "") -> bool:
    fx = (scales.get("fx") or {}).get("usd_per_eur") or 1.07
    fx_dt = (scales.get("fx") or {}).get("date") or ""
    pd_data = scales.get("un_pd") or {}
    pa_data = scales.get("un_pa") or {}
    gs_data = scales.get("un_gs_vienna") or {}
    vienna_pa = ((pa_data.get("stations") or {}).get("Austria") or {}).get("multiplier")

    g = grade.upper()
    # L-1..L-5 (UNIDO Project Personnel) entsprechen P-1..P-5 der ICSC-Skala
    icsc_g = "P-" + g[2:] if g.startswith("L-") else g
    if icsc_g in (pd_data.get("grades") or {}) and vienna_pa is not None:
        if not un_staende_passen(pd_data, pa_data):
            j.pop("sal", None); j.pop("salInfo", None)
            return False
        net_base = pd_data["grades"][icsc_g]["net_usd"]
        net_annual_usd = net_base * (1.0 + vienna_pa / 100.0)
        eur_mo = net_annual_usd / fx / 12.0
        tag = f"{prefix}{g}" if prefix else g
        j["sal"] = f"€ {_fmt_eur(eur_mo)} /Mo. netto · {tag}"
        j["salInfo"] = (f"UN ICSC ({pd_data.get('effective', '')}) + Wien PA {vienna_pa:.1f} % "
                        f"({pa_data.get('effective', '')}) · USD {_fmt_eur(net_annual_usd)}/J. netto · EZB-Kurs {fx:.4f} ({fx_dt})")
        return True
    if g in (gs_data.get("grades") or {}):
        info = gs_data["grades"][g]
        eur_mo = info["net_eur"] / 12.0
        j["sal"] = f"€ {_fmt_eur(eur_mo)} /Mo. netto · {g}"
        j["salInfo"] = (f"UN Wien GS-Skala ({gs_data.get('revision', '')}, ab {gs_data.get('effective', '')}) · "
                        f"€ {_fmt_eur(info['net_eur'])}/J. netto (€ {_fmt_eur(info['gross_eur'])} brutto)")
        return True
    if g == "I-1":
        if not j["id"].startswith("un-"):  # Regel nur des UN-Sekretariats; die IAEA zahlt zum Beispiel ein Stipendium
            j.pop("sal", None); j.pop("salInfo", None)
            return False
        j["sal"] = "unbezahlt · UN-Praktikum (I-1)"
        j["salInfo"] = "UN-Sekretariat: Praktika (I-1) sind gemäß ST/AI/2020/1 unbezahlt"
        return True
    if g == "CON":
        j["sal"] = "Honorar · UN-Consultant (CON)"
        j["salInfo"] = "UN Consultant / Individual Contractor: Honorar/Tagessatz nach Erfahrungsstufe (ST/AI/2013/4)"
        return True
    return False


def _apply_eu_scale(j: dict, scales: dict) -> bool:
    eu = scales.get("eu") or {}
    ad_ast = eu.get("ad_ast") or {}
    ast_sc = eu.get("ast_sc") or {}
    fg = eu.get("fg") or {}
    cc_map = eu.get("cc") or {}
    if not ad_ast:
        return False

    txt = f"{j.get('d', '')} | {j.get('t', '')}"
    cc_country, cc_val = _eu_cc_for_location(j.get("o", ""), cc_map)
    factor = cc_val / 100.0
    cc_note = f" · {CC_SHORT.get(cc_country, cc_country)} {cc_val:.1f}%".replace(".", ",") if cc_country else ""
    eff = eu.get("effective") or "2026"
    src_tail = f"EU-Statut ({eff})" + (f" · Korrekturkoeffizient {cc_country} {cc_val:.1f} %" if cc_country else " · 100 % (BE/LU)") + " · Grundgehalt brutto (EU-Steuer)"

    # 1. AST-SC (z. B. AST-SC 1 - AST-SC 6 oder AST/SC 2)
    m = re.search(r"\bAST[-/]SC\s*([1-6])(?:\s*[-–]\s*(?:AST[-/]SC\s*)?([1-6]))?\b", txt, re.I)
    if m:
        g1, g2 = int(m.group(1)), int(m.group(2) or m.group(1))
        if g1 > g2:
            g1, g2 = g2, g1
        v1 = ast_sc.get(str(g1), 0) * factor
        v2 = ast_sc.get(str(g2), 0) * factor
        if v1:
            rng = f"€ {_fmt_eur(v1)}–{_fmt_eur(v2)}" if g2 > g1 else f"€ {_fmt_eur(v1)}"
            lbl = f"AST/SC {g1}–{g2}" if g2 > g1 else f"AST/SC {g1}"
            j["sal"] = f"{rng} /Mo. · {lbl}"
            j["salInfo"] = f"{src_tail} (Stufe 1)"
            return True

    # 2. AD / AST (z. B. AD 10, AD 5 - AD 7, AST 3 - AST 9)
    m = re.search(r"\b(AD|AST)\s*(\d{1,2})(?:\s*[-–]\s*(?:(?:AD|AST)\s*)?(\d{1,2}))?\b", txt)
    if m:
        grp, g1, g2 = m.group(1).upper(), int(m.group(2)), int(m.group(3) or m.group(2))
        if g1 > g2:
            g1, g2 = g2, g1
        v1 = ad_ast.get(str(g1), 0) * factor
        v2 = ad_ast.get(str(g2), 0) * factor
        if v1:
            rng = f"€ {_fmt_eur(v1)}–{_fmt_eur(v2)}" if g2 > g1 else f"€ {_fmt_eur(v1)}"
            lbl = f"{grp} {g1}–{g2}" if g2 > g1 else f"{grp} {g1}"
            j["sal"] = f"{rng} /Mo. · {lbl}"
            j["salInfo"] = f"{src_tail} (Stufe 1)"
            return True

    # 3. Vertragsbedienstete FG I – FG IV
    m = re.search(r"\bFG\s*(IV|III|II|I)\b", txt)
    if m:
        key = f"FG {m.group(1)}"
        b = fg.get(key)
        if b:
            v1, v2 = b["min"] * factor, b["max"] * factor
            j["sal"] = f"€ {_fmt_eur(v1)}–{_fmt_eur(v2)} /Mo. · {key}"
            j["salInfo"] = f"{src_tail} (Art. 93 · {key})"
            return True

    # 4. EU Traineeship (offiziell 25 % von AD 5 Stufe 1, ggf. gewichtet)
    if re.search(r"\bTrainee(?:ship)?\b|\bPraktikum\b|\bSchuman\b", txt, re.I) and not j["id"].startswith(("ecb-", "eib-", "esm-")):
        ad5 = ad_ast.get("5", 0)
        if ad5:
            grant = ad5 * 0.25 * factor
            j["sal"] = f"€ {_fmt_eur(grant)} /Mo. · EU-Trainee"
            j["salInfo"] = f"EU-Traineeship-Vergütung (25 % von AD 5 Stufe 1 · {eff}){cc_note}"
            return True

    # 5. SNE (Seconded National Expert)
    if re.search(r"\bSNE\b|Seconded National Expert|Abgeordnete:r nationale:r", txt, re.I):
        j["sal"] = "Entsendung · SNE (+ Tagegeld)"
        j["salInfo"] = "Abgeordnete:r nationale:r Expert:in: Gehalt durch Heimatbehörde + EU-Tagegeld"
        return True

    return False


def apply_scale_salaries(jobs: list[dict], scales: dict) -> dict[str, int]:
    """Wendet tagesaktuelle offizielle Skalen auf alle passenden Stellen an (überschreibt alte Skalenwerte frisch)."""
    stats = {"un": 0, "unido": 0, "eu": 0, "ecb": 0, "osce": 0}
    fx = (scales.get("fx") or {}).get("usd_per_eur") or 1.07
    fx_dt = (scales.get("fx") or {}).get("date") or ""
    ecb_bands = (scales.get("ecb") or {}).get("bands") or {}
    ecb_by_net = {}
    for k, v in ecb_bands.items():
        if v.get("fixed_net"):
            ecb_by_net.setdefault(v["fixed_net"], k)

    for j in jobs:
        jid = j.get("id", "")
        # 1. UN Wien / UNODC / IAEA (UN Common System ICSC Wien)
        if jid.startswith(("un-", "iaea-")):
            g = _un_grade_from_job(j)
            if g and _apply_un_scale(j, scales, g):
                stats["un"] += 1
        # 2. UNIDO (unido-*): tagesaktuelle Umrechnung falls Detail-Meta (USD/EUR/Grade) vorhanden
        elif jid.startswith("unido-"):
            sm = j.get("_salMeta") or {}
            g = sm.get("grade") or ""
            if sm.get("eur"):
                eur_mo = sm["eur"] / 12.0
                j["sal"] = f"€ {_fmt_eur(eur_mo)} /Mo. netto · {g}" if g else f"€ {_fmt_eur(eur_mo)} /Mo. netto"
                j["salInfo"] = f"UNIDO Wien (offiziell lt. Ausschreibung) · € {_fmt_eur(sm['eur'])}/J. netto"
                stats["unido"] += 1
            elif sm.get("usd"):
                eur_mo = sm["usd"] / fx / 12.0
                j["sal"] = f"€ {_fmt_eur(eur_mo)} /Mo. netto · {g}" if g else f"€ {_fmt_eur(eur_mo)} /Mo. netto"
                j["salInfo"] = f"UNIDO Wien (lt. Ausschreibung USD {_fmt_eur(sm['usd'])}/J. netto) · EZB-Kurs {fx:.4f} ({fx_dt})"
                stats["unido"] += 1
            elif g:
                # z. B. ISA-P1 -> ICSC P-1 Referenz
                m_isa = re.search(r"ISA[- ]?(P-\d|P\d|G-\d|G\d)", g, re.I)
                ref = m_isa.group(1).upper() if m_isa else g
                if len(ref) == 2 and ref[0] in "PGLD":
                    ref = f"{ref[0]}-{ref[1]}"
                if _apply_un_scale(j, scales, ref, prefix="ISA/" if m_isa else ""):
                    stats["unido"] += 1
        # 3. EZB (ecb-*): Band-Zuordnung gegen tagesaktuelle EZB-Tabelle
        elif jid.startswith("ecb-"):
            sm = j.get("_salMeta") or {}
            net = sm.get("ecb_net")
            if net:
                band = ecb_by_net.get(net) or ("Trainee" if net < 2500 else "")
                j["sal"] = f"€ {_fmt_eur(net)} /Mo. netto · Band {band}" if band and band != "Trainee" else (
                    f"€ {_fmt_eur(net)} /Mo. netto · Trainee" if band == "Trainee" else f"€ {_fmt_eur(net)} /Mo. netto · EZB"
                )
                j["salInfo"] = "EZB Frankfurt · Mindest-Nettogehalt (Bracket 1 Step 1) + Zulagen" if band != "Trainee" else "EZB Frankfurt · monatliches Trainee-Stipendium netto"
                stats["ecb"] += 1
        # 4. OSZE (osce-*)
        elif jid.startswith("osce-"):
            sm = j.get("_salMeta") or {}
            if sm.get("osce_eur"):
                g = sm.get("grade") or ""
                betrag = f"{'rund ' if sm.get('ungefaehr') else ''}€ {_fmt_eur(sm['osce_eur'], 2)} /Mo."
                j["sal"] = f"{betrag} · {g}" if g else betrag
                j["salInfo"] = "OSZE · offizielles Monatsgehalt lt. Ausschreibung"
                stats["osce"] += 1
            elif sm.get("seconded"):
                g = sm.get("grade") or "S"
                j["sal"] = f"Entsendung · OSZE ({g})"
                j["salInfo"] = "OSZE Seconded: Finanzierung über entsendenden Staat + OSZE-Aufwandsentschädigung (BLA)"
                stats["osce"] += 1
        # 5. EU-Institutionen & Agenturen (Art. 66 / Art. 93 / Trainee / SNE)
        elif j.get("tr") == "EU" and not jid.startswith(("ecb-", "eib-", "esm-")):
            if _apply_eu_scale(j, scales):
                stats["eu"] += 1
    return stats


# ---------- 3. Detailseiten-Extraktion (UNIDO, OSZE, EZB + AT-Mindestgehälter) ----------

def _detail_url_for(j: dict) -> str:
    jid = j.get("id", "")
    if j.get("tr") == "FMA" and jid.isdigit():
        return f"https://karriere.fma.gv.at/de/?yid={jid}"
    if jid.startswith("wh-") and jid[3:].isdigit():
        return f"https://who-rexx.wienholding.at/de/?yid={jid[3:]}"
    if j.get("tr") == "OeNB" and jid.isdigit():
        return f"https://karriere.oenb.at/Job/{jid}"
    if j.get("tr", "").startswith("Wien ·") and jid.isdigit():
        return f"https://jobs.wien.gv.at/stellenangebote/details.html?jobId={jid}"
    url = j.get("l") or ""
    onlyfy = re.match(r"(https://[\w-]+\.onlyfy\.jobs)/(?:\w\w/)?job/(\w+)", url)  # AMS: die Hauptseite lädt den Text in einem Rahmen
    return f"{onlyfy[1]}/job/show/{onlyfy[2]}/full?lang=de&mode=candidate" if onlyfy else url


# Rubriken, deren Gehalt nur auf der Stellenseite steht. OMV, EVN, Flughafen, Lidl, Stadtwerke und waff lesen es schon beim Abruf der Liste.
AT_DETAIL_TR = {
    "BRZ", "VERBUND", "ASFINAG", "ORF", "OeNB", "RTR", "FMA", "Wien Holding",
    "AK Wien", "Österreichische Post", "AT-Banken", "Big 4", "Sozialversicherung",
    "A1 Telekom Austria", "Lotterien & Casinos", "OeSD", "Münze Österreich",
    "Statistik Austria", "AMS", "Wiener Städtische", "ÖBB",
}
# In „Wohnen & Immobilien“ lesen die übrigen Quellen das Gehalt selbst.
AT_DETAIL_PRAEFIXE = ("wwhb-", "wrwks-", "oesw-", "sozialbau-", "limberg-")


# Arbeitgeber ändern Gehälter in laufenden Inseraten, zum Beispiel zum neuen Kollektivvertrag (BRZ, Stadtwerke, Dezember 2026).
# Darum liest der Tageslauf auch bekannte Stellen wieder, sobald die letzte Prüfung so alt ist.
PRUEFUNG_GILT_TAGE = 14


# Stadt Wien und PwC laden das Inserat mit JavaScript nach. Das dauert etwa 7 Sekunden je Seite, darum die kleinere Obergrenze je Lauf.
MAX_BROWSER_JE_LAUF = 30
INSERAT_MAX_S = 20
BETRAG_SICHTBAR = r"() => /€|\bEUR\b|\bEuro\b/.test(document.body.innerText)"
MIN_ZEICHEN_INSERAT = 1300  # die PwC-Seite mit „no longer available“ hat 1.344 Zeichen, das kürzeste gelesene Inserat 2.545


# karriere.post.at lehnte am 29.12.2026 parallele Abrufe mit HTTP 429 ab. Darum je Host nur eine Seite nach der anderen.
PAUSE_JE_HOST_S = 0.4
MAX_AUSFAELLE_JE_HOST = 3  # so viele Fehler hintereinander heißen: Der Server ist nicht erreichbar
WARTEN_NACH_429_S = 10  # ohne Angabe des Servers


class ZuVieleAnfragen(Exception):
    """HTTP 429, auch nach dem Warten: Der Server wird in diesem Lauf nicht mehr abgefragt."""


class DetailNichtGelesen(Exception):
    """Vorübergehender Fehler beim Abruf einer Detailseite: beim nächsten Lauf wieder versuchen."""


def _seitentext(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return clean(soup.get_text(" "))


def _beschreibung(html: str) -> str:
    """Text des Inserats aus den strukturierten Daten: ÖSW zeigt ihn erst mit JavaScript, liefert ihn dort aber mit."""
    text = str(jsonld_jobposting(html).get("description") or "")
    return _seitentext(_seitentext(text) if "&lt;" in text else text)


def _pdf_text(inhalt: bytes) -> str:
    """Text eines Inserats im PDF; „“, wenn die Datei keinen lesbaren Text enthält."""
    try:
        return clean(" ".join(seite.extract_text() or "" for seite in PdfReader(io.BytesIO(inhalt)).pages))
    except Exception as e:  # pypdf wirft bei defekten Dateien auch AttributeError, KeyError u. a.: Ein PDF darf den Schritt nicht abbrechen
        print(f"Gehalt: PDF nicht lesbar: {e!r}")
        return ""


def osze_gehalt(text: str) -> dict:
    """Monatsgehalt eines OSZE-Inserats: „Monthly remuneration is around EUR 7,800“ oder „… 1,062.33 EUR“."""
    m = re.search(r"Monthly remuneration(?P<davor>[^0-9]{0,70})(?P<zahl>\d[\d,.]*)\s*(?P<danach>EUR)?", text, re.I)
    if not m or not (m["danach"] or re.search(r"EUR\s*$", m["davor"], re.I)):
        return {}
    roh = m["zahl"].rstrip(".,")
    dezimalkomma = re.fullmatch(r"\d+,\d{1,2}", roh)  # 750,17 statt 1,062.33
    return {"osce_eur": round(float(roh.replace(",", "." if dezimalkomma else "")), 2),
            **({"ungefaehr": True} if re.search(r"\baround\b|approx", m["davor"], re.I) else {})}


def _hole_seite(jid: str, url: str, sess: GepruefteSitzung) -> requests.Response:
    try:
        return sess.get(url, timeout=8)
    except requests.RequestException as e:
        raise DetailNichtGelesen(f"{jid}: {type(e).__name__}") from e


def _lies_host(stellen: list[dict], robots: Robots) -> tuple[list[tuple[str, dict | str | None]], list[str]]:
    """Seiten eines Hosts nacheinander lesen: Ergebnisse und die nicht gelesenen Stellen mit Grund."""
    gelesen, fehler, in_folge = [], [], 0
    with GepruefteSitzung(robots) as sess:
        for i, j in enumerate(stellen):
            if in_folge >= MAX_AUSFAELLE_JE_HOST:
                return gelesen, fehler + [f"{x['id']}: Server nicht mehr abgefragt" for x in stellen[i:]]
            if i:
                time.sleep(PAUSE_JE_HOST_S)
            try:
                gelesen.append(_fetch_one_detail(j, sess))
                in_folge = 0
            except SourceError as e:
                fehler.append(f"{j['id']}: {e}")
            except DetailNichtGelesen as e:
                fehler.append(str(e))
                in_folge += 1
            except ZuVieleAnfragen as e:
                fehler.append(str(e))
                in_folge = MAX_AUSFAELLE_JE_HOST
    return gelesen, fehler


def _fetch_one_detail(j: dict, sess: GepruefteSitzung) -> tuple[str, dict | str | None]:
    jid = j.get("id", "")
    url = _detail_url_for(j)
    if not url:
        return jid, None
    # Umantis-Portale (ÖGK/PVA/AUVA/BIG) sperren oft Cloud-IPs mit 403 -> direkt überspringen
    if "umantis.com" in url or "karriere.pv.at" in url or "jobs.big.at" in url:
        return jid, None
    r = _hole_seite(jid, url, sess)
    if r.status_code == 429:
        time.sleep(wartezeit(r.headers.get("Retry-After"), WARTEN_NACH_429_S))
        r = _hole_seite(jid, url, sess)
        if r.status_code == 429:
            raise ZuVieleAnfragen(f"{jid}: HTTP 429")
    if r.status_code >= 500:
        raise DetailNichtGelesen(f"{jid}: HTTP {r.status_code}")
    if r.status_code != 200:  # feste Antwort der Seite: ein neuer Versuch ändert nichts
        return jid, None
    txt = _pdf_text(r.content) if url.lower().endswith(".pdf") else _seitentext(r.text)

    if jid.startswith("unido-"):
        gm = re.search(r"Grade:\s*([A-Z0-9\-]+)", txt)
        grade = gm.group(1) if gm else ""
        if len(grade) == 2 and grade[0] in "PGLD":
            grade = f"{grade[0]}-{grade[1]}"
        sm = re.search(r"(?:Indicative Minimum Net Annual Salary|Annual Salary)[^:\n]{0,40}:\s*([\d,\.]+)\s*(USD|EUR)", txt, re.I)
        meta = {"grade": grade}
        if sm:
            val = float(sm.group(1).replace(",", ""))
            if sm.group(2).upper() == "EUR":
                meta["eur"] = round(val, 2)
            else:
                meta["usd"] = round(val, 2)
        return jid, meta

    if jid.startswith("osce-"):
        gm = re.search(r"Grade:\s*([A-Z0-9\-/]+)", txt)
        grade = gm.group(1) if gm else ""
        if re.fullmatch(r"(?:G|NP|P|S)\d", grade):
            grade = f"{grade[:-1]}-{grade[-1]}"
        jt = re.search(r"Job Type:\s*([A-Za-z \-]+?)(?:Number of posts|Location)", txt)
        sec = bool(jt and "seconded" in jt.group(1).lower()) or grade.startswith("S")
        return jid, {"grade": grade, "seconded": sec, **osze_gehalt(txt)}

    if jid.startswith("ecb-"):
        sm = (re.search(r"€\s*([\d,\.]+)\s*(?:plus benefits|per month|net)", txt, re.I)
              or re.search(r"(?:monthly\s+(?:net\s+)?(?:salary|grant)|grant\s+of|salary\s+of)\s*(?:€|EUR)\s*([\d,\.]+)", txt, re.I))
        if sm:
            val = int(round(float(sm.group(1).replace(",", ""))))
            if 500 <= val <= 30000:
                return jid, {"ecb_net": val}
        return jid, None

    # Österreichische Portale (Mindestgehalt)
    return jid, lies_gehalt(txt) or lies_gehalt(_beschreibung(r.text)) or None


def _nach_robots(todo: list[dict], robots: Robots) -> tuple[list[dict], collections.Counter, collections.Counter]:
    """Stellen, deren Detailseite gelesen werden darf; dazu je Host die Zahl der gesperrten und der Stellen ohne lesbare robots.txt."""
    frei, gesperrt, unlesbar = [], collections.Counter(), collections.Counter()
    for j in todo:
        url = _detail_url_for(j)
        host = urllib.parse.urlsplit(url).netloc
        if host in unlesbar:
            unlesbar[host] += 1
            continue
        try:
            if not url or robots.erlaubt(url):
                frei.append(j)
            else:
                gesperrt[host] += 1
        except SourceError:
            unlesbar[host] += 1
    return frei, gesperrt, unlesbar


def _pruefung_faellig(j: dict) -> bool:
    if j.get("os") == "aus":  # die Seite zeigt diese Stelle nicht (Ortsregel)
        return False
    geprueft = j.get("_salChecked")
    return not geprueft or (datetime.date.fromisoformat(today()) - datetime.date.fromisoformat(geprueft)).days >= PRUEFUNG_GILT_TAGE


def _nur_im_browser(j: dict) -> bool:
    return j.get("id", "").startswith("pwc-") or (j.get("tr", "").startswith("Wien ·") and j.get("id", "").isdigit())


def _nach_dringlichkeit(j: dict) -> tuple[bool, str]:
    """Zuerst Stellen ohne Gehalt, dann die am längsten nicht geprüften."""
    return bool(j.get("sal")), j.get("_salChecked") or ""


def _uebernimm(j: dict, gehalt: str | None) -> bool:
    """Gelesenes Gehalt eintragen; True bei einem neuen Wert. Ohne Betrag im Inserat bleibt der bisherige stehen."""
    j["_salChecked"] = today()
    if not gehalt or gehalt == j.get("sal"):
        return False
    j["sal"] = gehalt
    return True


def _intl_offen(j: dict) -> bool:
    """UNIDO, OSZE, EZB: Angaben fehlen noch. Ein OSZE-Inserat ohne Betrag wird wie die österreichischen später wieder gelesen."""
    meta = j.get("_salMeta")
    ohne_betrag = j["id"].startswith("osce-") and meta and not meta.get("osce_eur") and not meta.get("seconded")
    return not meta or bool(ohne_betrag and _pruefung_faellig(j))


def _at_faellig(jobs: list[dict]) -> list[dict]:
    """Österreichische Stellen, deren Seite zu lesen ist."""
    # PwC liest _lies_im_browser
    faellig = [j for j in jobs if not _nur_im_browser(j) and (j.get("tr") in AT_DETAIL_TR or j.get("id", "").startswith(AT_DETAIL_PRAEFIXE)) and _pruefung_faellig(j)]
    return sorted(faellig, key=_nach_dringlichkeit)


def enrich_detail_salaries(jobs: list[dict], scales: dict, robots: Robots, max_at_fetch: int = 120) -> dict:
    """Holt fehlende Detail-Gehälter für UNIDO/OSZE/EZB (immer) und liest fällige AT-Seiten (gedeckelt pro Lauf).
    Nennt eine Seite keinen Betrag, bleibt der bisherige stehen."""
    intl_todo = [j for j in jobs if j.get("id", "").startswith(("unido-", "osce-", "ecb-")) and _intl_offen(j)]
    at_todo = _at_faellig(jobs)
    intl_todo, gesperrt_intl, unlesbar_intl = _nach_robots(intl_todo, robots)
    at_todo, gesperrt, unlesbar = _nach_robots(at_todo, robots)
    gesperrt, unlesbar = gesperrt + gesperrt_intl, unlesbar + unlesbar_intl
    if max_at_fetch is not None and len(at_todo) > max_at_fetch:
        at_todo = at_todo[:max_at_fetch]

    todo = intl_todo + at_todo
    by_id = {j["id"]: j for j in jobs}
    intl_ok, at_ok = 0, 0
    failed = [f"{host}: robots.txt nicht lesbar" for host in unlesbar.elements()]
    je_host = collections.defaultdict(list)
    for j in todo:
        je_host[urllib.parse.urlsplit(_detail_url_for(j)).netloc].append(j)
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        ergebnisse = list(ex.map(lambda s: _lies_host(s, robots), je_host.values()))
    for gelesen, fehler in ergebnisse:
        failed += fehler
        for jid, res in gelesen:
            j = by_id.get(jid)
            if not j:
                continue
            if jid.startswith(("unido-", "osce-", "ecb-")):
                j["_salChecked"] = today()
                if isinstance(res, dict) and res:
                    j["_salMeta"] = res
                    intl_ok += 1
            else:
                at_ok += _uebernimm(j, res)

    if failed:
        print(f"Gehalt: {len(failed)} Detailseiten nicht gelesen, nächster Versuch beim nächsten Lauf: {failed[:10]}")
    # Skalen-Formatierung inkl. neu geladener UNIDO/OSZE/EZB-Metadaten anwenden
    apply_scale_salaries(jobs, scales)
    return {"fetched": len(todo), "intl_ok": intl_ok, "at_ok": at_ok, "failed": len(failed), "gesperrt": dict(gesperrt)}


def _browser_text(browser: Browser, url: str) -> str:
    pg = browser.page(url, 0)
    try:
        warte_auf(pg, BETRAG_SICHTBAR, INSERAT_MAX_S)
        text = clean(pg.inner_text("body"))
    finally:
        pg.close()
    if len(text) < MIN_ZEICHEN_INSERAT:
        raise DetailNichtGelesen(f"nur {len(text)} Zeichen geladen")
    return text


def _lies_im_browser(jobs: list[dict], browser: Browser) -> str:
    """Fällige Inserate von Stadt Wien und PwC lesen, höchstens MAX_BROWSER_JE_LAUF. Gibt eine Zeile für den Bericht zurück."""
    faellig = sorted((j for j in jobs if _nur_im_browser(j) and _pruefung_faellig(j)), key=_nach_dringlichkeit)
    gelesen = neu = 0
    fehler: list[str] = []
    in_folge: collections.Counter[str] = collections.Counter()
    for j in faellig[:MAX_BROWSER_JE_LAUF]:
        url = _detail_url_for(j)
        host = urllib.parse.urlsplit(url).netloc
        if in_folge[host] >= MAX_AUSFAELLE_JE_HOST:
            continue
        try:
            text = _browser_text(browser, url)
        except Exception as e:  # auch Fehler von Playwright: Eine Seite darf den Schritt nicht abbrechen
            in_folge[host] += 1
            fehler.append(f"{j['id']}: {(str(e) or repr(e))[:150]}")
            continue
        in_folge[host] = 0
        gelesen += 1
        neu += _uebernimm(j, lies_gehalt(text))
    return f"Browser (Stadt Wien, PwC): {gelesen} von {len(faellig)} fälligen gelesen, {neu} neu" + (f"; nicht gelesen: {fehler}" if fehler else "")


def run_enrichment(jobs_path: pathlib.Path, scales_path: pathlib.Path, robots: Robots, max_at_fetch: int = 120) -> tuple[str, dict[str, str]]:
    """Kompletter Tageslauf-Schritt: offizielle Skalen laden, Detail-Gehälter ergänzen, alle Skalen-Gehälter berechnen.
    Ergebnis: Bericht und Fehler je Gehaltstabelle (leer = geladen)."""
    scales, skalen_fehler = refresh_scales(scales_path, robots)
    jobs = json.loads(jobs_path.read_text(encoding="utf-8"))
    det = enrich_detail_salaries(jobs, scales, robots, max_at_fetch=max_at_fetch)
    browser = Browser(robots)
    try:
        im_browser = _lies_im_browser(jobs, browser)
    finally:
        browser.close()
    st = apply_scale_salaries(jobs, scales)
    # Interne Hilfsfelder kompakt halten (nicht unnötig aufblähen)
    tmp_path = jobs_path.with_name(f".{jobs_path.name}.tmp")
    tmp_path.write_text(json.dumps(jobs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp_path, jobs_path)
    total_sal = sum(1 for j in jobs if (j.get("sal") or "").strip())
    skalen = ", ".join(f"{k}: {v or 'ok'}" for k, v in skalen_fehler.items())
    bericht = (f"Skalen: {skalen} | "
               f"Skalen-Gehälter: UN={st['un']}, UNIDO={st['unido']}, EU={st['eu']}, EZB={st['ecb']}, OSZE={st['osce']} | "
               f"Details: {det['fetched']} geprüft (Intl +{det['intl_ok']}, AT +{det['at_ok']}, nicht gelesen {det['failed']}, robots.txt sperrt {det['gesperrt'] or 0}) | "
               f"{im_browser} | "
               f"Gesamt mit Gehalt: {total_sal}/{len(jobs)}")
    return bericht, skalen_fehler
# <<< AGY
