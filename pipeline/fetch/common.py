"""Gemeinsame Hilfen für die Abruf-Skripte: HTTP, Browser (Playwright), Datum, Parser für Karriereportale.

Alles hier ist deterministisch: keine KI, keine Schätzung. Was eine Quelle nicht liefert, bleibt leer.
"""
from __future__ import annotations

import datetime
import json
import pathlib
import re
import time
import urllib.parse
import urllib.robotparser
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

VIE = ZoneInfo("Europe/Vienna")
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36 "
      "Stellenuebersicht-privat (GitHub Actions)")
JS_DIR = pathlib.Path(__file__).with_name("js")


class SourceError(RuntimeError):
    """Eine Quelle hat nicht das erwartete Ergebnis geliefert. Der Lauf überspringt die Quelle und ändert ihre Daten nicht."""


def today() -> str:
    return datetime.datetime.now(VIE).date().isoformat()


def clean(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def dmy(d: datetime.date | None) -> str:
    return d.strftime("%d.%m.%Y") if d else ""


MON_EN = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
MON_DE = {"jän": 1, "jan": 1, "feb": 2, "mär": 3, "mar": 3, "apr": 4, "mai": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "okt": 10, "nov": 11, "dez": 12}


def parse_date(s) -> datetime.date | None:
    """Datum in gängigen Schreibweisen -> date. Unklare Werte -> None (nicht raten)."""
    s = clean(s)
    if not s:
        return None
    m = re.search(r"(\d{4})-(\d\d)-(\d\d)", s)
    if m:
        return _mk(int(m[1]), int(m[2]), int(m[3]))
    m = re.search(r"\b(\d{1,2})\.\s?(\d{1,2})\.\s?(\d{4})\b", s)
    if m:
        return _mk(int(m[3]), int(m[2]), int(m[1]))
    m = re.search(r"\b(\d{1,2})[-\s]([A-Za-zäÄ]{3})[a-zäÄ]*\.?[-\s,]+(\d{4})\b", s)  # 04-Jan-2027, 4 January 2027
    if m:
        mo = MON_EN.get(m[2].lower()) or MON_DE.get(m[2].lower())
        if mo:
            return _mk(int(m[3]), mo, int(m[1]))
    m = re.search(r"\b(\d{1,2})\.\s?([A-Za-zäÄ]{3})[a-zäÄ]*\s+(\d{4})\b", s)  # 4. Jänner 2027
    if m:
        mo = MON_DE.get(m[2].lower()[:3])
        if mo:
            return _mk(int(m[3]), mo, int(m[1]))
    m = re.search(r"\b([A-Za-z]{3})[a-z]*\.? (\d{1,2}), (\d{4})\b", s)  # January 4, 2027
    if m and MON_EN.get(m[1].lower()):
        return _mk(int(m[3]), MON_EN[m[1].lower()], int(m[2]))
    return None


def _mk(y, m, d):
    try:
        return datetime.date(y, m, d)
    except ValueError:
        return None


def iso_vienna(ts) -> str:
    """ISO-Zeitstempel/Epoch-ms -> Wiener Kalendertag YYYY-MM-DD; '' bei unbekanntem Format."""
    if ts in (None, ""):
        return ""
    try:
        if isinstance(ts, (int, float)) or re.fullmatch(r"\d{11,}", str(ts)):
            t = datetime.datetime.fromtimestamp(int(ts) / 1000, datetime.timezone.utc)
        else:
            t = datetime.datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
            if t.tzinfo is None:
                return t.date().isoformat()
        return t.astimezone(VIE).date().isoformat()
    except (ValueError, OverflowError):
        d = parse_date(ts)
        return d.isoformat() if d else ""


class Http:
    """requests mit festen Kopfzeilen, Wiederholung bei Netzfehlern und robots.txt-Prüfung je Host."""

    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": UA, "Accept-Language": "de-AT,de;q=0.9,en;q=0.8"})
        self._robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}

    def allowed(self, url: str) -> bool:
        p = urllib.parse.urlsplit(url)
        host = f"{p.scheme}://{p.netloc}"
        if host not in self._robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                r = self.s.get(host + "/robots.txt", timeout=20)
                rp.parse(r.text.splitlines() if r.status_code == 200 else [])
            except requests.RequestException:
                rp.parse([])
            self._robots[host] = rp
        return self._robots[host].can_fetch("*", url)

    def get(self, url, *, check_robots=True, tries=3, **kw) -> requests.Response:
        return self._req("GET", url, check_robots, tries, **kw)

    def post(self, url, *, check_robots=True, tries=3, **kw) -> requests.Response:
        return self._req("POST", url, check_robots, tries, **kw)

    def _req(self, meth, url, check_robots, tries, **kw):
        if check_robots and not self.allowed(url):
            raise SourceError(f"robots.txt sperrt {url}")
        kw.setdefault("timeout", 45)
        last = None
        for i in range(tries):
            try:
                r = self.s.request(meth, url, **kw)
                if r.status_code >= 500 or r.status_code == 429:
                    last = SourceError(f"HTTP {r.status_code} bei {url}")
                    time.sleep(3 * (i + 1))
                    continue
                if r.status_code >= 400:
                    raise SourceError(f"HTTP {r.status_code} bei {url}")
                return r
            except requests.RequestException as e:
                last = SourceError(f"Netzfehler bei {url}: {e}")
                time.sleep(3 * (i + 1))
        raise last

    def soup(self, url, **kw) -> BeautifulSoup:
        r = self.get(url, **kw)
        return BeautifulSoup(r.content, "lxml")

    def json(self, url, **kw):
        return self.get(url, **kw).json()


