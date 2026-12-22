"""Quellen für Quereinstieg, Ausbildung und Lehre sowie zwei Wiener Arbeitgeber (Vorgabe von Jake, 22.12.2026).

waff (Jobs PLUS Ausbildung), AMS, Lidl Wien, Volksbank, Wiener Städtische. Vertrag wie in traeger.py.
Vor der Aufnahme geprüft: robots.txt erlaubt den Abruf, und die Bedingungen der Seite enthalten kein Kopier- oder
Datenbankverbot (Fundstellen: RUNBOOK 11b.9). Gespeichert werden nur Fakten und der Link, keine Anzeigentexte.
Felder eaq/erwq: Angabe der Quelle zur Einstiegsart (Regel: einstieg.py).
"""
from __future__ import annotations

import json
import re
import time
import urllib.parse

from bs4 import BeautifulSoup

from . import cat
from .common import SourceError, clean, dmy, iso_vienna, parse_date
from .traeger import INITIATIV, rec, slug


def _text(s) -> str:
    """Sichtbarer Text ohne weiche Trennzeichen."""
    return clean(str(s or "").replace("\xad", ""))


def _vollstaendig(name: str, gelesen: int, gemeldet) -> None:
    """Die Quelle nennt ihre Gesamtzahl selbst; jede Abweichung bricht den Abruf ab."""
    if not isinstance(gemeldet, int) or isinstance(gemeldet, bool):
        raise SourceError(f"{name}: Gesamtzahl fehlt (gelesen {gelesen})")
    if gelesen != gemeldet:
        raise SourceError(f"{name}: Liste unvollständig ({gelesen} gelesen, Seite meldet {gemeldet})")


# ---------- waff – Jobs PLUS Ausbildung ----------
WAFF = "https://www.waff.at/ausbildungen/"


def waff_liste(html: str) -> list[dict]:
    s = BeautifulSoup(html, "lxml")
    out = {}
    for a in s.select('article a[href*="/ausbildung/"]'):
        h = a.find(["h2", "h3"])
        if h:
            out[urllib.parse.urljoin(WAFF, a["href"])] = dict(t=_text(h.get_text(" ")), zu="Bewerbungsfrist abgelaufen" in _text(a.get_text(" ")))
    m = re.search(r"(\d+)\s+von\s+(\d+)\s+Kurse", _text(s.get_text(" ")))
    _vollstaendig("waff", len(out), int(m[2]) if m else None)
    return [dict(v, l=k) for k, v in out.items()]


def waff_detail(html: str) -> dict:
    s = BeautifulSoup(html, "lxml")
    for x in s(["script", "style"]):
        x.decompose()
    t = _text((s.find("main") or s.body or s).get_text(" "))
    g = lambda rx: (re.search(rx, t) or [None, ""])[1]
    geld = g(r"mindestens ([\d.]+(?:,\d+)?) Euro pro Monat")
    alter = g(r"mindestens (\d\d) Jahre alt")
    return dict(f=dmy(parse_date(g(r"Bewerbungsfrist:\s*(\d{1,2}\.\s?[A-Za-zäÄ]+ \d{4})"))),
                sal=f"€ {geld} /Mo. · während der Ausbildung" if geld else "",
                m="Vollzeit" if re.search(r"kostenlose[^()]{0,60}Ausbildung \([^)]*Vollzeit\)", t) else "",
                arbeitslos="arbeitslos oder stehen vor einer beruflichen Veränderung" in t,
                # Lehrabschluss und Mindestalter 18+ stehen beide auf der Seite: Lehre für Erwachsene
                erw=bool(re.search(r"schließen mit einem Lehrabschluss", t)) and bool(alter) and int(alter) >= 18)


def waff(ctx):
    out = []
    for x in waff_liste(ctx.http.get(WAFF).text):
        r = rec(id="waff-" + slug(x["l"].rstrip("/").rsplit("/", 1)[-1]), t=x["t"], l=x["l"], o="Wien", b="Jobs PLUS Ausbildung",
                d="waff – Jobs PLUS Ausbildung", g="waff – Jobs PLUS Ausbildung", eaq="Ausbildung")
        # Frist vorbei, allgemeines Programm ohne bestimmten Beruf, oder ausgeschlossenes Berufsfeld (Pflege, Pädagogik; RUNBOOK 11a)
        if x["zu"] or not re.match(r"Ausbildung\b", x["t"]) or cat.tool.EXCL_TITLE.search(x["t"]):
            r["_neu_ausfiltern"] = True
        else:
            y = waff_detail(ctx.http.get(x["l"]).text)
            r.update({k: y[k] for k in ("f", "sal", "m") if y[k]})
            if y["arbeitslos"]:
                r["d"] += " (für Arbeitslose oder vor beruflicher Veränderung, Hauptwohnsitz Wien)"
            if y["erw"]:
                r["erwq"] = True
        out.append(r)
    return out


