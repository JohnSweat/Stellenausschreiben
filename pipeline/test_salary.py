"""Tests: Gehalt nur mit Beleg, und fehlgeschlagene Abrufe gelten nicht als geprüft (fetch/salary.py)."""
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


def ergaenze(j, antwort):
    """Detail-Gehälter mit einer festen Antwort (Status, HTML) oder einem Fehler ergänzen."""
    if isinstance(antwort, tuple):
        antwort = SimpleNamespace(status_code=antwort[0], text=antwort[1])
        ersatz = mock.patch.object(salary.requests, "get", return_value=antwort)
    else:
        ersatz = mock.patch.object(salary.requests, "get", side_effect=antwort)
    with ersatz as get:
        salary.enrich_detail_salaries([j], {}, SimpleNamespace(erlaubt=lambda url: True))
    return get.called


class DetailGehalt(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(salary, "today", return_value="2027-01-15")
        p.start()
        self.addCleanup(p.stop)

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


class Praktikum(unittest.TestCase):
    def test_unbezahlt_gilt_nur_fuer_das_un_sekretariat(self):
        un = {"id": "un-1", "tr": "Internationale Org.", "t": "Internship - Operations", "d": "UNODC"}
        iaea = dict(un, id="iaea-1", sal="unbezahlt · UN-Praktikum (I-1)", salInfo="UN-Sekretariat: …")
        salary.apply_scale_salaries([un, iaea], {})
        self.assertIn("unbezahlt", un["sal"])
        self.assertFalse({"sal", "salInfo"} & set(iaea))


if __name__ == "__main__":
    unittest.main()
