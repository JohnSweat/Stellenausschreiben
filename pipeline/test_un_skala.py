"""Tests: UN-Grundgehalt aus der ICSC-Tabelle lesen und nur mit dem Wien-Zuschlag desselben Jahres verrechnen (fetch/salary.py)."""
import json
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import melden  # noqa: E402
from fetch import salary  # noqa: E402

# Auszüge aus dem Text der Originale (GetDataFile/9377 und /8956), gelesen am 1.1.2027
TEXT_2027 = """In USD – effective 1 January 2027
Level  I  II   III
               USG Gross 242 458
 Net 175 522
ASG Gross 220 436
 Net 160 988
D-2 Gross 176 659 180 639 184 620
 Net 132 095 134 722 137 349
D-1 Gross 157 448 160 944 164 447
 Net 119 416 121 723 124 035
P-5 Gross 135 634 138 440 141 249
 Net 104 444 106 408 108 374
P-4 Gross 110 849 113 554 116 263
 Net 87 094 88 988 90 884
P-3 Gross 90 421 92 729 95 038
 Net 72 220 73 974 75 729
P-2 Gross 70 054 72 116 74 178
 Net 56 741 58 308 59 875
P-1 Gross 53 787 55 539 57 291
 Net 44 378 45 710 47 041
Pay points for staff beyond the maximum salaries
    P-4 Gross 146 040 148 749
 Net 111 728 113 624
"""
TEXT_2026 = """In US dollars - effective 1 January 2026
P-3 Gross 89,257 91,537       93,817
Net 71,335 73,068       74,801
P-1 Gross 53,071 54,803       56,533
Net 43,834 45,150       46,465
"""
LINKS = ('<a href="/Home/GetDataFile/9377">January 2027</a><a href="/Home/GetDataFile/8956">January 2026</a>'
         '<a href="/Home/GetDataFile/8324">January 2025</a>')


def pa(monat):
    return {"effective": f"Effective 1 {monat}", "stations": {"Austria": {"multiplier": 43.7}}}


class Lesen(unittest.TestCase):
    def test_neues_format_mit_leerzeichen(self):
        g = salary.lies_un_grundgehaelter(TEXT_2027)
        self.assertEqual(set(g), set(salary.UN_STUFEN))
        self.assertEqual(g["P-3"], {"gross_usd": 90421, "net_usd": 72220})
        self.assertEqual(g["USG"], {"gross_usd": 242458, "net_usd": 175522})

    def test_altes_format_mit_komma(self):
        g = salary.lies_un_grundgehaelter(TEXT_2026)
        self.assertEqual(g["P-3"], {"gross_usd": 89257, "net_usd": 71335})

    def test_zusatzstufen_ersetzen_keine_fehlende_stufe(self):
        ohne_p4 = TEXT_2027.replace("P-4 Gross 110 849", "P-4 110 849")
        self.assertNotIn("P-4", salary.lies_un_grundgehaelter(ohne_p4))


class TabelleWaehlen(unittest.TestCase):
    def hole(self, jahr, text=TEXT_2027):
        antwort = SimpleNamespace(text=LINKS, content=b"", raise_for_status=lambda: None)
        sess = SimpleNamespace(get=mock.Mock(return_value=antwort))
        with mock.patch.object(salary, "PdfReader", return_value=SimpleNamespace(pages=[SimpleNamespace(extract_text=lambda: text)])):
            return salary.fetch_un_pd_base(sess, jahr)

    def test_tabelle_gehoert_zum_jahr_des_zuschlags(self):
        for jahr, datei in ((2026, "8956"), (2027, "9377"), (2028, "9377")):
            with self.subTest(jahr=jahr):
                self.assertTrue(self.hole(jahr)["url"].endswith(datei))

    def test_unvollstaendige_tabelle_und_unbekanntes_jahr_sind_fehler(self):
        with self.assertRaisesRegex(RuntimeError, "nur 2 Stufen"):
            self.hole(2026, TEXT_2026)
        with self.assertRaisesRegex(RuntimeError, "unbekannt"):
            self.hole(0)


class Verrechnen(unittest.TestCase):
    def rechne(self, pd, zuschlag):
        j = {"id": "un-1", "t": "Officer, P-3", "d": "UNODC", "sal": "€ 1", "salInfo": "alt"}
        pd = {"grades": {"P-3": {"net_usd": 71335}}, **pd}
        salary.apply_scale_salaries([j], {"fx": {"usd_per_eur": 1.0585}, "un_pd": pd, "un_pa": zuschlag})
        return j

    def test_gleiches_jahr(self):
        self.assertEqual(self.rechne({"effective": "January 2026"}, pa("December 2026"))["sal"], "€ 8.070 /Mo. netto · P-3")

    def test_alter_grundwert_mit_neuem_zuschlag_laesst_das_feld_leer(self):
        j = self.rechne({"effective": "January 2026", "zuschlag_jahr": 2026}, pa("January 2027"))
        self.assertNotIn("sal", j)
        self.assertNotIn("salInfo", j)

    def test_jahr_ohne_neue_tabelle(self):
        self.assertIn("sal", self.rechne({"effective": "January 2023", "zuschlag_jahr": 2024}, pa("March 2024")))


class AusfallMelden(unittest.TestCase):
    def test_fehler_einer_tabelle_behaelt_den_speicher_und_zaehlt_als_ausfall(self):
        kaputt = mock.Mock(side_effect=RuntimeError("nur 0 Stufen"))
        gut = {n: mock.Mock(return_value=pa("January 2027")) for n in
               ("fetch_ecb_fx", "fetch_un_post_adjustment", "fetch_un_gs_vienna", "fetch_eu_staff_regulations", "fetch_ecb_bands")}
        with tempfile.TemporaryDirectory() as d, mock.patch.multiple(salary, fetch_un_pd_base=kaputt, **gut):
            p = pathlib.Path(d) / "s.json"
            p.write_text(json.dumps({"un_pd": {"effective": "January 2026"}}), encoding="utf-8")
            skalen, fehler = salary.refresh_scales(p, SimpleNamespace(pruefe=lambda url: None))
        self.assertEqual(kaputt.call_args.args[1], 2027)
        self.assertEqual(skalen["un_pd"], {"effective": "January 2026"})
        self.assertEqual({k for k, v in fehler.items() if v}, {"un_pd"})
        self.assertEqual(set(fehler), set(salary.SKALA_NAME))

        teile = {f"gehaelter/{salary.SKALA_NAME[k]}": {"fehler": v, "warnung": ""} for k, v in fehler.items()}
        stand = {}
        for tag in ("2027-01-01", "2027-01-02"):
            stand = melden.neuer_stand(stand, melden.ergebnisse([("gehaelter", "ok", "", 1)], teile), tag, voll=True)
        self.assertEqual(melden.offene(stand), {"gehaelter/Gehaltstabelle UN (Grundgehalt)"})
        self.assertEqual(melden.nachzuholen(stand), [])


if __name__ == "__main__":
    unittest.main()
