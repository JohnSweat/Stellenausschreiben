"""Tests: Gehalt mit der Einheit der Quelle lesen (fetch/gehaltsangabe.py). Die Texte stammen aus echten Inseraten vom 29.12.2026."""
import pathlib
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fetch import immo, registry, traeger  # noqa: E402
from fetch.gehaltsangabe import lies_gehalt  # noqa: E402

STADTWERKE_LEHRE = "Das ist finanziell für dich drin: Im ersten Lehrjahr verdienst du € {} brutto pro Monat. Arbeitsumfeld und Events"

FAELLE = {
    "Lehrjahr ist kein Jahresgehalt": (
        STADTWERKE_LEHRE.format("1.178,07"), "€ 1.178,07 /Mo. im 1. Lehrjahr"),
    "Betrag ohne Tausenderpunkt": (
        STADTWERKE_LEHRE.format("1060,26"), "€ 1.060,26 /Mo. im 1. Lehrjahr"),
    "Monatsgehalt mit EUR": (
        "Für diese Position bieten wir ein Mindestgehalt von EUR 3.302,84 brutto pro Monat auf Basis Vollzeit", "€ 3.302,84 /Mo."),
    "alle Lehrjahre: das erste zählt": (
        "Das Lehrlingseinkommen beträgt pro Monat/brutto (Stand Dezember 2025):\nim 1. Lehrjahr auf € 916,70\nim 2. Lehrjahr auf € 998,66"
        "\nim 3. Lehrjahr auf € 1.335,41", "€ 916,70 /Mo. im 1. Lehrjahr"),
    "Lehrstelle ohne genannte Einheit, mit Prämie davor": (
        "bis zu EUR 200,- Prämie pro Jahr. Du bekommst bei einen sehr guten Lehrabschluss bis zu EUR 400,-. Das Lehrlingseinkommen beläuft"
        " sich (Stand Jänner 2027) im 1. Lehrjahr auf € 1.045,51\nim 2. Lehrjahr auf € 1.217,38", "€ 1.045,51 im 1. Lehrjahr"),
    "Einheit hinter der Liste der Lehrjahre": (
        "Das Praktikumsentgelt beträgt im 1. Lehrjahr €1.090,--; 2. Lehrjahr €1.220,--; 3. Lehrjahr €1.445,--; 4. Lehrjahr €1.550,--"
        " brutto/Monat", "€ 1.090 /Mo. im 1. Lehrjahr"),
    "mögliche Überzahlung ist nicht das Gehalt": (
        "ein Mindestentgelt von € 55.307,- brutto/Jahr vorgesehen. Je nach Qualifikation ist eine Überzahlung von mindestens € 10.524,36"
        " brutto/Jahr möglich", "€ 55.307 /Jahr"),
    "Monatsbetrag in der Klammer": (
        "ein Mindestentgelt von € 42.807,10 (bzw. € 3.057,65 monatlich x 14) brutto/Jahr vorgesehen", "€ 42.807,10 /Jahr"),
    "Einheit in der Klammer": ("ein Mindestentgelt von € 55.307,00 (brutto/Jahr) bei 38,5 Wochenstunden", "€ 55.307,00 /Jahr"),
    "Jahr und Monat genannt": (
        "ein KV-Lohn inkl. Überzahlung von € 45.820,64 brutto/Jahr (€ 3.138,40 brutto/Monat) bezahlt", "€ 45.820,64 /Jahr"),
    "Leerzeichen als Tausendertrennung": ("ein Mindestentgelt von € 55 307,00 brutto/Jahr für 38,5 Wochenstunden", "€ 55.307,00 /Jahr"),
    "Einheit vor dem Betrag": (
        "ist ein monatlicher Durchschnittslohn* von € 3.735,90 brutto (auf Basis 40h Vollzeit) vorgesehen", "€ 3.735,90 /Mo."),
    "Spitzengehalt „bis zu“": (
        "Spitzengehalt von bis zu € 5.500 brutto pro Monat möglich: ein monatlicher Durchschnittslohn* von € 3.735,90 brutto",
        "€ 3.735,90 /Mo."),
    "Jahresbrutto": ("Eine leistungsgerechte Entlohnung ab € 63.000,-- Jahresbrutto auf Vollzeitbasis", "€ 63.000 /Jahr"),
    "Prämie ohne Gehaltswort": (
        "Bewerber:innen mit B2-Berechtigung: in Höhe von € 2.500,-- brutto nach mindestens 6 Monaten Betriebszugehörigkeit", ""),
    "keine Einheit genannt": ("Das Mindestgehalt beträgt € 3.100,00 brutto.", "€ 3.100,00"),
    "ohne Betrag": ("Gehalt nach Vereinbarung", ""),
    "leer": ("", ""),
}


class LiesGehalt(unittest.TestCase):
    def test_texte_aus_inseraten(self):
        for name, (text, erwartet) in FAELLE.items():
            with self.subTest(name):
                self.assertEqual(lies_gehalt(text), erwartet)


class Quellen(unittest.TestCase):
    def test_stadtwerke_nennen_das_gehalt_mit_einheit(self):
        inserat = {"id": 28097, "position": "Lehrberuf Elektronik", "jobOpening": {"company": {"name": "Wiener Netze"}},
                   "jobPublicationURL": "https://example.org/28097",
                   "renderedContent": {"weOffer": {"body": f"<p>{STADTWERKE_LEHRE.format('1.178,07')}</p>"}}}
        ctx = SimpleNamespace(http=SimpleNamespace(json=lambda url: [inserat]))
        self.assertEqual(traeger.wstw(ctx)[0]["sal"], "€ 1.178,07 /Mo. im 1. Lehrjahr")

    def test_oebb_liest_das_gehalt_der_detailseite(self):
        seite = "<p>Lehrlingseinkommen</p><p>im 1. Lehrjahr auf € 916,70</p><p>im 3. Lehrjahr auf € 1.335,41</p>"
        ctx = SimpleNamespace(http=SimpleNamespace(get=lambda url: SimpleNamespace(text=seite)))
        self.assertEqual(traeger.oebb_details(ctx, [{"l": "https://example.org/1"}])[0]["sal"], "€ 916,70 im 1. Lehrjahr")

    def test_bekannte_stadtwerke_stelle_bekommt_das_aktuelle_gehalt(self):
        gruppe = next(q for q in registry.SOURCES if q.name == "wiener-stadtwerke")
        self.assertIn("sal", gruppe.update_fields)

    def test_immo_lehrjahr_ist_kein_jahresgehalt(self):
        self.assertEqual(immo.extract_at_salary("Im 1. Lehrjahr € 1.100,00 brutto pro Monat"), "ab € 1.100/Monat")


if __name__ == "__main__":
    unittest.main()
