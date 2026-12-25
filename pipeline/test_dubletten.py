"""Tests für EU-Dubletten (fetch/dubletten.py) samt Zusammenspiel mit base.py und tool.py. Alles offline."""
from __future__ import annotations

import copy
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

PIPELINE_DIR = pathlib.Path(__file__).resolve().parent
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from fetch.base import Part, RecordGroup, SourceError, _reconcile_part
from fetch.dubletten import finde_dubletten, grad, titel


def _job(jid, t, d, f, l="", l2="", **extra):
    return {"id": jid, "t": t, "d": d, "f": f, "o": "", "a": "", "m": "", "b": "", "s": "", "u": "", "bef": True,
            "c": "Verwaltung", "tr": "EU", "g": d.split(" · ")[0], "l": l or f"https://example.org/{jid}", "l2": l2, "p": 0,
            "fs": "2026-12-11" if jid.startswith("eu-") else "2026-12-17", "ls": "2026-12-22", **extra}


TA, CA, SNE = "Zeitbedienstete:r (TA)", "Vertragsbedienstete:r (CA)", "Abgeordnete:r nationale:r Expert:in (SNE)"
LISA = "https://erecruitment.eulisa.europa.eu/en/our-jobs/"
# Echte Datensätze aus jobs.json (22.12.2026), auf die entscheidenden Felder gekürzt
PORTAL = [
    _job("eu-aml-expert_en", "AML Expert", f"AMLA · {CA} · FG IV", "22.12.2026", l2="https://amla.gestmax.eu/915/1/aml-expert"),
    _job("eu-team-leader-3_en", "Team Leader - IT Operations & Digital Workplace", f"ACER · {TA} · AD 7 - AD 9", "23.12.2026"),
    _job("eu-senior-policy-expert_en", "Senior Policy Expert", f"EBA · {TA} · AD 7 - AD 8", "23.12.2026"),
    _job("eu-human-resources-officer_en", "Human Resources Officer", f"ACER · {CA} · FG IV", "06.01.2027", l2="https://www.acer.europa.eu/the-agency/careers/vacancies"),
    _job("eu-policy-officer-23_en", "Policy Officer - Energy Infrastructure", f"ACER · {TA} · AD 5", "08.01.2027"),
    _job("eu-administrative-specialist_en", "Administrative Specialist", f"SRB · {TA} · AST 3", "11.01.2027"),
    _job("eu-security-officer_en", "Security Officer", f"eu-LISA · {TA} · AD 10", "06.01.2027", l2=LISA + "security-officer-ad10-238"),
    _job("eu-security-officer-1_en", "Security Officer", f"eu-LISA · {TA} · AD 5", "22.01.2027", l2=LISA + "security-officer-240"),
    _job("eu-seconded-national-expert-sne-1_en", "Seconded national expert (SNE)", f"ACER · {SNE}", ""),
    _job("eu-supervision-officer_en", "Supervision Officer", f"ESMA · {CA} · FGIV", "22.01.2027"),
]
EXTRA = [
    _job("amla-915", "AML Expert", "AMLA · Contract Agent (CA) · FG IV", "22.12.2026", l="https://amla.gestmax.eu/915/1/aml-expert"),
    _job("acer-2026-11", "Team Leader - IT Operations & Digital Workplace", "ACER · Temporary Agent (TA) · AD 7 · ACER-2026-11", "23.12.2026"),
    _job("eba-29", "Senior Policy Expert", "EBA · Temporary Agent (TA) · AD 7–AD 8 · PRSP SRRR TA-56-2026", "23.12.2026"),
    _job("acer-2026-13", "Human Resources Officer", "ACER · Contract Agent (CA) · FG IV · ACER-2026-13", "06.01.2027"),
    _job("acer-2026-12", "Policy Officer – Energy Infrastructure", "ACER · Temporary Agent (TA) · AD 5 · ACER-2026-12", "08.01.2027"),
    _job("srb-administrative-specialist", "Administrative Specialist (SRB/AST/2026/001)", "SRB · Temporary Agent (TA) · AST 3 · SRB/AST/2026/001", "11.01.2027"),
    _job("eulisa-240", "Security Officer", "eu-LISA · Temporary Staff (TS) · AD 5 · Ref. eu-LISA/26/TA/AD5/6.1", "22.01.2027", l=LISA + "security-officer-240"),
    _job("eulisa-238", "Security Officer (AD10)", "eu-LISA · Temporary Staff (TS) · AD 10 · Ref. eu-LISA/26/TA/AD10/21.1", "06.01.2027", l=LISA + "security-officer-ad10-238"),
    # bleiben eigene Einträge
    _job("eulisa-242", "Security Officer (AD5-AD7) Internal for eu-LISA staff only", "eu-LISA · Temporary Staff (TS) · AD 5–AD 7 · restricted", "22.01.2027"),
    _job("eulisa-237", "Security Officer (AD9-AD14) Internal for eu-LISA staff only", "eu-LISA · Temporary Staff (TS) · AD 9–AD 14 · restricted", "06.01.2027"),
    _job("acer-sne-2025-oc", "Seconded National Experts", "ACER · Seconded National Expert (SNE) · ACER-SNE-2025-OC", ""),
    _job("esma-114", "Supervision Officer", "ESMA · Contract Agents (CA)", ""),
]
PAARE = {"amla-915": "eu-aml-expert_en", "acer-2026-11": "eu-team-leader-3_en", "eba-29": "eu-senior-policy-expert_en",
         "acer-2026-13": "eu-human-resources-officer_en", "acer-2026-12": "eu-policy-officer-23_en",
         "srb-administrative-specialist": "eu-administrative-specialist_en", "eulisa-240": "eu-security-officer-1_en",
         "eulisa-238": "eu-security-officer_en"}


