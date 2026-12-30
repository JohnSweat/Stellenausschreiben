"""Tests: Gehalt nur mit Beleg, und fehlgeschlagene Abrufe gelten nicht als geprüft (fetch/salary.py)."""
import json
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

import requests

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fetch import salary  # noqa: E402

MIT_GEHALT = "<p>Das Mindestgehalt beträgt € 3.100,00 brutto pro Monat.</p>"


def stelle(**extra):
    return {"id": "brz-1", "tr": "BRZ", "t": "Jurist:in", "d": "BRZ", "l": "https://example.org/1", **extra}


def _erlaubt_alles():
    return SimpleNamespace(erlaubt=lambda url: True, pruefe=lambda url: None)


def ergaenze(j, antwort):
    """Detail-Gehälter mit einer festen Antwort (Status, HTML) oder einem Fehler ergänzen."""
    if isinstance(antwort, tuple):
        antwort = SimpleNamespace(status_code=antwort[0], text=antwort[1], headers={})
        ersatz = mock.patch.object(salary.GepruefteSitzung, "get", return_value=antwort)
    else:
        ersatz = mock.patch.object(salary.GepruefteSitzung, "get", side_effect=antwort)
    with ersatz as get:
        salary.enrich_detail_salaries([j], {}, _erlaubt_alles())
    return get.called


class DetailGehalt(unittest.TestCase):
    def setUp(self):
        for p in (mock.patch.object(salary, "today", return_value="2027-01-15"), mock.patch.object(salary.time, "sleep")):
            self.schlaf = p.start()  # zuletzt: time.sleep
            self.addCleanup(p.stop)

    def lies(self, anzahl, antworten):
        """Mehrere Stellen eines Servers mit einer Folge von Antworten lesen."""
        jobs = [stelle(id=f"brz-{n}", l=f"https://example.org/{n}") for n in range(anzahl)]
        folge = [SimpleNamespace(status_code=s, text=MIT_GEHALT, headers=h) for s, h in antworten]
        with mock.patch.object(salary.GepruefteSitzung, "get", side_effect=folge) as get:
            salary.enrich_detail_salaries(jobs, {}, _erlaubt_alles())
        return jobs, get.call_count

    def test_zu_viele_anfragen_wartet_so_lange_wie_der_server_verlangt(self):
        jobs, _ = self.lies(1, [(429, {"Retry-After": "7"}), (200, {})])
        self.schlaf.assert_called_once_with(7)
        self.assertEqual(jobs[0]["sal"], "€ 3.100,00 /Mo.")

    def test_zweite_ablehnung_beendet_die_abrufe_bei_diesem_server(self):
        jobs, abrufe = self.lies(5, [(200, {}), (429, {}), (429, {})])
        self.assertEqual(abrufe, 3)
        self.assertEqual([j["id"] for j in jobs if "_salChecked" in j], ["brz-0"])

    def test_nicht_erreichbarer_server_kostet_nur_drei_versuche(self):
        self.assertEqual(self.lies(10, [(503, {})] * 10)[1], 3)

    def test_voruebergehender_fehler_wird_spaeter_wiederholt(self):
        for antwort in (requests.ConnectTimeout("x"), (429, ""), (503, "")):
            with self.subTest(antwort=antwort):
                j = stelle()
                ergaenze(j, antwort)
                self.assertNotIn("_salChecked", j)
                ergaenze(j, (200, MIT_GEHALT))
                self.assertIn("3.100", j["sal"])

    def test_gelesene_seite_ohne_gehalt_und_feste_ablehnung_gelten_als_geprueft(self):
        for antwort in ((200, "<p>Ohne Angabe</p>"), (403, ""), (404, "")):
            with self.subTest(antwort=antwort):
                j = stelle()
                ergaenze(j, antwort)
                self.assertIn("_salChecked", j)
                self.assertFalse(ergaenze(j, (200, MIT_GEHALT)))

    def test_alte_markierung_wird_einmal_neu_geprueft(self):  # bis 25.12.2026 auch nach Fehlern gesetzt
        j = stelle(_salChecked="2026-12-24")
        ergaenze(j, (200, MIT_GEHALT))
        self.assertIn("3.100", j["sal"])


    def test_bekanntes_gehalt_wird_nach_vierzehn_tagen_erneuert(self):
        for geprueft, erwartet in (("2027-01-02", "€ 3.000,00 /Mo."), ("2027-01-01", "€ 3.100,00 /Mo.")):
            with self.subTest(geprueft=geprueft):
                j = stelle(sal="€ 3.000,00 /Mo.", _salChecked=geprueft)
                ergaenze(j, (200, MIT_GEHALT))
                self.assertEqual(j["sal"], erwartet)

    def test_seite_ohne_betrag_loescht_das_gehalt_nicht(self):
        j = stelle(sal="€ 3.000,00 /Mo.")
        ergaenze(j, (200, "<p>Ohne Angabe</p>"))
        self.assertEqual(j["sal"], "€ 3.000,00 /Mo.")

    def test_gehalt_nur_in_den_strukturierten_daten(self):  # ÖSW
        for text in ("<p>Einstiegsgehalt: brutto € 3.456,30 bis € 4.304,30</p>", "&lt;p&gt;Einstiegsgehalt: brutto € 3.456,30 bis € 4.304,30&lt;/p&gt;"):
            with self.subTest(text):
                j = stelle(tr="AMS")
                daten = json.dumps({"@type": "JobPosting", "description": text})
                ergaenze(j, (200, f'<script type="application/ld+json">{daten}</script><p>Alle Jobs</p>'))
                self.assertEqual(j["sal"], "€ 3.456,30–4.304,30")

    def test_ausgeblendete_stelle_wird_nicht_gelesen(self):
        self.assertFalse(ergaenze(stelle(os="aus"), (200, MIT_GEHALT)))

    def test_oenb_inserat_statt_der_liste(self):
        self.assertEqual(salary._detail_url_for({"id": "77", "tr": "OeNB", "l": "https://example.org/liste"}), "https://karriere.oenb.at/Job/77")

    def test_beschaedigtes_pdf_ergibt_keinen_text(self):
        self.assertEqual(salary._pdf_text(b"%PDF-1.4 kaputt"), "")

    def test_jeder_lesefehler_im_pdf_betrifft_nur_diese_stelle(self):
        """pypdf wirft bei defekten Dateien auch Fehler, die nicht von PyPdfError erben."""
        for fehler in (AttributeError, KeyError, ValueError, RecursionError):
            with self.subTest(fehler.__name__), mock.patch.object(salary, "PdfReader", side_effect=fehler("defekt")):
                pdf, andere = stelle(id="pdf-1", l="https://pdf.example/inserat.pdf"), stelle(id="brz-2", l="https://andere.example/2")
                antwort = mock.Mock(status_code=200, headers={}, content=b"%PDF", text=MIT_GEHALT)
                with mock.patch.object(salary, "_hole_seite", return_value=antwort):
                    salary.enrich_detail_salaries([pdf, andere], {}, mock.Mock(erlaubt=lambda url: True))
                self.assertFalse(pdf.get("sal"))
                self.assertTrue(andere.get("sal"))


