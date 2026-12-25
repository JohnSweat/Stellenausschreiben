"""Tests: unvollständige Abrufe werden erkannt und nie übernommen (common.vollstaendig, Blättern, 2-Tage-Bestätigung).
Die Fälle bilden Fehler vom 22.12.2026 nach: ASFINAG 11 von 25, Post 429 von 431, OSZE 9 von 51."""
import json
import pathlib
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from bs4 import BeautifulSoup  # noqa: E402

from fetch import base, common, eu_agencies, immo, intorg_extra, ortsregel, traeger  # noqa: E402
from fetch.common import SourceError  # noqa: E402


# ---------- Hilfen ----------
class FakePage:
    """Seite, die ihre Stellen selbst als JSON holt. antworten[nr] = Liste der Antworten je Aufruf; None = keine Antwort."""
    def __init__(self, antworten):
        self.antworten, self.closed = antworten, False

    def on(self, _ereignis, f):
        self.hoerer = f

    def goto(self, url, **_):
        nr = int(re.search(r"pageNumber=(\d+)", url)[1])
        a = self.antworten.get(nr)
        self.wartend = [(nr, a)] if a is not None else []

    def wait_for_timeout(self, _ms):
        for nr, a in self.wartend:  # Antwort kommt erst nach dem Laden
            r = mock.Mock(url="https://x/services/recruiting/v1/jobs", status=a.get("status", 200))
            r.request.post_data = json.dumps({"pageNumber": nr})
            r.json.return_value = a
            self.hoerer(r)
        self.wartend = []

    def close(self):
        self.closed = True


def csb_seite(ids, total):
    return {"totalJobs": total, "jobSearchResult": [{"response": {"id": i, "unifiedStandardTitle": f"T{i}"}} for i in ids]}


def csb(antworten):
    ctx, pg = mock.Mock(), FakePage(antworten)
    ctx.browser.page.return_value = pg
    ctx.browser.gesperrt = []
    with mock.patch.object(common, "SEITE_MAX_S", 0.01):
        return common.csb_jobs(ctx, "https://x/search/")


def sf_html(ids, total):
    zeilen = "".join(f'<tr class="data-row"><td><a class="jobTitle-link" href="/job/T/{i}/">T{i}</a></td></tr>' for i in ids)
    return BeautifulSoup(f'<span class="paginationLabel">Ergebnisse 1 – 25 von {total}</span><table>{zeilen}</table>', "lxml")


class SfHttp:
    """Liefert die Seiten in fester Reihenfolge der Aufrufe."""
    def __init__(self, seiten):
        self.seiten, self.urls = list(seiten), []

    def soup(self, url):
        self.urls.append(url)
        return self.seiten.pop(0)


A, B, C, D = 1000001, 1000002, 1000003, 1000004


class VollstaendigTest(unittest.TestCase):
    def setUp(self):
        common.BELEGE.clear()

    def test_abweichung_und_fehlende_zahl_brechen_ab(self):
        for gelesen, gemeldet in ((11, 25), (26, 25), (0, None), (5, None)):
            with self.assertRaises(SourceError):
                common.vollstaendig("X", gelesen, gemeldet)
        self.assertEqual(common.BELEGE, [])

    def test_gleiche_zahl_ist_beleg(self):
        common.vollstaendig("X", 0, 0)
        self.assertEqual(common.BELEGE, ["X"])

    def test_zahl(self):
        self.assertEqual(common.zahl(r"von ([\d.]+)", "1 bis 25 von 1.234"), 1234)
        self.assertIsNone(common.zahl(r"von (\d+)", ""))


class CsbTest(unittest.TestCase):
    """ASFINAG, ORF, KPMG"""
    def test_alle_seiten(self):
        jobs = csb({0: csb_seite([1, 2], 3), 1: csb_seite([3], 3)})
        self.assertEqual([j["id"] for j in jobs], [1, 2, 3])

    def test_seite_ohne_antwort_bricht_ab(self):  # Ursache ASFINAG: langsame zweite Seite galt als Ende der Liste
        with self.assertRaisesRegex(SourceError, "Seite 2 ohne Stellen-Antwort"):
            csb({0: csb_seite([1, 2], 3)})

    def test_leere_seite_bricht_ab(self):
        with self.assertRaisesRegex(SourceError, "2 Stellen gelesen, Seite meldet 3"):
            csb({0: csb_seite([1, 2], 3), 1: csb_seite([], 3)})

    def test_geaenderte_gesamtzahl_bricht_ab(self):
        with self.assertRaisesRegex(SourceError, "änderte sich"):
            csb({0: csb_seite([1, 2], 3), 1: csb_seite([3], 4)})

    def test_http_fehler_bricht_ab(self):
        with self.assertRaisesRegex(SourceError, "HTTP 500"):
            csb({0: dict(csb_seite([1], 1), status=500)})


