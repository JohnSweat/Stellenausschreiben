"""Unit- & Integrationstests für Functional Core (reconcile.py) & Imperative Shell (base.py, tool.py)."""
# >>> AGY [2026-12-18] Tests für Delta-Abgleich, 2-Tage-Bestätigung, Immutability & Fail-Fast Edge Cases
from __future__ import annotations

import copy
import datetime
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

PIPELINE_DIR = pathlib.Path(__file__).resolve().parent
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

import tool
from fetch.base import _reconcile_part, merge
from fetch.reconcile import (
    DEFAULT_POLICY,
    DropPolicy,
    classify_drop,
    clear_miss_flag,
    hold_missing_job,
    parse_iso_date,
    reconcile_missing,
    validate_policy,
)


def _job(jid: str, ls: str = "2026-12-17", **extra) -> dict:
    return {
        "id": jid,
        "tr": "Wohnen & Immobilien",
        "g": "GESIBA",
        "d": "GESIBA",
        "t": f"Stelle {jid}",
        "f": "",
        "o": "Wien",
        "a": "",
        "m": "",
        "b": "Wohnen & Immobilien",
        "s": "",
        "u": "",
        "bef": False,
        "c": "Verwaltung",
        "p": 0,
        "l": f"https://example.org/{jid}",
        "fs": "2026-12-13",
        "ls": ls,
        **extra,
    }


class TestReconcileCore(unittest.TestCase):
    def test_fail_fast_invalid_dates_counts_and_policy(self):
        for bad_date in ("", "2026-13-01", "18.12.2026", "2026-12-1", None, 123):
            with self.assertRaises(ValueError):
                parse_iso_date(bad_date)  # type: ignore[arg-type]

        for bad_known, bad_live in ((-1, 0), (0, -1), (True, 1), (1, False)):
            with self.assertRaises(ValueError):
                classify_drop(bad_known, bad_live)  # type: ignore[arg-type]

        for bad_policy in (
            DropPolicy(small_source_max=-1),
            DropPolicy(small_max_drop=-1),
            DropPolicy(small_min_ratio=0.0),
            DropPolicy(min_ratio=1.5),
            DropPolicy(confirm_days=0),
        ):
            with self.assertRaises(ValueError):
                validate_policy(bad_policy)

        with self.assertRaises(ValueError):
            reconcile_missing([_job("x", _miss="kaputt")], 20, 5, "2026-12-18")

    def test_small_sources_apply_immediately_for_normal_fluctuation(self):
        # Reale Fälle aus dem Tageslauf 2026-12-18
        for known, live in ((4, 3), (5, 4), (5, 3), (7, 5), (13, 11), (1, 0), (0, 3), (5, 6)):
            dec = classify_drop(known, live)
            self.assertEqual(dec.mode, "apply", f"Erwartet apply für {known}->{live}, bekam {dec}")

    def test_suspicious_drops_require_two_day_confirmation(self):
        for known, live in ((5, 0), (14, 2), (20, 10), (325, 20)):
            dec = classify_drop(known, live)
            self.assertEqual(dec.mode, "confirm", f"Erwartet confirm für {known}->{live}, bekam {dec}")

    def test_large_source_small_drop_applies_immediately(self):
        self.assertEqual(classify_drop(325, 290).mode, "apply")
        self.assertEqual(classify_drop(100, 85).mode, "apply")
        self.assertEqual(classify_drop(100, 84).mode, "confirm")

    def test_two_day_lifecycle_same_day_retry_clock_skew_and_immutability(self):
        missing = [_job("oebb-1"), _job("oebb-2")]
        snap = copy.deepcopy(missing)

        # Tag 1: vorgemerkt, nichts gelöscht, Eingaben unverändert
        day1 = reconcile_missing(missing, known_count=20, live_count=5, today_iso="2026-12-18")
        self.assertEqual(missing, snap, "Input wurde mutiert!")
        self.assertEqual(len(day1.kept), 2)
        self.assertEqual(len(day1.removed), 0)
        self.assertTrue(all(j["_miss"] == "2026-12-18" and j["_frozen"] is True for j in day1.kept))

        # Zweiter Lauf am selben Tag: weiterhin gehalten (keine vorzeitige Löschung)
        retry = reconcile_missing(day1.kept, known_count=20, live_count=5, today_iso="2026-12-18")
        self.assertEqual(len(retry.kept), 2)
        self.assertEqual(len(retry.removed), 0)

        # Clock Skew (Datum vor _miss): sicher gehalten
        skew = reconcile_missing(day1.kept, known_count=20, live_count=5, today_iso="2026-12-17")
        self.assertEqual(len(skew.kept), 2)
        self.assertEqual(len(skew.removed), 0)

        # Tag 2: weiterhin weg -> endgültig entfernt, ohne interne Flags
        day2 = reconcile_missing(day1.kept, known_count=20, live_count=5, today_iso="2026-12-19")
        self.assertEqual(len(day2.kept), 0)
        self.assertEqual(len(day2.removed), 2)
        self.assertTrue(all("_miss" not in j and "_frozen" not in j for j in day2.removed))

    def test_clear_and_hold_are_immutable(self):
        orig = _job("a", _miss="2026-12-18", _frozen=True)
        snap = copy.deepcopy(orig)
        cleaned = clear_miss_flag(orig)
        held = hold_missing_job(orig, "2026-12-19")
        self.assertEqual(orig, snap)
        self.assertNotIn("_miss", cleaned)
        self.assertNotIn("_frozen", cleaned)
        self.assertEqual(held["_miss"], "2026-12-18")  # behält Erst-Fehldatum


