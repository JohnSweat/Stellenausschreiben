"""Kleine und mittlere Hausverwaltungen mit Sitz in Wien (Vorgabe von Jake, 25.12.2026).

„Klein bis mittel“ heißt: unter 250 Beschäftigte (Grenze der EU-KMU-Definition). Belege, robots.txt und Bedingungen je
Quelle stehen im RUNBOOK, Abschnitt 7b.

Diese Seiten sind von Hand gepflegt und nennen meist keine Gesamtzahl. Darum gilt hier streng: Passt etwas nicht zum
bekannten Aufbau, bricht die Quelle mit SourceError ab, statt eine Stelle still zu übergehen.
"""
from __future__ import annotations

import datetime
import json
import re
import urllib.parse
from calendar import monthrange

from bs4 import BeautifulSoup, Tag

from .common import SourceError, clean, iso_vienna, jsonld_jobposting, today, vollstaendig
from .immo import extract_at_salary
from .traeger import INITIATIV, _ort, rec, slug

BEREICH = "Hausverwaltung & Immobilien"
KEINE_STELLEN = re.compile(r"(?:derzeit|aktuell|momentan|zur zeit)\b.{0,30}\bkeine offenen? stellen?\b", re.I)
MAX_ALTER = datetime.timedelta(days=365)

VIENNAESTATE = "https://www.viennaestate.com"
LIMBERG = "https://www.limberg.at/karriere/"
BRICHARD = "https://www.brichard.at/ueber-uns/karriere-jobangebote/"
STRAUSS = "https://karriere.porr.at/strauss-property-managment"  # Schreibweise der Quelle
OBERMEIER = "https://www.obermeier.at/erfahrene-hausverwaltung-wien"
KRENAUER = "https://krenauer.at/karriere/"
FRIEDRICH = "https://friedrich.at/uber-uns/karriere/"


# ---------- Functional Core ----------

def _satz(praefix: str, kennung: str, firma: str, **felder) -> dict:
    """Datensatz im Muster der Rubrik. Die Seite erkennt die Kategorie an „Kleine/mittlere Hausverwaltung“ in g."""
    if not kennung:
        raise SourceError(f"{firma}: Stelle ohne Kennung: {felder.get('t')!r}")
    sal = felder.pop("sal", "")
    satz = rec(id=f"{praefix}-{kennung}", d=f"{firma} · Kleine/mittlere HV", b=BEREICH,
               g=f"{firma} – Kleine/mittlere Hausverwaltung (Wien)", **felder)
    return {**satz, "sal": sal} if sal else satz


def _euro(betrag) -> str:
    return f"{round(float(betrag)):,}".replace(",", ".")


def gehalt(von, bis, einheit: str) -> str:
    """Gehalt aus getrennten Feldern der Quelle; '' ohne Betrag oder ohne bekannte Einheit (nicht raten)."""
    je = {"month": "/Monat", "year": "/Jahr"}.get(str(einheit or "").lower())
    if not je or not von:
        return ""
    if bis and float(bis) > float(von):
        return f"€ {_euro(von)}–{_euro(bis)}{je}"
    return f"ab € {_euro(von)}{je}"


def spaetestes_datum(dateiname: str) -> datetime.date | None:
    """Spätestes Datum, das ein Dateiname mit Jahr oder Jahr-Monat nennt: „2025-10-Elektriker“ -> 31.10.2025,
    „bautechniker-2024“ -> 31.12.2024. None ohne solche Angabe."""
    m = re.search(r"(?<!\d)(20[2-4]\d)(?:-(0[1-9]|1[0-2])(?!\d))?", dateiname)
    if not m:
        return None
    jahr, monat = int(m[1]), int(m[2] or 12)
    return datetime.date(jahr, monat, monthrange(jahr, monat)[1])


def _dateiname(url: str) -> str:
    """Dateiname ohne die zufällige Kennung (UUID) am Ende, denn auch sie kann wie ein Jahr aussehen."""
    name = urllib.parse.unquote(urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1])
    return re.sub(r"(-[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12})?\.pdf$", "", name, flags=re.I)


