"""Tests für pipeline/fetch/hausverwaltungen.py. Die HTML-Muster sind gekürzte Auszüge der Seiten vom 25.12.2026."""
from __future__ import annotations

import datetime
import json
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fetch import hausverwaltungen as hv  # noqa: E402
from fetch.common import BELEGE, SourceError  # noqa: E402
from fetch.ortsregel import ort_status  # noqa: E402

HEUTE = "2026-12-25"


def soup(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "lxml")


def ctx(seiten: dict[str, str]) -> SimpleNamespace:
    """Kontext, der nur die genannten Adressen kennt; jede andere Adresse ist ein Fehler im Test."""
    get = lambda url: SimpleNamespace(text=seiten[url])
    return SimpleNamespace(http=SimpleNamespace(get=get, soup=lambda url: soup(seiten[url])))


def ld(**felder) -> str:
    return f'<script type="application/ld+json">{json.dumps({"@type": "JobPosting", **felder})}</script>'


class Alter(unittest.TestCase):
    def test_spaetestes_datum(self):
        for name, erwartet in {
            "2025-10-Elektriker": datetime.date(2025, 10, 31),
            "bautechniker-2024": datetime.date(2024, 12, 31),
            "objektbuchhalter-20241": datetime.date(2024, 12, 31),
            "2026-02-Buchhalter": datetime.date(2026, 2, 28),
            "Hausverwalter": None,
            "inserat-120261": None,
        }.items():
            self.assertEqual(hv.spaetestes_datum(name), erwartet, name)

    def test_grenze_zwoelf_monate_und_uuid_zaehlt_nicht(self):
        def satz(datei):
            return {"l": f"https://x/{datei}.pdf"}
        saetze = [satz("2025-11-a"), satz("2025-12-b"), satz("ohne-datum"),
                  satz("neu-f482578b-e61b-42ad-2023-8c2736db87db")]
        aktuell, alt = hv.ohne_alte(saetze, datetime.date(2026, 12, 25))
        self.assertEqual(alt, saetze[:1])
        self.assertEqual(aktuell, saetze[1:])


class Gehalt(unittest.TestCase):
    def test_nur_belegte_angaben(self):
        self.assertEqual(hv.gehalt("6000.00", None, "month"), "ab € 6.000/Monat")
        self.assertEqual(hv.gehalt("42000", "50000", "YEAR"), "€ 42.000–50.000/Jahr")
        self.assertEqual(hv.gehalt("3000", None, ""), "")
        self.assertEqual(hv.gehalt(None, None, "month"), "")


class ViennaEstate(unittest.TestCase):
    KOPF = "<thead><tr>" + "".join(f"<th>{x}</th>" for x in hv.VE_SPALTEN) + "</tr></thead>"
    ZEILE = ('<tr><td><a href="/karriere/immobilienverwalter_innen_">Immobilienverwalter*in (m/w/d)</a></td>'
             "<td>1220 Wien, HoHo Wien</td><td>Vollzeit</td><td>Hausverwaltung</td><td>ViennaEstate Hausverwaltung GmbH</td></tr>")
    STELLE = f"{hv.VIENNAESTATE}/karriere/immobilienverwalter_innen_"

    def seiten(self, zeilen: str, *stellen: str) -> dict[str, str]:
        urls = [f"{hv.VIENNAESTATE}/karriere", *stellen]
        return {
            f"{hv.VIENNAESTATE}/karriere": f"<table>{self.KOPF}<tbody>{zeilen}</tbody></table>" if zeilen else "<p>Aktuelle Stellenangebote</p>",
            f"{hv.VIENNAESTATE}/sitemap.xml": "".join(f"<url><loc>{u}</loc></url>" for u in urls),
            self.STELLE: ld(datePosted="2026-12-03T08:01:00.000Z", description="<p>Jahresbruttogehalt ab EUR 50.000,- für 40 Stunden</p>"),
        }

    def setUp(self):
        BELEGE.clear()

    def test_stelle_vollstaendig_mit_gegenprobe(self):
        r, = hv.viennaestate(ctx(self.seiten(self.ZEILE, self.STELLE)))
        self.assertEqual((r["id"], r["t"], r["a"], r["pd"], r["sal"]),
                         ("viennaestate-immobilienverwalter-innen", "Immobilienverwalter*in (m/w/d)", "Vollzeit", "2026-12-03", "ab € 50.000/Jahr"))
        self.assertEqual(ort_status(r)[0], "wien")
        self.assertEqual(BELEGE, ["ViennaEstate"])

    def test_leer_nur_wenn_auch_die_sitemap_leer_ist(self):
        self.assertEqual(hv.viennaestate(ctx(self.seiten(""))), [])
        with self.assertRaisesRegex(SourceError, "0 Stellen gelesen, Seite meldet 1"):
            hv.viennaestate(ctx(self.seiten("", self.STELLE)))

    def test_fehlende_stelle_und_neuer_aufbau_brechen_ab(self):
        with self.assertRaises(SourceError):
            hv.viennaestate(ctx(self.seiten(self.ZEILE, self.STELLE, f"{hv.VIENNAESTATE}/karriere/b")))
        with self.assertRaises(SourceError):
            hv.viennaestate_liste(soup("<table><thead><tr><th>Job</th></tr></thead></table>"))
        with self.assertRaises(SourceError):
            hv.viennaestate_liste(soup(f"<table>{self.KOPF}<tbody><tr><td>Titel ohne Link</td></tr></tbody></table>"))
        with self.assertRaises(SourceError):
            hv.viennaestate_sitemap("<html>Wartung</html>")