class Browser:
    """Ein Headless-Chromium (Playwright) für Quellen, die nur im Browser funktionieren.
    Wird erst beim ersten Bedarf gestartet."""

    def __init__(self):
        self._pw = self._b = self._ctx = None

    def page(self, url: str, wait_ms: int = 4000):
        if self._ctx is None:
            from playwright.sync_api import sync_playwright
            self._pw = sync_playwright().start()
            self._b = self._pw.chromium.launch()
            self._ctx = self._b.new_context(locale="de-AT", timezone_id="Europe/Vienna", user_agent=UA)
        pg = self._ctx.new_page()
        pg.set_default_timeout(120_000)
        pg.goto(url, wait_until="domcontentloaded", timeout=90_000)
        pg.wait_for_timeout(wait_ms)
        dismiss_consent(pg)
        return pg

    def close(self):
        if self._b:
            self._b.close()
        if self._pw:
            self._pw.stop()


# Cookie-Fenster, die Klicks auf der Seite blockieren (z. B. ORF seit 19.12.2026: Didomi).
# Wir lehnen ab (datensparsam). Kein Fenster -> nichts tun.
CONSENT_REJECT = ("#didomi-notice-disagree-button", ".didomi-continue-without-agreeing",
                  "#onetrust-reject-all-handler", "#CybotCookiebotDialogBodyButtonDecline")


def dismiss_consent(page, wait_s: float = 4) -> str:
    """Cookie-Fenster schließen: Ablehnen-Knopf klicken, sonst Didomi-API (setUserDisagreeToAll).
    Gibt zurück, was getan wurde ('' = kein Fenster). Wirft nie: blockiert ein Fenster trotzdem, scheitert die Quelle
    später mit ihrer eigenen Meldung."""
    t0, done = time.time(), ""
    while not done and time.time() - t0 < wait_s:  # Fenster kann verzögert erscheinen
        try:
            for sel in CONSENT_REJECT:
                b = page.query_selector(sel)
                if b and b.is_visible():
                    b.click(timeout=5000)
                    done = sel
                    break
            if not done and page.evaluate("() => !!(window.Didomi && window.Didomi.notice && window.Didomi.notice.isVisible())"):
                page.evaluate("() => window.Didomi.setUserDisagreeToAll()")
                done = "Didomi.setUserDisagreeToAll"
        except Exception:  # Seite lädt gerade neu o. Ä.: nächster Versuch
            pass
        if not done:
            page.wait_for_timeout(1000)
    if done:
        page.wait_for_timeout(1500)
    return done


