"""Tests: Detailseiten des EU-Portals (js/eu_detail.js) in Chromium, ohne Netz.

Ein anderes Chromium wählt die Umgebungsvariable CHROMIUM_PATH.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
from unittest import mock

from playwright.sync_api import Route, sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fetch import portals  # noqa: E402
from fetch.common import SourceError  # noqa: E402

PORTAL = "https://eu.test"  # Chromium baut die Verbindung schon vor der abgefangenen Antwort auf: darum nie der echte Server
LISTE, FEED = "<main><h1>Jobs</h1></main>", "<rss><channel></channel></rss>"
STELLE = "<main><h1>Policy Officer</h1><p>Location: Vienna</p></main>"
FEHLERSEITE = "<main><h1>Service unavailable</h1></main>"


class EuDetail(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        cls.addClassCleanup(cls.browser.close)

    def lies(self, stellen: dict[str, tuple[int, str]]) -> list[list[str] | dict[str, str]]:
        """eu_details mit vorgegebenen Antworten (Status, HTML) je Stelle ausführen."""
        page = self.browser.new_page()
        self.addCleanup(page.close)

        def antwort(route: Route) -> None:
            pfad = route.request.url.removeprefix(PORTAL)
            if pfad.startswith("/node/"):
                return route.fulfill(content_type="text/xml", body=FEED)
            status, html = stellen.get(pfad.removeprefix("/jobs/"), (200, LISTE))
            if not status:
                return route.abort()
            route.fulfill(status=status, content_type="text/html", body=html)

        page.route("**/*", antwort)
        page.goto(f"{PORTAL}/jobs_en")
        with mock.patch.dict(portals._pages, {portals.EU_URL: page}):
            return [json.loads(z) for z in portals.eu_details(None, list(stellen)).splitlines()]

    def test_stelle_wird_gelesen(self) -> None:
        [zeile] = self.lies({"policy-officer": (200, STELLE)})
        self.assertEqual((zeile[0], zeile[3], zeile[9]), ("Policy Officer", "Vienna", "policy-officer"))

    def test_fehlerseite_wird_nie_zur_stelle(self) -> None:
        for status in (429, 503, 403, 404):
            with self.subTest(status=status):
                kaputt, gut = self.lies({"kaputt": (status, FEHLERSEITE), "policy-officer": (200, STELLE)})
                self.assertEqual(kaputt, {"k": "kaputt", "fehler": f"HTTP {status} bei {PORTAL}/jobs/kaputt"})
                self.assertEqual(gut[0], "Policy Officer")

    def test_seite_ohne_titel_wird_nie_zur_stelle(self) -> None:
        [zeile] = self.lies({"leer": (200, "<main></main>")})
        self.assertEqual(zeile, {"k": "leer", "fehler": f"ohne Titel: {PORTAL}/jobs/leer"})

    def test_abgebrochene_verbindung_ueberspringt_die_quelle(self) -> None:
        with self.assertRaisesRegex(SourceError, "EU-Details: .*Failed to fetch"):
            self.lies({"weg": (0, "")})


if __name__ == "__main__":
    unittest.main()