class Limberg(unittest.TestCase):
    HTML = ('<div class="text_content"><h2>Jetzt bewerben</h2><pre>'
            '<a href="/assets/2025-10-Elektriker.pdf">&gt; ElektrikerIn<br></a>'
            '<a href="/assets/2026-11-Buchhalter.pdf">&gt; BuchhalterIn Immobilienverwaltung</a>{}</pre></div>')

    def test_altes_inserat_faellt_weg_und_ort_bleibt_offen(self):
        with mock.patch.object(hv, "today", return_value=HEUTE), mock.patch("builtins.print") as log:
            r, = hv.limberg(ctx({hv.LIMBERG: self.HTML.format("")}))
        self.assertEqual((r["id"], r["t"], r["l"], r["o"]),
                         ("limberg-2026-11-buchhalter", "BuchhalterIn Immobilienverwaltung", "https://www.limberg.at/assets/2026-11-Buchhalter.pdf", ""))
        self.assertIn("2025-10-Elektriker", log.call_args[0][0])

    def test_unklare_liste_bricht_ab(self):
        for html in (self.HTML.format("&gt; Hausverwalter ohne PDF"), "<p>Jetzt bewerben</p>"):
            with self.assertRaises(SourceError):
                hv.limberg_liste(soup(html))
        self.assertEqual(hv.limberg_liste(soup("<p>Derzeit haben wir keine offenen Stellen.</p>")), [])


class Brichard(unittest.TestCase):
    URL = "https://jobs.talenthr.io/brichard/abteilungsleiter/8"

    @staticmethod
    def kasten(titel: str, link: str) -> str:
        return (f'<div class="talenthr-job-box-simple"><h4 class="talenthr-job-title-simple">{titel}</h4>'
                f'<p class="talenthr-location-simple">Location: <strong>Wien, 1190, AT</strong></p><a href="{link}">Apply Now</a></div>')

    INITIATIV = kasten("Initiativbewerbung", "https://jobs.talenthr.io/brichard/initiativbewerbung/9")

    def seite(self, **felder) -> str:
        daten = {"props": {"pageProps": {"jobData": {"datePosted": "2026-11-11 11:06:50", **felder}}}}
        return f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(daten)}</script>'

    def test_stelle_ohne_initiativbewerbung(self):
        detail = self.seite(city="Wien", postalCode="1190", employmentStatus="Full-Time", employmentType="Hybrid", minSalary="6000.00",
                            maxSalary=None, salaryUnit="month", validThrough="2027-01-11 23:59:59")
        r, = hv.brichard(ctx({hv.BRICHARD: self.kasten("Abteilungsleiter*in", self.URL) + self.INITIATIV, self.URL: detail}))
        self.assertEqual((r["id"], r["o"], r["a"], r["m"], r["pd"], r["sal"], r["f"]),
                         ("brichard-8", "1190 Wien", "Vollzeit", "Hybrid", "2026-11-11", "ab € 6.000/Monat", ""))

    def test_leer_nur_mit_kasten_initiativbewerbung(self):
        self.assertEqual(hv.brichard(ctx({hv.BRICHARD: self.INITIATIV})), [])
        with self.assertRaises(SourceError):
            hv.brichard(ctx({hv.BRICHARD: "<p>Karriere</p>"}))

    def test_stellenseite_ohne_daten_bricht_ab(self):
        with self.assertRaises(SourceError):
            hv.brichard_satz({"t": "x", "l": self.URL, "o": ""}, "<p>Seite nicht gefunden</p>")


