"""Tests der Einstiegsart (fetch/einstieg.py) und der Quellen in fetch/einstieg_quellen.py (Ausschnitte der echten Antworten vom 22.12.2026)."""
import copy
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from fetch import einstieg_quellen as q, registry  # noqa: E402
from fetch.common import SourceError  # noqa: E402
from fetch.einstieg import apply_einstieg, einstieg, titel_art  # noqa: E402
from fetch.ortsregel import ort_status  # noqa: E402


class Titel(unittest.TestCase):
    def pruefe(self, art, titel):
        for t in titel:
            self.assertEqual(titel_art(t), art, t)

    def test_quereinstieg(self):
        self.pruefe("Quereinstieg", ["Bereitstellungslokführer:in Quereinstieg, Wien", "Quereinsteiger:in (all genders) in der Personalverrechnung"])

    def test_ausbildung(self):
        self.pruefe("Ausbildung", ["Verwaltungspraktikum (Vorbereitungsausbildung) in der Abteilung VI/3 im Bundeskanzleramt",
                                   "Stellenausschreibung im Justizwachdienst - Justizanstalten Wien-Josefstadt"])

    def test_lehre(self):
        self.pruefe("Lehre", ["LEHRE Köchin bzw. Koch", "Lehrberuf Elektronik in Wien", "Lehrausbildung als Tischler*in", "Lehrlinge beim AMS Wien",
                              "Lehrlingsausbildung zur*m Speditionskauffrau*mann", 'Ausschreibung von Ausbildungsplätzen im Lehrberuf "Verwaltungsassistent/in"',
                              "Trainee der Dualen Akademie - Lehrausbildung als Kundenberater:in", "Ausbildung mit Zukunft: Lehrlinge für das Finanzamt Österreich in Wien gesucht!",
                              "Dein Einstieg ins Bankgeschäft: Lehre Bankkauffrau/-mann (m/w/d)", "Sicherheitsverwaltungsassistent/in (Lehrling) bei der LPD Salzburg 2027"])

    def test_praktikum_und_trainee(self):
        self.pruefe("Praktikum", ["Ferialpraktikum bei Wien Digital", "Ferialjob Lounge Agent (w/m/d)", "Internship - Operations", "Intern, Engineering",
                                  "Compliance Analyst Intern (f/m/d)", "Pflichtpraktikant:innen Bahnhofsmanagement", "PRAKTIKUM MONITORING ORF Newsroom"])
        self.pruefe("Trainee", ["Trainee Firmenkundenberatung (w/m/d)", "Traineeship - Cybersecurity profile", "Economist Graduate Programme 2027"])

    def test_regulaer(self):
        self.pruefe("", ["Ausbilder:in für den Lehrberuf Gleisbautechnik", "Assistentin/Assistent mit Lehrabschluss im Präsidialbüro",
                         "Facharbeiter:in im erlernten Lehrberuf - Anstaltsküche", "Interne:r Controller:in (all genders)", "Referent (intern)",
                         "Mitarbeiter:in in der Abteilung Schulen, Zentren für Lehre und Forschung", "(Senior) Associate (m/w/d) im Internal Audit Services",
                         "Hilfskoch/Hilfsköchin mit abgeschlossener Berufsausbildung", "IT Delivery Manager - Cash Management International",
                         "Berufseinsteiger:in (all genders) Steuerberatung", "Lehrer:in", ""])

    def test_quelle_geht_vor_und_wird_neu_bestimmt(self):
        self.assertEqual(einstieg({"t": "Verkaufsmitarbeiter/in", "eaq": "Quereinstieg"}), ("Quereinstieg", False))
        self.assertRaises(ValueError, einstieg, {"t": "x", "eaq": "Kurs"})
        d = [{"t": "Koch/Köchin", "ea": "Lehre", "erw": True}, {"t": "Ausbildung Koch", "eaq": "Ausbildung", "erwq": True}]
        apply_einstieg(d)
        self.assertEqual(d[0], {"t": "Koch/Köchin", "ea": ""})
        self.assertEqual((d[1]["ea"], d[1]["erw"]), ("Ausbildung", True))


KARTE = '<article><a href="https://www.waff.at/ausbildung/{0}/"><h2> {1} </h2><span>{2}</span></a></article>'
WAFF = "<main>" + KARTE.format("zukunftsberuf-2", "Jugend & Zukunftsberufe", "") + KARTE.format("heimhilfe", "Ausbildung Heimhilfe", "") \
    + KARTE.format("koch", "Ausbildung Koch/Köchin (m/w/d)", "") + KARTE.format("buero", "Ausbildung Büro", "Bewerbungsfrist abgelaufen!") + "<div>{0} von {0} Kurse</div></main>"