class TestFindeDubletten(unittest.TestCase):
    def test_echte_paare_und_gegenbeispiele(self):
        p, x = copy.deepcopy(PORTAL), copy.deepcopy(EXTRA)
        self.assertEqual(finde_dubletten(p, x), PAARE)
        self.assertEqual((p, x), (PORTAL, EXTRA), "Eingaben wurden verändert")

    def test_gleiche_quelle_wird_nie_zusammengefuehrt(self):
        d = "European Commission · Beamt:in · AST/SC 1"
        zwei = [_job("eu-secretary-37_en", "Secretary", d, "15.01.2027", unit="A"), _job("eu-secretary-34_en", "Secretary", d, "15.01.2027", unit="B")]
        self.assertEqual(finde_dubletten(zwei, []), {})
        # Zwei gleich lautende Portal-Einträge: Agentur-Stelle nicht eindeutig zuordenbar
        self.assertEqual(finde_dubletten(zwei, [_job("acer-1", "Secretary", d, "15.01.2027")]), {})

    def _eins(self, portal=None, extra=None):
        p = _job("eu-x_en", "Officer", f"EBA · {TA} · AD 7", "10.01.2027") | (portal or {})
        x = _job("eba-1", "Officer", "EBA · Temporary Agent (TA) · AD 7", "10.01.2027") | (extra or {})
        return bool(finde_dubletten([p], [x]))

    def test_im_zweifel_nicht(self):
        self.assertTrue(self._eins())
        for portal, extra in (
            ({}, {"f": "11.01.2027"}), ({"f": ""}, {"f": ""}), ({}, {"f": ""}),
            ({}, {"d": "EBA · Temporary Agent (TA) · AD 8"}), ({}, {"d": "EBA · Contract Agent (CA) · FG IV"}),
            ({}, {"d": "EBA · Temporary Agent (TA)"}),                       # Grad nur auf einer Seite
            ({}, {"d": "ESMA · Temporary Agent (TA) · AD 7"}),
            ({}, {"d": "EBA · Temporary Agent (TA) · AD 7 · restricted"}),
            ({}, {"t": "Officer (Legal)"}),
            ({"t": "Officer (EBA/TA/2026/001)"}, {"t": "Officer (EBA/TA/2026/002)"}),
            ({"l2": "https://eba.example/jobs/officer-30"}, {"l": "https://eba.example/jobs/officer-31"}),
        ):
            self.assertFalse(self._eins(portal, extra), (portal, extra))

    def test_zwei_agentur_stellen_auf_einen_portal_eintrag(self):
        p = _job("eu-x_en", "Officer", f"EBA · {TA} · AD 7", "10.01.2027")
        a, b = (_job(i, "Officer", "EBA · Temporary Agent (TA) · AD 7", "10.01.2027") for i in ("eba-1", "eba-2"))
        self.assertEqual(finde_dubletten([p], [a, b]), {})

    def test_titel_und_grad(self):
        self.assertEqual(titel("Policy  Officer – Energy"), titel("policy officer - energy"))
        self.assertEqual(titel("Head of Department (DOP)")[0], "head of department (dop)")
        self.assertEqual(grad({"d": "ESMA · CA · FGIV"}), ("FG", 4, 4))
        self.assertEqual(grad({"d": "ACER · TA · AD 7 - AD 9"}), ("AD", 7, 9))
        self.assertEqual(grad({"d": "X · AST/SC 1–AST/SC 3"}), ("AST/SC", 1, 3))
        self.assertIsNone(grad({"d": "SRB · SRB/AST/2026/001", "t": "Trainee"}))


