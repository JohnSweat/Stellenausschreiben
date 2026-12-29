"""Gemeinsame Hilfen für die Abruf-Skripte: HTTP, Browser (Playwright), Datum, Parser für Karriereportale.

Alles hier ist deterministisch: keine KI, keine Schätzung. Was eine Quelle nicht liefert, bleibt leer.
"""
from __future__ import annotations

import datetime
import html
import json
import pathlib
import re
import threading
import time
import urllib.parse
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

from . import robots

VIE = ZoneInfo("Europe/Vienna")
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36 "
      "Stellenuebersicht-privat (GitHub Actions)")
JS_DIR = pathlib.Path(__file__).with_name("js")


class SourceError(RuntimeError):
    """Eine Quelle hat nicht das erwartete Ergebnis geliefert. Der Lauf überspringt die Quelle und ändert ihre Daten nicht."""


# Quellen, deren Gesamtzahl im laufenden Abruf geprüft wurde (gefüllt von vollstaendig, gelesen von base.RecordGroup)
BELEGE: list[str] = []


def vollstaendig(name: str, gelesen: int, gemeldet: int | None) -> None:
    """Einzige Prüfung auf Vollständigkeit: gelesene Stellen gegen die Gesamtzahl, die die Quelle selbst nennt.
    Jede Abweichung und jede fehlende Zahl bricht den Abruf ab; die bisherigen Daten bleiben dann unverändert."""
    if gemeldet is None:
        raise SourceError(f"{name}: Gesamtzahl nicht lesbar (gelesen: {gelesen})")
    if gelesen != gemeldet:
        raise SourceError(f"{name}: {gelesen} Stellen gelesen, Seite meldet {gemeldet}")
    BELEGE.append(name)


def zahl(muster: str, text: str) -> int | None:
    """Erste Gruppe des Musters als Zahl („1.234“ -> 1234); None, wenn das Muster fehlt."""
    m = re.search(muster, text or "", re.I)
    return int(re.sub(r"\D", "", m[1])) if m else None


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


class Robots:
    """robots.txt je Host einmal lesen. Eine fehlende Datei (HTTP 4xx) erlaubt alles. Ist sie nicht lesbar (Netzfehler, 429, 5xx),
    ist die Erlaubnis unbekannt: Der Abruf unterbleibt, der Fehler gilt als vorübergehend."""

    VERSUCHE = 3

    def __init__(self):
        self._regeln: dict[str, tuple[robots.Regel, ...]] = {}
        self._schloss = threading.Lock()

    def erlaubt(self, url: str) -> bool:
        p = urllib.parse.urlsplit(url)
        if p.hostname in robots.AUSNAHMEN:
            return True
        host = f"{p.scheme}://{p.netloc}"
        with self._schloss:
            if host not in self._regeln:
                self._regeln[host] = robots.lies(self._lade(host))
        return robots.erlaubt(self._regeln[host], url)

    def pruefe(self, url: str) -> None:
        if not self.erlaubt(url):
            raise SourceError(f"robots.txt sperrt {url}")

    def _lade(self, host: str) -> str:
        grund = ""
        for i in range(self.VERSUCHE):
            if i:
                time.sleep(3 * i)
            try:
                r = requests.get(host + "/robots.txt", headers={"User-Agent": UA}, timeout=20)
            except requests.RequestException as e:
                grund = f"Netzfehler {type(e).__name__}: {str(e)[:300]}"
                continue
            if r.status_code == 429 or r.status_code >= 500:
                grund = f"HTTP {r.status_code}"
                continue
            return r.content.decode("utf-8", "replace") if r.status_code == 200 else ""
        raise SourceError(f"robots.txt von {host} nicht lesbar: {grund}")


class GepruefteSitzung(requests.Session):
    """requests-Sitzung mit festen Kopfzeilen, die vor jedem Abruf robots.txt prüft, auch bei Weiterleitungen."""

    def __init__(self, regeln: Robots):
        super().__init__()
        self.regeln = regeln
        self.headers.update({"User-Agent": UA, "Accept-Language": "de-AT,de;q=0.9,en;q=0.8"})

    def send(self, request, **kw):
        self.regeln.pruefe(request.url)
        return super().send(request, **kw)


