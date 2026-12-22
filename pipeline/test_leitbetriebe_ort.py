"""Arbeitsort bei Flughafen Wien und EVN: Stellen mit Arbeitsort Wien müssen sichtbar sein, nichts wird geraten."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bs4 import BeautifulSoup  # noqa: E402

from fetch import at_leitbetriebe, registry  # noqa: E402
from fetch.base import merge  # noqa: E402
from fetch.common import SourceError  # noqa: E402
from fetch.ortsregel import ort_status  # noqa: E402

LISTE = ('<p>1 gefundene Jobs</p><div class="bg-odd"><h3>Sales Manager</h3><span class="firma">FWAG</span>'
         '<a href="main.jart?job_id=8a9083">Details</a></div>')


def vie_stelle(detail):
    def soup(url):
        if url.endswith("/jobboerse"):
            return BeautifulSoup(LISTE, "html.parser")
        if detail is None:
            raise SourceError("Detailseite nicht lesbar")
        return BeautifulSoup(detail, "html.parser")
    return at_leitbetriebe.vie(SimpleNamespace(http=SimpleNamespace(soup=soup)))[0]


def evn_stelle(location):
    arr = [{"id": "1", "name": "Business Analyst*in", "location": location, "url": "https://evn.bewerberportal.at/job/1"}]
    return at_leitbetriebe.evn(SimpleNamespace(http=SimpleNamespace(json=lambda url: arr)))[0]


class FlughafenWien(unittest.TestCase):
    def test_arbeitsort_wien_ist_sichtbar(self):
        for detail in ("<p>Dienstort: 1010 Wien</p><p>Vollzeit</p>", "<b>Arbeitsort:</b><span>Wien, Innere Stadt</span>"):
            with self.subTest(detail=detail):
                self.assertEqual(ort_status(vie_stelle(detail))[0], "wien")

    def test_ort_endet_an_der_zeile(self):
        self.assertEqual(vie_stelle("<p>Dienstort: 1010 Wien</p><p>Vollzeit</p>")["o"], "1010 Wien")

    def test_ohne_ortsfeld_gilt_der_flughafen(self):
        r = vie_stelle("<p>Du bewirbst Dich bei dieser Firma am Flughafen Wien:</p>")
        self.assertEqual(ort_status(r)[0], "aus")

    def test_nicht_lesbare_detailseite_ist_ort_unklar(self):
        self.assertEqual(ort_status(vie_stelle(None))[0], "unklar")


class Evn(unittest.TestCase):
    def test_ort_der_quelle(self):
        self.assertEqual(ort_status(evn_stelle("Wien"))[0], "wien")
        self.assertEqual(ort_status(evn_stelle("Maria Enzersdorf"))[0], "aus")

    def test_fehlender_ort_wird_nicht_geraten(self):
        r = evn_stelle("")
        self.assertEqual(r["o"], "")
        self.assertEqual(ort_status(r)[0], "unklar")


class OrtWechsel(unittest.TestCase):
    def test_bekannte_stelle_uebernimmt_neuen_ort(self):
        gruppen = {g.name: g for g in registry.SOURCES if g.name in ("flughafen-wien", "evn")}
        self.assertEqual(len(gruppen), 2)
        for key, g in gruppen.items():
            with self.subTest(key):
                alt = [{"id": "x-1", "t": "A", "o": "Maria Enzersdorf"}]
                neu, _ = merge(alt, [{"id": "x-1", "t": "A", "o": "Wien"}], g.keep_fields, g.update_fields)
                self.assertEqual(neu[0]["o"], "Wien")


if __name__ == "__main__":
    unittest.main()