def ohne_alte(saetze: list[dict], heute: datetime.date) -> tuple[list[dict], list[dict]]:
    """(aktuelle, alte): Alt ist ein Inserat, dessen eigener Dateiname sicher länger als MAX_ALTER zurückliegt."""
    def alt(satz: dict) -> bool:
        datum = spaetestes_datum(_dateiname(satz["l"]))
        return datum is not None and heute - datum > MAX_ALTER
    return [s for s in saetze if not alt(s)], [s for s in saetze if alt(s)]


VE_SPALTEN = ["Titel", "Dienstort", "Arbeitszeitausmaß", "Berufsfeld", "Unternehmen"]


def viennaestate_liste(s: BeautifulSoup) -> list[dict]:
    """Zeilen der Stellentabelle -> {t, l, o, a}. Ohne Tabelle eine leere Liste; die Sitemap entscheidet, ob das stimmt."""
    tabelle = s.select_one("table")
    if tabelle is None:
        return []
    kopf = [clean(th.get_text(" ")) for th in tabelle.select("thead th")]
    if kopf != VE_SPALTEN:
        raise SourceError(f"ViennaEstate: Spalten der Stellentabelle geändert: {kopf}")
    stellen = []
    for zeile in tabelle.select("tbody tr"):
        zellen = zeile.select("td")
        link = zeile.select_one('a[href*="/karriere/"]')
        if link is None or len(zellen) != len(VE_SPALTEN):
            raise SourceError(f"ViennaEstate: Zeile nicht lesbar: {clean(zeile.get_text(' '))!r}")
        titel, ort, arbeitszeit = (clean(z.get_text(" ")) for z in zellen[:3])
        stellen.append({"t": titel, "l": urllib.parse.urljoin(VIENNAESTATE, link["href"]), "o": _ort(ort), "a": arbeitszeit})
    return stellen


def viennaestate_sitemap(xml: str) -> set[str]:
    """Adressen aller Stellenseiten in der Sitemap."""
    adressen = {clean(u) for u in re.findall(r"<loc>([^<]+)</loc>", xml)}
    if f"{VIENNAESTATE}/karriere" not in adressen:
        raise SourceError("ViennaEstate: Karriereseite fehlt in der Sitemap, sie taugt nicht als Gegenprobe")
    return {u for u in adressen if u.startswith(f"{VIENNAESTATE}/karriere/")}


def viennaestate_satz(stelle: dict, seite: str) -> dict:
    ld = jsonld_jobposting(seite)
    text = BeautifulSoup(ld.get("description") or "", "lxml").get_text(" ")
    kennung = slug(stelle["l"].rstrip("/").rsplit("/", 1)[-1])
    return _satz("viennaestate", kennung, "ViennaEstate", **stelle, pd=iso_vienna(ld.get("datePosted")) or None,
                 sal=extract_at_salary(text))


def limberg_liste(s: BeautifulSoup) -> list[dict]:
    """Stellen als PDF-Links. Jede Stelle beginnt mit „>“: Eine Stelle ohne PDF oder ein fremdes PDF fällt so auf."""
    block = next((b for b in s.select(".text_content") if b.select_one('a[href*="/assets/"][href$=".pdf"]')), None)
    if block is None:
        if KEINE_STELLEN.search(clean(s.get_text(" "))):
            return []
        raise SourceError("Limberg: keine PDF-Inserate und kein Hinweis auf eine leere Liste")
    links = {a["href"]: clean(a.get_text(" ")) for a in s.select('a[href$=".pdf"]')}
    angekuendigt = block.get_text().count(">")
    if len(links) != angekuendigt:
        raise SourceError(f"Limberg: {len(links)} PDF-Inserate, aber {angekuendigt} Einträge mit „>“")
    return [_satz("limberg", slug(_dateiname(href)), "Limberg", t=titel.lstrip("> "), l=urllib.parse.urljoin(LIMBERG, href))
            for href, titel in links.items() if not INITIATIV.search(titel)]


