"""Browser-Tests der Seite (index.html, features/): Chromium lädt die Dateien des Repos, ohne Netz.

Start: python -m unittest discover -s tests
Ein anderes Chromium wählt die Umgebungsvariable CHROMIUM_PATH.
"""
from __future__ import annotations

import json
import mimetypes
import os
import unittest
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlsplit

from playwright.sync_api import Page, Route, sync_playwright

REPO = Path(__file__).resolve().parent.parent
SEITE = "http://seite.test/"
KI = "AI-Unternehmen"
WARTEN_MS = 10_000  # fehlt ein Element, schlägt der Test schnell fehl


def stelle(id_: str, **felder: object) -> dict[str, object]:
    return {"id": id_, "t": f"Stelle {id_}", "d": "Arbeitgeber", "f": "", "o": "Wien", "a": "Vollzeit", "m": "", "b": "", "s": "", "u": "",
            "bef": False, "c": "Verwaltung", "g": "Arbeitgeber", "l": f"https://example.org/{id_}", "pd": "", "tr": "Bund", "p": 0,
            "fs": "2026-12-11", "ls": "2026-12-25", "os": "wien", **felder}


class SeitenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        cls.addClassCleanup(cls.browser.close)

    def lade(self, jobs: list[dict[str, object]] | None = None, hash_: str = "") -> Page:
        """Seite in einem neuen Browserprofil öffnen; jobs ersetzt die Daten des Repos."""
        context = self.browser.new_context()
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(WARTEN_MS)
        self.fehler: list[str] = []
        page.on("pageerror", lambda e: self.fehler.append(str(e)))
        page.on("console", lambda m: self.fehler.append(m.text) if m.type == "error" else None)

        def antwort(route: Route) -> None:
            url = urlsplit(route.request.url)
            if url.netloc != urlsplit(SEITE).netloc:  # Schriften: im Test leer
                return route.fulfill(status=200, content_type="text/css", body="")
            pfad = unquote(url.path).lstrip("/") or "index.html"
            if jobs is not None and pfad == "jobs.json":
                return route.fulfill(json=jobs)
            datei = REPO / pfad
            if not datei.is_file():
                return route.fulfill(status=404)
            route.fulfill(body=datei.read_bytes(), content_type=mimetypes.guess_type(pfad)[0] or "application/octet-stream")

        context.route("**/*", antwort)
        page.goto(SEITE + hash_)
        page.wait_for_selector("#cards article, #cards .empty")
        return page

    def karten(self, page: Page) -> list[str]:
        return page.locator("#cards article").evaluate_all("a => a.map(x => x.dataset.uk)")

    def test_seite_zeigt_die_daten_des_repos_ohne_fehler(self) -> None:
        page = self.lade()
        self.assertGreater(len(self.karten(page)), 0)
        self.assertEqual(self.fehler, [])

    def test_stundenlohn_zaehlt_nicht_als_monatsgehalt(self) -> None:
        page = self.lade([stelle("b1", sal="€ 14,67 /Std."), stelle("b2", sal="€ 1.277 /Mo. bei 20 Std./Woche"), stelle("b3", sal="€ 70.000 /Jahr")])
        kachel = page.locator('#radar [data-rd="sal"]').inner_text()
        self.assertIn("2 von 3 Stellen", kachel)  # Median aus 1.277 und 70.000 / 14 = 5.000
        self.assertRegex(kachel, r"3.139 /Mo\.")

    def test_kein_geschaetzter_bewerbungsaufwand(self) -> None:
        page = self.lade([stelle("b1"), stelle("ai0", tr=KI), stelle("eu-1", tr="EU")])
        self.assertEqual(len(self.karten(page)), 3)
        text = page.locator("#cards").inner_text()
        self.assertNotIn("Min.", text)
        self.assertNotIn("Std.", text)

    def test_kleine_hausverwaltung_hat_eigene_kategorie(self) -> None:
        hv = dict(t="Immobilienverwalter*in (m/w/d)", tr="Wohnen & Immobilien", d="ViennaEstate · Kleine/mittlere HV",
                  g="ViennaEstate – Kleine/mittlere Hausverwaltung (Wien)")
        page = self.lade([stelle("viennaestate-a", **hv), stelle("b1")], "#tr=Immo")
        karte = page.locator("#cards article")
        self.assertEqual(karte.count(), 1)
        self.assertIn("Kleine/mittlere HV", karte.locator(".immo-b").inner_text())
        self.assertNotIn("· Kleine/mittlere HV", karte.inner_text())
        self.assertIn("Kleine & mittlere Hausverwaltungen", page.locator("#empList").text_content() or "")
        self.assertEqual(self.fehler, [])

    def test_strauss_nennt_den_porr_konzern(self) -> None:
        strauss = dict(tr="Wohnen & Immobilien", t="Assistent*in Property Management", d="STRAUSS Property Management · Kleine/mittlere HV",
                       g="STRAUSS Property Management – Kleine/mittlere Hausverwaltung (Wien)")
        page = self.lade([stelle("strauss-9830", **strauss), stelle("b1")], "#emps=" + quote("hv_km:STRAUSS (PORR-Konzern)"))
        self.assertIn("STRAUSS Property Management (PORR-Konzern)", page.locator("#cards .c-emp").inner_text())
        self.assertEqual(self.karten(page), ["Wohnen & Immobilien::strauss-9830"])  # Filter greift, Merkliste bleibt gültig
        self.assertEqual(self.fehler, [])

    def test_immo_zeigt_nur_immobilienstellen_und_verliert_keine(self) -> None:
        imv = dict(tr="Wohnen & Immobilien", d="IMV Immobilien · Große HV", g="IMV Immobilien Management – Große Hausverwaltung (Wien)")
        gesiba = dict(tr="Wohnen & Immobilien", d="GESIBA", g="GESIBA – Gemeinnützige Siedlungs- und Baugesellschaft (Wien)")
        wwhb = dict(tr="Wohnen & Immobilien", d="Wiener Wohnen Hausbetreuung", g="Wiener Wohnen Hausbetreuung GmbH (Wien)")
        immoh = dict(tr="Wiener Stadtwerke", d="immOH!", g="immOH! (Gebäude & Infrastruktur)")
        ww = dict(tr="Wien · Wiener Wohnen", d="Wiener Wohnen", g="Wiener Wohnen")
        oebb = dict(tr="ÖBB", d="ÖBB-Immobilienmanagement GmbH", g="ÖBB-Immobilienmanagement GmbH")
        infra = dict(tr="ÖBB", d="ÖBB-Infrastruktur AG", g="ÖBB-Infrastruktur AG")
        faelle = {  # Titel aus echten Inseraten -> (Firma, Kategorie im Arbeitgeber-Filter)
            "Assistent:in in der Hausverwaltung (w/m/x)": (imv, "hv"),
            "Immobilienmanager:in Gewerbe(w/m/x)": (imv, "hv"),
            "ImmobilienbuchhalterIn (w/m/x)": (imv, "hv"),
            "Buchhalter:in (w/m/x)": (imv, "hv"),
            "Mitarbeiter:in Kautions- und Zahlungsverkehr (w/m/x)": (imv, "hv"),
            "Support Manager für Rücknahmen/Übergaben u. Hausbegehungen (m/w/d)": (imv, "hv"),
            "Assistent*in Property Management": (imv, "hv"),
            "Teamleiter Immobilienverwaltung (m/w/d)": (gesiba, "gbv"),
            "Verwaltungspraktikum - Fachbereich Hausverwaltung und Kundenbetreuung": (ww, "immo_konz"),
            "Junior Immobilienverwaltungsassistent:in": (oebb, "immo_konz"),
            "Portfoliomanager:in Bestandsimmobilien": (oebb, "immo_konz"),
            "Gebäude-, Liegenschafts- und Bahnhofsbetreuer:in vor Ort": (oebb, "infra"),
            "Facility Monteur:in für ÖBB-Objekte": (oebb, "infra"),
            "Senior Immobilienanalyst:in für Datenmanagement & Bestandsentwicklung": (infra, "infra"),
            "Finanzbuchhalter:in (w/m/x)": (imv, "immo_sonst"),
            "HR-Assistenz (w/m/x)": (imv, "immo_sonst"),
            "Applikationsbetreuer:in in der Immobilienverwaltung (m/w/d)": (imv, "immo_sonst"),
            "IT-Mitarbeiter*in Support & Betrieb (w/m/d)": (gesiba, "immo_sonst"),
            "Objektreinigungskraft": (wwhb, "wien"),
            "Kantinenkraft (w/d/m)": (immoh, "wien"),
            "Objektleiter*in HKLS Facility Management (w/m/d)": (immoh, "wien"),
            "Bautechniker*in - Fokus Befundung und Wartung": (ww, "wien"),
        }
        jobs = [stelle(f"x{i}", **firma, t=titel) for i, (titel, (firma, _)) in enumerate(faelle.items())]
        rubriken = {"hv", "gbv", "immo_konz"}
        self.assertEqual(self.titel(self.lade(jobs, "#tr=Immo")), {t for t, (_, kat) in faelle.items() if kat in rubriken})
        self.assertEqual(self.titel(self.lade(jobs, "#tr=Alle")), set(faelle))
        for kat in {kat for _, kat in faelle.values()}:
            with self.subTest(kategorie=kat):
                self.assertEqual(self.titel(self.lade(jobs, f"#tr=Alle&ecats={kat}")), {t for t, (_, k) in faelle.items() if k == kat})
        self.assertEqual(self.fehler, [])

    def titel(self, page: Page) -> set[str]:
        jobs = {f"{j['tr']}::{j['id']}": j["t"] for j in page.evaluate("fetch('jobs.json').then(r => r.json())")}
        return {jobs[uk] for uk in self.karten(page)}

    LEHRE = dict(t="Lehrberuf Koch in Wien", ea="Lehre", s="", u="befristet", sal="€ 1.102,60 (1. Lehrjahr)", c="Praktikum & Lehre")
    LEH = dict(lj=[[1, "1.102,60"], [2, "1.300,80"], [3, "1.527,40"]], dau="3 Jahre", beg="01.09.2027")

    def test_ansicht_lehre_zeigt_lehre_quereinstieg_und_ausbildung(self) -> None:
        jobs = [stelle("l", ea="Lehre"), stelle("q", ea="Quereinstieg"), stelle("a", ea="Ausbildung"), stelle("p", ea="Praktikum"), stelle("r", ea=""),
                stelle("graz", ea="Lehre", os="aus")]
        page = self.lade(jobs, "#olehre=1&ea=Praktikum")
        page.click("#tabs [data-t=Lehre]")
        self.assertEqual(set(self.karten(page)), {"Bund::l", "Bund::q", "Bund::a"})  # störende Filter sind aus
        self.assertIn("3", page.locator("#tabs [data-t=Lehre] b").inner_text())
        self.assertTrue(page.locator("#lehreHint").is_visible())
        page.reload()
        self.assertEqual(len(self.karten(page)), 3)  # die Adresse merkt sich die Ansicht
        page.click("#tabs [data-t=Alle]")
        self.assertEqual(len(self.karten(page)), 5)
        self.assertFalse(page.locator("#lehreHint").is_visible())
        self.assertEqual(self.fehler, [])

    def test_lehrstelle_zeigt_einkommen_dauer_beginn_und_alter(self) -> None:
        page = self.lade([stelle("l", **self.LEHRE, leh={**self.LEH, "ab": 15, "bis": 17})])
        text = " ".join((page.locator("#cards article").text_content() or "").split())
        for teil in ("1. Lehrjahr€ 1.102,60", "2. Lehrjahr€ 1.300,80", "3. Lehrjahr€ 1.527,40", "Ausbildungsdauer3 Jahre", "Start01.09.2027",
                     "Alterab 15 Jahren, höchstens 17 Jahre", "Dauerbefristet"):
            self.assertIn(teil, text)
        self.assertEqual(text.count("1.102,60"), 1)  # das Abzeichen mit dem 1. Lehrjahr wäre doppelt

    def test_lehrstelle_ohne_angaben_zeigt_keine_leeren_felder(self) -> None:
        page = self.lade([stelle("l", **self.LEHRE)])
        text = page.locator("#cards article").text_content() or ""
        for wort in ("Lehrjahr€", "Ausbildungsdauer", "Start", "Alter"):
            self.assertNotIn(wort, text)
        self.assertIn("€ 1.102,60 (1. Lehrjahr)", text)

    def test_jedes_alter_steht_auf_der_karte(self) -> None:
        page = self.lade([stelle("l", **self.LEHRE, erw=True, leh={"jedes": True})], "#ea=Erwachsenenlehre")
        self.assertIn("jedes Alter willkommen", page.locator("#cards article").text_content() or "")

    def test_lehrangaben_in_kompakter_liste_und_im_vergleich(self) -> None:
        page = self.lade([stelle("l", **self.LEHRE, leh=self.LEH), stelle("m", **self.LEHRE)])
        for nr in (0, 1):
            page.locator("#cards [data-act=cmp]").nth(nr).click()
        page.click("#cmpOpen")
        self.assertIn("3. Lehrjahr € 1.527,40", page.locator("#cmpBody").inner_text())
        page.keyboard.press("Escape")
        page.locator("[data-vw=compact]").click()
        self.assertIn("1. Lehrjahr € 1.102,60 · 2. Lehrjahr € 1.300,80 · 3. Lehrjahr € 1.527,40 · Dauer 3 Jahre · Start 01.09.2027",
                      page.locator("#cards .crow-leh").text_content() or "")

    def test_ansicht_lehre_passt_auf_das_handy(self) -> None:
        lj = [[n, "1.885,52"] for n in (1, 2, 3, 4)]
        page = self.lade([stelle("l", **self.LEHRE, leh={**self.LEH, "lj": lj})], "#tr=Lehre")
        page.set_viewport_size({"width": 360, "height": 800})
        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 360)
        self.assertTrue(page.locator("#cards .lj").evaluate("e => e.scrollWidth <= e.clientWidth"))

    def handy(self, breite: int = 390, jobs: list[dict[str, object]] | None = None) -> Page:
        page = self.lade(jobs)
        page.set_viewport_size({"width": breite, "height": 780})
        return page

    def test_handy_zeigt_die_erste_stelle_ohne_scrollen(self) -> None:
        for breite in (360, 390, 480):
            with self.subTest(breite=breite):
                page = self.handy(breite)
                self.assertLess(page.locator("#cards article").first.bounding_box()["y"], 500)
                self.assertTrue(page.locator("#tabs").is_visible())
                self.assertFalse(page.locator("#quickBar").is_visible())
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), breite)

    def test_handy_titel_ist_ganz_lesbar(self) -> None:
        for breite in (360, 390, 480):
            with self.subTest(breite=breite):
                page = self.handy(breite)
                self.assertTrue(page.locator(".brand h1").evaluate("e => e.scrollWidth <= e.clientWidth"))
                titel, knoepfe = (page.locator(s).bounding_box() for s in (".brand", ".top-utils"))
                self.assertLessEqual(titel["x"] + titel["width"], knoepfe["x"])

    def test_handy_filterknopf_oeffnet_alle_filter(self) -> None:
        page = self.handy(jobs=[stelle("l", ea="Lehre"), stelle("r")])
        page.click("#btnFilt")
        for wahl in ("#quickBar", "#eaBar", "#catBar", "#btnEmpPanel", "#collar", "#jfMatcherTog"):
            self.assertTrue(page.locator(wahl).is_visible(), wahl)
        page.click("#eaBar [data-ea=Lehre]")
        page.click("#sheetApply")
        self.assertFalse(page.locator("#eaBar").is_visible())
        self.assertEqual(self.karten(page), ["Bund::l"])
        self.assertEqual(page.locator("#filtCnt").inner_text(), "1")
        self.assertEqual(self.fehler, [])

    def test_pc_zeigt_die_filter_weiter_neben_der_liste(self) -> None:
        page = self.lade([stelle("b1")])
        page.set_viewport_size({"width": 1400, "height": 900})
        for wahl in ("#quickBar", "#eaBar", "#catBar", "#collar", "#jfMatcherTog"):
            self.assertTrue(page.locator(wahl).is_visible(), wahl)

    def test_filter_eu_sne_erscheint_nur_wenn_er_etwas_ausblendet(self) -> None:
        sne = dict(tr="EU", t="Seconded National Expert (SNE)")
        knopf = "#quickBar [data-qf=nosne]"
        self.assertEqual(self.lade([stelle("b1"), stelle("eu-1", **sne, os="aus")]).locator(knopf).count(), 0)
        page = self.lade([stelle("b1"), stelle("eu-1", **sne)])
        self.assertEqual(page.locator(knopf + " b").inner_text(), "1")
        page.click(knopf)
        self.assertEqual(self.karten(page), ["Bund::b1"])
        self.assertEqual(self.lade([stelle("b1")], "#nosne=1").locator(knopf).count(), 1)  # aktiver Filter bleibt abwählbar

    def oeffi(self, **felder: object) -> list[str]:
        return self.lade([stelle("x", **felder)]).locator("#cards .jf-transit").all_inner_texts()

    def oeffi_ziel(self, **felder: object) -> tuple[str, str]:
        """Ziel im Google-Maps-Link und Text des Dialogs."""
        page = self.lade([stelle("x", **felder)])
        page.click("#cards .jf-transit")
        ziel = parse_qs(urlsplit(page.get_attribute("#jfGmaps", "href") or "").query)["destination"][0]
        return ziel, page.locator("#jfInfoDlg").inner_text()

    def test_oeffi_hinweis_mit_postleitzahl_oder_wien_im_ort(self) -> None:
        self.assertEqual(self.oeffi(o="1230 Wien, Halban-Kurz-Straße 11"), ["🚇 1230 Wien"])
        self.assertEqual(self.oeffi(o="Wien"), ["🚇 Wien"])
        self.assertEqual(self.oeffi(o="Vienna, Austria"), ["🚇 Wien"])
        self.assertEqual(self.oeffi(o="Linz, Wien"), ["🚇 Wien"])
        self.assertEqual(self.oeffi(o="Gasse 6, 1210 Wien, Straße 2, 1100 Wien"), ["🚇 Wien"])

    def test_oeffi_hinweis_fehlt_ohne_wien_im_ort(self) -> None:
        self.assertEqual(self.oeffi(d="Stadt Wien", g="Wien Energie", o="3 Standorte verfügbar"), [])
        self.assertEqual(self.oeffi(d="Stadt Wien", g="Wien Energie", o="", os="unklar"), [])

    def test_oeffi_hinweis_nennt_nie_die_zentrale(self) -> None:
        self.assertEqual(self.oeffi(d="ÖBB-Infrastruktur AG", o="Wien-Leopoldstadt, Wien, Österreich"), ["🚇 Wien"])
        self.assertEqual(self.oeffi_ziel(d="FMA", g="Finanzmarktaufsicht", o="Wien")[0], "Wien")

    def test_oeffi_ziel_ist_der_ort_aus_dem_inserat(self) -> None:
        for ort in ("1230 Wien, Halban-Kurz-Straße 11", "Wien-Leopoldstadt, Wien, Österreich", "Wien (Spittelauer Lände 45)"):
            self.assertEqual(self.oeffi_ziel(o=ort)[0], ort)

    def test_oeffi_ziel_ist_wien_bei_mehreren_orten(self) -> None:
        for ort in ("Linz, Wien", "Wien (+4 weitere)", "1030 Wien, 5020 Salzburg"):
            self.assertEqual(self.oeffi_ziel(o=ort)[0], "Wien, Österreich")

    def test_oeffi_dialog_sagt_wenn_die_adresse_fehlt(self) -> None:
        self.assertIn("nennt keine genaue Adresse", self.oeffi_ziel(o="Wien")[1])
        self.assertNotIn("nennt keine genaue Adresse", self.oeffi_ziel(o="1230 Wien, Halban-Kurz-Straße 11")[1])

    def test_shortlist_link_gilt_auch_nach_neuer_nummerierung(self) -> None:
        a, b = "https://example.org/a?gh_jid=1&x=2", "https://example.org/b"
        page = self.lade([stelle("ai0", tr=KI, l=a), stelle("ai1", tr=KI, l=b), stelle("b1")])
        page.evaluate("navigator.clipboard.writeText = t => { window.kopiert = t; return Promise.resolve(); }"
                      if page.evaluate("!!navigator.clipboard") else
                      "document.execCommand = () => { window.kopiert = document.activeElement.value; return true; }")
        for uk in (a, "Bund::b1"):
            page.locator(f'article[data-uk="{uk}"] [data-act="saved"]').click()
        page.click("#btnShareShortlist")
        link = page.evaluate("window.kopiert")
        # Am nächsten Tag steht eine neue Stelle vorn, die Nummern rücken weiter.
        neu = [stelle("ai0", tr=KI, l="https://example.org/neu"), stelle("ai1", tr=KI, l=a, os="aus"), stelle("ai2", tr=KI, l=b), stelle("b1")]
        page2 = self.lade(neu, "#" + link.split("#", 1)[1])
        self.assertEqual(sorted(self.karten(page2)), sorted([a, "Bund::b1"]))

    def test_alter_shortlist_link_zeigt_keine_falsche_stelle(self) -> None:
        page = self.lade([stelle("ai0", tr=KI), stelle("b1"), stelle("b2")], "#shortlist=ai0,b1")
        self.assertEqual(self.karten(page), ["Bund::b1"])

    def test_nur_webadressen_werden_zu_links(self) -> None:
        boese = "javascript:window.x=1"
        page = self.lade([stelle("b1", l=boese, l2=boese), stelle("b2", l="https://example.org/b2", l2="https://example.org/direkt")])
        hrefs = "a => a.map(x => x.getAttribute('href')).filter(h => h !== null)"
        self.assertEqual(sorted(page.locator("#cards a").evaluate_all(hrefs)), ["https://example.org/b2", "https://example.org/direkt"])
        self.assertIn("Stelle b1", page.locator('article[data-uk="Bund::b1"]').text_content())
        for uk in ("b1", "b2"):
            page.locator(f'article[data-uk="Bund::{uk}"] [data-act="cmp"]').click()
        page.click("#cmpOpen")
        self.assertEqual(page.locator("#cmpBody a").evaluate_all(hrefs), ["https://example.org/b2"])
        page.keyboard.press("Escape")
        page.click('[data-vw="compact"]')
        self.assertEqual(page.locator("#cards a").evaluate_all(hrefs), ["https://example.org/b2"])

    def test_flagge_ist_fuer_vorleseprogramme_ein_bild_mit_namen(self) -> None:
        page = self.lade([stelle("b1", tr="EU")])
        self.assertGreater(page.locator("#cards").get_by_role("img", name="Österreich").count(), 0)

    def fakten(self, **felder: object) -> dict[str, str]:
        """Angaben der Karte (dt → dd) für eine einzelne Stelle."""
        return self.lade([stelle("b1", **felder)]).locator("#cards article .facts > div").evaluate_all(
            "d => Object.fromEntries(d.map(x => [x.querySelector('dt').textContent, x.querySelector('dd').textContent]))")

    def test_karte_nennt_veroeffentlichung_und_aufnahme_in_die_app(self) -> None:
        fakten = self.fakten(pd="2026-12-01", fs="2026-12-14")
        self.assertIn("01.12.2026", fakten["Veröffentlichung"])
        self.assertEqual(fakten["In der App seit"], "14.12.2026")

    def test_karte_ohne_veroeffentlichungsdatum_nennt_die_aufnahme_nur_einmal(self) -> None:
        fakten = self.fakten(fs="2026-12-14")
        self.assertEqual(fakten["Veröffentlichung"], "unbekannt")
        self.assertEqual(fakten["In der App seit"], "14.12.2026")

    def test_karte_ohne_erfassungsdatum_laesst_die_angabe_weg(self) -> None:
        self.assertNotIn("In der App seit", self.fakten(pd="2026-12-01", fs=""))

    def test_neu_abzeichen_wiederholt_das_datum_nicht(self) -> None:
        page = self.lade([stelle("b1", fs="2026-12-14"), stelle("b2", fs="2026-12-14", pd="2026-11-01")])
        self.assertEqual(sorted(page.locator("#cards .c-top > .nb, #cards .c-top > .bd").all_text_contents()), ["neu", "neu erfasst"])

    def test_kompakte_liste_nennt_die_aufnahme_in_die_app(self) -> None:
        page = self.lade([stelle("b1", pd="2026-12-01", fs="2026-12-14"), stelle("b2", fs="2026-12-15"), stelle("b3", fs="")])
        page.click('[data-vw="compact"]')
        # text_content statt inner_text: .crow hat content-visibility:auto, inner_text ist bis zum ersten Zeichnen leer
        zeile = {uk: page.locator(f'article.crow[data-uk="Bund::{uk}"]').text_content() for uk in ("b1", "b2", "b3")}
        self.assertIn("in App seit 14.12.", zeile["b1"])
        self.assertEqual(zeile["b2"].count("15.12."), 1)
        self.assertNotIn("in App seit", zeile["b3"])

    def test_vergleich_nennt_die_aufnahme_in_die_app(self) -> None:
        page = self.lade([stelle("b1", fs="2026-12-14"), stelle("b2", fs="")])
        for uk in ("b1", "b2"):
            page.locator(f'article[data-uk="Bund::{uk}"] [data-act="cmp"]').click()
        page.click("#cmpOpen")
        zeile = page.locator("#cmpBody tr", has=page.locator("th", has_text="In der App seit"))
        self.assertEqual(sorted(zeile.locator("td").all_inner_texts()), ["14.12.2026", "–"])

    def test_ohne_lehre_chip_entfernt_nur_ohne_lehre(self) -> None:
        page = self.lade([stelle("b1", ea="Lehre"), stelle("b2", ea="")], "#tr=Lehre&olehre=1")
        page.locator('#act button[data-clr="nolehre"]').click()
        params = parse_qs(urlsplit(page.url).fragment)
        self.assertEqual(params.get("tr"), ["Lehre"])
        self.assertNotIn("olehre", params)

    def test_reset_setzt_skill_matcher_komplett_zurueck(self) -> None:
        page = self.lade([stelle("b1", t="Projektmanagement Referent"), stelle("b2", t="Sachbearbeitung")])
        page.click("#jfMatcherTog")
        page.locator("#jfSkList button", has_text="Projektmanagement").click()
        only_btn = page.locator('#jfMatcherBody button[data-act="only"]')
        only_btn.click()
        self.assertEqual(self.karten(page), ["Bund::b1"])
        self.assertFalse(page.locator("#btnReset").is_disabled())
        page.click("#btnReset")
        self.assertEqual(only_btn.get_attribute("aria-pressed"), "false")
        self.assertEqual(sorted(self.karten(page)), ["Bund::b1", "Bund::b2"])
        self.assertEqual(page.locator("#jfMatcherMeta").inner_text(), "1 Skill")
        self.assertEqual(page.locator(".jf-match").count(), 1)
        self.assertTrue(page.locator("#btnReset").is_disabled())

    def test_emp_panel_meta_entspricht_sichtbaren_kategorien(self) -> None:
        page = self.lade(None)
        meta = page.locator("#empPanelMeta").inner_text()
        page.click("#btnEmpPanel")
        cats = page.locator("#empList .emp-cat").count()
        self.assertEqual(meta, f"{cats} Kategorien")

    def test_hist_dialog_clippt_nicht_am_desktop(self) -> None:
        page = self.lade(None)
        page.set_viewport_size({"width": 1440, "height": 900})
        page.click("#btnHist")
        page.wait_for_selector("#histDlg[open]")
        sizes = page.evaluate("""() => {
            const w = document.querySelector('#histDlg .tbl-wrap');
            const t = document.querySelector('#histDlg .histtbl');
            return { wrap: w.clientWidth, table: t.scrollWidth };
        }""")
        self.assertLessEqual(sizes["table"], sizes["wrap"] + 1)

    def test_sal_badge_dedupliziert_rivit(self) -> None:
        page = self.lade([stelle("b1", sal="RIVIT 3 € 6.004,70 brutto · RIVIT 3")])
        badge = page.locator("#cards .sal-b").inner_text()
        self.assertEqual(badge, "RIVIT 3 € 6.004,70 brutto")

    def test_ladefehler_zeigt_dateiauswahl_ohne_exception(self) -> None:
        context = self.browser.new_context()
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(WARTEN_MS)
        fehler: list[str] = []
        page.on("pageerror", lambda e: fehler.append(str(e)))

        def antwort(route: Route) -> None:
            url = urlsplit(route.request.url)
            if url.netloc != urlsplit(SEITE).netloc:
                return route.fulfill(status=200, content_type="text/css", body="")
            pfad = unquote(url.path).lstrip("/") or "index.html"
            if pfad in ("jobs.json", "jobs-data.js"):
                return route.fulfill(status=404, body="missing")
            datei = REPO / pfad
            if not datei.is_file():
                return route.fulfill(status=404, body="")
            mime = mimetypes.guess_type(datei.name)[0] or "application/octet-stream"
            return route.fulfill(status=200, content_type=mime, body=datei.read_bytes())

        page.route("**/*", antwort)
        page.goto(SEITE)
        page.wait_for_selector("#btnPickJobs")
        self.assertEqual(fehler, [])


if __name__ == "__main__":
    unittest.main()