def js(name: str) -> str:
    """Snippet aus pipeline/fetch/js als Funktionsausdruck mit dem Argument __NEW__."""
    body = (JS_DIR / f"{name}.js").read_text(encoding="utf-8")
    body = "\n".join(l for l in body.splitlines() if not l.startswith("//")).strip()
    return "(__NEW__) => " + body


def poll(page, expr: str, done_key: str = "done", timeout_s: int = 600, every_s: float = 5):
    """Status eines im Tab laufenden Snippets abfragen, bis done wahr ist."""
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        st = page.evaluate(expr)
        if st and st.get(done_key):
            return st
        time.sleep(every_s)
    raise SourceError(f"Zeitüberschreitung nach {timeout_s} s: {expr}")


# ---------- Parser für verbreitete Karriereportale ----------

def successfactors(http: Http, base: str, query: str = "/search/?q=", page_size_hint: int = 25, max_pages: int = 60):
    """SAP SuccessFactors Career Site (tr.data-row). Liefert Dicts {id, t, l, o, dept, fac, date, shift}.
    Bricht ab, wenn die gemeldete Gesamtzahl („Ergebnisse 1 – 25 von N“) nicht erreicht wird."""
    out, total, start = {}, None, 0
    sep = "&" if "?" in query else "?"
    for _ in range(max_pages):
        url = base + query + (f"{sep}startrow={start}" if start else "")
        s = http.soup(url)
        lab = s.select_one(".paginationLabel")
        m = re.search(r"(?:von|of)\s+([\d.,]+)", lab.get_text(" ", strip=True)) if lab else \
            re.search(r"Es werden \d+ bis \d+ von ([\d.,]+) Stellen angezeigt", s.get_text(" "))
        if m:
            total = int(re.sub(r"[.,]", "", m[1]))
        rows = s.select("tr.data-row")
        if not rows:  # andere Vorlage (Kacheln): je Stelle ein eigener Block um den Titel-Link
            seen = set()
            for a in s.select("a.jobTitle-link[href]"):
                if a["href"] not in seen:
                    seen.add(a["href"]); rows.append(a.find_parent(["li", "tr", "article"]) or a.parent)
        if not rows:
            break
        for r in rows:
            a = r.select_one("a.jobTitle-link[href]") or (r if r.name == "a" else None)
            if not a:
                continue
            href = urllib.parse.urljoin(base, a["href"])
            m = re.search(r"/(\d{6,})/?$", href) or re.search(r"/(\d+)(?:-[a-z]{2}_[A-Z]{2})?/?$", href)
            jid = m[1] if m else href
            g = lambda c: clean(r.select_one(f"td .{c}, span.{c}").get_text(" ", strip=True)) if r.select_one(f"td .{c}, span.{c}") else ""
            out[jid] = dict(id=jid, t=clean(a.get_text()), l=href, o=g("jobLocation"), dept=g("jobDepartment"),
                            fac=g("jobFacility"), date=g("jobDate"), shift=g("jobShifttype"))
        start += len(rows)
        if total is not None and start >= total:
            break
    if total is None:
        raise SourceError(f"{base}: Gesamtzahl nicht lesbar")
    if len(out) != total:
        raise SourceError(f"{base}: {len(out)} Stellen gelesen, Portal meldet {total}")
    return list(out.values())


def jsonld_jobposting(html: str) -> dict:
    s = BeautifulSoup(html, "lxml")
    for sc in s.select('script[type="application/ld+json"]'):
        try:
            o = json.loads(sc.string or sc.get_text())
        except (json.JSONDecodeError, TypeError):
            continue
        for x in (o if isinstance(o, list) else o.get("@graph", [o]) if isinstance(o, dict) else []):
            if isinstance(x, dict) and x.get("@type") == "JobPosting":
                return x
    return {}
