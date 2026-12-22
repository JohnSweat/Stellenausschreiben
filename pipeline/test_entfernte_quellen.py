"""CTBTO und EPO: Entscheidung des Nutzers vom 22.12.2026, nicht abrufen und bisherige Stellen entfernen."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fetch import registry  # noqa: E402
from fetch.base import RecordGroup  # noqa: E402


class CtbtoEpo(unittest.TestCase):
    def test_kein_abruf_und_alte_stellen_weg_andere_bleiben(self):
        intorg = next(s for s in registry.SOURCES if s.name == "int-org")
        teile = [p for p in intorg.parts if p.name in ("CTBTO", "EPO", "OPEC Sekretariat")]  # OPEC: gesperrt, Stellen bleiben
        self.assertEqual(len(teile), 3)
        jobs = [{"id": i, "tr": "Internationale Org.", "t": i, "l": i} for i in ("ctbto-1", "epo-2", "opec-3")]
        geschrieben = {}
        ctx = mock.Mock(env={"RUNDATE": "2026-12-23"}, teile={})
        ctx.jobs.return_value = jobs
        ctx.tool.return_value = ""
        ctx.write.side_effect = lambda name, text: geschrieben.setdefault("text", text)
        RecordGroup("int-org", intorg.src, teile).run(ctx)
        self.assertEqual([json.loads(z)["id"] for z in geschrieben["text"].splitlines()], ["opec-3"])
        self.assertEqual((ctx.http.mock_calls, ctx.browser.mock_calls), ([], []))


if __name__ == "__main__":
    unittest.main()