def brichard_liste(s: BeautifulSoup) -> list[dict]:
    """Stellenkästen -> {t, l, o}. Der Kasten „Initiativbewerbung“ steht immer dort und belegt, dass die Liste geladen ist."""
    stellen = []
    for kasten in s.select(".talenthr-job-box-simple"):
        titel, link = kasten.select_one(".talenthr-job-title-simple"), kasten.select_one('a[href*="jobs.talenthr.io/brichard/"]')
        if titel is None or link is None:
            raise SourceError(f"Brichard: Stellenkasten nicht lesbar: {clean(kasten.get_text(' '))!r}")
        ort = kasten.select_one(".talenthr-location-simple strong")
        stellen.append({"t": clean(titel.get_text(" ")), "l": link["href"], "o": clean(ort.get_text(" ")) if ort else ""})
    if not stellen:
        raise SourceError("Brichard: keine Stellenkästen, auch nicht „Initiativbewerbung“")
    return [x for x in stellen if not INITIATIV.search(x["t"])]


def _finde(daten, feld: str) -> dict:
    """Erstes Objekt mit diesem Feld in verschachtelten JSON-Daten; {} wenn es fehlt."""
    if isinstance(daten, dict) and feld in daten:
        return daten
    kinder = daten.values() if isinstance(daten, dict) else daten if isinstance(daten, list) else ()
    return next((x for x in (_finde(k, feld) for k in kinder) if x), {})


TALENTHR_ZEIT = {"full-time": "Vollzeit", "part-time": "Teilzeit"}


def brichard_satz(stelle: dict, seite: str) -> dict:
    """validThrough bleibt weg: Es ist Anlage + 2 Monate, die Seite zeigt es nicht als Bewerbungsfrist."""
    skript = BeautifulSoup(seite, "lxml").select_one("script#__NEXT_DATA__")
    x = _finde(json.loads(skript.string), "datePosted") if skript and skript.string else {}
    if not x:
        raise SourceError(f"Brichard: Stellenseite ohne Stellendaten: {stelle['l']}")
    ort = clean(f"{x.get('postalCode') or ''} {x.get('city') or ''}") if x.get("city") else stelle["o"]
    modus = x.get("employmentType")
    return _satz("brichard", stelle["l"].rstrip("/").rsplit("/", 1)[-1], "Brichard Immobilien", t=stelle["t"], l=stelle["l"], o=ort,
                 a=TALENTHR_ZEIT.get(str(x.get("employmentStatus") or "").lower(), ""), m=modus if modus in ("Hybrid", "Remote") else "",
                 pd=iso_vienna(x["datePosted"]) or None, sal=gehalt(x.get("minSalary"), x.get("maxSalary"), x.get("salaryUnit")))


def _merkmal(karte: Tag, name: str) -> str:
    dt = next((d for d in karte.select("dt") if clean(d.get_text(" ")) == name), None)
    dd = dt.find_next_sibling("dd") if dt else None
    return clean(dd.get_text(" ")) if dd else ""


def strauss_liste(s: BeautifulSoup) -> list[dict]:
    """Stellenkarten -> {t, l, o, a}. Die Seite lädt weitere Stellen über data-vacancy-next nach; diese Adresse sperrt
    robots.txt. Steht der Verweis dort, ist die Liste unvollständig."""
    liste = s.select_one("[data-vacancy-results]")
    if liste is None:
        raise SourceError("STRAUSS: Stellenliste nicht gefunden")
    if s.select_one("[data-vacancy-next]"):
        raise SourceError("STRAUSS: Liste hat weitere Seiten, deren Abruf robots.txt sperrt")
    karten = liste.select("[data-vacancy-card]")
    if not karten and not KEINE_STELLEN.search(clean(s.get_text(" "))):
        raise SourceError("STRAUSS: keine Stellen und kein Hinweis auf eine leere Liste")
    return [{"t": k["data-vacancy-title"], "l": k["data-vacancy-url"], "o": _merkmal(k, "Arbeitsort"), "a": _merkmal(k, "Arbeitszeit")}
            for k in karten if not INITIATIV.search(k["data-vacancy-title"])]


def strauss_satz(stelle: dict, seite: str) -> dict:
    ld = jsonld_jobposting(seite)
    if not ld:
        raise SourceError(f"STRAUSS: Stellenseite ohne Stellendaten: {stelle['l']}")
    lohn = (ld.get("baseSalary") or {}).get("value") or {}
    return _satz("strauss", stelle["l"].rstrip("/").rsplit("/", 1)[-1], "STRAUSS Property Management", **stelle,
                 pd=iso_vienna(ld.get("datePosted")) or None,
                 sal=gehalt(lohn.get("minValue"), lohn.get("maxValue"), lohn.get("unitText")))