class Osze(unittest.TestCase):
    def test_betrag_vor_und_hinter_der_waehrung(self):
        for text, erwartet in {
            "Monthly remuneration is around EUR 7,800, depending on post adjustment": {"osce_eur": 7800, "ungefaehr": True},
            "Monthly remuneration, subject to social security deductions, is 1,062.33 EUR": {"osce_eur": 1062.33},
            "Monthly remuneration is 750,17 EUR": {"osce_eur": 750.17},
            "Monthly remuneration depends on 3 dependants": {},
            "No remuneration": {},
        }.items():
            with self.subTest(text):
                self.assertEqual(salary.osze_gehalt(text), erwartet)

    def test_ungefaehrer_betrag_bleibt_als_solcher_erkennbar(self):
        j = {"id": "osce-1", "_salMeta": {"grade": "P-3", "osce_eur": 7800, "ungefaehr": True}}
        salary.apply_scale_salaries([j], {})
        self.assertTrue(j["sal"].startswith("rund € 7.800"))


class ImBrowser(unittest.TestCase):
    """Stadt Wien und PwC: Browser mit festen Antworten (Text oder Fehler) statt echter Seiten."""

    def lies(self, jobs, antwort):
        self.gelesen = []

        def page(url, wait_ms):
            self.gelesen.append(url)
            if isinstance(antwort, Exception):
                raise antwort
            return SimpleNamespace(wait_for_function=lambda *a, **k: None, inner_text=lambda sel: antwort, close=lambda: None)

        with mock.patch.object(salary, "today", return_value="2027-01-15"):
            return salary._lies_im_browser(jobs, SimpleNamespace(page=page))

    def wien(self, nr=59336, **extra):
        return {"id": str(nr), "tr": "Wien · Gesundheitsverbund", "t": "Lehre", "l": "", **extra}

    def test_wien_und_pwc_bekommen_das_gehalt(self):
        jobs = [self.wien(), {"id": "pwc-1WD", "tr": "Big 4", "l": "https://example.org/pwc"}, stelle()]
        self.lies(jobs, "Aufgaben " * 200 + "Das Mindestgehalt beträgt € 3.119,00 brutto pro Monat")
        self.assertEqual([j.get("sal") for j in jobs], ["€ 3.119,00 /Mo.", "€ 3.119,00 /Mo.", None])
        self.assertEqual(self.gelesen, ["https://jobs.wien.gv.at/stellenangebote/details.html?jobId=59336", "https://example.org/pwc"])

    def test_leere_seite_gilt_nicht_als_geprueft(self):
        j = self.wien()
        self.assertIn("nicht gelesen", self.lies([j], "Bitte warten"))
        self.assertNotIn("_salChecked", j)

    def test_ausfall_bricht_nach_drei_fehlern_ab(self):
        self.lies([self.wien(n) for n in range(10)], RuntimeError("Timeout"))
        self.assertEqual(len(self.gelesen), salary.MAX_AUSFAELLE_JE_HOST)

    def test_obergrenze_je_lauf_und_stellen_ohne_gehalt_zuerst(self):
        jobs = [self.wien(n, sal="€ 1") for n in range(40)] + [self.wien(99)]
        self.lies(jobs, "Aufgaben " * 200)
        self.assertEqual(len(self.gelesen), salary.MAX_BROWSER_JE_LAUF)
        self.assertTrue(self.gelesen[0].endswith("=99"))


class Praktikum(unittest.TestCase):
    def test_unbezahlt_gilt_nur_fuer_das_un_sekretariat(self):
        un = {"id": "un-1", "tr": "Internationale Org.", "t": "Internship - Operations", "d": "UNODC"}
        iaea = dict(un, id="iaea-1", sal="unbezahlt · UN-Praktikum (I-1)", salInfo="UN-Sekretariat: …")
        salary.apply_scale_salaries([un, iaea], {})
        self.assertIn("unbezahlt", un["sal"])
        self.assertFalse({"sal", "salInfo"} & set(iaea))


if __name__ == "__main__":
    unittest.main()
