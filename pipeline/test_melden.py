import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import melden
from fetch import base, firms, registry
from fetch.common import SourceError

OK, AUS = {"fehler": "", "warnung": ""}, {"fehler": "HTTP 500", "warnung": ""}


def verlauf(folge, name="a/x"):
    st = {}
    for i, c in enumerate(folge):
        st = melden.neuer_stand(st, {name: AUS if c == "F" else OK}, f"2026-12-{i + 1:02}", True)
    return st


class Stand(unittest.TestCase):
    def test_wann_offen(self):
        for folge, offen in (("F", False), ("oF", False), ("FF", True), ("FoF", True), ("FoFo", True), ("FFoo", False), ("FooooF", False)):
            self.assertEqual(bool(melden.offene(verlauf(folge))), offen, folge)

    def test_letzter_erfolg_bleibt_bei_ausfall(self):
        self.assertEqual(verlauf("ooF")["a/x"]["letzter_erfolg"], "2026-12-02")

    def test_teillauf_aendert_andere_nicht(self):
        alt = verlauf("FF")
        self.assertEqual(melden.neuer_stand(alt, {"b": OK}, "2026-12-09", False)["a/x"], alt["a/x"])

    def test_voller_lauf_vergisst_entfernte_aber_nicht_bei_gruppenausfall(self):
        alt = verlauf("FF")
        self.assertNotIn("a/x", melden.neuer_stand(alt, {"a": OK}, "2026-12-09", True))
        self.assertIn("a/x", melden.neuer_stand(alt, {"a": AUS}, "2026-12-09", True))

    def test_gruppe_zaehlt_nur_ohne_schuldige_teilquelle(self):
        r = [("wohnen", "übersprungen", "t", 1), ("eu", "übersprungen", "kaputt", 1)]
        e = melden.ergebnisse(r, {"wohnen/BIG": AUS})
        self.assertEqual((e["wohnen"]["fehler"], e["eu"]["fehler"]), ("", "kaputt"))


class Nachholen(unittest.TestCase):
    def test_nur_voruebergehende_ausfaelle_je_quelle(self):
        def e(verlauf, grund=""):
            return {"verlauf": verlauf, "grund": grund}
        stand = {"wohnen/BWSG": e("oF", "Netzfehler: ConnectTimeout"), "wohnen/GESIBA": e("o"), "asfinag/ASFINAG": e("F", "Page.goto: Timeout"),
                 "x/Y": e("F", "HTTP 403 bei https://x"), "z": e("F", "robots.txt sperrt https://z"), "gehaelter": e("F", "Netzfehler"), "lehrangaben/Lehrangaben Lidl": e("F", "Netzfehler"), "eu": e("Fo")}
        self.assertEqual(melden.nachzuholen(stand), ["asfinag", "wohnen"])

    def test_zu_viele_anfragen_werden_nachgeholt(self):
        self.assertEqual(melden.nachzuholen({"x/Y": {"verlauf": "F", "grund": "HTTP 429 bei https://x"}}), ["x"])

    def test_zweiter_abruf_ersetzt_ergebnis_des_tages(self):
        tag = "2026-12-22"
        alt = melden.neuer_stand({}, {"a/x": AUS, "a/y": OK, "b": AUS}, tag, True)
        neu = melden.neuer_stand(alt, {"a/x": OK, "a/y": AUS, "b": AUS}, tag, False, nachholen=True)
        self.assertEqual({k: v["verlauf"] for k, v in neu.items()}, {"a/x": "o", "a/y": "o", "b": "F"})
        self.assertEqual((neu["a/x"]["letzter_erfolg"], neu["a/x"]["fehler_in_folge"], neu["b"]["fehler_in_folge"]), (tag, 0, 1))
        self.assertEqual(melden.nachzuholen(neu), ["b"])