class TestReconcileShell(unittest.TestCase):
    def test_record_group_reconcile_never_blocks_new_jobs(self):
        # 20 bekannte Stellen -> 5 bleiben + 1 brandneue -> 15 fehlende werden an Tag 1 gehalten,
        # die 1 neue Stelle kommt TROTZDEM sofort rein!
        mine = [_job(f"big-{i}") for i in range(20)]
        recs = [_job(f"big-{i}") for i in range(5)] + [_job("big-new")]
        recs_snap = copy.deepcopy(recs)

        out1, msg1 = _reconcile_part(mine, recs, ("t",), ("f",), "2026-12-18")
        self.assertEqual(recs, recs_snap, "merge hat Eingabe mutiert!")
        ids1 = {j["id"] for j in out1}
        self.assertIn("big-new", ids1)
        self.assertEqual(len(out1), 21)  # 5 live + 1 neu + 15 vorgemerkt
        self.assertIn("vorgemerkt 15", msg1)

        # Tag 2: dieselben 15 fehlen immer noch -> jetzt sauber entfernt
        out2, msg2 = _reconcile_part(out1, recs, ("t",), ("f",), "2026-12-19")
        self.assertEqual({j["id"] for j in out2}, {f"big-{i}" for i in range(5)} | {"big-new"})
        self.assertNotIn("vorgemerkt", msg2)

    def test_record_group_gesiba_5_to_3_updates_immediately(self):
        mine = [_job(f"gesiba-{i}") for i in range(5)]
        recs = [_job(f"gesiba-{i}") for i in range(3)]
        out, msg = _reconcile_part(mine, recs, ("t",), ("f",), "2026-12-18")
        self.assertEqual(len(out), 3)
        self.assertNotIn("vorgemerkt", msg)

    def test_merge_clears_miss_flag_when_job_returns_live(self):
        old = [_job("x-1", _miss="2026-12-18")]
        merged, _ = merge(old, [_job("x-1")], ("t",), ("f",))
        self.assertEqual(len(merged), 1)
        self.assertNotIn("_miss", merged[0])
        self.assertNotIn("_frozen", merged[0])

    def test_neue_ausschreibung_mit_gleichem_titel_ersetzt_die_alte(self):
        alt = _job("x-1", t="Referent:in", l="https://example.org/alt", o="Graz", f="01.01.2027", sal="€ 1 /Mo.", g="Gepflegte Gruppe")
        neu = _job("x-2", t="Referent:in", l="https://example.org/neu", o="Wien", g="Name laut Quelle")
        del neu["fs"], neu["ls"]
        merged, msg = merge([alt], [neu], ("t", "l", "o", "g"), ("f",))
        self.assertEqual([(j["id"], j["l"], j["o"], j["f"], j["g"]) for j in merged],
                         [("x-2", "https://example.org/neu", "Wien", "", "Gepflegte Gruppe")])
        self.assertFalse({"fs", "ls", "sal"} & set(merged[0]), "Angaben der alten Ausschreibung gelten nicht weiter")
        self.assertIn("neu 1, weggefallen 1", msg)

    def test_viele_stellen_mit_gleichem_titel_sind_keine_nachfolger(self):  # Lidl 25.12.2026: 119 „Nachfolger“ einer Stelle
        alt = _job("lidl-1", t="Lehrling", l="https://example.org/1", o="Wien", g="Gepflegte Gruppe")
        neu = [_job(f"lidl-{i}", t="Lehrling", l=f"https://example.org/{i}", o=o, g="Lidl", **filt)
               for i, o, filt in ((2, "Wien", {}), (3, "Graz", {"_neu_ausfiltern": True}), (4, "Wien", {}))]
        merged, msg = merge([alt], neu, ("t", "l", "o", "g"), ("f",))
        self.assertEqual([(j["id"], j["g"]) for j in merged], [("lidl-2", "Lidl"), ("lidl-4", "Lidl")])
        self.assertIn("neu 2, weggefallen 1, geändert 0, nicht im Filter 1", msg)

    def test_filter_gilt_auch_fuer_neu_ausschreibung(self):
        merged, msg = merge([_job("x-1", t="Lehrling", l="https://example.org/1", o="Wien")],
                            [_job("x-2", t="Lehrling", l="https://example.org/2", o="Graz", _neu_ausfiltern=True)], ("t", "l"), ("f",))
        self.assertEqual(merged, [])
        self.assertIn("nicht im Filter 1", msg)

    def test_gleiches_aktenzeichen_bleibt_dieselbe_stelle(self):  # Europol: Titel und Link von Hand gepflegt
        alt = _job("europol-efippp", t="EFIPPP Manager", d="Europol/2026/TA/AD7/786", l="https://example.org/liste")
        neu = _job("europol-1102", t="Senior Specialist", d="Europol/2026/TA/AD7/786", l="https://example.org/1102")
        merged, msg = merge([alt], [neu], ("t", "l", "d"), ("f",))
        self.assertEqual([(j["id"], j["t"]) for j in merged], [("europol-efippp", "EFIPPP Manager")])
        self.assertIn("neu 0, weggefallen 0", msg)

    def test_andere_stelle_auf_gemeinsamer_seite_ist_neu(self):  # E-Control, OeBFA: ein Link für alle Stellen
        alt = _job("ec-1", t="Jurist:in", l="https://example.org/stellen")
        merged, _ = merge([alt], [_job("ec-2", t="Controller:in", l="https://example.org/stellen")], ("t", "l"), ("f",))
        self.assertEqual([(j["id"], j["t"]) for j in merged], [("ec-2", "Controller:in")])

    def test_gleicher_link_und_titel_bleibt_dieselbe_stelle(self):  # Quelle vergibt die id neu
        alt = [_job(f"ec-{i}", t=t, l="https://example.org/stellen") for i, t in ((1, "Jurist:in"), (2, "Controller:in"))]
        neu = [_job(f"ec-{i}", t=t, l="https://example.org/stellen") for i, t in ((8, "Jurist:in"), (9, "Controller:in"))]
        merged, msg = merge(alt, neu, ("t", "l"), ("f",))
        self.assertEqual([j["id"] for j in merged], ["ec-1", "ec-2"])
        self.assertIn("neu 0, weggefallen 0", msg)

    def test_expire_merkt_schluessel_der_quelle(self):  # EIB: alle Stellen haben denselben Sammel-Link
        link = "https://example.org/sammel"
        jobs = [dict(_job("eib-1"), tr="EU", l=link, f="01.12.2026"), dict(_job("eu-a_en"), tr="EU", l=link, f="01.12.2026"),
                dict(_job("ai0"), tr="AI-Unternehmen", l="https://example.org/ai", f="01.12.2026"), dict(_job("gesiba-1"), f="01.12.2026")]
        with tempfile.TemporaryDirectory() as td, mock.patch.object(tool, "HIST", str(pathlib.Path(td) / "h.json")):
            tool.expire(jobs, datetime.date(2026, 12, 2))
            self.assertEqual([h["key"] for h in tool.load_hist()], ["eib-1", "a_en", "https://example.org/ai", "gesiba-1"])

    def test_tool_prune_two_day_confirmation_cli(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td)
            jobs_p, hist_p, excl_p = tmp / "jobs.json", tmp / "history.json", tmp / "excluded.json"
            # 20 bekannte AI-Stellen (DiffSource ohne #total-Pflicht)
            jobs = [
                {
                    "id": f"ai-{i}", "tr": "AI-Unternehmen", "g": "Anthropic", "d": "Anthropic",
                    "t": f"Role {i}", "f": "", "o": "Wien", "a": "", "m": "", "b": "AI",
                    "s": "", "u": "", "bef": False, "c": "Technik & IT", "p": 0,
                    "l": f"https://boards.greenhouse.io/anthropic/jobs/{i}", "fs": "2026-12-11", "ls": "2026-12-17",
                }
                for i in range(20)
            ]
            jobs_p.write_text(json.dumps(jobs), encoding="utf-8")
            hist_p.write_text("[]", encoding="utf-8")
            excl_p.write_text("{}", encoding="utf-8")

            cur_tsv = tmp / "cur.tsv"
            cur_tsv.write_text("\n".join(j["l"] for j in jobs[:5]) + "\n", encoding="utf-8")

            def run_tool(rundate: str):
                env = dict(os.environ, JOBS=str(jobs_p), HISTORY=str(hist_p), EXCLUDED=str(excl_p), RUNDATE=rundate)
                return subprocess.run(
                    [sys.executable, str(PIPELINE_DIR / "tool.py"), "prune", "ai", str(cur_tsv)],
                    env=env, capture_output=True, text=True, check=True,
                )

            # Tag 1: 15 fehlende vorgemerkt, nichts gelöscht, kein _frozen in jobs.json
            r1 = run_tool("2026-12-18")
            self.assertIn("vorgemerkt 15", r1.stdout)
            d1 = json.loads(jobs_p.read_text(encoding="utf-8"))
            self.assertEqual(len(d1), 20)
            self.assertTrue(all("_frozen" not in j for j in d1))
            held1 = [j for j in d1 if j.get("_miss") == "2026-12-18"]
            self.assertEqual(len(held1), 15)
            self.assertTrue(all(j["ls"] == "2026-12-17" for j in held1))
            self.assertEqual(len(json.loads(hist_p.read_text(encoding="utf-8"))), 0)

            # Tag 2: 1 Stelle kehrt zurück (jobs[5]), 14 bleiben weg -> 14 entfernt, jobs[5] verliert _miss
            cur_tsv.write_text("\n".join(j["l"] for j in jobs[:6]) + "\n", encoding="utf-8")
            run_tool("2026-12-19")
            d2 = json.loads(jobs_p.read_text(encoding="utf-8"))
            h2 = json.loads(hist_p.read_text(encoding="utf-8"))
            self.assertEqual(len(d2), 6)
            self.assertEqual(len(h2), 14)
            self.assertTrue(all("_miss" not in j and j["ls"] == "2026-12-19" for j in d2))
            self.assertTrue(all("_miss" not in h for h in h2))


if __name__ == "__main__":
    unittest.main()
# <<< AGY
