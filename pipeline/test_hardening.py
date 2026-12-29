"""Gezielte Tests für die Härtungs-Fixes des technischen Reviews."""
import os
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import tool  # noqa: E402
from fetch import base, einstieg_quellen, ortsregel, salary, traeger  # noqa: E402
from fetch.common import Browser, GepruefteSitzung, SourceError  # noqa: E402


class TechnicalReviewHardening(unittest.TestCase):
    def test_norm_bund_deduplicates_rating_in_payment(self):
        base_row = [
            "G1", "Referent:in", "BMF", "31.12.2026", "Wien", "Vollzeit",
            "Finanz/Zoll", "sofort", "unbefristet", "", "Finanzen", "2026-12-01",
        ]
        r_dup = tool.norm_bund(base_row + ["RIVIT 3 € 6.004,70 brutto", "RIVIT 3"])
        self.assertEqual(r_dup["sal"], "RIVIT 3 € 6.004,70 brutto")

        r_ci = tool.norm_bund(base_row + ["rivit 3 € 6.004,70 brutto", "RIVIT 3"])
        self.assertEqual(r_ci["sal"], "rivit 3 € 6.004,70 brutto")

        r_diff = tool.norm_bund(base_row + ["€ 6.004,70 brutto", "RIVIT 3"])
        self.assertEqual(r_diff["sal"], "€ 6.004,70 brutto · RIVIT 3")

        r_word_boundary = tool.norm_bund(base_row + ["RIVIT 30 € 6.004,70 brutto", "RIVIT 3"])
        self.assertEqual(r_word_boundary["sal"], "RIVIT 30 € 6.004,70 brutto · RIVIT 3")

    def test_traeger_ort_comma_dedup(self):
        self.assertEqual(traeger._ort("Österreich, Österreich, Österreich"), "Österreich")
        self.assertEqual(traeger._ort("Oberösterreich, Oberösterreich, Österreich"), "Oberösterreich, Österreich")
        self.assertEqual(traeger._ort("Wien, AT, Wien"), "Wien")
        self.assertEqual(traeger._dedup_ort("Linz, Wien, Linz"), "Linz, Wien")

    def test_wstw_sets_a_instead_of_m(self):
        payload = [{
            "id": 42,
            "position": "Referent:in",
            "jobPublicationURL": "https://jobs.wienerstadtwerke.at/42",
            "jobOpening": {
                "company": {"name": "Wiener Linien"},
                "workingTimes": [{"name": "Vollzeit"}],
                "categories": [{"name": "Recht"}],
                "location": "Erdberg",
                "contractPeriod": {"name": "unbefristet"},
            },
        }]
        ctx = SimpleNamespace(http=SimpleNamespace(json=lambda url: payload))
        rec = traeger.wstw(ctx)[0]
        self.assertEqual(rec["a"], "Vollzeit")
        self.assertEqual(rec["m"], "")

    def test_waff_detail_sets_a_instead_of_m(self):
        html = "<main>kostenlose Ausbildung (18 Monate / Vollzeit)</main>"
        det = einstieg_quellen.waff_detail(html)
        self.assertEqual(det["a"], "Vollzeit")
        self.assertNotIn("m", det)

    def test_oegk_requires_env_key_and_sets_a(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            ctx = SimpleNamespace(http=SimpleNamespace(get=lambda url: None))
            with self.assertRaisesRegex(SourceError, "OEGK_UMANTIS_KEY"):
                traeger.oegk(ctx)

        xml = (
            b"<jobs><job><StellenID>123</StellenID><Jobtitel>Analyst</Jobtitel>"
            b"<ContractType>befristet</ContractType><Employment>Vollzeit</Employment>"
            b"<PlaceOfWork>Wien</PlaceOfWork><PublicationURL>https://example.org/123</PublicationURL></job></jobs>"
        )
        seen_urls = []

        def fake_get(url):
            seen_urls.append(url)
            return SimpleNamespace(content=xml)

        with mock.patch.dict(os.environ, {"OEGK_UMANTIS_KEY": "test-key-123"}, clear=True):
            ctx = SimpleNamespace(http=SimpleNamespace(get=fake_get))
            rec = traeger.oegk(ctx)[0]
        self.assertIn("Key=test-key-123", seen_urls[0])
        self.assertEqual(rec["a"], "Vollzeit")
        self.assertEqual(rec["m"], "")
        self.assertTrue(rec["bef"])

    def test_base_merge_backfills_empty_link(self):
        old = [{"id": "x-1", "t": "Analyst", "l": "", "o": "Wien"}]
        new = [{"id": "x-1", "t": "Analyst", "l": "https://example.org/x-1", "o": "Wien"}]
        merged, msg = base.merge(old, new, keep_fields=("l", "o"), update_fields=("f",))
        self.assertEqual(merged[0]["l"], "https://example.org/x-1")
        self.assertIn("geändert 1", msg)

    def test_browser_daten_der_quelle_avoids_public_suffix_collision(self):
        browser = Browser(SimpleNamespace(erlaubt=lambda u: True))
        req = lambda url, page_url, typ="xhr": SimpleNamespace(
            url=url, resource_type=typ, frame=SimpleNamespace(page=SimpleNamespace(url=page_url))
        )
        self.assertFalse(browser._daten_der_quelle(req("https://bar.gv.at/api", "https://foo.gv.at/jobs")))
        self.assertFalse(browser._daten_der_quelle(req("https://bar.europa.eu/api", "https://foo.europa.eu/jobs")))
        self.assertFalse(browser._daten_der_quelle(req("https://bar.co.uk/api", "https://foo.co.uk/jobs")))
        self.assertFalse(browser._daten_der_quelle(req("https://notexample.org/api", "https://example.org/jobs")))
        self.assertTrue(browser._daten_der_quelle(req("https://FOO.gv.at/api", "https://foo.gv.at/jobs")))
        self.assertTrue(browser._daten_der_quelle(req("https://api.example.org/data", "https://example.org/jobs")))

    def test_salary_hole_seite_uses_gepruefte_sitzung_for_robots(self):
        sess = mock.Mock(spec=GepruefteSitzung)
        sess.get.side_effect = SourceError("robots.txt sperrt https://blocked.example/target")
        with self.assertRaisesRegex(SourceError, "robots.txt sperrt"):
            salary._hole_seite("brz-1", "https://allowed.example/start", sess)
        sess.get.assert_called_once_with("https://allowed.example/start", timeout=8)

        # In _lies_host: SourceError on redirect is reported without aborting remaining host jobs
        jobs = [
            {"id": "brz-1", "tr": "BRZ", "l": "https://example.org/1"},
            {"id": "brz-2", "tr": "BRZ", "l": "https://example.org/2"},
        ]
        ok_resp = SimpleNamespace(status_code=200, text="<p>Mindestgehalt € 3.000,00</p>", headers={})
        with mock.patch.object(salary, "GepruefteSitzung") as cls:
            mock_sess = cls.return_value.__enter__.return_value
            mock_sess.get.side_effect = [SourceError("robots.txt sperrt https://blocked.example/r"), ok_resp]
            with mock.patch.object(salary.time, "sleep"):
                gelesen, fehler = salary._lies_host(jobs, SimpleNamespace(erlaubt=lambda u: True, pruefe=lambda u: None))
        self.assertEqual(len(gelesen), 1)
        self.assertEqual(gelesen[0][0], "brz-2")
        self.assertEqual(len(fehler), 1)
        self.assertIn("robots.txt sperrt", fehler[0])

    def test_ortsregel_offen_matches_verschiedene_and_verschiedende(self):
        self.assertTrue(ortsregel.OFFEN.search("verschiedene Standorte"))
        self.assertTrue(ortsregel.OFFEN.search("verschiedende Standorte"))
        self.assertFalse(ortsregel.OFFEN.search("verschiedend"))

    def test_maengel_validates_link_scheme_when_present(self):
        base_job = {"id": "1", "t": "Test", "tr": "BRZ", "c": "Verwaltung"}
        self.assertEqual(tool.maengel([base_job])[1], [])
        self.assertEqual(tool.maengel([{**base_job, "l": "https://example.org"}])[1], [])
        self.assertEqual(tool.maengel([{**base_job, "l": "javascript:alert(1)"}])[1], ["1"])


if __name__ == "__main__":
    unittest.main()