class SuccessFactorsTest(unittest.TestCase):
    """Post, EY, OMV, Erste, Wiener Wohnen Hausbetreuung"""
    def lauf(self, *seiten):
        http = SfHttp([sf_html(i, n) for i, n in seiten])
        return [x["id"] for x in common.successfactors(http, "https://x")], http

    def test_neue_stelle_beim_blaettern_startet_neu(self):  # Post: Gesamtzahl 431 -> 432, eine Stelle doppelt, eine fehlt
        ids, http = self.lauf(([A, B], 3), ([B, C], 4), ([D, A], 4), ([B, C], 4))
        self.assertEqual(sorted(ids), [str(x) for x in (A, B, C, D)])
        self.assertEqual(len(http.urls), 4)

    def test_doppelte_stelle_bei_gleicher_zahl_startet_neu(self):
        ids, _ = self.lauf(([A, B], 3), ([B], 3), ([A, B], 3), ([C], 3))
        self.assertEqual(sorted(ids), [str(x) for x in (A, B, C)])

    def test_dauerhaft_unvollstaendig_bricht_ab(self):
        with self.assertRaisesRegex(SourceError, "2 Stellen gelesen, Seite meldet 3"):
            self.lauf(*[([A, B], 3), ([], 3)] * common.SF_DURCHGAENGE)

    def test_staendig_neue_zahl_bricht_ab(self):
        with self.assertRaisesRegex(SourceError, "änderte sich"):
            self.lauf(*[([A, B], 3), ([C], 4)] * common.SF_DURCHGAENGE)


class OsceTest(unittest.TestCase):
    def http(self, seiten):
        def get(url):
            m = re.search(r"/page(\d+)$", url)
            zeilen, total = seiten[int(m[1]) if m else 1]
            html = f'<span class="total_results">{total}</span>' + "".join(
                f'<div id="job_list_{i}"><a class="job_link" href="/jobs/{i}">T{i}</a><span class="location">SEC, Vienna</span></div>' for i in zeilen)
            return mock.Mock(content=html.encode(), url="https://vacancies.osce.org/jobs/search/123")
        return mock.Mock(http=mock.Mock(get=mock.Mock(side_effect=get)))

    def test_alle_seiten(self):
        r = traeger.osce(self.http({1: ([1, 2], 3), 2: ([3], 3)}))
        self.assertEqual([x["id"] for x in r], ["osce-1", "osce-2", "osce-3"])
        self.assertEqual(r[0]["o"], "SEC, Wien")

    def test_leere_zweite_seite_bricht_ab(self):
        with self.assertRaises(SourceError):
            traeger.osce(self.http({1: ([1, 2], 3), 2: ([], 3)}))

    def test_orte(self):
        for o, soll in (("SEC - OSCE Secretariat, Wien", "wien"), ("TAJ - OSCE Programme Office in Dushanbe, Dushanbe", "aus"),
                        ("ODI - Office for Democratic Institutions and Human Rights (ODIHR), Warsaw", "aus"),
                        ("KOS - OSCE Mission in Kosovo, Prishtine / Pristina", "aus"), ("ALB - OSCE Presence in Albania, Tirana", "aus")):
            self.assertEqual(ortsregel.ort_status({"o": o})[0], soll, o)


