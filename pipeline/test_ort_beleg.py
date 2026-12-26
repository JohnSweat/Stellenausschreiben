"""Tests: Fehlt der Arbeitsort in der Quelle, bleibt er leer („Ort unklar“). Kein Abrufskript setzt dafür „Wien“ ein."""
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fetch import base, at_leitbetriebe, aufsicht, common, immo, traeger  # noqa: E402
from fetch.ortsregel import ort_status  # noqa: E402


def ctx(html="", daten=None):
    antwort = SimpleNamespace(text=html, content=html.encode(), headers={"X-WP-Total": "1"}, json=lambda: daten)
    return SimpleNamespace(http=SimpleNamespace(get=lambda *a, **k: antwort, post=lambda *a, **k: antwort, json=lambda *a, **k: daten,
                                                soup=lambda *a, **k: BeautifulSoup(html, "lxml")))


def eine(stellen):
    stellen = list(stellen)
    assert len(stellen) == 1, stellen
    return stellen[0]


ERECRUITER = [{"Id": 7, "Title": "Controller:in", "Location": ""}]


class OhneOrtsangabe(unittest.TestCase):
    def pruefe(self, r):
        self.assertEqual(r["o"], "")
        self.assertEqual(ort_status(r)[0], "unklar")

    def test_traeger(self):
        with mock.patch.object(traeger, "successfactors", return_value=[{"id": "1", "t": "Controller:in", "o": "", "l": "https://x/1"}]):
            self.pruefe(eine(traeger.wwhb(ctx())))
        self.pruefe(eine(traeger.wrwks(ctx(daten=[{"slug": "a", "title": {"rendered": "Bautechnik"}, "date": "2026-12-01T00:00:00"}]))))
        self.pruefe(eine(traeger.sozialbau(ctx('<a href="/unternehmen/karriere-bei-uns/a">Controller:in</a>'))))
        self.pruefe(eine(traeger.wienholding(ctx('<table><tr><td><a href="?yid=5">Controller:in</a></td><td>Therme Wien</td></tr></table>'))))
        self.pruefe(eine(traeger.wstw(ctx(daten=[{"id": 1, "position": "Controller:in", "jobOpening": {"company": {"name": "WienIT"}}}]))))
        with mock.patch.object(aufsicht, "erecruiter_list", return_value=ERECRUITER):
            self.pruefe(eine(traeger.brz(ctx())))

    def test_aufsicht(self):
        with mock.patch.object(aufsicht, "erecruiter_list", return_value=ERECRUITER):
            self.pruefe(eine(aufsicht.oenb(ctx())))
        self.pruefe(eine(aufsicht.rtr(ctx('<a href="/Stellenangebote_aktiv/a.de.html">Controller:in</a>'))))
        self.pruefe(eine(aufsicht.econtrol(ctx('<div class="accordion-item"><h2 class="accordion-title">Controller:in</h2></div>'))))

    def test_immobilien(self):
        self.pruefe(immo.parse_imv_detail("1", "https://x/1", "<h1>Controller:in</h1>"))
        r = eine(immo.parse_rustler_list('<div><p><a href="https://rustler.eu/jobs/a/">Controller:in</a></p></div>'))
        self.pruefe(immo.parse_rustler_detail(r, ""))
        self.pruefe(immo.parse_bwsg_detail("https://www.bwsg.at/job/a/", "<h1>Controller:in</h1>"))

    def test_ca_immo_ohne_ort_faellt_nicht_weg(self):
        self.pruefe(eine(immo.caimmo(ctx('<p>1 Stelle gefunden</p><a href="/de/job/abc">Controller:in</a>'))))

    def test_leitbetriebe(self):
        liste = '<li class="job_listing"><a href="/job/a"><h3>Controller:in</h3></a></li>'
        self.pruefe(eine(at_leitbetriebe.oesd(ctx(daten={"found_jobs": True, "max_num_pages": 1, "html": liste}))))
        self.pruefe(eine(at_leitbetriebe.muenze(ctx('<main><a href="/ueber-uns/offene-stellen/a">Controller:in</a></main>'))))


class BekannteStelle(unittest.TestCase):
    """Bis PR 37 setzten Skripte „Wien“ ein, wenn die Quelle keinen Ort nannte. Dieser Wert steht noch in jobs.json."""
    def abgleich(self, alt, neu):
        out, text = base.merge([{"id": "a-1", "t": "T", "l": "x", "o": alt}], [{"id": "a-1", "t": "T", "l": "x", "o": neu}], ("o",), ("f",))
        return out[0]["o"], text

    def test_wien_ohne_beleg_wird_geleert(self):
        ort, text = self.abgleich("Wien", "")
        self.assertEqual(ort, "")
        self.assertIn("geändert 1", text)
        self.assertIn("„Wien“ ohne Beleg geleert 1 (a-1)", text)

    def test_belegter_oder_genauerer_ort_bleibt(self):
        self.assertEqual(self.abgleich("Wien", "Wien")[0], "Wien")
        self.assertEqual(self.abgleich("Wien", "Linz, Wien")[0], "Wien")
        self.assertEqual(self.abgleich("1136 Wien (Hugo-Portisch-Gasse 1)", "")[0], "1136 Wien (Hugo-Portisch-Gasse 1)")
        self.assertNotIn("Beleg", self.abgleich("Wien", "Wien")[1])


class MitOrtsangabe(unittest.TestCase):
    def test_successfactors_nennt_den_ort_im_link(self):
        for link, titel, ort in (("/job/Wien-Abteilungsleitung-Objekttechnik-1030/1380926357/", "Abteilungsleitung Objekttechnik", "1030 Wien"),
                                 ("/job/Wien-LEHRE-K%C3%B6chin-bzw_-Koch/1379166455/", "LEHRE Köchin bzw. Koch", "Wien"),
                                 ("/job/St_-P%C3%B6lten-Lehrling/1/", "Lehrling", "St. Pölten"),
                                 ("/job/Wien-Forschungsassistenz/1/", "Anderer Titel", ""), ("/job/Wien-Energie-Techniker/1/", "Wien Energie Techniker", ""),
                                 ("/job/Lehrling/5-de_DE", "Lehrling", ""), ("/karriere/Wien-Lehrling", "Lehrling", "")):
            self.assertEqual(common.ort_im_link("https://x.at" + link, titel), ort, link)

    def test_liste_ohne_ortsspalte(self):
        html = '<span class="paginationLabel">1 bis 1 von 1</span><table><tr class="data-row"><td><a class="jobTitle-link" href="/job/Wien-Koch/1379166455/">Koch</a></td></tr></table>'
        self.assertEqual(eine(traeger.akwien(ctx(html)))["o"], "Wien")

    def test_wiener_postleitzahl_belegt_wien(self):
        html = '<h1>X</h1><script type="application/ld+json">{"title": "Controller:in", "postalCode": "1040"}</script>'
        self.assertEqual(ort_status(immo.parse_imv_detail("1", "https://x/1", html))[0], "wien")


if __name__ == "__main__":
    unittest.main()