class Http:
    """Abrufe mit Wiederholung bei Netzfehlern und robots.txt-Prüfung."""

    def __init__(self):
        self.robots = Robots()
        self.s = GepruefteSitzung(self.robots)

    def get(self, url, *, tries=3, **kw) -> requests.Response:
        return self._req("GET", url, tries, **kw)

    def post(self, url, *, tries=3, **kw) -> requests.Response:
        return self._req("POST", url, tries, **kw)

    def _req(self, meth, url, tries, **kw):
        kw.setdefault("timeout", (15, 45))  # Verbindung, Antwort
        last = None
        for i in range(tries):
            try:
                r = self.s.request(meth, url, **kw)
                if r.status_code >= 500 or r.status_code == 429:
                    last = SourceError(f"HTTP {r.status_code} bei {url}")
                    if i + 1 < tries:
                        time.sleep(wartezeit(r.headers.get("Retry-After"), 3 * (i + 1)))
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


MAX_WARTEN_S = 60  # verlangt ein Server mehr, scheitert der Versuch und der nächste Lauf holt es nach


def wartezeit(retry_after: str | None, sonst: float) -> float:
    """Sekunden bis zum nächsten Versuch: so lange, wie der Server verlangt (Retry-After in Sekunden), höchstens MAX_WARTEN_S."""
    return min(float(retry_after), MAX_WARTEN_S) if (retry_after or "").strip().isdigit() else sonst


class Browser:
    """Ein Headless-Chromium (Playwright) für Quellen, die nur im Browser funktionieren.
    Wird erst beim ersten Bedarf gestartet. Seiten und Datenabrufe, die robots.txt sperrt, lädt er nicht (gesperrt)."""

    DATENABRUF = ("xhr", "fetch")

    def __init__(self, regeln: Robots):
        self._pw = self._b = self._ctx = None
        self.regeln = regeln
        self.gesperrt: list[str] = []

    def _leite(self, route) -> None:
        req = route.request
        pruefen = req.url.startswith("http") and (req.is_navigation_request() or self._daten_der_quelle(req))
        try:
            erlaubt = not pruefen or self.regeln.erlaubt(req.url)
        except SourceError as e:  # Erlaubnis unbekannt: nicht laden. Die Quelle scheitert vorübergehend.
            print(f"  {e}", flush=True)
            return route.abort()
        if not erlaubt:
            self.gesperrt.append(req.url)
            return route.abort()
        route.continue_()

    def _daten_der_quelle(self, req) -> bool:
        """Datenabruf bei derselben Domain wie die Seite; fremde Dienste (z. B. Statistik) prüfen wir nicht."""
        if req.resource_type not in self.DATENABRUF:
            return False
        host = lambda url: (urllib.parse.urlsplit(url).hostname or "").lower().rstrip(".")
        a, b = host(req.url), host(req.frame.page.url)
        return bool(a and b) and (a == b or a.endswith("." + b) or b.endswith("." + a))

    def page(self, url: str, wait_ms: int = 4000):
        if url != "about:blank":
            self.regeln.pruefe(url)
        if self._ctx is None:
            from playwright.sync_api import sync_playwright
            self._pw = sync_playwright().start()
            self._b = self._pw.chromium.launch()
            self._ctx = self._b.new_context(locale="de-AT", timezone_id="Europe/Vienna", user_agent=UA,
                                            service_workers="block")  # ihre Abrufe gingen sonst an _leite vorbei
            self._ctx.route("**/*", self._leite)
        pg = self._ctx.new_page()
        pg.set_default_timeout(120_000)
        pg.goto(url, wait_until="domcontentloaded", timeout=90_000)
        if url != "about:blank":
            self.regeln.pruefe(pg.url)  # Ziel einer Weiterleitung: Playwright leitet es nicht über _leite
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


def warte_auf(pg, bedingung: str, max_s: int = 0) -> bool:
    """Warten, bis die Bedingung (JavaScript-Funktion) auf der Seite gilt, statt eine feste Zeit. False = Zeit abgelaufen:
    Die Quelle prüft danach selbst, was auf der Seite steht."""
    try:
        pg.wait_for_function(bedingung, timeout=(max_s or SEITE_MAX_S) * 1000)
        return True
    except Exception:
        return False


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

def _nur_buchstaben(text: str) -> str:
    return re.sub(r"[\W_]", "", text).casefold()


