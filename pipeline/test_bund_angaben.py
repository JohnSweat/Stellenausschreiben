"""Tests für Gehalt und Befristung der Bund-Stellen (tool.py): keine doppelte Einstufung, kein leerer Strich."""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from tool import ohne_doppelte_einstufung, ohne_leere_angabe


class BundAngabenTest(unittest.TestCase):
    def test_genannte_einstufung_steht_nur_einmal(self) -> None:
        faelle = {  # Werte aus echten Inseraten
            "RIVIT 5 € 4.503,53 brutto · RIVIT 5": "RIVIT 5 € 4.503,53 brutto",
            "RIVIT-Gruppe 6 mindestens € 4.002,88 brutto · RIVIT 6": "RIVIT-Gruppe 6 mindestens € 4.002,88 brutto",
            "€ 3.635,20 (v1) · v1": "€ 3.635,20 (v1)",
            "€ 4.653,70 (A1/6) bzw. € 5.633,20 (v1/4) · A1/6 bzw v1/4": "€ 4.653,70 (A1/6) bzw. € 5.633,20 (v1/4)",
        }
        for vorher, nachher in faelle.items():
            with self.subTest(vorher):
                self.assertEqual(ohne_doppelte_einstufung(vorher), nachher)

    def test_neue_angabe_bleibt(self) -> None:
        for sal in ("€ 6.004,70 · RIVIT 3", "€ 5.004,17 brutto · RIVIT 4", "Bei Vollbeschäftigung: v3: EUR 2.560,60 · v3/3",
                    "€ 1.258,40 (v4/2) · v4", "€ 2.355,40 (A4) · A4 bzw v4/2", "€ 2.653,70", ""):
            with self.subTest(sal):
                self.assertEqual(ohne_doppelte_einstufung(sal), sal)

    def test_strich_ist_keine_befristung(self) -> None:
        self.assertEqual(ohne_leere_angabe("befristet oder unbefristet · -"), "befristet oder unbefristet")
        self.assertEqual(ohne_leere_angabe("befristet: -"), "befristet")
        self.assertEqual(ohne_leere_angabe("-"), "")
        for dauer in ("unbefristet", "befristet bis 31.12.2027", "befristet oder unbefristet · Möglichkeit der unbefristeten Übernahme", ""):
            self.assertEqual(ohne_leere_angabe(dauer), dauer)

    def test_finalize_berichtigt_bekannte_stellen(self) -> None:
        with tempfile.TemporaryDirectory() as ordner:
            ziel = pathlib.Path(ordner)
            job = dict(id="x", t="IT-Analyst/in", d="BM", g="BM", tr="Bund", c="Technik & IT", o="Wien", f="", a="Vollzeit", m="", b="", s="",
                       bef=False, p=0, fs="2026-12-15", ls="2026-12-29", pd="2026-12-14", l="https://example.org/x",
                       u="befristet oder unbefristet · -", sal="RIVIT 5 € 4.503,53 brutto · RIVIT 5")
            fremd = {**job, "id": "y", "tr": "EU", "u": "", "sal": "€ 4.982 /Mo. netto · Band E"}
            (ziel / "jobs.json").write_text(json.dumps([job, fremd]), encoding="utf-8")
            (ziel / "index.html").write_text("Stand 1. Jänner 2026", encoding="utf-8")
            (ziel / "h.json").write_text("[]", encoding="utf-8")
            env = dict(os.environ, JOBS=str(ziel / "jobs.json"), INDEX=str(ziel / "index.html"), HISTORY=str(ziel / "h.json"),
                       EXCLUDED=str(ziel / "e.json"))
            r = subprocess.run([sys.executable, str(HERE / "tool.py"), "finalize", "2026-12-29"], env=env, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            bund, eu = json.loads((ziel / "jobs.json").read_text(encoding="utf-8"))
            self.assertEqual((bund["sal"], bund["u"]), ("RIVIT 5 € 4.503,53 brutto", "befristet oder unbefristet"))
            self.assertEqual(eu["sal"], fremd["sal"])


if __name__ == "__main__":
    unittest.main()
