"""Tests der Angaben zu Lehre, Ausbildung und Quereinstieg (fetch/lehre.py). Texte: Ausschnitte echter Inserate vom 29.12.2026."""
import json
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from fetch.common import SourceError  # noqa: E402
from fetch.einstieg import einstieg  # noqa: E402
from fetch.lehre import ergaenze, lies_lehre  # noqa: E402
from fetch.lehre_abruf import MAX_AUSFAELLE_JE_HOST, InseratLeser, adresse, lauf  # noqa: E402

DREI = [[1, "1.102,60"], [2, "1.300,80"], [3, "1.527,40"]]


class Einkommen(unittest.TestCase):
    def pruefe(self, text, erwartet):
        self.assertEqual(lies_lehre(text).get("lj", []), erwartet, text)

    def test_alle_lehrjahre(self):
        self.pruefe("1. Lehrjahr: € 1.102,60 brutto 2. Lehrjahr: € 1.300,80 brutto 3. Lehrjahr: € 1.527,40 brutto", DREI)
        self.pruefe("(14 mal im Jahr; Stand 2026): 1. Lehrjahr: 960,00 € 2. Lehrjahr: 1.210,00 € 3. Lehrjahr: 1.410,00 € 4. Lehrjahr: 1.750,00 € Auswahl",
                    [[1, "960"], [2, "1.210"], [3, "1.410"], [4, "1.750"]])
        self.pruefe("im 1. Lehrjahr € 872,--, im 2. Lehrjahr € 1.149,-- und im 3. Lehrjahr € 1.537,--. Wir", [[1, "872"], [2, "1.149"], [3, "1.537"]])
        self.pruefe("(Stand Dez. 2025) im 1. Lehrjahr auf € 916,70 im 2. Lehrjahr auf € 998,66 im 3. Lehrjahr auf € 1\xa0335,41 Deine Bewerbung",
                    [[1, "916,70"], [2, "998,66"], [3, "1.335,41"]])
        self.pruefe("ansprechendes Gehalt: 1. Lj. € 1.400,- / 2. Lj. € 1.600,- / 3. Lj. € 2.000,- bis zu € 7.550,- Erfolgsprämien",
                    [[1, "1.400"], [2, "1.600"], [3, "2.000"]])
        self.pruefe("1. Lj:. €1102,6 (btto); 2.Lj.: €1300,8(btto); 3. Lj.: € 1527,4(btto", DREI)

    def test_betrag_vor_dem_lehrjahr(self):
        ams = [[1, "996,90"], [2, "1.240,70"], [3, "1.606,50"]]
        self.pruefe("monatlich: € 996,90 (1. Lehrjahr) € 1.240,70 (2. Lehrjahr) € 1.606,50 (3. Lehrjahr) Das", ams)
        self.pruefe("€ 996,90 im 1. Lehrjahr, € 1.240,70 im 2. Lehrjahr und € 1.606,50 im 3. Lehrjahr", ams)

    def test_nur_genannte_lehrjahre(self):
        self.pruefe("EUR 1.102,60 brutto (1. Lehrjahr)", DREI[:1])
        self.pruefe("€ 1.102,60 brutto im ersten Lehrjahr", DREI[:1])
        self.pruefe("Lehrlingsentschädigung beträgt derzeit im 1. Lehrjahr brutto 1.102,60 Euro.", DREI[:1])
        self.pruefe("Im ersten Lehrjahr verdienst du € 1060,26 brutto pro Monat.", [[1, "1.060,26"]])
        self.pruefe("1. Lehrjahr 1.099,89 € bis hin zu 1.885,52 € im 4. Lehrjahr. Das Einkommen wird 2027 angehoben", [[1, "1.099,89"], [4, "1.885,52"]])
        self.pruefe("1. Lehrjahr 1.099,89 € bis hin zu 2.000 € im 4. Lehrjahr.", [[1, "1.099,89"], [4, "2.000"]])

    def test_hoeheres_einkommen_mit_matura_ersetzt_das_erste_nicht(self):
        self.pruefe("im o ersten Lehrjahr € 1.102,60 brutto o zweiten Lehrjahr € 1.300,80 brutto o dritten Lehrjahr € 1.527,40 brutto • Bei bereits "
                    "absolvierter Reifeprüfung o ersten Lehrjahr € 1.300,80 brutto o im zweiten Lehrjahr € 1.527,40 brutto o im dritten Lehrjahr € 1.866,80", DREI)

    def test_praemien_und_andere_betraege_zaehlen_nicht(self):
        self.pruefe("Beteiligungsprämie ab dem 2. Lehrjahr (diese betrug für das Jahr 2026 836,- Euro) Führerschein bis 1.800,- Euro", [])
        self.pruefe("Prämie bis zu 1.500,00 Euro. Auslandspraktikum im 3. Lehrjahr. Berufsschule 12 Wochen pro Lehrjahr.", [])
        self.pruefe("Mindestentgelt von € 39.437,58 brutto/Jahr", [])