# ---------- AMS ----------
AMS = "https://www.ams.at/organisation/karriere-beim-ams/aktuelle-stellenausschreibungen"
AMS_LAENDER = {"burgenland", "kaernten", "niederoesterreich", "oberoesterreich", "salzburg", "steiermark", "tirol", "vorarlberg", "wien"}
# Werte der Schnittstelle, deren Bedeutung geprüft ist; andere bleiben leer
AMS_MODUS = {"office_and_remote": "Teilweise Remote"}


def ams_listen(html: str) -> list[str]:
    """Adressen der Stellenlisten: eine je Bundesland und die Bundesgeschäftsstelle."""
    urls = list(dict.fromkeys(e["data-ws-url"] for e in BeautifulSoup(html, "lxml").select(".ams-job-postings[data-ws-url]")))
    hosts = {urllib.parse.urlsplit(u).netloc.split(".")[0] for u in urls}
    fehlt = ({f"ams-{x}" for x in AMS_LAENDER} | {"ams"}) - hosts
    if fehlt:
        raise SourceError(f"AMS: Stellenlisten fehlen auf der Seite: {sorted(fehlt)}")
    return urls


def ams_stellen(j: dict) -> list[dict]:
    jobs = j.get("jobs") or []
    name = _text(j.get("company")).replace("Arbeitsmarktservice", "AMS")
    _vollstaendig(name or "AMS", len(jobs), j.get("totalResults"))
    out = []
    for x in jobs:
        t, city = _text(x.get("title")), x.get("city") or {}
        t = re.sub(r"(\w)- (?=[a-zäöü])(?!und\b|oder\b|bzw\b)", r"\1", t)  # Trennstrich im Titel: „Servicedefinitions- verantwortliche:r“
        r = rec(id=f"ams-{x['shortHandle']}", t=t, l=x["showUrl"], o=_text(f"{city.get('zip_code') or ''} {city.get('title') or ''}"),
                d=name, b=_text((x.get("department") or {}).get("title")), g="AMS – Arbeitsmarktservice",
                a=_text((x.get("positionType") or {}).get("title")), m=AMS_MODUS.get(x.get("remote"), ""), pd=iso_vienna(x.get("published_at")))
        if INITIATIV.search(t):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


def ams(ctx):
    out = {}
    for u in ams_listen(ctx.http.get(AMS).text):
        for r in ams_stellen(ctx.http.json(u)):
            out[r["id"]] = r  # die Liste „Management“ nennt Stellen der Bundesgeschäftsstelle ein zweites Mal
        time.sleep(1)  # robots.txt: Crawl-delay 1
    return list(out.values())


# ---------- Lidl Österreich (nur Wien, nur Lehre und Quereinstieg) ----------
LIDL = "https://karriere.lidl.at/api/v1/search"
WIEN_PLZ = re.compile(r"1(?:[01]\d|2[0-3])0")


def lidl_stelle(x: dict) -> dict:
    ort, kat = x.get("location") or {}, x.get("categories") or {}
    val = lambda k: _text((kat.get(k) or {}).get("value"))
    plz = _text(ort.get("zipCode"))
    lehre = x.get("entryLevelId") == "Apprenticeship"
    quer = bool(re.search(r"Quereinsteig", x.get("descResponsibilities") or ""))
    r = rec(id=f"lidl-{x['postingId']}", t=x.get("title"), l=(x.get("availableLanguages") or [{}])[0].get("href"), d="Lidl Österreich",
            o=", ".join(v for v in (_text(f"{plz} {ort.get('city') or ''}"), _text(ort.get("address"))) if v), b=val("employment_area"),
            a=val("contract_type"), g="Lidl Österreich", pd=iso_vienna(x.get("onlineFrom")), eaq="Lehre" if lehre else "Quereinstieg" if quer else None)
    if not r["l"]:
        raise SourceError(f"Lidl: Stelle {x['postingId']} ohne Link")
    if not WIEN_PLZ.fullmatch(plz) or not (lehre or quer):
        r["_neu_ausfiltern"] = True
    return r


