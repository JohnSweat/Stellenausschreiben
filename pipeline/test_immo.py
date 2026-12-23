# >>> AGY [2026-12-18] Unit-Tests für pipeline/fetch/immo.py (Functional Core + Fail-Fast Shell)
from __future__ import annotations

import pathlib
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fetch import immo
from fetch.common import SourceError


class ImmoCoreTests(unittest.TestCase):
    def test_extract_at_salary_range_and_single_and_ignores_punctuation(self):
        self.assertEqual(
            immo.extract_at_salary("Jahresbruttogehalt zwischen EUR 33.600 und 53.200 auf Vollzeitbasis"),
            "€ 33.600–53.200/Jahr",
        )
        self.assertEqual(
            immo.extract_at_salary("Gehalt liegt zwischen EUR 908 bis 1.299,- pro Monat."),
            "€ 908–1.299/Monat",
        )
        self.assertEqual(
            immo.extract_at_salary("Faires Gehalt: Zwischen EUR 2.200,00 und EUR 2.800,00 monatlich"),
            "€ 2.200–2.800/Monat",
        )
        self.assertEqual(immo.extract_at_salary("Alle Angaben in . EUR ohne Betrag."), "")
        self.assertEqual(immo.extract_at_salary("Bonus € 50 für Bewerbung"), "")

    def test_parse_imv_list_deduplicates(self):
        html = (
            '<a href="/de/Job/102425/HR-Assistenz">HR</a>'
            '<a href="/de/Job/102425/HR-Assistenz">HR dup</a>'
            '<a href="/de/Job/87741/Buchhalterin">Buchhaltung</a>'
        )
        pairs = immo.parse_imv_list(html)
        self.assertEqual(len(pairs), 2)
        self.assertEqual(pairs[0], ("102425", "https://imv.bewerberportal.at/de/Job/102425/HR-Assistenz"))

    def test_parse_imv_detail_handles_malformed_jsonld_and_ignores_identifier_value(self):
        # eRecruiter liefert unescaped Newlines, identifier.value und teils leere baseSalary-Felder
        html = '''<html><body><h1>Fallback</h1><script type="application/ld+json">{
            "title": "Immobilienverwalter:in (m/w/d)",
            "description": "<p>Zeile 1\nZeile 2</p>",
            "identifier": {"@type": "PropertyValue", "name": "eRecruiter", "value": "87741"},
            "datePosted": "2026-12-15",
            "addressLocality": "Wien",
            "postalCode": "1040",
            "baseSalary": {"value": {"minValue": 2800, "maxValue": 3200, "unitText": "MONTH"}},
            "employmentType": "FULL_TIME"
        }</script></body></html>'''
        row = immo.parse_imv_detail("102425", "https://imv.bewerberportal.at/de/Job/102425/x", html)
        self.assertEqual(row["id"], "imv-102425")
        self.assertEqual(row["o"], "Wien")
        self.assertEqual(row["a"], "Vollzeit")
        self.assertEqual(row["pd"], "2026-12-15")
        self.assertEqual(row["sal"], "€ 2.800–3.200/Monat")
        self.assertIn("Große HV", row["d"])

        html_empty_sal = '''<html><body><h1>Buchhalter:in</h1><p>Gehalt ab EUR 2.600,00 pro Monat.</p><script type="application/ld+json">{
            "title": "Buchhalter:in (w/m/x)",
            "identifier": {"@type": "PropertyValue", "name": "eRecruiter", "value": "87741"},
            "datePosted": "2026-11-16",
            "addressLocality": "Wien",
            "baseSalary": {"value": {"minValue": , "maxValue": , "unitText": "MONTH"}},
            "employmentType": "FULL_TIME"
        }</script></body></html>'''
        row2 = immo.parse_imv_detail("87741", "https://imv.bewerberportal.at/de/Job/87741/x", html_empty_sal)
        self.assertEqual(row2["sal"], "ab € 2.600/Monat")

    def test_parse_rustler_list_and_detail_filters_initiativ(self):
        list_html = '''
        <div class="job-card"><div><a href="https://rustler.eu/jobs/immobilienverwalter-wien/">Immobilienverwalter (m/w/d)</a></div><span>Wien</span><span>Vollzeit</span></div>
        <div class="job-card"><div><a href="https://rustler.eu/jobs/initiativbewerbung/">Initiativbewerbung</a></div><span>Wien</span><span>Vollzeit</span></div>
        '''
        items = immo.parse_rustler_list(list_html)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["o"], "Wien")
        self.assertEqual(items[0]["a"], "Vollzeit")

        det_html = '<html><script>{"datePublished":"2026-12-10T08:00:00+00:00"}</script><body>Gehalt ab EUR 3.100,00 brutto/Monat</body></html>'
        row = immo.parse_rustler_detail(items[0], det_html)
        self.assertEqual(row["id"], "rustler-immobilienverwalter-wien")
        self.assertEqual(row["pd"], "2026-12-10")
        self.assertEqual(row["sal"], "ab € 3.100/Monat")

    def test_parse_bwsg_list_and_detail_splits_heading(self):
        urls = immo.parse_bwsg_list(
            '<a href="https://www.bwsg.at/job/objektverwalter/">X</a>'
            '<a href="https://www.bwsg.at/job/initiativbewerbungen/">Init</a>'
        )
        self.assertEqual(urls, ("https://www.bwsg.at/job/objektverwalter/",))

        det = (
            '<html><body><h1>Mitarbeiter:in Wohnungsübergaben (m/w/d) 20 Wochenstunden | Standort Salzburg</h1>'
            '<p>Das Jahresbruttogehalt liegt zwischen EUR 33.600 bis 53.200 auf Vollzeitbasis.</p></body></html>'
        )
        row = immo.parse_bwsg_detail(urls[0], det)
        self.assertEqual(row["t"], "Mitarbeiter:in Wohnungsübergaben (m/w/d)")
        self.assertEqual(row["o"], "Salzburg")
        self.assertEqual(row["a"], "Teilzeit · 20 Std.")
        self.assertEqual(row["sal"], "€ 33.600–53.200/Jahr")
        self.assertIn("GBV", row["d"])

    def test_parse_heimat_oe_list_extracts_location_from_path(self):
        html = (
            '<a href="/Jobs-Karriere/Salzburg/2026/122026-Stelleninserat-Objektbuchhaltung.pdf">'
            'Mitarbeiter Objektbuchhaltung (m/w/d) - Vollzeit</a>'
        )
        rows = immo.parse_heimat_oe_list(html)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["o"], "Salzburg")
        self.assertEqual(rows[0]["a"], "Vollzeit")
        self.assertEqual(rows[0]["t"], "Mitarbeiter Objektbuchhaltung (m/w/d)")

    def test_parse_caimmo_list_parses_onlyfy_tokens(self):
        html = (
            '<a href="/de/job/94f3pgv23273nesdzbqdvmgpd6wu2ya">'
            '<span>Junior Valuation Manager (all genders)</span><span>ab sofort</span><span>VZ</span>'
            '<span>Frankfurt am Main</span><span>Vollzeit</span><span>Details</span></a>'
        )
        rows = immo.parse_caimmo_list(html)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["t"], "Junior Valuation Manager (all genders)")
        self.assertEqual(rows[0]["o"], "Frankfurt am Main")
        self.assertEqual(rows[0]["a"], "Vollzeit")
        self.assertIn("Immobilien-Konzern", rows[0]["d"])

    def test_only_austria_drops_foreign_locations(self):
        rows = ({"o": "Wien"}, {"o": "Frankfurt am Main"}, {"o": "Graz"}, {"o": "Praha"}, {"o": ""})
        self.assertEqual(immo.only_austria(rows), ({"o": "Wien"}, {"o": "Graz"}))
        self.assertTrue(immo.is_at_ort("1030 Wien, Österreich"))
        self.assertFalse(immo.is_at_ort("Berlin"))

    def test_shell_fails_fast_on_unexpected_empty_page(self):
        fake_ctx = SimpleNamespace(http=SimpleNamespace(get=lambda url: SimpleNamespace(text="<html><body>Wartung</body></html>")))
        with self.assertRaises(SourceError):
            immo.caimmo(fake_ctx)
        empty_ctx = SimpleNamespace(http=SimpleNamespace(get=lambda url: SimpleNamespace(text="<html><body>Derzeit keine offenen Stellen.</body></html>")))
        self.assertEqual(immo.caimmo(empty_ctx), [])


if __name__ == "__main__":
    unittest.main()
# <<< AGY