KOCH = ("<main><span>Bewerbungsfrist: </span><strong>28. Februar 2027</strong> kostenlose Ausbildung (18 Monate / Vollzeit) Geld während der Ausbildung "
        "(mindestens 1.415,80 Euro pro Monat oder mehr) Sie sind bei Ausbildungsbeginn mindestens 20 Jahre alt Sie sind arbeitslos oder stehen vor einer "
        "beruflichen Veränderung Sie schließen mit einem Lehrabschluss als Koch/Köchin ab</main>")


class Antwort:
    def __init__(self, text):
        self.text = text


class Http:
    def __init__(self, seiten):
        self.seiten, self.geholt = seiten, []

    def get(self, url, **kw):
        self.geholt.append(url)
        return Antwort(self.seiten[url])


class Ctx:
    def __init__(self, http):
        self.http = http


class Waff(unittest.TestCase):
    def test_nur_passende_angebote(self):
        http = Http({q.WAFF: WAFF.format(4), "https://www.waff.at/ausbildung/koch/": KOCH})
        recs = q.waff(Ctx(http))
        self.assertEqual(len(recs), 4)
        neu = [r for r in recs if not r.get("_neu_ausfiltern")]
        self.assertEqual([r["id"] for r in neu], ["waff-koch"])
        self.assertEqual((neu[0]["f"], neu[0]["sal"], neu[0]["m"], neu[0]["eaq"], neu[0]["erwq"]),
                         ("28.02.2027", "€ 1.415,80 /Mo. · während der Ausbildung", "Vollzeit", "Ausbildung", True))
        self.assertEqual(http.geholt, [q.WAFF, "https://www.waff.at/ausbildung/koch/"])

    def test_unvollstaendig(self):
        self.assertRaises(SourceError, q.waff_liste, WAFF.format(5))
        self.assertRaises(SourceError, q.waff_liste, "<main></main>")

    def test_ohne_lehrabschluss_nicht_erwachsenenlehre(self):
        self.assertFalse(q.waff_detail(KOCH.replace("Lehrabschluss", "Zeugnis"))["erw"])
        self.assertFalse(q.waff_detail(KOCH.replace("mindestens 20 Jahre", "mindestens 15 Jahre"))["erw"])


AMS_JOB = dict(title="Lehrlinge beim AMS Wien ", shortHandle="j84ze5vu", showUrl="https://ams-wien.onlyfy.jobs/job/x", department={"title": "Verwaltung"},
               city={"title": "Wien", "zip_code": "1030"}, positionType={"title": "Vollzeit"}, published_at="2026-11-15", remote=None)


class Ams(unittest.TestCase):
    def test_stelle(self):
        r = q.ams_stellen({"company": "Arbeitsmarktservice Wien", "totalResults": 1, "jobs": [AMS_JOB]})[0]
        self.assertEqual((r["id"], r["t"], r["o"], r["d"], r["pd"], r["m"]), ("ams-j84ze5vu", "Lehrlinge beim AMS Wien", "1030 Wien", "AMS Wien", "2026-11-15", ""))

    def test_trennstrich_und_hybrid(self):
        x = dict(AMS_JOB, title="Servicedefinitions-                           verantwortliche:r", remote="office_and_remote")
        y = dict(AMS_JOB, title="Personal- und Budgetreferent:in", shortHandle="b")
        a, b = q.ams_stellen({"company": "AMS", "totalResults": 2, "jobs": [x, y]})
        self.assertEqual((a["t"], a["m"], b["t"]), ("Servicedefinitionsverantwortliche:r", "Teilweise Remote", "Personal- und Budgetreferent:in"))

    def test_vollstaendig(self):
        self.assertRaises(SourceError, q.ams_stellen, {"company": "AMS", "totalResults": 2, "jobs": [AMS_JOB]})
        self.assertRaises(SourceError, q.ams_stellen, {"company": "AMS", "jobs": []})
        self.assertEqual(q.ams_stellen({"company": "AMS Kärnten", "totalResults": 0, "jobs": []}), [])
        div = '<div class="ams-job-postings" data-ws-url="https://{0}.prescreenapp.io/job/list/x?format=json&amp;lang=de"></div>'
        alle = [f"ams-{x}" for x in sorted(q.AMS_LAENDER)] + ["ams"]
        self.assertEqual(len(q.ams_listen("".join(div.format(h) for h in alle))), 10)
        self.assertRaises(SourceError, q.ams_listen, "".join(div.format(h) for h in alle if h != "ams-wien"))


def lidl_job(nr, plz="1230", level="Apprenticeship", text=""):
    return dict(postingId=nr, title="Lehrling im Einzelhandel (w/m/d)", entryLevelId=level, descResponsibilities=text, onlineFrom="2026-09-03T22:00:00+00:00",
                location=dict(zipCode=plz, city="Wien", address="Teststraße 1"), availableLanguages=[{"href": f"https://karriere.lidl.at/x-{nr}"}],
                categories={"contract_type": {"value": "Vollzeit"}, "employment_area": {"value": "Filiale"}})