def ort_im_link(link: str, titel: str) -> str:
    """Ort aus einem SuccessFactors-Link /job/<Ort>-<Titel>[-<PLZ>]/<Nummer>/ (z. B. AK Wien, deren Liste keinen Ort zeigt).
    '' wenn der Titel nicht passt oder kein Ort davor steht."""
    m = re.search(r"/job/([^/?#]+)/\d+/?$", link)
    teile, kern = urllib.parse.unquote(m[1]).split("-") if m else [], _nur_buchstaben(titel)
    if not kern or _nur_buchstaben("".join(teile)).startswith(kern):  # kein Ort vor dem Titel
        return ""
    for i in range(1, len(teile)):
        if _nur_buchstaben("".join(teile[i:])).startswith(kern):
            plz = teile[-1] if re.fullmatch(r"\d{4}", teile[-1]) and not titel.endswith(teile[-1]) else ""
            return f"{plz} {' '.join(teile[:i]).replace('_', '.')}".strip()
    return ""


def _sf_seite(s: BeautifulSoup, base: str):
    """Eine Seite der SuccessFactors-Liste -> (Zeilen, gemeldete Gesamtzahl oder None)."""
    lab = s.select_one(".paginationLabel")
    total = zahl(r"(?:von|of)\s+([\d.,]+)", lab.get_text(" ", strip=True)) if lab else \
        zahl(r"Es werden \d+ bis \d+ von ([\d.,]+) Stellen angezeigt", s.get_text(" "))
    rows = s.select("tr.data-row")
    if not rows:  # andere Vorlage (Kacheln): je Stelle ein eigener Block um den Titel-Link
        seen = set()
        for a in s.select("a.jobTitle-link[href]"):
            if a["href"] not in seen:
                seen.add(a["href"]); rows.append(a.find_parent(["li", "tr", "article"]) or a.parent)
    out = []
    for r in rows:
        a = r.select_one("a.jobTitle-link[href]") or (r if r.name == "a" else None)
        if not a:
            raise SourceError(f"{base}: Zeile ohne Titel-Link – Seite geändert")
        href = urllib.parse.urljoin(base, a["href"])
        m = re.search(r"/(\d{6,})/?$", href) or re.search(r"/(\d+)(?:-[a-z]{2}_[A-Z]{2})?/?$", href)
        g = lambda c: clean(r.select_one(f"td .{c}, span.{c}").get_text(" ", strip=True)) if r.select_one(f"td .{c}, span.{c}") else ""
        out.append(dict(id=m[1] if m else href, t=clean(a.get_text()), l=href, o=g("jobLocation") or ort_im_link(href, clean(a.get_text())), dept=g("jobDepartment"),
                        fac=g("jobFacility"), date=g("jobDate"), shift=g("jobShifttype")))
    return out, total


SF_DURCHGAENGE = 3
SEITE_MAX_S = 90  # gemessen am 22.12.2026 in GitHub Actions: ASFINAG brauchte bis zu 30,0 s


def successfactors(http: Http, base: str, query: str = "/search/?q=", max_pages: int = 60):
    """SAP SuccessFactors Career Site (tr.data-row). Liefert Dicts {id, t, l, o, dept, fac, date, shift}.
    Neue Stellen verschieben die Liste während des Blätterns: Eine Stelle steht dann auf zwei Seiten, eine andere auf keiner
    (Post, 22.12.2026: Gesamtzahl stieg von 431 auf 432, gelesen 430). Nur ein Durchgang ohne Lücke und mit gleicher
    Gesamtzahl auf jeder Seite zählt; sonst beginnt das Skript von vorn, höchstens SF_DURCHGAENGE-mal."""
    sep = "&" if "?" in query else "?"
    for _ in range(SF_DURCHGAENGE):
        out, total, start, geaendert = {}, None, 0, False
        for _ in range(max_pages):
            rows, n = _sf_seite(http.soup(base + query + (f"{sep}startrow={start}" if start else "")), base)
            geaendert = total is not None and n != total
            total = n
            out.update((x["id"], x) for x in rows)
            start += len(rows)
            if geaendert or not rows or total is None or start >= total:
                break
        if not geaendert and len(out) == total:
            break
    if geaendert:
        raise SourceError(f"{base}: Gesamtzahl änderte sich beim Blättern in jedem von {SF_DURCHGAENGE} Durchgängen")
    vollstaendig(base, len(out), total)
    return list(out.values())


