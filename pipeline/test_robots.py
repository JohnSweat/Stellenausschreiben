"""Tests: robots.txt gilt für jeden Abruf, auch im Browser und bei Detailseiten (fetch/robots.py, fetch/common.py)."""
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

import requests

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fetch import base, common, robots, salary  # noqa: E402
from fetch.common import Browser, GepruefteSitzung, Robots, SourceError  # noqa: E402

HOST = "https://example.org"


def erlaubt(text, pfad):
    return robots.erlaubt(robots.lies(text), HOST + pfad)


def antwort(status=200, text=""):
    return SimpleNamespace(status_code=status, content=text.encode())


class Regeln(unittest.TestCase):
    def test_platzhalter_und_zeilenende(self):
        text = "User-agent: *\nDisallow: /*/jobs/\nDisallow: /*.pdf$"
        self.assertFalse(erlaubt(text, "/de/jobs/1"))
        self.assertFalse(erlaubt(text, "/a.pdf"))
        self.assertTrue(erlaubt(text, "/a.pdf?x=1"))
        self.assertTrue(erlaubt(text, "/karriere"))

    def test_laengste_regel_gilt_bei_gleichstand_erlaubt(self):
        self.assertTrue(erlaubt("User-agent: *\nDisallow: /a\nAllow: /a/jobs", "/a/jobs/1"))
        self.assertFalse(erlaubt("User-agent: *\nAllow: /a\nDisallow: /a/jobs", "/a/jobs/1"))
        self.assertTrue(erlaubt("User-agent: *\nDisallow: /a\nAllow: /a", "/a"))

    def test_nur_gruppen_fuer_alle_programme(self):
        text = "User-agent: Bot\nUser-agent: *\nDisallow: /a\n\nUser-agent: Bot2\nDisallow: /\n\nUser-agent: *\nDisallow: /b # Hinweis"
        self.assertEqual([erlaubt(text, p) for p in ("/a", "/b", "/c")], [False, False, True])

    def test_leere_regel_abfrage_und_umlaute(self):
        self.assertTrue(erlaubt("User-agent: *\nDisallow:", "/a"))
        self.assertFalse(erlaubt("User-agent: *\nDisallow: /*?q=", "/suche?q=x"))
        self.assertFalse(erlaubt("User-agent: *\nDisallow: /über", "/%C3%BCber"))
        self.assertTrue(erlaubt("<html>Seite</html>", "/a"))


class Abruf(unittest.TestCase):
    def setUp(self):
        for ziel in (mock.patch.object(common.time, "sleep"), mock.patch.object(common.requests, "get")):
            self.get = ziel.start()
            self.addCleanup(ziel.stop)

    def test_gesperrt_wird_nicht_abgerufen(self):
        self.get.return_value = antwort(text="User-agent: *\nDisallow: /x")
        with mock.patch.object(requests.Session, "send") as abruf:
            sitzung = GepruefteSitzung(Robots())
            with self.assertRaisesRegex(SourceError, "robots.txt sperrt https://example.org/x"):
                sitzung.get(HOST + "/x")
            abruf.assert_not_called()
            sitzung.get(HOST + "/y")
            abruf.assert_called_once()
        self.get.assert_called_once()  # robots.txt je Host nur einmal

    def test_fehlende_robots_txt_erlaubt(self):
        for status in (403, 404):
            self.get.return_value = antwort(status, "User-agent: *\nDisallow: /")
            self.assertTrue(Robots().erlaubt(HOST + "/x"))

    def test_nicht_lesbar_bricht_ab_und_wird_wiederholt(self):
        for fehler in ({"return_value": antwort(503)}, {"return_value": antwort(429)}, {"side_effect": requests.ConnectTimeout("x")}):
            self.get.configure_mock(**fehler)
            r = Robots()
            with self.assertRaises(SourceError) as e:
                r.erlaubt(HOST + "/x")
            self.assertIsNone(base.NO_RETRY.search(str(e.exception)))
            self.get.configure_mock(side_effect=None, return_value=antwort())
            self.assertTrue(r.erlaubt(HOST + "/x"))

    def test_entschiedene_ausnahme(self):
        self.get.return_value = antwort(text="User-agent: *\nDisallow: /")
        self.assertTrue(Robots().erlaubt("https://api.smartrecruiters.com/v1/companies/X/postings"))
        self.assertTrue(Robots().erlaubt("https://opportunities.enisa.europa.eu/"))
        self.assertFalse(Robots().erlaubt("https://jobs.smartrecruiters.com/X"))