class _Ctx:
    """Wie run.Ctx, aber auf einem Datenordner in /tmp und ohne Netz."""

    def __init__(self, ordner, tag):
        self.work = pathlib.Path(ordner)
        self.browser = SimpleNamespace(gesperrt=[])
        self.env = dict(os.environ, RUNDATE=tag, JOBS=str(self.work / "jobs.json"), HISTORY=str(self.work / "history.json"),
                        EXCLUDED=str(self.work / "excluded.json"))

    def lade(self, n):
        return json.loads((self.work / n).read_text(encoding="utf-8"))

    def jobs(self):
        return self.lade("jobs.json")

    def write(self, name, text):
        p = self.work / name
        p.write_text(text, encoding="utf-8")
        return p

    def tool(self, *args):
        r = subprocess.run([sys.executable, str(PIPELINE_DIR / "tool.py"), *map(str, args)], env=self.env, capture_output=True, text=True)
        if r.returncode:
            raise SourceError(r.stdout + r.stderr)
        return r.stdout


class TestTageslauf(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.dir = td.name
        c = _Ctx(self.dir, "2026-12-22")
        c.write("jobs.json", json.dumps(PORTAL + EXTRA))
        c.write("history.json", "[]")
        c.write("excluded.json", "{}")

    def lauf(self, tag, live=EXTRA, defekt=()):
        """Ein eu-extra-Lauf; live = was die Agenturen melden (ohne fs/ls, wie frisch abgerufen)."""
        frisch = [{k: v for k, v in x.items() if k not in ("fs", "ls", "l2")} for x in live]

        def teil(pre):
            def fetch(ctx):
                if pre in defekt:
                    raise SourceError("HTTP 403")
                return [dict(x) for x in frisch if x["id"].startswith(pre)]
            return Part(pre, (pre,), fetch)
        c = _Ctx(self.dir, tag)
        msg = RecordGroup("eu-extra", "eu-extra", [teil(p) for p in ("amla-", "acer-", "eba-", "srb-", "eulisa-", "esma-")])
        try:
            msg = msg.run(c)
        except SourceError as e:
            msg = str(e)
        return {j["id"]: j for j in c.jobs()}, c.lade("history.json"), msg

    def portal_weg(self, tag, slug):
        """Quelle „eu“: das Portal führt die Stelle nicht mehr."""
        c = _Ctx(self.dir, tag)
        keys = [j["id"][3:] for j in c.jobs() if j["id"].startswith("eu-") and j["id"][3:] != slug]
        c.tool("prune", "eu", c.write("cur.tsv", f"#total\t{len(keys)}\n" + "\n".join(keys) + "\n"))

    def test_zwei_laeufe_idempotent(self):
        eins, hist, msg = self.lauf("2026-12-23")
        self.assertEqual(len(eins), len(PORTAL) + len(EXTRA) - len(PAARE))
        self.assertFalse(set(PAARE) & set(eins))
        self.assertEqual({p: eins[p]["dub"] for p in PAARE.values()}, {p: a for a, p in PAARE.items()})
        self.assertEqual(eins["eu-team-leader-3_en"]["l2"], "https://example.org/acer-2026-11")  # leer -> ergänzt
        self.assertEqual(eins["eu-human-resources-officer_en"]["l2"], PORTAL[3]["l2"])           # vorhanden -> bleibt
        self.assertEqual(hist, [])
        zwei, hist, msg = self.lauf("2026-12-24")
        ohne_ls = lambda d: {i: {k: v for k, v in j.items() if k != "ls"} for i, j in d.items()}
        self.assertEqual(ohne_ls(zwei), ohne_ls(eins))
        self.assertEqual(hist, [])
        self.assertEqual(_Ctx(self.dir, "2026-12-24").lade("excluded.json"), {})
        self.assertIn("davon neu 0", msg)
        self.assertNotIn("vorgemerkt", msg)
        self.assertRegex(msg, r"acer-: 4 Stellen live, bisher 1; neu 0, weggefallen 0")

    def test_portal_eintrag_verschwindet_und_kommt_wieder(self):
        self.lauf("2026-12-23")
        self.portal_weg("2026-12-24", "human-resources-officer_en")
        jobs, hist, _ = self.lauf("2026-12-24")
        self.assertEqual(jobs["acer-2026-13"]["fs"], "2026-12-11")  # fs des Portal-Eintrags, nicht der Lauftag
        self.assertEqual([h["key"] for h in hist], ["human-resources-officer_en"])
        # Portal führt die Stelle wieder: Agentur-Eintrag geht, ohne als weggefallen zu gelten
        c = _Ctx(self.dir, "2026-12-25")
        c.write("jobs.json", json.dumps(c.jobs() + [PORTAL[3]]))
        jobs, hist, _ = self.lauf("2026-12-25")
        self.assertNotIn("acer-2026-13", jobs)
        self.assertNotIn("acer-2026-13", [h["key"] for h in hist])

    def test_frist_weicht_spaeter_ab(self):
        self.lauf("2026-12-23")
        live = [dict(x, f="31.01.2027") if x["id"] == "eba-29" else x for x in EXTRA]
        jobs, hist, _ = self.lauf("2026-12-24", live)
        self.assertEqual((jobs["eba-29"]["fs"], jobs["eba-29"]["f"]), ("2026-12-11", "31.01.2027"))
        self.assertIn("eu-senior-policy-expert_en", jobs)
        self.assertEqual(hist, [])

    def test_gescheiterte_teilquelle(self):
        self.lauf("2026-12-23")
        jobs, hist, msg = self.lauf("2026-12-24", defekt=("acer-",))
        self.assertIn("acer-: HTTP 403", msg)
        self.assertIn("acer-sne-2025-oc", jobs)
        self.assertEqual(jobs["eu-team-leader-3_en"]["dub"], "acer-2026-11")
        self.assertEqual(hist, [])

    def test_rueckgangs_pruefung_zaehlt_dubletten_mit(self):
        # ACER: 1 sichtbar + 3 über das Portal = 4 bekannt; 0 gemeldet -> 2-Tage-Prüfung statt sofort löschen
        self.lauf("2026-12-23")
        ohne = [x for x in EXTRA if not x["id"].startswith("acer-")]
        jobs, hist, msg = self.lauf("2026-12-24", ohne)
        self.assertIn("vorgemerkt 1 (0 statt 4", msg)
        self.assertEqual((jobs["acer-sne-2025-oc"]["_miss"], hist), ("2026-12-24", []))

    def test_dublette_wird_keiner_weggefallenen_stelle_gleichen_titels_zugeordnet(self):
        alt = _job("eulisa-200", "Security Officer", "eu-LISA · TA · AD 12", "01.01.2027")
        out, ch = _reconcile_part([alt], [EXTRA[6]], ("t",), ("f",), "2026-12-24", {"eulisa-240"})
        self.assertEqual([j["id"] for j in out if not j.get("_miss")], ["eulisa-240"])
        self.assertIn("neu 0, weggefallen 1", ch)


if __name__ == "__main__":
    unittest.main()
