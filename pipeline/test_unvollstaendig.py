"""Tests: Ein mangelhafter Datensatz überspringt nur seine Quelle; der Probelauf überschreibt den Tagesbericht nicht."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

PIPELINE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(PIPELINE))

import run  # noqa: E402
from fetch import base  # noqa: E402
from fetch.common import SourceError  # noqa: E402


def stelle(jid, **felder):
    return {"id": jid, "tr": "G", "t": f"Titel {jid}", "c": "Sonstiges", "d": "D", "o": "Wien", "l": f"https://x/{jid}", **felder}


class Datensaetze(unittest.TestCase):
    def test_nur_die_teilquelle_mit_mangel_wird_uebersprungen(self):
        for mangel in ("id", "t", "c"):
            ctx = mock.Mock(teile={}, env={"RUNDATE": "2026-12-22"}, browser=mock.Mock(gesperrt=[]))
            ctx.jobs.return_value = [stelle("k-1")]
            ctx.tool.return_value = ""
            gruppe = base.RecordGroup("g", "manual:G", [base.Part("Gut", ("r-",), lambda c: [stelle("r-1")]),
                                                        base.Part("Mangel", ("k-",), lambda c: [stelle("k-2", **{mangel: ""})])])
            with mock.patch.object(base.time, "sleep"), self.assertRaisesRegex(SourceError, "ohne Kennung, Titel oder Kategorie"):
                gruppe.run(ctx)
            self.assertEqual(ctx.teile["g/Gut"]["fehler"], "")
            gespeichert = [json.loads(z)["id"] for z in ctx.write.call_args.args[1].splitlines()]
            self.assertEqual(sorted(gespeichert), ["k-1", "r-1"])

    def test_tool_speichert_keine_mangelhaften_datensaetze(self):
        for neu in ([stelle("m-1", c="")], [stelle("m-1", t="")], [stelle("m-1"), stelle("m-1", l="https://x/2")]):
            with self.subTest(neu), tempfile.TemporaryDirectory() as td:
                d = pathlib.Path(td)
                vorher = json.dumps([stelle("alt")])
                for name, text in (("jobs.json", vorher), ("h.json", "[]"), ("e.json", "{}"), ("neu.jsonl", "\n".join(map(json.dumps, neu)))):
                    (d / name).write_text(text, encoding="utf-8")
                env = dict(os.environ, JOBS=str(d / "jobs.json"), HISTORY=str(d / "h.json"), EXCLUDED=str(d / "e.json"), RUNDATE="2026-12-22")
                r = subprocess.run([sys.executable, str(PIPELINE / "tool.py"), "replace", "manual:G", str(d / "neu.jsonl")], env=env, capture_output=True, text=True)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("nicht gespeichert", r.stderr)
                self.assertEqual((d / "jobs.json").read_text(encoding="utf-8"), vorher)


class Bericht(unittest.TestCase):
    def test_probelauf_laesst_den_tagesbericht_stehen(self):
        with tempfile.TemporaryDirectory() as td, mock.patch.object(run, "ROOT", pathlib.Path(td)):
            (pathlib.Path(td) / "pipeline").mkdir()
            run.write_report([], True, "", dry=False)
            tagesbericht = (pathlib.Path(td) / run.BERICHT).read_text(encoding="utf-8")
            run.write_report([], True, "", dry=True)
            self.assertEqual((pathlib.Path(td) / run.BERICHT).read_text(encoding="utf-8"), tagesbericht)
            self.assertIn("Probelauf", (pathlib.Path(td) / run.PROBE_BERICHT).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
