import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import melden


def bericht(**q):
    z = "\n".join(f"| {n} | {'ok' if ok else 'übersprungen'} | 1 | x |" for n, ok in q.items())
    return f"# Tageslauf\n\n## Quellen\n\n| Quelle | Status | Sekunden | Ergebnis |\n|---|---|---:|---|\n{z}\n\n## Details\n| orf | übersprungen |\n"


class Entscheide(unittest.TestCase):
    def test_status_liest_nur_quellen_tabelle(self):
        self.assertEqual(melden.status(bericht(eu=True, orf=True)), {"eu": True, "orf": True})

    def test_einzelner_ausfall_meldet_nicht(self):
        self.assertEqual(melden.entscheide({"eu": True}, {"eu": False}, set()), (set(), set(), False))

    def test_zweiter_ausfall_meldet_einmal(self):
        self.assertEqual(melden.entscheide({"eu": False}, {"eu": False}, set()), ({"eu"}, {"eu"}, False))
        self.assertEqual(melden.entscheide({"eu": False}, {"eu": False}, {"eu"}), ({"eu"}, set(), False))

    def test_alles_ok_schliesst(self):
        self.assertEqual(melden.entscheide({"eu": False}, {"eu": True}, {"eu"}), (set(), set(), True))

    def test_teillauf_schliesst_nie_und_behaelt_andere(self):
        self.assertEqual(melden.entscheide({}, {"orf": True}, {"eu"}, True), ({"eu"}, set(), False))


class Ablauf(unittest.TestCase):
    def lauf(self, alt, neu, issues):
        with tempfile.TemporaryDirectory() as d:
            a, n = pathlib.Path(d, "a"), pathlib.Path(d, "n")
            a.write_text(alt, encoding="utf-8"); n.write_text(neu, encoding="utf-8")
            rufe = []

            def gh(*args, eingabe=None):
                rufe.append((args, eingabe))
                return json.dumps(issues)
            with mock.patch.object(melden, "gh", gh), mock.patch.dict(os.environ, GITHUB_REPOSITORY="o/r", LAUF_URL="u"):
                melden.main([str(a), str(n)])
        return rufe[1:]

    def test_neues_issue(self):
        r = self.lauf(bericht(eu=False), bericht(eu=False), [])
        self.assertEqual(len(r), 1)
        self.assertIn("<!-- gemeldet: eu -->", json.loads(r[0][1])["body"])

    def test_einzelner_ausfall_ohne_issue_schweigt(self):
        self.assertEqual(self.lauf(bericht(eu=True), bericht(eu=False), []), [])

    def test_altes_issue_ohne_marke_wird_geschlossen(self):
        r = self.lauf(bericht(eu=True), bericht(eu=True), [{"number": 6, "title": melden.TITEL, "body": "alt"}])
        self.assertIn("state=closed", r[-1][0])

    def test_bekannter_ausfall_kein_kommentar(self):
        r = self.lauf(bericht(eu=False), bericht(eu=False), [{"number": 6, "title": melden.TITEL, "body": "<!-- gemeldet: eu -->"}])
        self.assertEqual(len(r), 1)
        self.assertIn("PATCH", r[0][0])


if __name__ == "__main__":
    unittest.main()