class ImBrowser(unittest.TestCase):
    def leite(self, url, typ="xhr", navigation=False, seite=HOST + "/jobs"):
        regeln = SimpleNamespace(erlaubt=lambda u: "/gesperrt" not in u)
        browser = Browser(regeln)
        seite_ = SimpleNamespace(page=SimpleNamespace(url=seite))
        route = mock.Mock(request=SimpleNamespace(url=url, resource_type=typ, frame=seite_, is_navigation_request=lambda: navigation))
        browser._leite(route)
        self.assertEqual(route.abort.called, bool(browser.gesperrt))
        self.assertNotEqual(route.abort.called, route.continue_.called)
        return route.abort.called

    def test_seiten_und_datenabrufe_der_quelle_werden_geprueft(self):
        self.assertTrue(self.leite(HOST + "/gesperrt"))
        self.assertTrue(self.leite("https://api.example.org/gesperrt", "fetch"))
        self.assertTrue(self.leite("https://anders.at/gesperrt", "document", navigation=True))
        self.assertFalse(self.leite(HOST + "/frei"))

    def test_bilder_und_fremde_dienste_werden_nicht_geprueft(self):
        self.assertFalse(self.leite(HOST + "/gesperrt.png", "image"))
        self.assertFalse(self.leite("https://statistik.com/gesperrt"))

    def test_gesperrte_startseite(self):
        with self.assertRaisesRegex(SourceError, "robots.txt sperrt"):
            Browser(mock.Mock(pruefe=mock.Mock(side_effect=SourceError("robots.txt sperrt x")))).page(HOST)

    def test_weiterleitung_auf_gesperrte_seite(self):
        browser = Browser(mock.Mock(pruefe=mock.Mock(side_effect=[None, SourceError("robots.txt sperrt y")])))
        browser._ctx = mock.Mock()
        browser._ctx.new_page.return_value.url = HOST + "/ziel"
        with self.assertRaisesRegex(SourceError, "robots.txt sperrt y"):
            browser.page(HOST)
        browser.regeln.pruefe.assert_called_with(HOST + "/ziel")

    def test_nebensaechliche_sperre_ist_nur_ein_hinweis(self):
        text = base.mit_sperren(SourceError("Seite ohne Stellen"), [HOST + "/zaehlung"])
        self.assertEqual(text, "Seite ohne Stellen (wegen robots.txt nicht geladen: https://example.org/zaehlung)")
        self.assertIsNone(base.NO_RETRY.search(text))
        self.assertEqual(base.mit_sperren(SourceError("Seite ohne Stellen"), []), "Seite ohne Stellen")

    def test_gesperrte_stellen_schnittstelle_stoppt_vor_dem_oeffnen(self):
        regeln = mock.Mock(pruefe=mock.Mock(side_effect=SourceError("robots.txt sperrt x")))
        ctx = SimpleNamespace(http=SimpleNamespace(robots=regeln), browser=mock.Mock())
        with self.assertRaisesRegex(SourceError, "robots.txt sperrt"):
            common.csb_jobs(ctx, HOST + "/search/")
        regeln.pruefe.assert_called_once_with(HOST + "/services/recruiting/v1/jobs")
        ctx.browser.page.assert_not_called()


class GehaltsDetails(unittest.TestCase):
    def test_gesperrte_detailseite_wird_nicht_gelesen(self):
        jobs = [{"id": f"brz-{i}", "tr": "BRZ", "t": "Jurist:in", "d": "BRZ", "l": f"{HOST}/{p}"} for i, p in enumerate(("gesperrt", "frei"))]
        regeln = SimpleNamespace(erlaubt=lambda u: "/gesperrt" not in u)
        with mock.patch.object(salary.requests, "get", return_value=SimpleNamespace(status_code=200, text="")) as get:
            zahlen = salary.enrich_detail_salaries(jobs, {}, regeln, max_at_fetch=1)
        self.assertEqual([c.args[0] for c in get.call_args_list], [HOST + "/frei"])
        self.assertEqual(zahlen["gesperrt"], {"example.org": 1})
        self.assertNotIn("_salChecked", jobs[0])

    def test_robots_nicht_lesbar_gilt_nicht_als_geprueft(self):
        jobs = [{"id": f"brz-{i}", "tr": "BRZ", "t": "Jurist:in", "d": "BRZ", "l": f"{HOST}/{i}"} for i in range(2)]
        regeln = mock.Mock()
        regeln.erlaubt.side_effect = SourceError("nicht lesbar")
        zahlen = salary.enrich_detail_salaries(jobs, {}, regeln)
        self.assertEqual((regeln.erlaubt.call_count, zahlen["failed"]), (1, 2))  # je Host nur ein Versuch
        self.assertNotIn("_salChecked", jobs[0])


if __name__ == "__main__":
    unittest.main()