class Strauss(unittest.TestCase):
    URL = "https://karriere.porr.at/jobboerse/job/9830"
    KARTE = (f'<a data-vacancy-card data-vacancy-url="{URL}" data-vacancy-title="Assistent*in Property Management"><dl>'
             '<div><dt><span class="sr-only">Arbeitszeit</span></dt><dd>Vollzeit</dd></div>'
             '<div><dt><span class="sr-only">Arbeitsort</span></dt><dd>Wien</dd></div></dl></a>')

    @staticmethod
    def liste(inhalt: str) -> str:
        return f"<div data-vacancy-board><div data-vacancy-results>{inhalt}</div></div>"

    def test_stelle(self):
        detail = ld(datePosted="2026-12-21T00:00:00Z", baseSalary={"value": {"minValue": "3000", "unitText": "MONTH"}})
        r, = hv.strauss(ctx({hv.STRAUSS: self.liste(self.KARTE), self.URL: detail}))
        self.assertEqual((r["id"], r["o"], r["a"], r["pd"], r["sal"]), ("strauss-9830", "Wien", "Vollzeit", "2026-12-21", "ab € 3.000/Monat"))

    def test_weitere_seite_leere_liste_und_neuer_aufbau_brechen_ab(self):
        for html in (self.liste(self.KARTE) + '<a data-vacancy-next href="?p=2"></a>', self.liste(""), "<p>PORR</p>"):
            with self.assertRaises(SourceError):
                hv.strauss_liste(soup(html))


class Obermeier(unittest.TestCase):
    @staticmethod
    def block(titel: str, datei: str = "") -> str:
        link = f'<a href="https://onecdn.io/media/{datei}.pdf">DOWNLOAD</a>' if datei else ""
        return f'<div data-molecule="text-block"><div data-atom="label-text">Vollzeit・m/w/d</div><h3>{titel}</h3>{link}</div>'

    def seite(self, *bloecke: str) -> str:
        return f'<section><div id="karriere"></div></section><section>{"".join(bloecke)}</section>'

    def test_altes_inserat_faellt_weg_neues_kommt_herein(self):
        html = self.seite(self.block("Bautechniker:in", "bautechniker-2024-f482578b-e61b-42ad-9e20-8c2736db87db"),
                          self.block("Hausverwalter:in", "hausverwalter-2026-48babc4c-59a7-4516-8351-c2fcf2aa0515"), self.block("Initiativbewerbung"))
        with mock.patch.object(hv, "today", return_value=HEUTE), mock.patch("builtins.print"):
            r, = hv.obermeier(ctx({hv.OBERMEIER: html}))
        self.assertEqual((r["id"], r["a"], r["o"]), ("obermeier-hausverwalter-in", "Vollzeit", ""))

    def test_unklarer_aufbau_bricht_ab(self):
        for html in (self.seite(self.block("Hausverwalter:in"), self.block("Initiativbewerbung")), self.seite(), "<p>Obermeier</p>"):
            with self.assertRaises(SourceError):
                hv.obermeier_liste(soup(html))
        self.assertEqual(hv.obermeier_liste(soup(self.seite(self.block("Initiativbewerbung")))), [])


class NurLeermeldung(unittest.TestCase):
    def test_krenauer(self):
        leer = '<div class="stellen-empty"><h3>Derzeit gibt es keine offenen Stellen.</h3></div>'
        seite = lambda inhalt: ctx({hv.KRENAUER: f'<div class="stellen-list">{inhalt}</div>'})
        self.assertEqual(hv.krenauer(seite(leer)), [])
        for inhalt in ("", "<article><h3>Hausverwalter:in</h3></article>", leer + "<article>Hausverwalter:in</article>"):
            with self.assertRaises(SourceError):
                hv.krenauer(seite(inhalt))

    def test_friedrich(self):
        seite = lambda titel: ctx({hv.FRIEDRICH: f'<main id="main"><div class="reading-box"><h2>{titel}</h2></div></main>'})
        self.assertEqual(hv.friedrich(seite("Zur Zeit keine offene Stelle")), [])
        with self.assertRaisesRegex(SourceError, "Aufbau noch nicht: 'Objektbuchhalter"):
            hv.friedrich(seite("Objektbuchhalter:in"))


if __name__ == "__main__":
    unittest.main()