class Lidl(unittest.TestCase):
    def test_filter(self):
        f = lambda **k: q.lidl_stelle(lidl_job(1, **k))
        a = f()
        self.assertEqual((a["o"], a["pd"], a["eaq"], a.get("_neu_ausfiltern")), ("1230 Wien, Teststraße 1", "2026-09-04", "Lehre", None))
        self.assertEqual(f(level="x", text="<li>Quereinsteiger/innen (w/m/d) willkommen</li>")["eaq"], "Quereinstieg")
        self.assertTrue(f(level="x")["_neu_ausfiltern"])
        self.assertEqual(f(text="<li>ansprechendes Gehalt: 1. Lj. € 1.400,- / 2. Lj. € 1.600,-</li>")["sal"], "€ 1.400 im 1. Lehrjahr")
        self.assertFalse(f(text="<li>Mitarbeiterrabatte</li>").get("sal"))
        for plz in ("2700", "6780", "1300", ""):
            self.assertTrue(f(plz=plz)["_neu_ausfiltern"], plz)

    def test_blaettern_und_gesamtzahl(self):
        class H:
            def __init__(self, total):
                self.total, self.n = total, 0

            def json(self, url):
                self.n += 1
                return {"meta": {"totalCount": self.total}, "jobs": [lidl_job(i) for i in range((self.n - 1) * 100, min(self.n * 100, 150))]}
        self.assertEqual(len(q.lidl(Ctx(H(150)))), 150)
        self.assertRaises(SourceError, q.lidl, Ctx(H(151)))


VB = {"numberOfItems": 1, "dataFeedElement": [{"item": {
    "title": "Lehre als Bankkauffrau/Bankkaufmann 2027 (w/m/d)", "datePosted": "2026-12-18T11:43:43.129+01:00", "validThrough": "2028-12-18T11:43:43.129+01:00",
    "@id": "https://jobs.volksbank.at/jobs/5/Lehre/#jobposting", "employmentType": ["FULL_TIME", "TEMPORARY"], "hiringOrganization": {"name": "Volksbank Wien"},
    "jobLocation": {"address": {"addressRegion": "Wien", "addressLocality": "Wien", "postalCode": "1030"}}}}]}


class Volksbank(unittest.TestCase):
    def test_stelle(self):
        r = q.volksbank_stellen(VB)[0]
        self.assertEqual((r["id"], r["l"], r["o"], r["a"], r["u"], r["f"], r["pd"]),
                         ("volksbank-5", "https://jobs.volksbank.at/jobs/5/Lehre/", "1030 Wien, Wien", "Vollzeit", "befristet", "", "2026-12-18"))

    def test_unvollstaendig(self):
        x = copy.deepcopy(VB)
        x["numberOfItems"] = 2
        self.assertRaises(SourceError, q.volksbank_stellen, x)


ZEILE = '<tr><td><a href="/karriere/guterjob/jobs-bewerbung/offene-stellen/detail/{0}.html">Young Pro\xadfes\xadsi\xado\xadnal ({0})</a></td><td>Wien<br></td><td>Vollzeit<br></td></tr>'


class WienerStaedtische(unittest.TestCase):
    def test_tabelle(self):
        r = q.wstaedtische_stellen("<html><table>" + ZEILE.format("a") + "</table></html>")
        self.assertEqual([(x["id"], x["t"], x["o"], x["a"]) for x in r], [("wstaedt-a", "Young Professional (a)", "Wien", "Vollzeit")])

    def test_abgeschnitten(self):
        z = "<html><table>" + ZEILE.format("a")
        self.assertRaises(SourceError, q.wstaedtische_stellen, z)  # Seite nicht zu Ende geladen
        self.assertRaises(SourceError, q.wstaedtische_stellen, z + '</table><a href="/x/offene-stellen/detail/b.html">b</a></html>')
        self.assertRaises(SourceError, q.wstaedtische_stellen, "<html></html>")


class Verdrahtung(unittest.TestCase):
    def test_orte_der_neuen_quellen(self):
        for o, soll in (("Sankt Pölten", "aus"), ("Neunkirchen", "aus"), ("Niederösterreich", "aus"), ("1030 Wien, Wien", "wien"), ("1230 Wien, Teststraße 1", "wien")):
            self.assertEqual(ort_status({"o": o, "t": "Berater:in"})[0], soll, o)

    def test_rubriken_auf_der_seite(self):
        html = (HERE.parent / "index.html").read_text(encoding="utf-8")
        gruppen = next(z for z in html.splitlines() if z.startswith("const GROUPS="))
        for s in registry.SOURCES:
            if s.src.startswith("manual:"):
                self.assertIn(f'"{s.src[7:]}"', gruppen)


if __name__ == "__main__":
    unittest.main()