class Dauer(unittest.TestCase):
    def pruefe(self, text, erwartet):
        self.assertEqual(lies_lehre(text).get("dau", ""), erwartet, text)

    def test_dauer(self):
        self.pruefe("Die Lehrzeit beträgt drei Jahre und endet mit einer Lehrabschlussprüfung", "3 Jahre")
        self.pruefe("Die Lehrzeit im Lehrberuf Verwaltungsassistentin/Verwaltungsassistent beträgt 3 Jahre und endet", "3 Jahre")
        self.pruefe("Die Lehrzeit dauert 3 Jahre.", "3 Jahre")
        self.pruefe("Die Ausbildung dauert 3 Jahre.", "3 Jahre")
        self.pruefe("eine fundierte Lehrlingsausbildung mit einer Lehrzeit von 3 Jahren", "3 Jahre")
        self.pruefe("Während deiner 3-jährigen Ausbildung wirst du Teammitglied. 3-monatige Probezeit", "3 Jahre")
        self.pruefe("Sie durchlaufen eine 3-jährige Lehre", "3 Jahre")
        self.pruefe("Möchtest du eine 3\u2010jährige Ausbildung machen?", "3 Jahre")
        self.pruefe("eine 3,5-jährige Ausbildung bei Wien Energie", "3,5 Jahre")
        self.pruefe("Beginn deiner dreieinhalb-jährigen Ausbildung: 1. September 2027", "3,5 Jahre")
        self.pruefe("Du erhältst eine vierjährige, intensive Ausbildung", "4 Jahre")
        self.pruefe("Abschluss der einjährigen Grundausbildung", "1 Jahr")
        self.pruefe("Dauer der Ausbildung 22 Monate , Vollzeit", "22 Monate")
        self.pruefe("deutlich kürzere Ausbildung (ca. 28 Wochen) als", "ca. 28 Wochen")
        self.pruefe("Elektro- und Gebäudetechnik (3,5 - 4 Jahre) Beschäftigungsausmaß", "3,5–4 Jahre")

    def test_mindestalter_ist_keine_dauer(self):  # ÖBB, Quereinstieg Lokführer:in
        text = "Eine abgeschlossene (Berufs-) Ausbildung ist vorhanden, und das Mindestalter von 20 Jahren wird zu Kursbeginn erreicht."
        self.assertEqual({"ab": 20}, lies_lehre(text))
        self.pruefe("Ausbildungsverhältnis, welches auf maximal zwölf Monate befristet ist", "max. 12 Monate")
        self.pruefe("eine für die Dauer eines Jahres befristete Vorbereitungsausbildung", "1 Jahr")

    def test_schulbildung_und_erfahrung_sind_keine_dauer(self):
        self.pruefe("Abschluss einer mittleren Schule (z. B. dreijährige Fachschule)", "")
        self.pruefe("Sie haben die 9-jährige Schulpflicht bereits abgeschlossen", "")
        self.pruefe("Nach 3 Jahren in der Funktion steigt die Entlohnung. Die Ausbildung ist bezahlt.", "")
        self.pruefe("Voraussetzung ist eine abgeschlossene 3-jährige Ausbildung", "")