class Erfassung(unittest.TestCase):
    def test_firmen_api_fehler(self):
        ctx = mock.Mock(teile={}, http=None)
        ctx.jobs.return_value = []
        def kaputt(http, b):
            raise SourceError("HTTP 404")
        liste = [("Gut", lambda h, b: [], "g"), ("Schlecht", kaputt, "s")]
        with mock.patch.dict(firms.FIRMEN, krypto=liste):
            next(s for s in registry.SOURCES if s.name == "krypto").listing(ctx)
        self.assertEqual({k: v["fehler"] for k, v in ctx.teile.items()}, {"krypto/Gut": "", "krypto/Schlecht": "HTTP 404"})

    def test_teilquellen_und_rueckgang(self):
        def kaputt(ctx):
            raise SourceError("HTTP 403")
        alt = [{"id": f"r-{i}", "tr": "G", "t": f"Titel {i}", "c": "Sonstiges", "l": f"l{i}"} for i in range(20)]
        ctx = mock.Mock(teile={}, env={"RUNDATE": "2026-12-22"}, browser=mock.Mock(gesperrt=[]))
        ctx.jobs.return_value = alt
        ctx.tool.return_value = ""
        g = base.RecordGroup("g", "manual:G", [base.Part("R", ("r-",), lambda c: [dict(j) for j in alt[:5]]), base.Part("K", ("k-",), kaputt)])
        with self.assertRaises(SourceError):
            g.run(ctx)
        self.assertEqual(ctx.teile["g/K"]["fehler"], "HTTP 403")
        self.assertIn("vorgemerkt 15", ctx.teile["g/R"]["warnung"])