# ---------- SuccessFactors Career Site Builder (React-Seite) ----------
# Die Liste holt ihre Stellen aus /services/, das robots.txt sperrt. Sitemap und Stellenseiten sind frei (Nutzer, 25.12.2026).
CSB_KENNUNG = re.compile(r"/job/([^?#]*)/(\d+)-([a-z]{2}_[A-Z]{2})/?$")  # /job/<Titel>/<Stellennummer>-<Sprache>/
CSB_ORT = re.compile(r"(?:Standort\(e\)|Dienstort|Location for Posting)\s*:\s*([^\n]+)")
CSB_PLZ_ORT = re.compile(r"^\d{4} [A-ZÄÖÜ].*$", re.M)  # ASFINAG: je Ort eine Zeile „1030 Wien Austro-Tower“ ohne Beschriftung


def csb_stelle(seite: str, url: str) -> dict:
    """Stellenseite -> {id, sprache, t, o, l}; o ist leer, wenn die Seite keinen Ort nennt."""
    s = BeautifulSoup(seite, "lxml")
    kanonisch = s.select_one('link[rel="canonical"][href]')
    link = urllib.parse.urljoin(url, kanonisch["href"]) if kanonisch else ""
    kennung = CSB_KENNUNG.search(link)
    if not kennung:
        raise SourceError(f"{url}: Stellennummer nicht lesbar (kanonische Adresse {link!r})")
    titel_im_link = _nur_buchstaben(urllib.parse.unquote(kennung[1]))
    koepfe = [clean(h.get_text()) for h in s.select("h1, h2")]
    for x in s(["script", "style"]):
        x.decompose()
    for x in s(["br", "p", "div", "li", "h1", "h2", "h3"]):
        x.append("\n")
    zeilen = [clean(z) for z in s.body.get_text().split("\n")]
    # Nur ein Text, der zum Titel in der Adresse passt: Überschrift, sonst eine ganze Zeile (ASFINAG setzt den Titel nicht als Überschrift).
    titel = next((k for k in koepfe if k and _nur_buchstaben(k).startswith(titel_im_link)), "") or \
        next((z for z in zeilen if z and _nur_buchstaben(z) == titel_im_link), "")
    if not titel:
        raise SourceError(f"{url}: Titel nicht lesbar (Adresse {link!r}, Überschriften {koepfe[:5]}, Text {[z for z in zeilen if z][:60]})")
    text = "\n".join(zeilen)
    beschriftet = CSB_ORT.search(text)
    return {"id": kennung[2], "sprache": kennung[3], "t": titel, "l": link.rstrip("/"),
            "o": clean(beschriftet[1]) if beschriftet else "; ".join(dict.fromkeys(CSB_PLZ_ORT.findall(text))) or ort_im_link(url, titel)}


def csb_jobs(http: Http, base: str) -> list[dict]:
    """Alle Stellen einer Career-Site-Builder-Seite aus der Sitemap. Je Stelle und Sprache steht dort eine Adresse; Deutsch hat Vorrang.
    Die Sitemap nennt keine Gesamtzahl. Eine Stellenseite mit HTTP 404/410 ist offline, jeder andere Fehler bricht ab."""
    sitemap = http.get(urllib.parse.urljoin(base, "/sitemap.xml")).text
    urls = [u for u in map(html.unescape, re.findall(r"<loc>\s*([^<]+?)\s*</loc>", sitemap)) if "/job/" in u]
    if not urls:
        raise SourceError(f"{base}: Sitemap ohne Stellen – nichts geändert")
    stellen = {}
    for url in dict.fromkeys(urls):
        try:
            x = csb_stelle(http.get(url).content.decode("utf-8", "replace"), url)
        except SourceError as e:
            if not re.search(r"HTTP 4(04|10)\b", str(e)):
                raise
            print(f"  Sitemap nennt eine Stelle, die offline ist: {url}", flush=True)
            continue
        if x["id"] not in stellen or x["sprache"].startswith("de"):
            stellen[x["id"]] = x
    if not stellen:
        raise SourceError(f"{base}: keine der {len(urls)} Stellenseiten lesbar – nichts geändert")
    print(f"  {base}: {len(urls)} Adressen in der Sitemap, {len(stellen)} Stellen, ohne Ort: {[x['id'] for x in stellen.values() if not x['o']]}", flush=True)
    return list(stellen.values())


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