class Beginn(unittest.TestCase):
    def pruefe(self, text, erwartet):
        self.assertEqual(lies_lehre(text).get("beg", ""), erwartet, text)

    def test_beginn(self):
        self.pruefe("Der Beginn der Lehre ist am 1. September 2027.", "01.09.2027")
        self.pruefe("Ausbildungsbeginn ist Montag, 02. August 2027", "02.08.2027")
        self.pruefe("Das Lehrverhältnis startet am 1.9.2027.", "01.09.2027")
        self.pruefe("Beginn deiner dreieinhalb-jährigen Ausbildung: 1. September 2027", "01.09.2027")
        self.pruefe("Start: 06. September 2027 Ende: 29. Juni 2029 Bewerbungsfrist: 17. Januar 2027", "06.09.2027")
        self.pruefe("Starte ab 23.04.2027 deine Ausbildung", "23.04.2027")
        self.pruefe("Bewirb dich jetzt und starte im August 2027.", "August 2027")
        self.pruefe("beabsichtigt ab 1. September 2027 fünf Lehrlinge im Lehrberuf", "01.09.2027")
        self.pruefe("möchten wir Sie als Lehrling ab 1. September 2027 für die duale Ausbildung", "01.09.2027")
        self.pruefe("Der Lehrstart erfolgt mit September 2027 Das Lehrlingseinkommen", "September 2027")
        self.pruefe("Lehrbeginn: Sommer 2027 Für die Bewerbung", "Sommer 2027")
        self.pruefe("Lehrlinge ab September 27 gesucht: Doppellehre", "September 2027")
        self.pruefe("Lehrlinge für September 27 gesucht: Metalltechniker*in", "September 2027")

    def test_andere_daten_sind_kein_beginn(self):
        self.pruefe("Bewerbungsfrist: 17. Januar 2027. Der 18. Geburtstag darf nicht vor dem 31. August 2027 liegen", "")
        self.pruefe("Präsenzdienst vor Ausbildungsbeginn abgeschlossen. Bewerbung bis 24. Jänner 2027", "")
        self.pruefe("Positiver Pflichtschulabschluss zu Lehrbeginn", "")


class Alter(unittest.TestCase):
    def pruefe(self, text, erwartet):
        got = lies_lehre(text)
        self.assertEqual({k: got[k] for k in ("ab", "bis", "jedes") if k in got}, erwartet, text)

    def test_alter(self):
        self.pruefe("Wir freuen uns über Bewerbungen von Lehrstellen-Interessierten jeden Alters.", {"jedes": True})
        self.pruefe("Höchstalter 17 Jahre (der 18. Geburtstag darf nicht vor dem 31. August 2027 liegen)", {"bis": 17})
        self.pruefe("Sie sind bei Ausbildungsbeginn mindestens 20 Jahre alt", {"ab": 20})
        self.pruefe("ein Lebensalter von mindestens 18 Jahren", {"ab": 18})
        self.pruefe("das Mindestalter von 20 Jahren wird zu Kursbeginn erreicht", {"ab": 20})
        self.pruefe("Vollendung des 15. Lebensjahres zum Zeitpunkt", {"ab": 15})

    def test_ohne_altersangabe_keine_aussage(self):
        self.pruefe("Arbeitsumfeld für alle – unabhängig von Alter, Herkunft. Wir begleiten Kund:innen jeden Alters.", {})
        self.pruefe("Mindestens 3 Jahre Berufserfahrung", {})


class FuerErwachsene(unittest.TestCase):
    def test_nur_mit_beleg(self):
        self.assertEqual(einstieg({"t": "Lehrling gesucht", "leh": {"jedes": True}}), ("Lehre", True))
        self.assertEqual(einstieg({"t": "Lehrling gesucht", "leh": {"ab": 15}}), ("Lehre", False))
        self.assertEqual(einstieg({"t": "Lehrling gesucht", "leh": {"bis": 17}}), ("Lehre", False))
        self.assertEqual(einstieg({"t": "Lehrling gesucht"}), ("Lehre", False))
        self.assertEqual(einstieg({"t": "Lokführer:in Quereinstieg", "leh": {"ab": 20}}), ("Quereinstieg", False))