class Prune(unittest.TestCase):
    def test_geschuetzte_stellen_behalten_ls(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            jobs = [{"id": f"k-{i}", "tr": "Krypto-Firmen", "g": g, "t": "T", "l": f"https://x/{i}", "ls": "2026-12-20"} for i, g in enumerate(["Gut", "Aus"])]
            (d / "jobs.json").write_text(json.dumps(jobs)); (d / "h.json").write_text("[]"); (d / "e.json").write_text("{}")
            env = dict(os.environ, JOBS=str(d / "jobs.json"), HISTORY=str(d / "h.json"), EXCLUDED=str(d / "e.json"), RUNDATE="2026-12-22")

            def tool(*a):
                r = subprocess.run([sys.executable, str(pathlib.Path(melden.__file__).with_name("tool.py")), *map(str, a)], env=env, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                return r.stdout + r.stderr

            def write(name, text):
                (d / name).write_text(text, encoding="utf-8")
                return d / name
            ctx = mock.Mock(tool=tool, write=write, work=d, teile={})
            base.DiffSource("krypto", "krypto", lambda c: ("https://x/0\n", "", ["https://x/1"]), None, update=False).run(ctx)
            self.assertEqual([j["ls"] for j in json.loads((d / "jobs.json").read_text())], ["2026-12-22", "2026-12-20"])


class NeueStelleNichtLesbar(unittest.TestCase):
    LISTE = "#total\t3\n#excluded\t0\nalt\t01.03.2027\ngut\t02.03.2027\nkaputt\t03.03.2027\n"
    FEHLER = json.dumps({"k": "kaputt", "fehler": "HTTP 503 bei https://x/jobs/kaputt"})

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = pathlib.Path(tmp.name)
        (self.d / "jobs.json").write_text(json.dumps([self.stelle_alt()])); (self.d / "h.json").write_text("[]"); (self.d / "e.json").write_text("{}")

    @staticmethod
    def stelle_alt():
        return {"id": "eu-alt", "tr": "EU", "t": "Alt", "c": "Verwaltung", "g": "EU", "f": "01.03.2027", "ls": "2026-12-28", "fs": "2026-12-20",
                "l": "https://eu-careers.europa.eu/jobs/alt"}

    @staticmethod
    def zeile(slug):
        return json.dumps(["Policy Officer " + slug, "FRA", "02.03.2027", "Vienna (Austria)", "", "", "AD 5", "", "", slug, "", ""])

    def lauf(self, details):
        env = dict(os.environ, JOBS=str(self.d / "jobs.json"), HISTORY=str(self.d / "h.json"), EXCLUDED=str(self.d / "e.json"), RUNDATE="2026-12-29")
        gefragt = []

        def tool(*a):
            r = subprocess.run([sys.executable, str(pathlib.Path(melden.__file__).with_name("tool.py")), *map(str, a)], env=env, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stdout + r.stderr

        def write(name, text):
            (self.d / name).write_text(text, encoding="utf-8")
            return self.d / name

        def hole(_, neu):
            gefragt.extend(neu)
            return "\n".join(details[k] for k in neu)
        ctx = mock.Mock(tool=tool, write=write, work=self.d, teile={})
        text = base.DiffSource("eu", "eu", lambda c: (self.LISTE, "", []), hole).run(ctx)
        titel = sorted(j["t"] for j in json.loads((self.d / "jobs.json").read_text()))
        return text, titel, gefragt, melden.ergebnisse([("eu", "ok", text, 1)], ctx.teile)["eu"]["fehler"]

    def test_nur_die_fehlerhafte_stelle_fehlt_und_kommt_spaeter_nach(self):
        text, titel, _, fehler = self.lauf({"gut": self.zeile("gut"), "kaputt": self.FEHLER})
        self.assertEqual(titel, ["Alt", "Policy Officer gut"])
        self.assertIn("1 von 2 neuen Stellen ausgelassen, Detailseite nicht lesbar: HTTP 503 bei https://x/jobs/kaputt", text)
        self.assertEqual(json.loads((self.d / "e.json").read_text()), {})
        stand = melden.neuer_stand({}, {"eu": {"fehler": fehler, "warnung": ""}}, "2026-12-29", True)
        self.assertEqual(melden.nachzuholen(stand), ["eu"])

        _, titel, gefragt, fehler = self.lauf({"kaputt": self.zeile("kaputt")})
        self.assertEqual((gefragt, fehler), (["kaputt"], ""))
        self.assertEqual(titel, ["Alt", "Policy Officer gut", "Policy Officer kaputt"])

    def test_alle_seiten_fehlerhaft_uebernimmt_nichts_neues(self):
        _, titel, _, fehler = self.lauf({"gut": self.FEHLER, "kaputt": self.FEHLER})
        self.assertEqual(titel, ["Alt"])
        self.assertIn("2 von 2", fehler)

    def test_fehlende_zeile_bricht_weiter_ab(self):
        with self.assertRaisesRegex(SourceError, "Details: 1 von 2"):
            self.lauf({"gut": self.zeile("gut"), "kaputt": ""})


class Issue(unittest.TestCase):
    def lauf(self, stand, issues, *argv):
        rufe = []

        def gh(*args, eingabe=None):
            rufe.append((args, eingabe))
            return json.dumps(issues)
        with mock.patch.object(melden, "gh", gh), mock.patch.object(melden, "lesen", lambda p: {"quellen": stand}), \
                mock.patch.dict(os.environ, GITHUB_REPOSITORY="o/r", LAUF_URL="u"):
            melden.main(list(argv))
        return rufe[1:]

    def issue(self, body):
        return [{"number": 6, "title": melden.TITEL, "body": body}]

    def test_erster_ausfall_schweigt_zweiter_oeffnet(self):
        self.assertEqual(self.lauf(verlauf("F"), []), [])
        r = self.lauf(verlauf("FF"), [])
        self.assertIn("<!-- gemeldet: a/x -->", json.loads(r[0][1])["body"])

    def test_bekannt_schweigt_weitere_quelle_meldet(self):
        body = "<!-- gemeldet: a/x -->"
        self.assertEqual(len(self.lauf(verlauf("FF"), self.issue(body))), 1)
        r = self.lauf({**verlauf("FF"), **verlauf("FF", "a/y")}, self.issue(body))
        self.assertIn("a/y", r[1][0][-1])
        self.assertNotIn("a/x", r[1][0][-1])

    def test_schliessen_nur_bei_vollem_lauf_ohne_ausfall(self):
        self.assertIn("state=closed", self.lauf(verlauf("o"), self.issue("alt"))[-1][0])
        self.assertNotIn("state=closed", self.lauf(verlauf("o"), self.issue("alt"), "--teillauf")[-1][0])
        self.assertNotIn("state=closed", self.lauf(verlauf("oF"), self.issue("alt"))[-1][0])


class Datei(unittest.TestCase):
    def test_fortschreiben(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d, "s.json")
            melden.fortschreiben(p, {"a": AUS}, "2026-12-22", True, "z1")
            melden.fortschreiben(p, {"a": AUS}, "2026-12-23", False, "z2")
            s = melden.lesen(p)
            self.assertEqual(s["lauf"], "z1")
            self.assertEqual({k: s["quellen"]["a"][k] for k in ("letzter_erfolg", "fehler_in_folge", "fehler_seit")},
                             {"letzter_erfolg": "", "fehler_in_folge": 2, "fehler_seit": "2026-12-22"})


if __name__ == "__main__":
    unittest.main()