def obermeier_liste(s: BeautifulSoup) -> list[dict]:
    """Stellen im Abschnitt nach #karriere: je Textblock ein h3-Titel, die Arbeitszeit und ein PDF.
    Der Block „Initiativbewerbung“ steht immer dort und belegt, dass der Abschnitt vollständig geladen ist."""
    anker = s.select_one("#karriere")
    abschnitt = anker.find_next("section") if anker else None
    titel = abschnitt.select("h3") if abschnitt else []
    if not any(INITIATIV.search(clean(h.get_text(" "))) for h in titel):
        raise SourceError("Obermeier: Karriere-Abschnitt mit „Initiativbewerbung“ nicht gefunden")
    stellen = []
    for h in titel:
        name = clean(h.get_text(" "))
        if INITIATIV.search(name):
            continue
        block = h.find_parent(attrs={"data-molecule": "text-block"})
        pdf = block.select_one('a[href$=".pdf"]') if block else None
        if pdf is None:
            raise SourceError(f"Obermeier: Stelle ohne PDF-Inserat: {name!r}")
        zeit = block.select_one('[data-atom="label-text"]')
        stellen.append(_satz("obermeier", slug(name), "Obermeier", t=name, l=pdf["href"],
                             a=clean(zeit.get_text(" ")).split("・")[0] if zeit else ""))
    return stellen


def nur_leermeldung(firma: str, bloecke: list[Tag]) -> list[dict]:
    """Für Seiten, die bisher nur ohne Stellen zu sehen waren: Der Aufbau mit Stellen ist unbekannt. Steht dort etwas
    anderes als die Leermeldung, muss ein Mensch den Parser ergänzen; die Quelle meldet das als Fehler."""
    texte = [clean(b.get_text(" ")) for b in bloecke]
    if not texte:
        raise SourceError(f"{firma}: Stellenbereich nicht gefunden")
    anders = [t for t in texte if not KEINE_STELLEN.search(t)]
    if anders:
        raise SourceError(f"{firma}: Seite zeigt wohl Stellen, der Parser kennt den Aufbau noch nicht: {anders[0][:200]!r}")
    return []


# ---------- Imperative Shell ----------

def _aktuelle(firma: str, saetze: list[dict]) -> list[dict]:
    aktuell, alt = ohne_alte(saetze, datetime.date.fromisoformat(today()))
    for s in alt:
        print(f"  {firma}: altes Inserat nicht übernommen (laut Dateiname über 12 Monate alt): {s['t']} | {s['l']}", flush=True)
    return aktuell


def viennaestate(ctx) -> list[dict]:
    stellen = viennaestate_liste(ctx.http.soup(f"{VIENNAESTATE}/karriere"))
    vollstaendig("ViennaEstate", len({x["l"] for x in stellen}), len(viennaestate_sitemap(ctx.http.get(f"{VIENNAESTATE}/sitemap.xml").text)))
    return [viennaestate_satz(x, ctx.http.get(x["l"]).text) for x in stellen if not INITIATIV.search(x["t"])]


def limberg(ctx) -> list[dict]:
    return _aktuelle("Limberg", limberg_liste(ctx.http.soup(LIMBERG)))


def brichard(ctx) -> list[dict]:
    return [brichard_satz(x, ctx.http.get(x["l"]).text) for x in brichard_liste(ctx.http.soup(BRICHARD))]


def strauss(ctx) -> list[dict]:
    return [strauss_satz(x, ctx.http.get(x["l"]).text) for x in strauss_liste(ctx.http.soup(STRAUSS))]


def obermeier(ctx) -> list[dict]:
    return _aktuelle("Obermeier", obermeier_liste(ctx.http.soup(OBERMEIER)))


def krenauer(ctx) -> list[dict]:
    return nur_leermeldung("Krenauer", ctx.http.soup(KRENAUER).select(".stellen-list > *"))


def friedrich(ctx) -> list[dict]:
    return nur_leermeldung("Otto Friedrich & Partner", ctx.http.soup(FRIEDRICH).select("#main .reading-box"))