def lidl(ctx):
    out, page, total = {}, 1, None
    while page <= 30:
        q = json.dumps({"page": page, "resultsPerPage": 100, "sortField": "", "sortOrder": "asc"}, separators=(",", ":"))
        j = ctx.http.json(f"{LIDL}?general={urllib.parse.quote(q)}")
        total = (j.get("meta") or {}).get("totalCount")
        jobs = j.get("jobs") or []
        for x in jobs:
            out[x["postingId"]] = lidl_stelle(x)
        if not jobs or not isinstance(total, int) or len(out) >= total:
            break
        page += 1
    _vollstaendig("Lidl", len(out), total)
    return list(out.values())


# ---------- Volksbank (alle Regionalbanken in einem Feed) ----------
VOLKSBANK = "https://jobs.volksbankwien.at/jobs.feed.json"
ZEIT = {"FULL_TIME": "Vollzeit", "PART_TIME": "Teilzeit"}


def volksbank_stellen(j: dict) -> list[dict]:
    items = j.get("dataFeedElement") or []
    _vollstaendig("Volksbank", len(items), j.get("numberOfItems"))
    out = []
    for e in items:
        x = e.get("item") or e
        l = x["@id"].split("#")[0]
        nr = re.search(r"/jobs/(\d+)/", l)
        if not nr:
            raise SourceError(f"Volksbank: unerwarteter Link {l}")
        orte = x.get("jobLocation") or []
        orte = orte if isinstance(orte, list) else [orte]
        orte = [o.get("address") or {} for o in orte]
        art = x.get("employmentType") or []
        art = [art] if isinstance(art, str) else art
        firma = _text((x.get("hiringOrganization") or {}).get("name")) or "Volksbank"
        o = "; ".join(dict.fromkeys(", ".join(dict.fromkeys(v for v in (_text(f"{a.get('postalCode') or ''} {a.get('addressLocality') or ''}"),
                                                                        _text(a.get("addressRegion"))) if v)) for a in orte))
        # validThrough liegt immer genau zwei Jahre nach datePosted: technischer Wert, keine Bewerbungsfrist
        r = rec(id=f"volksbank-{nr[1]}", t=_text(x.get("title")), l=l, d=firma, g=firma, b="AT-Banken", o=o, pd=iso_vienna(x.get("datePosted")),
                a=", ".join(ZEIT[z] for z in art if z in ZEIT), **(dict(u="befristet", bef=True) if "TEMPORARY" in art else {}))
        if INITIATIV.search(r["t"]):
            r["_neu_ausfiltern"] = True
        out.append(r)
    return out


def volksbank(ctx):
    return volksbank_stellen(ctx.http.json(VOLKSBANK))


# ---------- Wiener Städtische ----------
WSTAE = "https://www.wienerstaedtische.at/karriere/guterjob/jobs-bewerbung/offene-stellen.html"


def wstaedtische_stellen(html: str) -> list[dict]:
    """Die Seite nennt keine Gesamtzahl. Sie liefert alle Stellen in einer Tabelle ohne Blättern; geprüft wird deshalb,
    dass jeder Stellen-Link in einer vollständigen Zeile steht und die Seite bis zum Ende geladen ist."""
    s = BeautifulSoup(html, "lxml")
    links = {a["href"] for a in s.select('a[href*="/offene-stellen/detail/"]')}
    out = {}
    for tr in s.select("tr"):
        a, td = tr.select_one('a[href*="/offene-stellen/detail/"]'), tr.find_all("td")
        if not a:
            continue
        if len(td) != 3:
            raise SourceError(f"Wiener Städtische: Zeile mit {len(td)} statt 3 Spalten")
        l = urllib.parse.urljoin(WSTAE, a["href"])
        out[a["href"]] = rec(id="wstaedt-" + slug(l.rsplit("/", 1)[-1].removesuffix(".html"), 90), t=_text(a.get_text(" ")), l=l,
                             o=_text(td[1].get_text(" ")), a=_text(td[2].get_text(" ")), d="Wiener Städtische Versicherung", b="Versicherung",
                             g="Wiener Städtische Versicherung")
    if "</html>" not in html[-400:].lower() or not out or set(out) != links:
        raise SourceError(f"Wiener Städtische: Tabelle unvollständig ({len(out)} Zeilen, {len(links)} Links)")
    return list(out.values())


def wstaedtische(ctx):
    return wstaedtische_stellen(ctx.http.get(WSTAE).text)
