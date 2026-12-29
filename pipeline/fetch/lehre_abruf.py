"""Inserate der Lehr-, Ausbildungs- und Quereinstiegsstellen lesen und das Feld `leh` nachführen (Regeln: lehre.py).

Der Schritt liest jeden Tag alle betroffenen Inserate, auch die bekannter Stellen: Einkommen und Beginn können sich ändern.
Alle Abrufe prüfen robots.txt (ctx.http, ctx.browser).
"""
from __future__ import annotations

import collections
import json
import pathlib
import re
import urllib.parse
from typing import Any, Mapping

from bs4 import BeautifulSoup

from .base import merke
from .common import SourceError, clean, warte_auf
from .lehre import betrifft, ergaenze
from .portals import BUND_URL, _page
from .salary import _detail_url_for

NAME = "lehrangaben"
MAX_AUSFAELLE_JE_HOST = 3  # danach gilt der Server als nicht erreichbar: Sonst wartet der Lauf bei jeder Stelle bis zum Zeitlimit
WIEN_DETAIL = "https://jobs.wien.gv.at/stellenangebote/details.html?jobId="
BUND_FELDER = ("PostingHeader", "Preamble", "Payment", "Tasks", "Requirements", "RecordAndProcedure", "OfferTxt")
BUND_JS = """async guid => {
  const r = await fetch(`/sap/opu/odata/sap/ZGW_EREC_JOBSUCHE_SRV/Jobs('${guid}')?$format=json`, {headers: {Accept: 'application/json'}});
  return r.ok ? (await r.json()).d : {status: r.status};
}"""


def seitentext(html: str | bytes) -> str:
    """Sichtbarer Text ohne Menü und Fußzeile: Dort steht Werbung für andere Stellen."""
    s = BeautifulSoup(html, "lxml")
    for x in s(["script", "style", "noscript", "nav", "footer"]):
        x.decompose()
    return clean(s.get_text(" "))


def adresse(j: Mapping[str, Any]) -> str:
    """Seite, auf der der Text des Inserats steht."""
    url = _detail_url_for(dict(j))
    onlyfy = re.match(r"(https://[\w-]+\.onlyfy\.jobs)/(?:\w\w/)?job/(\w+)", url)
    return f"{onlyfy[1]}/job/show/{onlyfy[2]}/full?lang=de&mode=candidate" if onlyfy else url  # die Hauptseite lädt den Text in einem Rahmen


class InseratLeser:
    """Text eines Inserats; Fehler sind immer SourceError."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.ausfaelle: collections.Counter[str] = collections.Counter()

    def __call__(self, j: Mapping[str, Any]) -> str:
        host = str(j["tr"]) if j["tr"] == "Bund" or str(j["tr"]).startswith("Wien ·") else urllib.parse.urlsplit(adresse(j)).netloc
        if self.ausfaelle[host] >= MAX_AUSFAELLE_JE_HOST:
            raise SourceError(f"{host} nach {MAX_AUSFAELLE_JE_HOST} Fehlern nicht mehr abgefragt")
        try:
            text = self._lies(j)
        except Exception as e:  # auch Fehler von Playwright: Ein Inserat darf den Schritt nicht abbrechen
            self.ausfaelle[host] += 1
            raise SourceError(str(e)[:200] or repr(e)) from e
        self.ausfaelle[host] = 0
        return text

    def _lies(self, j: Mapping[str, Any]) -> str:
        if j["tr"] == "Bund":
            return self._bund(str(j["id"]))
        if str(j["tr"]).startswith("Wien ·"):
            return self._wien(str(j["id"]))
        url = adresse(j)
        if not url:
            raise SourceError("kein Link")
        return seitentext(self.ctx.http.get(url, tries=2).content)

    def _bund(self, guid: str) -> str:
        d = _page(self.ctx, BUND_URL, 5000).evaluate(BUND_JS, guid)
        if "status" in d:
            raise SourceError(f"HTTP {d['status']}")
        return " \n ".join(seitentext(d[f]) for f in BUND_FELDER if d.get(f))

    def _wien(self, jid: str) -> str:
        pg = self.ctx.browser.page(WIEN_DETAIL + jid, 0)
        try:
            warte_auf(pg, "() => /Beschäftigungsausmaß/.test(document.body.innerText)", 20)
            return pg.inner_text("body")
        finally:
            pg.close()


def lauf(ctx, jobs_datei: pathlib.Path) -> str:
    """Schritt des Tageslaufs. Fällt eine ganze Rubrik aus, meldet das melden.py wie den Ausfall einer Quelle."""
    jobs, fehler = ergaenze(json.loads(jobs_datei.read_text(encoding="utf-8")), InseratLeser(ctx))
    jobs_datei.write_text(json.dumps(jobs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    ziel = [j for j in jobs if betrifft(j)]
    je_rubrik = collections.Counter(j["tr"] for j in ziel)
    ohne = collections.Counter(j["tr"] for j in ziel if j["id"] in fehler)
    for tr, n in je_rubrik.items():
        grund = next((fehler[j["id"]] for j in ziel if j["tr"] == tr and j["id"] in fehler), "")
        merke(ctx, f"{NAME}/Lehrangaben {tr}", fehler=f"kein Inserat lesbar: {grund}" if ohne[tr] == n else "")
    felder = {k: sum(1 for j in ziel if k in j.get("leh", {})) for k in ("lj", "dau", "beg", "ab", "bis", "jedes")}
    zeilen = [f"{len(ziel) - len(fehler)} von {len(ziel)} Inseraten gelesen; genannt: Einkommen je Lehrjahr {felder['lj']}, Dauer {felder['dau']}, "
              f"Beginn {felder['beg']}, Mindestalter {felder['ab']}, Höchstalter {felder['bis']}, jedes Alter {felder['jedes']}"]
    zeilen += [f"  nicht gelesen, Stand bleibt: {jid}: {grund}" for jid, grund in fehler.items()]
    zeilen += [f"  {j['id']} | {j['t'][:50]} | {json.dumps(j.get('leh', {}), ensure_ascii=False)}" for j in ziel if j["id"] not in fehler]
    return "\n".join(zeilen)
