"""Tests der Ortsregel (fetch/ortsregel.py): Wien oder echtes Remote zeigen, Rest ausblenden, Unklares kennzeichnen."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import types
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from fetch import base, registry, traeger  # noqa: E402
from fetch.common import SourceError  # noqa: E402
from fetch.ortsregel import apply_ort, bericht, ort_status  # noqa: E402


def st(o, t="Referent:in", m="", **kw):
    return ort_status(dict(o=o, t=t, m=m, **kw))[0]


class Wien(unittest.TestCase):
    def test_wien_schreibweisen(self):
        for o in ("Wien", "WIEN", "Vienna, Austria", "1220 Wien, Langobardenstraße 122", "Wien-Favoriten, Wien, Österreich",
                  "Wien, Vienna, AT, 1030", "1030, Thomas-Klestil-Platz 11", "wienweit", "Wienweit", "ganzer Wiener Bereich möglich",
                  "WINWIN Prater 1, Wien", "AKH Wien", "1136 Wien (Hugo-Portisch-Gasse 1)", "22., Kierischitzweg 6; 21., An der oberen Alten Donau 96"):
            self.assertEqual(st(o), "wien", o)

    def test_mehrere_orte_mit_wien(self):
        for o in ("Linz, Wien", "Wien, Berlin, Barcelona, Bukarest", "Wien (+4 weitere)", "Mehrere Orte (1030 Wien Austro-Tower, 5020 Salzburg)",
                  "Kärnten, Graz, Niederösterreich, Wien, Burgenland"):
            self.assertEqual(st(o), "wien", o)

    def test_hybrid_in_wien_passt(self):
        self.assertEqual(st("Wien", m="Hybrid"), "wien")

    def test_wien_nur_als_nachbar_ist_nicht_wien(self):
        for o in ("Gerasdorf bei Wien", "Laxenburg bei Wien", "Seibersdorf bei Wien", "Flughafen Wien / Schwechat", "Laxenburg (NÖ / Raum Wien)",
                  "Wiener Neustadt", "Betriebsleitung Wiental; 3011 Purkersdorf, An der Stadlhütte 3"):
            self.assertEqual(st(o), "aus", o)


class Remote(unittest.TestCase):
    def test_volles_remote(self):
        for o in ("EMEA remote", "Homebased / Remote", "Graz oder remote", "EMEA; Remote Roles - EMEA", "EMEA remote (auch USA)", "Remote", "Remote (Austria)"):
            self.assertEqual(st(o), "remote", o)
        self.assertEqual(st("Graz", m="Full Remote"), "remote")
        self.assertEqual(st("", m="Remote"), "remote")

    def test_teilweise_remote_oder_hybrid_ausserhalb(self):
        self.assertEqual(st("Graz, teilweise remote"), "aus")
        self.assertEqual(st("Salzburg", m="Teilweise Remote"), "aus")
        self.assertEqual(st("Luxemburg (hybrid)"), "aus")
        self.assertEqual(st("Österreich", m="Teilweise Remote"), "unklar")

    def test_remote_nur_in_anderem_land(self):
        for o in ("Remote UK", "Remote (UK)", "Remote Luxemburg", "Remote Irland", "Cardiff, London or Remote (UK)", "London, Dublin, UK-Remote",
                  "London - Hybrid; United Kingdom - Remote", "Deutschland remote, Niederösterreich"):
            self.assertEqual(st(o), "aus", o)

    def test_remote_im_titel_ohne_beleg_zaehlt_nicht(self):
        self.assertEqual(st("Ispra, Italien", t="Remote Sensing Expert"), "aus")


class Aus(unittest.TestCase):
    def test_bundeslaender_und_ausland(self):
        for o in ("Innsbruck, Tirol, Österreich", "Bludenz, Vorarlberg, AT, 6700", "St. Pölten", "Casino Bregenz, Vorarlberg", "4040 Linz",
                  "8940 Ardning", "Brüssel, Belgien", "Paris, Madrid, Amsterdam, Brüssel, Berlin, Zürich, London", "Maria Enzersdorf",
                  "Oberösterreich, Oberösterreich, Österreich", "UK, Irland, Zypern, Portugal, Polen", "Raum Oberösterreich, Salzburg, Tirol und Vorarlberg"):
            self.assertEqual(st(o), "aus", o)

    def test_orte_ohne_plz_und_bundesland(self):
        # 28.12.2026: KPMG nannte nur „Oberwart“, Bund nur „Göllersdorf“, OSZE den abgeschnittenen Namen von ODIHR (Warschau).
        self.assertEqual(st("Oberwart"), "aus")
        self.assertEqual(st("Göllersdorf"), "aus")
        self.assertEqual(st("ODI - Office for Democratic Institutions and Human Rights (O"), "aus")
        self.assertEqual(st("Regierungsgebäude"), "unklar")  # kein Ort genannt: nicht raten

    def test_ungenauer_ort_titel_nennt_den_ort(self):
        self.assertEqual(st("3 Standorte verfügbar", t="Lokführer:in Quereinstieg, Tirol"), "aus")
        self.assertEqual(st("Österreich, Österreich, Österreich", t="KFZ-Techniker:in – Mobilitätsprogramm für Wolfurt (Vorarlberg)"), "aus")
        self.assertEqual(st("4 Standorte verfügbar", t="Pflichtpraktikant:in Gastronomie Wien"), "wien")
        self.assertEqual(st("4 Standorte verfügbar", t="KFZ-Techniker:in - Niederösterreich, Wien"), "wien")


class Unklar(unittest.TestCase):
    def test_kein_oder_ungenauer_ort(self):
        for o in ("", None, "Österreich, Österreich, Österreich", "österreichweit", "3 Standorte verfügbar", "Linz (+3 weitere)", "An allen Standorten",
                  "EMEA", "London, EMEA (auch USA)", "Office-wide, EPO", "Raum Wien", "Raum Wien, Niederösterreich und Burgenland", "Wiener Stadtwerke- Gruppe"):
            self.assertEqual(st(o), "unklar", o)

    def test_unbekannter_ortsname_faellt_nie_still_weg(self):
        s, grund = ort_status(dict(o="Hintertupfing", t="Koch"))
        self.assertEqual(s, "unklar")
        self.assertIn("Hintertupfing", grund)


SEITE = """<html><body><h1>Claim Manager:in</h1><ul><li>Wien-Floridsdorf, Wien, Österreich</li><li>Linz, Oberösterreich, Österreich</li>
<li> St. Pölten, Niederösterreich, Österreich </li></ul><p>Komm in den ÖBB Job Shop bei Wien Mitte, Österreich.</p></body></html>"""


class OebbOrte(unittest.TestCase):
    """Die ÖBB-Liste nennt bei mehreren Orten nur die Anzahl; die Einzelorte stehen auf der Detailseite."""

    def lauf(self, o, html=SEITE):
        class Http:
            calls = 0

            def get(self, url):
                self.calls += 1
                if html is None:
                    raise SourceError("HTTP 500")
                return types.SimpleNamespace(text=html)
        ctx = types.SimpleNamespace(http=Http())
        r = dict(id="oebb-1", o=o, l="https://x/1", t="Claim Manager:in")
        traeger.oebb_orte(ctx, [r])
        return r, ctx.http.calls

    def test_einzelorte_von_der_detailseite(self):
        r, _ = self.lauf("3 Standorte verfügbar")
        self.assertEqual(r["orte"], "Wien-Floridsdorf, Wien; Linz, Oberösterreich; St. Pölten, Niederösterreich")
        self.assertEqual(ort_status(r)[0], "wien")

    def test_anzahl_passt_nicht_dann_nichts_setzen(self):
        self.assertNotIn("orte", self.lauf("4 Standorte verfügbar")[0])

    def test_fehler_der_detailseite_bricht_nicht_ab(self):
        self.assertNotIn("orte", self.lauf("3 Standorte verfügbar", None)[0])

    def test_einzelner_ort_braucht_keinen_abruf(self):
        self.assertEqual(self.lauf("Linz, Oberösterreich, Österreich")[1], 0)

    def test_alte_einzelorte_gelten_nicht_mehr_wenn_die_liste_einen_ort_nennt(self):
        self.assertEqual(ort_status(dict(o="Linz, Oberösterreich, Österreich", orte="Wien-Favoriten, Wien; Linz, Oberösterreich", t="x"))[0], "aus")

    def test_bekannte_oebb_stelle_uebernimmt_neuen_ort(self):
        g = next(s for s in registry.SOURCES if s.name == "oebb")
        alt = dict(id="oebb-1", t="x", o="Wien, Österreich", f="", l="https://x/1")
        neu = dict(alt, o="Linz, Oberösterreich, Österreich")
        self.assertEqual(base.merge([alt], [neu], g.keep_fields, g.update_fields)[0][0]["o"], "Linz, Oberösterreich, Österreich")


class Anwenden(unittest.TestCase):
    def test_feld_wird_gesetzt_und_nichts_entfernt(self):
        d = [dict(o="Wien", t="a", tr="X"), dict(o="Graz", t="b", tr="X"), dict(o="", t="c", tr="Y", os="aus")]
        apply_ort(d)
        self.assertEqual([j["os"] for j in d], ["wien", "aus", "unklar"])

    def test_bericht_nennt_zahlen_je_rubrik(self):
        d = [dict(o="Wien", t="a", tr="X", id="1"), dict(o="Graz", t="b", tr="X", id="2"), dict(o="", t="c", tr="Y", id="3")]
        apply_ort(d)
        txt = bericht(d)
        self.assertIn("gezeigt 2 von 3", txt)
        self.assertIn("X: 1 ausgeblendet, 0 unklar, 1 gezeigt von 2", " ".join(txt.split()))

    def test_finalize_setzt_os_und_behaelt_alle_stellen(self):
        with tempfile.TemporaryDirectory() as w:
            w = pathlib.Path(w)
            (w / "index.html").write_text("Stand 1. Jänner 2026", encoding="utf-8")
            jobs = [dict(id=str(i), t="Referent:in Verwaltung", d="X", g="X", tr="ORF", c="Verwaltung", o=o, f="", a="", m="", b="", s="", u="", bef=False, p=0, fs="2026-12-14", ls="2026-12-22")
                    for i, o in enumerate(("Wien", "Innsbruck", ""))]
            (w / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
            hist = [dict(key="h1", t="x", o="Graz", tr="X", gone="2026-12-20"), dict(key="h2", t="x", o="", os="wien", tr="X", gone="2026-12-20")]
            (w / "h.json").write_text(json.dumps(hist), encoding="utf-8")
            env = dict(os.environ, JOBS=str(w / "jobs.json"), INDEX=str(w / "index.html"), HISTORY=str(w / "h.json"), EXCLUDED=str(w / "e.json"))
            r = subprocess.run([sys.executable, str(HERE / "tool.py"), "finalize", "2026-12-22"], env=env, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            got = json.loads((w / "jobs.json").read_text(encoding="utf-8"))
            self.assertEqual([j["os"] for j in got], ["wien", "aus", "unklar"])
            self.assertIn("Ortsregel", r.stdout)
            self.assertEqual([h["os"] for h in json.loads((w / "h.json").read_text(encoding="utf-8"))], ["aus", "wien"])


if __name__ == "__main__":
    unittest.main()