class WeitereQuellenTest(unittest.TestCase):
    def test_adequasys_volle_seite_bricht_ab(self):
        def ctx(n):
            daten = {"props": {"pageProps": {"offers": [{}] * n, "nbOfOffersPerPage": 6}}}
            html = f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(daten)}</script>'
            return mock.Mock(http=mock.Mock(get=mock.Mock(return_value=mock.Mock(text=html, content=html.encode())),
                                            soup=mock.Mock(return_value=BeautifulSoup(html, "lxml"))))
        self.assertEqual(len(eu_agencies._adequasys_next(ctx(5), "https://x", "X")), 5)
        with self.assertRaisesRegex(SourceError, "weitere Stellen möglich"):
            eu_agencies._adequasys_next(ctx(6), "https://x", "X")

    def test_enisa_blaettert_bis_zu_abgelaufenen_fristen(self):
        def ctx(*fristen):
            def soup(url):
                nr = int(url.split("page=")[1])
                zeilen = "".join(f"<tr><td>{f}{i}</td><td></td><td></td><td>{f}</td><td>Open</td></tr>" for i, f in enumerate(fristen[nr]))
                return BeautifulSoup(f'<table><tbody>{zeilen}</tbody></table><a rel="next" href="?page=9">Next</a>', "lxml")
            return mock.Mock(http=mock.Mock(soup=mock.Mock(side_effect=soup)))
        neu, alt = ["31 Dec 2099"] * 2, ["2 Mar 2020"] * 2
        self.assertEqual(len(eu_agencies._enisa_zeilen(ctx(neu, ["31 Dec 2098"] + alt[:1], alt))), 4)  # danach nur ältere
        self.assertEqual(len(eu_agencies._enisa_zeilen(ctx(alt[:1] + neu[:1], neu[:1] + ["laufend"], alt))), 6)  # nicht sortiert, Datum fehlt
        with self.assertRaisesRegex(SourceError, "Seite 2 .* dieselben Zeilen"):
            eu_agencies._enisa_zeilen(ctx(neu, neu))

    def test_iaea_server_zaehlt_eine_stelle_zu_viel(self):
        def ctx(*antworten, total, groesse=25):
            ant = [mock.Mock(json=mock.Mock(return_value={"pagingData": {"totalCount": total, "pageSize": groesse}, "requisitionList": [
                {"jobId": i, "contestNo": i, "column": [f"T{i}", "Austria-Vienna", ""]} for i in ids]})) for ids in antworten]
            return mock.Mock(http=mock.Mock(post=mock.Mock(side_effect=ant)))
        with mock.patch.object(intorg_extra, "_iaea_portal_id", return_value="1"):
            common.BELEGE.clear()
            self.assertEqual(len(intorg_extra.iaea(ctx([1, 2], [2, 1], total=3))), 2)
            self.assertEqual(common.BELEGE, [])  # kein Beleg: fehlende Stellen erst nach zwei Tagen entfernen
            for falsch in (ctx([1, 2], [1, 3], total=3), ctx([], total=3), ctx([1, 2], [2], total=4, groesse=2)):
                with self.assertRaises(SourceError):
                    intorg_extra.iaea(falsch)

    def test_detailseite_ohne_titel_bricht_ab(self):  # vorher fiel die Stelle still weg
        for f in (lambda: immo.parse_imv_detail("1", "https://x", "<p>Wartung</p>"), lambda: immo.parse_bwsg_detail("https://x", "<p>Wartung</p>")):
            with self.assertRaisesRegex(SourceError, "ohne Titel"):
                f()


class OhneGesamtzahlTest(unittest.TestCase):
    """Quellen ohne Gesamtzahl: Eine fehlende Stelle verschwindet erst, wenn sie an zwei Tagen fehlt."""
    alt = [{"id": f"x-{i}", "t": f"Stelle {i}"} for i in range(20)]

    def abgleich(self, alt, belegt, tag):
        return base._reconcile_part(alt, [dict(x) for x in self.alt[1:]], ("t",), ("f",), tag, belegt=belegt)

    def test_mit_gesamtzahl_sofort(self):
        self.assertEqual(len(self.abgleich(self.alt, True, "2026-12-22")[0]), 19)

    def test_ohne_gesamtzahl_erst_am_zweiten_tag(self):
        tag1, text = self.abgleich(self.alt, False, "2026-12-22")
        self.assertEqual(len(tag1), 20)
        self.assertIn("bleiben bis zur Bestätigung", text)
        self.assertEqual(len(self.abgleich(tag1, False, "2026-12-22")[0]), 20)  # zweiter Lauf am selben Tag zählt nicht
        self.assertEqual(len(self.abgleich(tag1, False, "2026-12-23")[0]), 19)

    def test_beleg_nur_vom_letzten_versuch(self):
        class P:
            name, n = "X", 0

            def fetch(self, _ctx):
                self.n += 1
                if self.n == 1:
                    common.vollstaendig("Teil 1", 3, 3)
                    raise SourceError("Netzfehler")
                return []
        with mock.patch.object(base, "RETRY_PAUSE_S", 0):
            base._fetch_retry(P(), None)
        self.assertEqual(common.BELEGE, [])


if __name__ == "__main__":
    unittest.main()