class Ergaenzen(unittest.TestCase):
    LEHRE = {"id": "x-1", "t": "Lehrberuf Koch (w/m/d)", "o": "Wien"}
    TEXT = "Lehrberuf Koch (w/m/d) Die Lehrzeit dauert 3 Jahre."

    def test_bekannte_stelle_bekommt_neue_angaben(self):
        alt = {**self.LEHRE, "fs": "2026-12-11", "leh": {"dau": "4 Jahre", "ab": 15}}
        neu, fehler = ergaenze([alt], lambda j: self.TEXT)
        self.assertEqual((neu[0]["leh"], neu[0]["fs"], fehler), ({"dau": "3 Jahre"}, "2026-12-11", {}))
        self.assertEqual(alt["leh"], {"dau": "4 Jahre", "ab": 15})  # Eingabe unverändert

    def test_inserat_ohne_angaben_leert_das_feld(self):
        neu, _ = ergaenze([{**self.LEHRE, "leh": {"ab": 15}}], lambda j: "Lehrberuf Koch in Wien")
        self.assertNotIn("leh", neu[0])

    def test_fehler_oder_fremde_seite_laesst_den_stand(self):
        def kaputt(j):
            raise SourceError("HTTP 503")
        alt = {**self.LEHRE, "leh": {"dau": "3 Jahre"}}
        for lies in (kaputt, lambda j: "Alle Stellen auf einen Blick", lambda j: ""):
            neu, fehler = ergaenze([alt], lies)
            self.assertEqual(neu, [alt])
            self.assertEqual(list(fehler), ["x-1"])

    def test_nur_gezeigte_stellen_der_drei_arten(self):
        gelesen = []
        jobs = [self.LEHRE, {**self.LEHRE, "id": "graz", "o": "8010 Graz"}, {"id": "p", "t": "Praktikum", "o": "Wien"}, {"id": "r", "t": "Koch", "o": "Wien"}]
        neu, _ = ergaenze(jobs, lambda j: gelesen.append(j["id"]) or self.TEXT)
        self.assertEqual((gelesen, len(neu)), (["x-1"], 4))


class Abruf(unittest.TestCase):
    def lauf(self, jobs, seiten):
        """Schritt des Tageslaufs mit festen Seiten: {Adresse: HTML}; eine fehlende Adresse ist ein Netzfehler."""
        self.abrufe = []

        def get(url, tries):
            self.abrufe.append(url)
            if url not in seiten:
                raise SourceError("Netzfehler")
            return SimpleNamespace(content=seiten[url].encode())
        self.ctx = SimpleNamespace(http=SimpleNamespace(get=get), teile={})
        with tempfile.TemporaryDirectory() as d:
            datei = pathlib.Path(d) / "jobs.json"
            datei.write_text(json.dumps(jobs), encoding="utf-8")
            text = lauf(self.ctx, datei)
            return json.loads(datei.read_text(encoding="utf-8")), text

    @staticmethod
    def lehre(nr, tr="Post"):
        return {"id": f"{tr}-{nr}", "t": "Lehre Koch", "o": "Wien", "tr": tr, "l": f"https://{tr}.test/{nr}"}

    def test_liest_inserat_ohne_menue_und_meldet_ausfall_einer_rubrik(self):
        seite = "<nav>Die Lehrzeit dauert 4 Jahre</nav><h1>Lehre Koch</h1><p>Die Lehrzeit dauert 3&nbsp;Jahre.</p>"
        jobs, text = self.lauf([self.lehre(1), self.lehre(2), self.lehre(1, "Lidl")], {"https://Post.test/1": seite})
        self.assertEqual([j.get("leh") for j in jobs], [{"dau": "3 Jahre"}, None, None])
        self.assertIn("1 von 3 Inseraten gelesen", text)
        self.assertEqual({k: bool(v["fehler"]) for k, v in self.ctx.teile.items()}, {"lehrangaben/Lehrangaben Post": False, "lehrangaben/Lehrangaben Lidl": True})

    def test_nicht_erreichbarer_server_wird_nicht_immer_wieder_abgefragt(self):
        self.lauf([self.lehre(n) for n in range(10)], {})
        self.assertEqual(len(self.abrufe), MAX_AUSFAELLE_JE_HOST)

    def test_fehler_im_browser_bricht_den_schritt_nicht_ab(self):
        def seite(url, ms):
            raise RuntimeError("Target closed")
        leser = InseratLeser(SimpleNamespace(browser=SimpleNamespace(page=seite)))
        self.assertRaisesRegex(SourceError, "Target closed", leser, {"id": "1", "t": "Lehre", "tr": "Wien · Magistrat"})

    def test_adresse_des_textes(self):
        self.assertEqual(adresse({"id": "ams-1", "l": "https://ams-wien.onlyfy.jobs/de/job/6ky64"}),
                         "https://ams-wien.onlyfy.jobs/job/show/6ky64/full?lang=de&mode=candidate")
        self.assertEqual(adresse({"id": "x", "l": "https://karriere.post.at/job/1/"}), "https://karriere.post.at/job/1/")


if __name__ == "__main__":
    unittest.main()
