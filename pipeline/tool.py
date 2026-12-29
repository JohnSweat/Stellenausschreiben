#!/usr/bin/env python3
"""Tägliche Aktualisierung von jobs.json (Stellenübersicht).
jobs.json ist die einzige Datenquelle. Jede Quelle wird per Diff aktualisiert:
  ids    SRC                 -> bekannte Schlüssel einer Quelle ausgeben
  diff   SRC cur.txt         -> neue Schlüssel (für den Detail-Snippet) und Anzahl weggefallener
  prune  SRC cur.txt         -> weggefallene Einträge der Quelle aus jobs.json löschen (-> history.json), ls der übrigen setzen
  add    SRC rows.jsonl      -> neue Rohzeilen normalisieren und anhängen (pd aus der Rohzeile, dauer, rp, ls)
  replace SRC rows.(jsonl|tsv) -> alle Einträge der Quelle ersetzen (kleine Quellen)
  update SRC cur.(tsv|jsonl) -> bestehende Datensätze aktualisieren: Frist f (Fristverlängerung), optional Titel t und Ort o
                                (TSV-Zeilen "Schlüssel<TAB>Frist[<TAB>Titel[<TAB>Ort]]" – dieselbe Datei wie für diff/prune)
  finalize YYYY-MM-DD        -> Datum in index.html setzen, p/dauer/pb nachrechnen, Prüfungen, Zusammenfassung
Neue Stellen bekommen fs=<Datum des Laufs> (Umgebungsvariable RUNDATE=YYYY-MM-DD, sonst heutiges Datum);
taucht ein Schlüssel aus history.json wieder auf, gilt dessen fs (sonst pd bzw. ls).
Die Rubrik „Neu“ der Seite zeigt Stellen, deren fs im gewählten Zeitraum liegt UND die kein pd haben oder deren pd höchstens
7 Tage vor fs liegt (sonst Abzeichen „neu erfasst“). Stellen ohne pd aus der Erst-Erfassung einer Quelle zählen nicht als neu.
  list   SRC                 -> Schlüssel | Titel | Frist
  export SRC                 -> vorhandene Datensätze als JSONL (zum Bearbeiten und für replace)
  seen   SRC                 -> ls=<RUNDATE> für alle Einträge einer Quelle (geprüft, unverändert)
  setpd  SRC datei.tsv [--force] -> Veröffentlichungsdatum nachtragen: Zeilen "Schlüssel<TAB>Datum"
                                (Datum als YYYY-MM-DD, dd.mm.yyyy, ISO-Zeitstempel, RSS-Datum; "<=YYYY-MM-DD" setzt pv)
Quellen (SRC): bund, wien, eu, ecb, eib, krypto-manual (Coinfinity, fertige Datensätze), eu-extra (ESMA/Europol/EPPO/FRA, fertige Datensätze), ai, krypto, manual:<Träger> (FMA, OeNB, E-Control, RTR, Statistik Austria, OeBFA, Wohnen & Immobilien; fertige Datensätze)
Schlüssel: bund=GUID, wien=jobId, eu=Slug (ohne _en-Suffix nicht kürzen), ai/krypto=Link (l), krypto-manual=id (coinfinity-<slug>).
Listen-Dateien (cur.txt/cur.tsv): je Zeile ein Schlüssel, optional mit TAB-getrennten Feldern (Frist, Titel, Ort); Zeilen mit # sind
Kommentare, "#total<TAB>N" = von der Quelle gemeldete Gesamtzahl (prune verlangt sie für bund, wien, eu).

Felder zum Veröffentlichungsdatum (alle optional, abwärtskompatibel):
  pd    Veröffentlichungsdatum YYYY-MM-DD, nur wenn von der Quelle belegt
  pv    nur EU-Portal: „spätestens veröffentlicht am“ (Obergrenze), wenn kein genaues Datum belegt ist
  pb    nur EU-Portal: Altersstufe w (≤ 7 Tage), m (≤ 30 Tage), y (≤ 365 Tage), o (älter) – wird von finalize täglich aus pd berechnet
        (bei nur pv: Stufe des Mindestalters, die Seite zeigt dann „mind. X Tage“)
  dauer true bei Dauer-/Daueraufrufen (Regel: is_dauer) – wird von add/replace/finalize gesetzt
  dub   nur EU-Portal: id des weggelassenen Agentur-Datensatzes derselben Stelle (fetch/dubletten.py) – setzt replace eu-extra
  ls    zuletzt gesehen (YYYY-MM-DD) – prune/replace/add/seen setzen es
  rp    Neu-Ausschreibung: Datum (pd, sonst fs, sonst ls) der früheren, inzwischen weggefallenen gleichartigen Stelle aus
        history.json (Regel: find_rp) – setzt add/replace
  os    Ortsstatus wien/remote/unklar/aus (fetch/ortsregel.py) – finalize setzt es täglich; die Seite blendet „aus“ aus
  ea    Einstiegsart Quereinstieg/Ausbildung/Lehre/Trainee/Praktikum, erw = Lehre für Erwachsene (fetch/einstieg.py) – finalize
        setzt beide täglich aus eaq/erwq (Angabe der Quelle) oder aus dem Titel; ohne Beleg ist ea leer
  leh   Angaben zu Lehre/Ausbildung/Quereinstieg: Einkommen je Lehrjahr, Dauer, Beginn, Alter (fetch/lehre.py) – setzt run.py täglich
  orte  Einzelorte von der Detailseite, wenn die Liste nur „N Standorte verfügbar“ nennt (ÖBB)
  p     Profilbezug 0/1/2 (Regel: calc_p) – alle Normalisierer setzen es, finalize ergänzt fehlende Werte
Weggefallene Stellen landen in history.json (Umgebungsvariable HISTORY, Standard history.json im Arbeitsverzeichnis;
im Artifact pipeline/history.json): Liste {key, tr, g, d, t, o, pd, fs, ls, gone, (unit)}; Einträge älter als 180 Tage werden entfernt.
"""
import html, json, re, sys, collections, os, datetime, email.utils
# >>> AGY [2026-12-18] Functional Core für Delta-Abgleich & 2-Tage-Bestätigung einbinden
_TOOL_DIR = os.path.dirname(os.path.abspath(__file__))
if _TOOL_DIR not in sys.path:
    sys.path.insert(0, _TOOL_DIR)
from fetch.dubletten import finde_dubletten
from fetch.einstieg import apply_einstieg, bericht as einstieg_bericht
from fetch.ortsregel import apply_ort, bericht as ort_bericht
from fetch.reconcile import UNBELEGT, clear_miss_flag, reconcile_missing
# <<< AGY
J = os.environ.get("JOBS", "jobs.json")
H = os.environ.get("INDEX", "index.html")
HIST = os.environ.get("HISTORY", "history.json")
HIST_DAYS = 180
PRUNE_MIN = 0.85                      # Referenz-Schwelle (Details in fetch/reconcile.py)
PRUNE_TOTAL = ("bund", "wien", "eu")  # Quellen, die eine Gesamtzahl melden: Abgleich Pflicht
UPDATE_EMPTY_F = ("bund",)            # Quellen, bei denen eine leere Frist in der Liste „ohne Frist (9999)“ bedeutet
BASE_FS = "2026-12-11"                # Beginn der Übersicht: Datensätze ohne fs gelten als seit diesem Tag erfasst
# >>> AGY [2026-12-14] Neue Quellen (Erst-Erfassung 2026-12-14, Big 4 2026-12-16) + Ausschluss-Filter (Pflege, Medizin, Psychologie, Sozialarbeit, Lehramt, Anwalt/Recht)
BASE_FS_TR = {
    "Wohnen & Immobilien": "2026-12-13",
    "FinTech & RegTech": "2026-12-14",
    "Internationale Org.": "2026-12-14",
    "Wiener Stadtwerke": "2026-12-14",
    "AK Wien": "2026-12-14",
    "Schienen-Control": "2026-12-14",
    "AT-Banken": "2026-12-14",
    "ÖBB": "2026-12-14",
    "BRZ": "2026-12-14",
    "Wien Holding": "2026-12-14",
    "ASFINAG": "2026-12-14",
    "Österreichische Post": "2026-12-14",
    "VERBUND": "2026-12-14",
    "ORF": "2026-12-14",
    "Sozialversicherung": "2026-12-14",
    "Big 4": "2026-12-16",
    "Flughafen Wien": "2026-12-17",
    "OMV": "2026-12-17",
    "A1 Telekom Austria": "2026-12-17",
    "Lotterien & Casinos": "2026-12-17",
    "EVN": "2026-12-17",
    "OeSD": "2026-12-17",
    "Münze Österreich": "2026-12-17",
    "waff": "2026-12-22",
    "AMS": "2026-12-22",
    "Lidl": "2026-12-22",
    "Wiener Städtische": "2026-12-22",
}
EXCL_FILE = os.environ.get("EXCLUDED", "excluded.json")
EXCL_CATS = {"Medizin", "Pflege", "Therapie & Labor", "Bildung & Soziales"}
EXCL_B = {"Pflege", "Zahngesundheit", "Sonstige Gesundheitsberufe"}
# Gesundheit/Pflege/Therapie, Sozialarbeit und Unterricht: immer ausgeschlossen
EXCL_TITLE = re.compile(
    r"Krankenpfleg|\bDGKP\b|\bFBKP\b|Pflegekraft|Pflegeassist|Pflegefach|Pflegedienst|Pflegeperson|Heimhilf|Tierpfleg|School Nurses|"
    r"Ärzt|Arzt|ärzt|Chirurg|Psycholog|Psychotherap|Ergotherap|Physiotherap|Logopäd|Diätolog|Radiolog|Orthopt|Biomedizin|Pharmaz|Gesundheitsberuf|Hebamme|Ordinationsassist|OP-Assist|Apothek|Sanitäter|Medizinstudent|"
    r"Zahntechniker|Masseur|Medizinische\S*\s+(?:Fachkraft|Schreibkraft)|Therapieleitung|Operationsassistenz|Operationstechnische|OP-\s*und\s*Gipsassistenz|Gipsassistenz|Sterilisationsassistenz|\bAEMP\b|Famulatur|Anästhesiologie|Intensivmedizin|Arbeitsmedizin|"
    r"Sozialarbeit|"
    r"Lehrer|Lehramt|Lehrperson|Lehrkraft|Lehrbeauftragt|Schulleit|Schulassist|Elementarpädagog|Hortpädagog|Sozialpädagog|Freizeitpädagog|Kindergartenpäd|Professur|\bLecturer\b",
    re.I,
)
# Anwalt/Recht (AGY-Entscheidung): Justiz-Ämter immer ausgeschlossen, juristische Stellen nur ohne Finanz-/AML-Bezug (p = 0)
EXCL_JUSTIZ = re.compile(r"\bAnwalt\b|\bAnwält|Rechtsanwalt|Rechtsanwält|Staatsanwalt|Staatsanwält|Oberstaatsanw|Staatsanwaltschaftliche|Richter:in|Richter/|Richteramts|Rechtspfleger|\bAttorney\b|Litigation", re.I)
EXCL_RECHT = re.compile(r"\bLawyer\b|\bCounsel\b|Jurist|Rechtsabteilung|Rechtsbüro|\bLegal\b|\bLegislation\b|Rechtsangelegenheiten|Rechts-\s*und\s*Grundsatz|Anwaltschaft", re.I)
EXCL_KEEP = re.compile(r"Baumpfleg|Grünanlagenpfleg|Sekretariatskraft|Arztsekretariat|Medizincontrolling|Medizintechni", re.I)
def excl_reason(j):
    """Grund des Ausschlusses oder "" (Pflege/Medizin/Therapie, Unterricht/Sozialarbeit, Justiz, Recht ohne Finanzbezug)."""
    t = j.get("t") or ""
    if EXCL_KEEP.search(t): return ""
    if j.get("c") in EXCL_CATS or (j.get("b") or "") in EXCL_B or EXCL_TITLE.search(t): return "Gesundheit/Unterricht"
    if EXCL_JUSTIZ.search(t): return "Justiz"
    if j.get("c") == "Recht" or EXCL_RECHT.search(t):
        if EXCL_JUSTIZ.search(j.get("g") or ""): return "Justiz"
        p = j.get("p") if j.get("p") is not None else calc_p(j)
        return "" if (p or 0) >= 1 else "Recht ohne Finanzbezug"
    return ""
def is_excluded(j): return bool(excl_reason(j))
def load_excl():
    try:
        with open(EXCL_FILE, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
def save_excl(ex):
    with open(EXCL_FILE, "w", encoding="utf-8") as f:
        json.dump({k: sorted(set(v)) for k, v in sorted(ex.items()) if v}, f, ensure_ascii=False, indent=2)
# <<< AGY

def load():
    with open(J, encoding="utf-8") as f:
        return json.load(f)
def save(d):
    with open(J, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
def load_hist():
    try:
        with open(HIST, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
def save_hist(h, today):
    lim = (datetime.date.fromisoformat(today) - datetime.timedelta(days=HIST_DAYS)).isoformat()
    h = [x for x in h if (x.get("gone") or "") >= lim]
    with open(HIST, "w", encoding="utf-8") as f:
        json.dump(h, f, ensure_ascii=False, indent=0)
    return h
def rundate(): return os.environ.get("RUNDATE") or datetime.date.today().isoformat()

# ---------- Datumswerte ----------
def _last_sunday(y, m):
    d = datetime.date(y, m + 1, 1) - datetime.timedelta(days=1) if m < 12 else datetime.date(y, 12, 31)
    return d - datetime.timedelta(days=(d.weekday() + 1) % 7)
class _EUVienna(datetime.tzinfo):
    """Ersatz ohne Zeitzonendaten: MEZ/MESZ nach EU-Regel (Sommerzeit vom letzten Sonntag im März 01:00 UTC
    bis zum letzten Sonntag im Oktober 01:00 UTC) – keine stille Näherung mit festem UTC+1."""
    def _dst(self, utc):
        y = utc.year
        a = datetime.datetime.combine(_last_sunday(y, 3), datetime.time(1))
        b = datetime.datetime.combine(_last_sunday(y, 10), datetime.time(1))
        return a <= utc.replace(tzinfo=None) < b
    def utcoffset(self, t): return datetime.timedelta(hours=1) + self.dst(t)
    def dst(self, t):  # t ist lokale Zeit; für die Datumsbestimmung wird nur fromutc verwendet
        return datetime.timedelta(hours=1) if t is not None and self._dst(t - datetime.timedelta(hours=1)) else datetime.timedelta(0)
    def tzname(self, t): return "MESZ" if self.dst(t) else "MEZ"
    def fromutc(self, t):
        off = datetime.timedelta(hours=2) if self._dst(t) else datetime.timedelta(hours=1)
        return (t + off).replace(tzinfo=self)
try:
    from zoneinfo import ZoneInfo
    VIE = ZoneInfo("Europe/Vienna")
except Exception:
    VIE = _EUVienna()
def _vie(t):
    """Zeitpunkt -> Wiener Kalendertag. Zeitstempel mit eigenem Offset (≠ UTC) liefern ihr lokales Datum unverändert
    (die Quelle meint diesen Kalendertag, z. B. 2026-06-01T00:00:00+02:00 -> 2026-06-01); UTC/naiv -> Umrechnung nach Wien."""
    if t.tzinfo is not None and t.utcoffset() not in (None, datetime.timedelta(0)):
        return t.date().isoformat()
    if t.tzinfo is None: t = t.replace(tzinfo=datetime.timezone.utc)
    return t.astimezone(VIE).date().isoformat()
def normdate(v):
    """Datum aus der Quelle -> YYYY-MM-DD (Wiener Kalendertag); '' wenn leer/ungültig.
    Erlaubt: YYYY-MM-DD, dd.mm.yyyy, ISO-Zeitstempel mit Zone, /Date(ms)/, Epoch-ms, RSS-Datum (RFC 2822), 'Mon Dec 07 02:00:00 UTC 2026'."""
    if v is None or v == "": return ""
    s = str(v).strip()
    try:
        if re.fullmatch(r"\d{4}-\d\d-\d\d", s): return datetime.date.fromisoformat(s).isoformat()
        m = re.fullmatch(r"(\d{1,2})\.\s?(\d{1,2})\.\s?(\d{4})", s)
        if m: return datetime.date(int(m[3]), int(m[2]), int(m[1])).isoformat()
        m = re.fullmatch(r"/Date\((-?\d+)[^)]*\)/|(\d{11,})", s)
        if m: return _vie(datetime.datetime.fromtimestamp(int(m[1] or m[2]) / 1000, datetime.timezone.utc))
        if re.match(r"\d{4}-\d\d-\d\dT", s):
            t = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
            return _vie(t) if t.tzinfo else t.date().isoformat()
        m = re.fullmatch(r"[A-Z][a-z]{2} ([A-Z][a-z]{2}) (\d\d) (\d\d:\d\d:\d\d) UTC (\d{4})", s)
        if m: return _vie(datetime.datetime.strptime(f"{m[1]} {m[2]} {m[4]} {m[3]}", "%b %d %Y %H:%M:%S"))
        t = email.utils.parsedate_to_datetime(s)
        if t: return _vie(t)
    except (ValueError, TypeError, OverflowError):
        pass
    return ""
def set_pd(x, v):
    """Rohwert v als pd (oder pv bei '<=…') übernehmen; leere/ungültige Werte werden ignoriert."""
    v = (v or "").strip() if isinstance(v, str) else v
    if isinstance(v, str) and v.startswith("<="):
        p = normdate(v[2:])
        if p: x["pv"] = p
        return
    p = normdate(v)
    if p: x["pd"] = p
def normfrist(v):
    """Frist aus der Quelle -> dd.mm.yyyy; '' bei leer, 9999 (unbefristet) oder ungültig."""
    if v is None: return ""
    s = str(v).strip()
    if not s or "9999" in s or re.search(r"/Date\(253402", s): return ""
    m = re.fullmatch(r"(\d{1,2})\.\s?(\d{1,2})\.\s?(\d{4})", s)
    if m:
        try: return datetime.date(int(m[3]), int(m[2]), int(m[1])).strftime("%d.%m.%Y")
        except ValueError: return ""
    m = re.fullmatch(r"/Date\((-?\d+)[^)]*\)/", s)
    if m:  # SAP-Datum: Mitternacht UTC = Kalendertag
        return datetime.datetime.fromtimestamp(int(m[1]) / 1000, datetime.timezone.utc).strftime("%d.%m.%Y")
    if re.match(r"\d{4}-\d\d-\d\d", s):
        try: return datetime.date.fromisoformat(s[:10]).strftime("%d.%m.%Y")
        except ValueError: return ""
    return ""
def fdate(f):
    m = re.fullmatch(r"(\d\d)\.(\d\d)\.(\d{4})", f or "")
    return datetime.date(int(m[3]), int(m[2]), int(m[1])) if m else None
def stufe(pd, day):
    a = (day - datetime.date.fromisoformat(pd)).days
    return "w" if a <= 7 else "m" if a <= 30 else "y" if a <= 365 else "o"

# ---------- Daueraufrufe ----------
DAUER_U = re.compile(r"^\s*(Initiativbewerbung|Open Application|Talent\s?-?pool|Talent Pool|Reserve|laufender Aufruf)", re.I)
DAUER_T = re.compile(r"^\s*(Initiativbewerbung|Open Application|Spontaneous Application|General Application|Talent\s?-?pool|Talent Pool)\b", re.I)
SNE = re.compile(r"\bSNE\b|Seconded|national(e:r|en)? Expert", re.I)
BUND_DAUER_TAGE = 180
def is_dauer(j, today=None):
    """Dauer-/Daueraufruf, nicht dringend: Feld u beginnt mit Initiativbewerbung/Open Application/Talentpool/Reserve/laufender Aufruf,
    Titel beginnt mit Initiativbewerbung/Open Application/Talent Pool, SNE-Aufruf mit Frist ab 2028, oder Bund-Stelle ohne Frist
    (EndDate 9999) mit Veröffentlichung pd vor mehr als 180 Tagen."""
    if DAUER_U.search(j.get("u") or "") or DAUER_T.search(j.get("t") or ""): return True
    f = fdate(j.get("f", ""))
    if f and f.year >= 2028 and SNE.search((j.get("t") or "") + " " + (j.get("d") or "")): return True
    if j.get("tr") == "Bund" and not j.get("f") and normdate(j.get("pd")):
        day = datetime.date.fromisoformat(today or rundate())
        return (day - datetime.date.fromisoformat(j["pd"])).days > BUND_DAUER_TAGE
    return False
def apply_dauer(j, today=None):
    if is_dauer(j, today): j["dauer"] = True
    else: j.pop("dauer", None)

# ---------- Neu-Ausschreibungen ----------
GEN = re.compile(r"\((?:\s*(?:[mwfdxa]|all genders?|alle geschlechter|gn)\s*[/|,]?\s*)+\)", re.I)
def ntitle(t):
    """Titel normalisieren: Kleinbuchstaben, Gender-Klammern ((m/w/d), (w/m/d), (all genders) …) und Endungen (*in, :in, _in, /-in, /in, *innen …) vereinheitlichen."""
    s = GEN.sub(" ", t or "")
    s = re.sub(r"(?<=[a-zäöüß])In(nen)?\b", "", s)                     # Binnen-I: MitarbeiterIn
    s = s.lower()
    s = re.sub(r"(?<=\w)(?:[*:_]|/-?)(?:in|innen|r|e|n)\b", "", s)   # Jurist*in, Expert:innen, Leiter/-in, Beamt:in
    s = re.sub(r"(?<=[a-zäöüß])/(?:frau|mann)\b", "", s)              # Bürokaufmann/frau
    s = re.sub(r"[\s\-–—,;.]+$", "", re.sub(r"\s+", " ", s)).strip()
    return s
# Massenausschreibungen: gleicher Titel an vielen Orten -> nur Neu-Ausschreibung, wenn zusätzlich Ort und Dienststelle gleich sind
MASS = re.compile(r"\bDGKP\b|Lehrling|Lehrlinge|Lehrstelle|Maturaabschluss|Pflegeassist|Pflegefachassist|Praktik|Ferialpraxis|Polizei|Exekutiv|Justizwache|Pädagog|Lehrer|Lehrperson|Reinigung|Objektreinigung", re.I)
def jdate(j): return j.get("pd") or j.get("fs") or ""
EU_GRADE = re.compile(r"\b(AD|AST-SC|AST|FG|SC)\s?([IVX]+|\d+)(\s?-\s?(AD|AST-SC|AST|FG|SC)?\s?([IVX]+|\d+))?\b")
def eu_sig(j):
    """EU: Vertragsart und Grad aus d (Job-ID der EIB ausgenommen)."""
    return re.sub(r"\s*·\s*Job-ID \d+", "", j.get("d") or "").strip()
def find_rp(x, k, cur, hist, today):
    """Datum der früheren, inzwischen WEGGEFALLENEN gleichartigen Stelle (oder '').
    Kandidaten nur aus history.json (weggefallen in den letzten 180 Tagen) – gleichzeitig offene Stellen sind Parallelstellen,
    keine Neu-Ausschreibung. Gleichartig: gleiche Rubrik tr, gleiche Gruppe g, gleicher normalisierter Titel; wo eine Einheit (unit, EU)
    angegeben ist, muss sie gleich sein; bei EU zusätzlich gleiche Vertragsart und gleicher Grad (aus d). Massenausschreibungen
    (MASS-Muster oder ≥ 3 gleiche Titel in der Gruppe) zählen nur bei gleichem Ort o und gleicher Dienststelle d.
    Gleicher Schlüssel zählt nicht (das ist ein Wiederauftauchen, kein Nachfolger)."""
    nt = ntitle(x.get("t")); tr, g = x.get("tr"), x.get("g")
    if not nt: return ""
    lim = (datetime.date.fromisoformat(today) - datetime.timedelta(days=HIST_DAYS)).isoformat()
    hs = [h for h in hist if h.get("tr") == tr and h.get("g") == g and ntitle(h.get("t")) == nt and (h.get("gone") or "") >= lim and h.get("key") != k]
    if not hs: return ""
    same = [j for j in cur if j is not x and j.get("tr") == tr and j.get("g") == g and ntitle(j.get("t")) == nt]
    mass = bool(MASS.search(x.get("t") or "")) or len(same) + len(hs) + 1 >= 3
    def ok(o):
        if (o.get("unit") or "") != (x.get("unit") or ""): return False
        if tr == "EU" and eu_sig(o) != eu_sig(x): return False
        return not mass or ((o.get("o") or "") == (x.get("o") or "") and (o.get("d") or "") == (x.get("d") or ""))
    mine = jdate(x) or today
    best = ""
    for h in hs:
        dh = h.get("pd") or h.get("fs") or h.get("ls") or ""
        if dh and dh <= mine and ok(h) and dh > best: best = dh
    return best
def to_hist(j, k, today):
    return {"key": k, "tr": j.get("tr", ""), "g": j.get("g", ""), "d": j.get("d", ""), "t": j.get("t", ""), "o": j.get("o", ""),
            "pd": j.get("pd", ""), "fs": j.get("fs", ""), "ls": j.get("ls", ""), "gone": today, **{f: j[f] for f in ("unit", "dub", "os") if j.get(f)}}
def rows(fn):
    with open(fn, encoding="utf-8") as f:
        if fn.endswith(".tsv"):
            return [l.rstrip("\n").split("\t") for l in f if l.strip()]
        return [json.loads(l) for l in f if l.strip()]
def read_list(fn):
    """Listen-Datei lesen -> (Schlüssel-Liste, {Schlüssel: [weitere Felder]}, gemeldete Gesamtzahl oder None).
    Zeilen mit TAB: erstes Feld = Schlüssel; ohne TAB: Schlüssel durch Komma/Leerraum getrennt (altes Format).
    '#total<TAB>N' = Gesamtzahl laut Quelle, '#excluded<TAB>M' = davon bewusst ausgelassene Einträge (z. B. EZB-Stellen im EU-Portal,
    die Gesamtzahl gilt dann als N − M); andere #-Zeilen werden ignoriert."""
    keys, extra, total, excl = [], {}, None, 0
    with open(fn, encoding="utf-8") as f:
        for l in f:
            l = l.rstrip("\n")
            if not l.strip(): continue
            if l.startswith("#"):
                m = re.match(r"#\s*(total|excluded)\s+(\d+)", l.replace("\t", " "))
                if m and m[1] == "total": total = int(m[2])
                elif m: excl = int(m[2])
                continue
            if "\t" in l:
                p = l.split("\t"); k = p[0].strip()
                if k: keys.append(k); extra[k] = [x.strip() for x in p[1:]]
            else:
                keys.extend(x.strip() for x in re.split(r"[\s,]+", l) if x.strip())
    return keys, extra, (total - excl if total is not None else None)
def cur(fn): return set(read_list(fn)[0])

# Handwerk & Service: Küche, Reinigung, Hausbetreuung, Garten, handwerkliche Gewerke, Fahrdienst
HANDW_NOT = re.compile(r"Rechnungsprüf|Projektleit|Ingenieur|Referent|Sachbearbeit|Sekretariat|Leitung der Abteilung|Abteilungsvorst", re.I)
def is_handw(t): return bool(HANDW.search(t or "")) and not HANDW_NOT.search(t or "")
HANDW = re.compile(r"\bKoch\b|Köch|Hilfskoch|Küche|Reinig|Hausbetreu|Hausarbeiter|Hausmeister|Schulwart|Hauswart|Maler|Anstreicher|Gärtner|gärtner|\bGarten|Grünanlagen|Baumpfleg|Mähboot|Facharbeiter|Installateur|Schlosser|Metalltechniker|Tischler|Chauffeu|Kraftfahrer|Berufskraftfahr|Schädlingsbekämpf|Allrounder|Gewerk:|Elektrotechniker:in|Elektriker|KFZ.?Techniker|Kfz-Mechan|Serviceassistent", re.I)
PRAK = re.compile(r"Verwaltungspraktik|Praktikum|Praktikant|Ferialpraktik|Lehrling|Lehrstelle|\bLehre\b|Lehrberuf|Lehrausbildung|Trainee|Traineeship|Intern\b|Internship|Graduate Programme", re.I)
WIEN_TR = ("Wien · Magistrat", "Wien · Gesundheitsverbund", "Wien · Wiener Wohnen")

# ---------- Zuordnung Quelle -> Datensätze / Schlüssel ----------
def of(src, j):
    tr = j["tr"]
    if src == "bund": return tr == "Bund"
    if src == "wien": return tr in WIEN_TR
    if src == "eu": return j["id"].startswith("eu-")
    if src == "ecb": return j["id"].startswith("ecb-")
    if src == "eib": return j["id"].startswith("eib-")
    if src == "ai": return tr == "AI-Unternehmen"
    if src == "krypto": return tr == "Krypto-Firmen" and not j["g"].startswith("Coinfinity")
    if src == "krypto-manual": return tr == "Krypto-Firmen" and j["g"].startswith("Coinfinity")
    # >>> AGY [2026-12-17] Neue Quellen: FinTech & RegTech + Paket 2 EU-Agenturen in eu-extra
    if src == "fintech": return tr == "FinTech & RegTech"
    if src == "eu-extra": return j["id"].split("-")[0] in ("esma", "europol", "eppo", "fra", "esm", "amla", "eba", "eiopa", "srb", "acer", "enisa", "eulisa")
    # <<< AGY
    if src.startswith("manual:"): return tr == src.split(":", 1)[1]
    raise SystemExit("unbekannte Quelle " + src)
def key(src, j):
    if src == "eu": return j["id"][3:]
    # >>> AGY [2026-12-14] Neue Quelle fintech nutzt wie ai/krypto den Stellen-Link als Schlüssel
    if src in ("ai", "krypto", "fintech"): return j.get("l", "")
    # <<< AGY
    return j["id"]

def quelle(j):
    """Quelle eines Datensatzes; außerhalb der eigenen Quellen gilt „manual:<Rubrik>“."""
    for src in ("bund", "wien", "eu", "ecb", "eib", "ai", "krypto", "fintech", "krypto-manual", "eu-extra"):
        if of(src, j): return src
    return "manual:" + j.get("tr", "")

# ---------- Normalisierer ----------
BCAT = {"Bildungswesen": "Bildung & Soziales", "Wissenschaft und Forschung": "Bildung & Soziales", "Öffentlichkeitsarbeit/Service": "Verwaltung",
        "Administration/Organisation": "Verwaltung", "Personalwesen/HR": "Verwaltung", "EU/Internationales": "Verwaltung", "Sonstiges": "Verwaltung",
        "Natur/Landwirtschaft/Technik": "Technik & IT", "Informationstechnologie": "Technik & IT", "Facility-/Liegenschaftsmanagement/Transport": "Technik & IT",
        "Gastronomie/Küche": "Handwerk & Service", "Gesundheitswesen/Arbeitsschutz": "Medizin", "Recht/Legistik": "Recht", "Finanz/Zoll": "Finanz & Aufsicht",
        "Sicherheit/Justizwache": "Sicherheit"}
RESS = [("Bildung", "Bildung (Schulen, Bildungsdirektionen, PH)"), ("Justiz", "Justiz (Gerichte, Staatsanwaltschaften, Justizanstalten)"),
        ("Land- und Forst", "Land- und Forstwirtschaft, Klima, Umwelt (BMLUK)"), ("Klima", "Land- und Forstwirtschaft, Klima, Umwelt (BMLUK)"),
        ("europäische und internationale", "Außenministerium (BMEIA)"), ("Äußeres", "Außenministerium (BMEIA)"), ("Inneres", "Inneres (BMI, Polizei)"),
        ("Frauen, Wissenschaft", "Frauen, Wissenschaft, Forschung (BMFWF)"), ("Finanzen", "Finanzen"), ("Arbeit, Soziales", "Arbeit, Soziales, Gesundheit (BMASGPK)"),
        ("Parlament", "Parlamentsdirektion"), ("Landesverteidigung", "Landesverteidigung (BMLV)"), ("Wirtschaft, Energie", "Wirtschaft, Energie, Tourismus (BMWET)"),
        ("Verfassungsgerichtshof", "Verfassungsgerichtshof"), ("Rechnungshof", "Rechnungshof"), ("Bundeskanzleramt", "Bundeskanzleramt"),
        ("Wohnen, Kunst", "Wohnen, Kunst, Kultur, Medien, Sport (BMWKMS)"), ("Innovation, Mobilität", "Innovation, Mobilität, Infrastruktur (BMIMI)")]
def bund_cat(t, b):
    if PRAK.search(t): return "Praktikum & Lehre"
    if re.search(r"Ärzt|Arzt|ärzt", t) and not re.search(r"Sekretariat|Assistenz|Backoffice", t): return "Medizin"
    if re.search(r"Psycholog", t) and not re.search(r"Sekretariat|Assistenz|Backoffice", t): return "Therapie & Labor"
    if is_handw(t): return "Handwerk & Service"
    return BCAT.get(b, "Verwaltung")
def ohne_doppelte_einstufung(sal: str) -> str:
    """„RIVIT 5 € 4.503,53 brutto · RIVIT 5“: Der Bund nennt die Einstufung oft schon im Gehaltstext. Dann entfällt sie am Ende."""
    betrag, trenner, einstufung = sal.rpartition(" · ")
    text = betrag.replace("RIVIT-Gruppe", "RIVIT")
    genannt = all(re.search(rf"(?<![\w/]){re.escape(teil)}(?![\w/])", text, re.I) for teil in einstufung.split(" bzw "))
    return betrag if trenner and genannt else sal
def ohne_leere_angabe(dauer: str) -> str:
    """„befristet oder unbefristet · -“: Ein Strich im Feld Befristung ist keine Angabe."""
    return re.sub(r"(?:(?: ·|:)\s*|^)[-–—]+\s*$", "", dauer)
def isdate(s): return bool(re.fullmatch(r"\d\d\.\d\d\.\d{4}", s or ""))
def norm_bund(r):
    # [guid, titel, dienststelle, frist, ort, ausmass, fachbereich, beginn, vertragsart, befristung, ressort, (PublishedBegda), (Payment), (Rating)]
    x = _norm_bund(r[:11])
    if len(r) > 11: set_pd(x, r[11])
    # >>> AGY [2026-12-14] Item 3: Optionales Gehalt/Einstufung (sal) aus Bund-OData (Payment + Rating) übernehmen
    if len(r) > 12:
        parts = [re.sub(r"\s+", " ", str(v or "")).strip() for v in r[12:14] if str(v or "").strip()]
        if parts: x["sal"] = ohne_doppelte_einstufung(" · ".join(parts))[:80]
    # <<< AGY
    return x
def _norm_bund(r):
    g, t, dn, f, o, a, b, s, ct, u, rt = r
    t = re.sub(r"\s+", " ", t).strip()
    f = normfrist(f)
    ress = next((v for k, v in RESS if k in rt), rt or "Sonstige")
    dshow = dn
    if ress == "Finanzen":
        if re.search(r"DS (Ost|Süd|West|Nord|Mitte)", dn) or "Zollamt" in dn or "Zollamt" in t: grp = "Zollamt Österreich"; dshow = "Zollamt Österreich"
        elif "Betrugsbekämpfung" in dn: grp = "Amt für Betrugsbekämpfung (Finanzpolizei, Steuerfahndung, Finanzstrafsachen)"
        elif "Finanzamt" in dn or "Sonderzuständigkeiten" in dn: grp = "Finanzamt Österreich"
        elif "Prüfdienst" in dn: grp = "Prüfdienst für Lohnabgaben und Beiträge"
        else: grp = "Finanzministerium (BMF Zentralleitung)"; dshow = "BMF Zentralleitung" if "Zentral" in dn else dn
    elif "Korruption" in dn or "WKStA" in dn: grp = "WKStA (Wirtschafts- und Korruptionsstaatsanwaltschaft)"
    elif ress.startswith("Inneres") and "Bundeskriminalamt" in (t + dn): grp = "Bundeskriminalamt"; dshow = "Bundeskriminalamt"
    elif "Datenschutzbehörde" in dn: grp = "Datenschutzbehörde"
    else: grp = ress
    ctl = (ct or "").lower()
    if ctl == "unbefristet": dur = "unbefristet"; bef = False
    elif ctl == "befristet": dur = ("befristet bis " + u) if isdate(u) else ("befristet: " + u if u else "befristet"); bef = True
    elif "/" in ctl: dur = "befristet oder unbefristet" + ((" · " + u) if u else ""); bef = False
    else: dur = u; bef = False
    cat = bund_cat(t, b)
    x = dict(id=g, t=t, d=dshow, f=f, o=o, a=(a or "").replace("/", " / "), m="", b=b, s=s, u=dur, bef=bef, c=cat, tr="Bund", g=grp,
             l="https://bund.jobboerse.gv.at/sap/bc/jobs/#/details/" + g)
    x["p"] = calc_p(x)
    return x

def wien_tr(d):
    if re.match(r"^MA \d|^Magistratsdirektion", d): return "Wien · Magistrat"
    if re.search(r"Wiener Wohnen|Wien Kanal", d): return "Wien · Wiener Wohnen"
    return "Wien · Gesundheitsverbund"
def wien_short(d):
    d = re.sub(r"^Universitätsklinikum ", "", d); d = d.replace("Standort Penzing der Klinik Ottakring - KPE", "Klinik Penzing - KPE")
    d = re.sub(r"^Magistratsdirektion - .*$", "Magistratsdirektion (Lehrlinge)", d)
    d = d.replace("Teilunternehmung Pflegewohnhäuser und Geriatriezentren - TPD", "Pflegewohnhäuser - TPD"); return re.sub(r"^Unternehmung ", "", d)
def wien_cat(t):
    if PRAK.search(t): return "Praktikum & Lehre"
    if re.search(r"Ärzt|Arzt|ärzt|Mediziner|Apothek", t): return "Medizin"
    if re.search(r"Pflege|Krankenpfleg|DGKP|FBKP|Hebamme|Stationsleitung|Pflegefach|Pflegeassist", t) and not re.search(r"Baumpfleg|Grünanlagenpfleg", t): return "Pflege"
    if is_handw(t): return "Handwerk & Service"
    if re.search(r"Analytiker|Radiolog|Physiotherap|Ergotherap|Logopäd|Diätolog|Orthopt|MTD|Assistent\*in|Desinfektion|Labor|Röntgen|Operationstechn|Ordinationsassist|Psycholog", t): return "Therapie & Labor"
    if re.search(r"Pädagog|Sozialarbeit|Sozialpädagog|Kindergarten|Hort|Freizeitpädagog|Elementar|Betreuer|Erzieh", t): return "Bildung & Soziales"
    if re.search(r"Techni|Ingenieur|IT-|IT |Informatik|Elektr|Installateur|Werkmeister|Handwerk|Bau|Vermessung|Architekt|Software|Daten|Fahrzeug|Tischler|Schlosser|Gärtner", t): return "Technik & IT"
    if re.search(r"Jurist|Recht", t): return "Recht"
    return "Verwaltung"
def norm_wien(r):
    # {"id","t","d","f","o","a","m","s","u"}  (s=Beginn, u=Befristung; leer wenn unbekannt)
    a = r.get("a", ""); u = r.get("u", "")
    bef = bool(re.search("befrist", a, re.I) or re.search(r"^befristet|Karenz|Monate|bis ", u, re.I))
    x = dict(id=str(r["id"]), t=r["t"], d=wien_short(r["d"]), f=r.get("f", ""), o=r.get("o", ""), a=a.replace(", befristetes Dienstverhältnis", ""),
             m=r.get("m", ""), b="", s=r.get("s", ""), u=u or ("befristet" if bef else ""), bef=bef, c=wien_cat(r["t"]), tr=wien_tr(r["d"]),
             g=wien_short(r["d"]), l="https://jobs.wien.gv.at/stellenangebote/details.html?jobId=" + str(r["id"]))
    set_pd(x, r.get("pd"))  # datePosted aus dem JSON-LD der Detailseite
    x["p"] = calc_p(x)
    return x

EU_G = {"AMLA": "AMLA – Geldwäschebehörde (Frankfurt)", "ECB": "EZB – Europäische Zentralbank (Frankfurt)", "EBA": "EBA – Bankenaufsicht (Paris)",
        "EIOPA": "EIOPA – Versicherungsaufsicht (Frankfurt)", "ESMA": "ESMA – Wertpapieraufsicht (Paris)", "SRB": "SRB – Abwicklungsbehörde (Brüssel)",
        "Europol": "Europol (Den Haag)", "Eurojust": "Eurojust (Den Haag)", "EIB": "EIB-Gruppe – Investitionsbank (Luxemburg)",
        "European Commission": "Europäische Kommission", "EEAS": "EAD – Auswärtiger Dienst (Brüssel)", "FRONTEX": "Frontex (Warschau)",
        "CJEU": "EuGH – Gerichtshof (Luxemburg)", "European Parliament": "Europäisches Parlament (Brüssel)", "Council of the European Union": "Rat der EU (Brüssel)",
        "ELA": "ELA – Arbeitsbehörde (Bratislava)", "CEPOL": "CEPOL – Polizeiakademie (Budapest)", "eu-LISA": "eu-LISA – IT-Großsysteme (Tallinn)",
        "EDA": "EDA – Verteidigungsagentur (Brüssel)", "EUSPA": "EUSPA – Raumfahrtagentur (Prag, Paris)", "ACER": "ACER – Energieregulatoren (Ljubljana)",
        "Cedefop": "Cedefop – Berufsbildung (Thessaloniki)", "ECDC": "ECDC – Seuchenschutz (Stockholm)", "EFSA": "EFSA – Lebensmittelsicherheit (Parma)",
        "ENISA": "ENISA – Cybersicherheit (Athen)", "EUAA": "EUAA – Asylagentur (Valletta)", "F4E": "Fusion for Energy (Barcelona)",
        "CdT": "Übersetzungszentrum CdT (Luxemburg)", "FRA": "FRA – Grundrechteagentur (Wien)", "EPPO": "EPPO – Europäische Staatsanwaltschaft (Luxemburg)"}
PLACE = {"Brussels": "Brüssel", "Belgium": "Belgien", "Warsaw": "Warschau", "Poland": "Polen", "Italy": "Italien", "Seville": "Sevilla", "Spain": "Spanien",
         "France": "Frankreich", "Prague": "Prag", "Czechia": "Tschechien", "Luxembourg, Luxembourg": "Luxemburg", "Germany": "Deutschland", "Slovakia": "Slowakei",
         "Kyiv": "Kiew", "Greece": "Griechenland", "Athens": "Athen", "Ireland": "Irland", "The Hague": "Den Haag", "Netherlands": "Niederlande",
         "Hungary": "Ungarn", "Slovenia": "Slowenien", "Estonia": "Estland", "Sweden": "Schweden", "Vienna": "Wien", "Austria": "Österreich", "Lisbon": "Lissabon",
         "Portugal": "Portugal", "Denmark": "Dänemark", "Copenhagen": "Kopenhagen", "Croatia": "Kroatien", "Romania": "Rumänien", "Bulgaria": "Bulgarien",
         "Finland": "Finnland", "Lithuania": "Litauen", "Latvia": "Lettland", "Cyprus": "Zypern"}
def place(s):
    for k, v in PLACE.items(): s = s.replace(k, v)
    return s
CT = {"Contract staff": "Vertragsbedienstete:r (CA)", "Temporary staff": "Zeitbedienstete:r (TA)", "Permanent official": "Beamt:in",
      "Seconded national experts": "Abgeordnete:r nationale:r Expert:in (SNE)", "Call for expression of interest": "Interessensbekundung",
      "Fixed-term contract": "befristeter Vertrag", "Fixed-term non-convertible contract": "befristet, nicht verlängerbar"}
def eu_cat(dom, t):
    if PRAK.search(t): return "Praktikum & Lehre"
    if re.search(r"\bLegal\b|Lawyer|Jurist", t): return "Recht"
    d = (dom or "").split(",")[0].strip()
    if d in ("Anti-Money Laundering", "Economics", "Budget and Finances", "Taxation"): return "Finanz & Aufsicht"
    if d in ("Law", "Data protection"): return "Recht"
    if d in ("Information Technology", "Cybersecurity", "Digital decade and connectivity"): return "Technik & IT"
    if d in ("EU’s internal and external security", "Crisis management and Internal security", "Defence"): return "Sicherheit"
    if d in ("Science and Research", "External Relations", "Regional Policies", "Trade", "European Policy", "International cooperation and development",
             "Energy", "Transport", "Agriculture", "Space", "Health Public Administration"): return "Politik & Programme"
    return "Verwaltung"
P2 = re.compile(r"\bAML\b|AMLO|MLRO|money laundering|Geldwäsche|financial crime|Financial Intelligence|EFIPPP|Investigat|Name Screening|Travel Rule|\bKYC\b|\bKYB\b|Due Diligence|Market Surveillance|Compliance (Analyst|Associate|Officer|Team)|Blockchain Intelligence|Threat Intelligence Analyst, Crypto|Asset Tracer|Onchain Compliance|sanction", re.I)
P1 = re.compile(r"Steuer(?!ung)|Prüfer|Prüfdienst|Prüfungsbereich|Finanzstraf|Betrugsbekämpf|Korruption|Bankenaufsicht|Wertpapier|digitale[rn]? Euro|Compliance|Risk|Audit|Assurance|\bRegulat|\bTax|Supervis|Aufsicht|Threat Intelligence|Intelligence Analyst|Distributed Ledger|digital euro|Hacks|Fraud", re.I)
# >>> AGY [2026-12-14] Item 6 + neue Quellen: False-Positive-Filter für P2/P1 + CFT/Anti-Financial-Crime/Anti-Corruption
P2_EXTRA = re.compile(r"\bCFT\b|Anti-Financial Crime|Anti-Corruption|Screening Engine", re.I)
P2_CLEAN = re.compile(r"(?:Employment|HR|People|Workplace|Employee)\s+Investigat\w*", re.I)
P1_CLEAN = re.compile(r"\b(?:Örtliche[rn]?\s+)?(?:Bau|Schul|Bade|Lern)aufsicht\w*|\bSecurity\s+Compliance\b", re.I)
def prof(t, extra=""):
    s = P2_CLEAN.sub(" ", t + " " + extra)
    if P2.search(s) or P2_EXTRA.search(s): return 2
    return 1 if P1.search(P1_CLEAN.sub(" ", s)) else 0
# <<< AGY
def calc_p(x):
    """Profilbezug 0/1/2 aus Titel t + Dienststelle d + Gruppe g + Bereich b (prof) plus Gruppen-Regeln:
    FMA-Gruppe mit „Geldwäsche“ -> 2, Bund-Gruppe „Amt für Betrugsbekämpfung“ -> 2, FMA Krypto-Aufsicht -> mind. 1."""
    p = prof(x.get("t") or "", " ".join(x.get(f) or "" for f in ("d", "g", "b")))
    tr, g = x.get("tr"), x.get("g") or ""
    if tr == "FMA" and "Geldwäsche" in g: p = 2
    if tr == "Bund" and g.startswith("Amt für Betrugsbekämpfung"): p = 2
    if tr == "FMA" and re.search(r"Krypto", g): p = max(p, 1)
    return p
# >>> AGY [2026-12-14] Item 6: EU-Befristung konsistent aus Vertragsart ableiten (TA, CA, SNE, Fixed-term, Trainee)
EU_BEF = re.compile(r"Temporary staff|Contract staff|Seconded national|Fixed-term|Zeitbedienstete|Vertragsbedienstete|Abgeordnete:r nationale:r|befristet|\bTrainee\b", re.I)
def eu_is_bef(ct_or_d, t="", u=""):
    return bool(EU_BEF.search(f"{ct_or_d or ''} {u or ''}") or PRAK.search(t or ""))
# <<< AGY
def norm_eu(r):
    # [titel, institution(kurz), frist dd.mm.yyyy, ort, domain, vertragsart, grade, einheit, externer_link, slug, keywords, (pubDate aus RSS)]
    t, inst, f, loc, dom, ct, gr, unit, ext, slug, kw = r[:11]
    if inst == "ECB": return None
    x = _norm_eu(t, inst, f, loc, dom, ct, gr, unit, ext, slug, kw)
    if len(r) > 11: set_pd(x, r[11])
    return x
def _norm_eu(t, inst, f, loc, dom, ct, gr, unit, ext, slug, kw):
    u = ""
    if f[-4:].isdigit() and int(f[-4:]) >= 2028: u = f"laufender Aufruf (offen bis {f})"; f = ""
    d = " · ".join(x for x in [inst, CT.get(ct, ct), gr] if x)
    p = prof(t, dom + " " + unit + (" money laundering" if "money laundering" in kw else ""))
    if "Seconded national" in ct and p == 0 and re.search(r"Economics|Finance|Anti-Money", dom): p = 1
    # >>> AGY [2026-12-14] Item 6: bef statt fest False aus EU-Vertragsart bestimmen
    bef = eu_is_bef(ct, t, u)
    return dict(id="eu-" + slug, t=t, d=d, f=f, o=place(loc), a="", m="", b=dom, s="", u=u, bef=bef, c=eu_cat(dom, t), tr="EU",
                g=EU_G.get(inst, inst), l="https://eu-careers.europa.eu/jobs/" + slug, l2=ext, unit=unit, p=p)
    # <<< AGY
def norm_ecb(r):
    # TSV: titel, bereich, frist dd.mm.yyyy, slug/ID
    t, area, f, slug = r[:4]
    c = "Praktikum & Lehre" if PRAK.search(t) else ("Technik & IT" if re.search(r"IT |Ledger|Developer|Engineer", t) else "Verwaltung" if re.search(r"Translator|HR |Assistant", t) else "Finanz & Aufsicht")
    # >>> AGY [2026-12-14] Item 6: Traineeships/Praktika bei EZB als befristet markieren
    return dict(id="ecb-" + slug.split("/")[-1], t=t, d="EZB · " + area, f=f, o="Frankfurt am Main", a="", m="", b=area, s="", u="", bef=eu_is_bef("", t), c=c,
                tr="EU", g=EU_G["ECB"], l="https://talent.ecb.europa.eu/careers/JobDetail/" + slug, p=prof(t, area))
    # <<< AGY
EIBC = {"Legal": "Recht", "Information Technology": "Technik & IT", "Engineering": "Technik & IT", "Trainees/Junior Professionals": "Praktikum & Lehre",
        "Accounting and Finance": "Finanz & Aufsicht", "Risk Management": "Finanz & Aufsicht", "Audit and Internal Control": "Finanz & Aufsicht", "Tax": "Finanz & Aufsicht"}
def norm_eib(r):
    # TSV: titel, job-id, EIB|EIF, kategorie, funktionsstufe, frist (dd.mm.yyyy oder "Open Until Filled"), (Posted Date dd.mm.yyyy)
    t, jid, bu, jc, lvl, f, posted = (r + [""] * 7)[:7]
    t = re.sub(r"\s*[-–]\s*based in Luxembourg\s*$", "", t)
    if not isdate(f): f = ""
    x = _eib(t, jid, bu, jc, lvl, f)
    set_pd(x, posted)
    return x
def _eib(t, jid, bu, jc, lvl, f):
    # >>> AGY [2026-12-14] Item 6: Traineeships/Praktika bei EIB als befristet markieren
    return dict(id="eib-" + jid, t=t, d=f"{bu} · Job-ID {jid}" + (f" · Funktionsstufe {lvl}" if lvl else ""), f=f, o="Luxemburg", a="", m="", b=jc, s="",
                u="" if f else "läuft bis Besetzung", bef=eu_is_bef("", t), c=EIBC.get(jc, "Verwaltung"), tr="EU", g=EU_G["EIB"],
                l="https://erecruitment.eib.org/psc/hr/EIBJOBS/CAREERS/c/HRS_HRAM_FL.HRS_CG_SEARCH_FL.GBL?Page=HRS_APP_SCHJOB_FL&Action=U", p=prof(t, jc))
    # <<< AGY
def api_cat(t):
    if re.search(r"\bIntern\b|Praktik|Traineeship", t): return "Praktikum & Lehre"
    if re.search(r"Legal|Counsel", t): return "Recht"
    if re.search(r"AML|Compliance|KYC|KYB|Due Diligence|Risk|Audit|Assurance|Surveillance|Investigat|Intelligence|Tax|Treasury|Accountant|Fraud", t): return "Finanz & Aufsicht"
    if re.search(r"Safety|Safeguard|Integrity|Trust", t): return "Sicherheit"
    if re.search(r"Engineer|Security|SOC|Developer|DevOps|\bIT\b|ICT|QA|Product|Architect|Data|Scientist", t): return "Technik & IT"
    return "Verwaltung"
def norm_api(tr):
    def f(r):
        # [firma (Anzeigename), titel, orte, link, (veröffentlicht: first_published/publishedAt/createdAt/published_on)]
        co, t, o, l = r[:4]
        x = dict(id="", t=t, d=co, f="", o=o, a="", m="", b=tr, s="", u="", bef=False, c=api_cat(t), tr=tr, g=co, l=l, p=prof(t))
        if len(r) > 4: set_pd(x, r[4])
        return x
    return f

# >>> AGY [2026-12-14] Neue Quelle fintech in NORM & renumber (ft0…) + excluded.json in diff berücksichtigen
NORM = {"bund": norm_bund, "wien": norm_wien, "eu": norm_eu, "ecb": norm_ecb, "eib": norm_eib,
        "ai": norm_api("AI-Unternehmen"), "krypto": norm_api("Krypto-Firmen"), "fintech": norm_api("FinTech & RegTech")}

def expire(d, day):
    """Stellen mit Frist vor `day` (Frist = heute gilt noch) nach history.json verschieben; gibt die entfernten Datensätze zurück."""
    gone = [j for j in d if isdate(j.get("f", "")) and datetime.date(*map(int, reversed(j["f"].split(".")))) < day]
    if gone:
        h = load_hist()
        for j in gone: h.append(to_hist(j, key(quelle(j), j), day.isoformat()) | {"why": "Frist abgelaufen " + j["f"]})
        save_hist(h, day.isoformat())
        print(f"Frist abgelaufen, entfernt: {len(gone)}", [j["id"] for j in gone])
    return gone
def renumber(d):
    """Laufende ids ai0…/cr0…/ft0… für die API-Firmen; Coinfinity (krypto-manual) behält seine stabile id coinfinity-<slug>."""
    n = collections.Counter()
    for j in d:
        if j["tr"] in ("AI-Unternehmen", "Krypto-Firmen", "FinTech & RegTech") and not (j.get("g") or "").startswith("Coinfinity"):
            pre = "ai" if j["tr"] == "AI-Unternehmen" else "cr" if j["tr"] == "Krypto-Firmen" else "ft"
            j["id"] = f"{pre}{n[pre]}"; n[pre] += 1
# <<< AGY

def maengel(d):
    """(doppelte Kennungen, unvollständige Datensätze). Beides darf nie gespeichert werden."""
    ids = collections.Counter((j["tr"], j["id"]) for j in d)
    bad = [j["id"] for j in d if not j.get("t") or not j.get("tr") or not j.get("c")
           or (j.get("l") and not str(j["l"]).startswith(("http://", "https://")))]
    return [k for k, n in ids.items() if n > 1], bad

def main(a):
    cmd = a[0]
    if cmd == "ids":
        print("\n".join(sorted(key(a[1], j) for j in load() if of(a[1], j))))
    elif cmd == "list":
        for j in load():
            if of(a[1], j): print(key(a[1], j), "|", j["t"], "|", j.get("f", ""))
    elif cmd == "export":
        for j in load():
            if of(a[1], j): print(json.dumps(j, ensure_ascii=False))
    elif cmd == "diff":
        # >>> AGY [2026-12-14] Bereits ausgeschlossene Schlüssel (excluded.json) bei diff überspringen
        src, have = a[1], cur(a[2]); known = {key(src, j) for j in load() if of(src, j)}
        ignored = set(load_excl().get(src, []))
        new = sorted(have - known - ignored); gone = known - have
        print(json.dumps(new)); print(f"# {src}: aktuell {len(have)}, bekannt {len(known)}, ausgeschlossen {len(have & ignored)}, neu {len(new)}, weggefallen {len(gone)}", file=sys.stderr)
        # <<< AGY
    elif cmd == "prune":
        src = a[1]; keys, extra, total = read_list(a[2]); have = set(keys); d = load(); today = rundate()
        if "--total" in a: total = int(a[a.index("--total") + 1])
        known = {key(src, j) for j in d if of(src, j)}
        force = "--force" in a
        if len(have) == 0:
            raise SystemExit(f"Abbruch: Liste für {src} ist leer")
        if src in PRUNE_TOTAL and total is None and not force:
            raise SystemExit(f"Abbruch: {src} meldet eine Gesamtzahl – bitte '#total<TAB>N' in der Liste oder --total N angeben (Abgleich Pflicht)")
        if total is not None and total != len(have) and not force:
            raise SystemExit(f"Abbruch: Liste für {src} hat {len(have)} Schlüssel, die Quelle meldet {total} – Liste unvollständig, nichts gelöscht")
        # >>> AGY [2026-12-18] Imperative Shell: Delta-Abgleich + 2-Tage-Bestätigung bei prune (statt hartem Freeze)
        gone_cands = [j for j in d if of(src, j) and key(src, j) not in have]
        if force:
            held, gone, note = (), tuple(clear_miss_flag(j) for j in gone_cands), ""
        else:
            res = reconcile_missing(gone_cands, len(known), len(have), today, belegt=total is not None)  # ohne #total (Firmen-APIs): 2 Tage
            held = tuple({k: v for k, v in j.items() if k != "_frozen"} for j in res.kept)
            gone = res.removed
            note = "" if not held else f", {len(held)} fehlen heute und bleiben bis zur Bestätigung morgen" if res.decision.reason == UNBELEGT else f", vorgemerkt {len(held)} ({res.decision.reason})"
        held_by_key = {key(src, j): j for j in held}
        gone_keys = {key(src, j) for j in gone}
        keep = []
        for j in d:
            if not of(src, j):
                keep.append(j)
                continue
            k = key(src, j)
            if k in gone_keys:
                continue
            if k in held_by_key:
                keep.append(held_by_key[k])
                continue
            if extra.get(k) == ["#geschützt"]:  # Abruf der Firma scheiterte: Stand (auch ls) unverändert lassen
                keep.append(j)
                continue
            live_j = clear_miss_flag(j)
            live_j["ls"] = today
            keep.append(live_j)
        hist = load_hist(); hist.extend(to_hist(j, key(src, j), today) for j in gone); save_hist(hist, today)
        print(f"{src}: {len(gone)} entfernt (→ history.json){note}, ls={today} für {sum(1 for j in keep if of(src, j) and not j.get('_miss') and extra.get(key(src, j)) != ['#geschützt'])}"); save(keep)
        # <<< AGY
    elif cmd == "update":
        # bestehende Datensätze: Frist (und optional Titel/Ort) aus der aktuellen Liste übernehmen
        src, fn = a[1], a[2]; d = load(); today = rundate()
        if fn.endswith(".jsonl"):
            m = {}
            for r in rows(fn):
                if isinstance(r, dict): m[str(r.get("k") or r.get("key") or r.get("id"))] = [r.get("f", ""), r.get("t", ""), r.get("o", "")]
                else: m[str(r[0])] = [str(v) for v in r[1:4]]
        else:
            _, m, _ = read_list(fn)
        ch = []
        for j in d:
            if not of(src, j): continue
            k = key(src, j)
            if k not in m: continue
            e = (list(m[k]) + ["", "", ""])[:3]
            nf = normfrist(e[0])
            if src == "eu" and nf and int(nf[-4:]) >= 2028: nf = j.get("f") or ""  # laufende Aufrufe: Frist steht in u, nicht ändern
            diffs = []
            # leere/unlesbare Frist ändert nichts – außer bei Quellen, wo leer „ohne Frist“ bedeutet (Bund: EndDate 9999)
            if nf != (j.get("f") or "") and (nf or (src in UPDATE_EMPTY_F and e[0])):
                diffs.append(f"f {j.get('f') or '–'} → {nf or 'ohne Frist'}"); j["f"] = nf
            if e[1] and re.sub(r"\s+", " ", e[1]).strip() != j.get("t"):
                diffs.append(f"t {j.get('t')!r} → {e[1]!r}"); j["t"] = re.sub(r"\s+", " ", e[1]).strip()
            if e[2] and src not in ("eu",) and e[2] != j.get("o"):
                diffs.append(f"o {j.get('o')!r} → {e[2]!r}"); j["o"] = e[2]
            if not j.get("l") and src in ("bund", "wien"):
                url = (f"https://bund.jobboerse.gv.at/sap/bc/jobs/#/details/{k}" if src == "bund"
                       else f"https://jobs.wien.gv.at/stellenangebote/details.html?jobId={k}")
                diffs.append(f"l → {url}"); j["l"] = url
            if diffs:
                j["ls"] = today; apply_dauer(j, today); ch.append((k, j.get("t", "")[:60], "; ".join(diffs)))
        save(d)
        print(f"{src}: {len(ch)} aktualisiert")
        for c in ch: print("  ", c[0], "|", c[1], "|", c[2])
    elif cmd == "seen":
        src = a[1]; d = load(); today = rundate(); n = 0
        for j in d:
            if of(src, j): j["ls"] = today; n += 1
        save(d); print(f"{src}: ls={today} für {n}")
    elif cmd == "setpd":
        src, fn = a[1], a[2]; d = load(); force = "--force" in a
        m = {}
        with open(fn, encoding="utf-8") as f:
            for l in f:
                if l.strip(): k, v = l.rstrip("\n").split("\t")[:2]; m[k.strip()] = v.strip()
        n = bad = 0
        for j in d:
            if not of(src, j) or key(src, j) not in m: continue
            v = m[key(src, j)]
            if not (normdate(v[2:]) if v.startswith("<=") else normdate(v)): bad += 1; continue
            if j.get("pd") and not force: continue
            if force: j.pop("pd", None); j.pop("pv", None)
            set_pd(j, v); n += 1
        save(d); print(f"{src}: pd/pv gesetzt für {n}, ungültig {bad}, Schlüssel ohne Treffer {len(set(m) - {key(src, j) for j in d if of(src, j)})}")
    # >>> AGY [2026-12-14] Item 3: Gehalt/Einstufung (sal) aus TSV nachtragen (Schlüssel<TAB>Gehalt)
    elif cmd == "setsal":
        src, fn = a[1], a[2]; d = load(); force = "--force" in a
        m = {}
        with open(fn, encoding="utf-8") as f:
            for l in f:
                if l.strip() and "\t" in l:
                    k, v = l.rstrip("\n").split("\t")[:2]
                    if v.strip(): m[k.strip()] = re.sub(r"\s+", " ", v).strip()[:80]
        n = 0
        for j in d:
            if not of(src, j) or key(src, j) not in m: continue
            if j.get("sal") and not force: continue
            j["sal"] = m[key(src, j)]; n += 1
        save(d); print(f"{src}: sal gesetzt für {n}")
    # <<< AGY
    elif cmd in ("add", "replace"):
        src, fn = a[1], a[2]; d = load(); hist = load_hist()
        if src.startswith("manual:") or src in ("eu-extra", "krypto-manual"):
            new = rows(fn)
            for x in new:
                x.setdefault("tr", {"eu-extra": "EU", "krypto-manual": "Krypto-Firmen"}.get(src) or src.split(":", 1)[1])
                if "p" not in x: x["p"] = calc_p(x)
            if src == "krypto-manual":
                bad = [x.get("id") for x in new if not str(x.get("id", "")).startswith("coinfinity-")]
                if bad: raise SystemExit(f"Abbruch: krypto-manual braucht ids 'coinfinity-<slug>': {bad}")
        else:
            new = [x for x in map(NORM[src], rows(fn)) if x]
        # >>> AGY [2026-12-14] Unerwünschte Berufsfelder (Pflege, Medizin, Psychologie, Lehramt, Anwalt/Recht) ausfiltern & Schlüssel in excluded.json merken
        dropped = [x for x in new if is_excluded(x)]
        if dropped:
            ex = load_excl()
            ex.setdefault(src, []).extend(key(src, x) for x in dropped if key(src, x))
            save_excl(ex)
            new = [x for x in new if not is_excluded(x)]
            print(f"{src}: {len(dropped)} ausgeschlossene Stellen ignoriert (→ {EXCL_FILE})")
        # <<< AGY
        today = rundate()
        old = {key(src, j): j for j in d if of(src, j)}
        hk = {h["key"]: h for h in hist if h.get("key")}
        fresh = []  # wirklich neue Stellen (für rp)
        back = set()  # wieder aufgetauchte Schlüssel
        if cmd == "replace":
            if not new and "--allow-empty" not in a: raise SystemExit("keine Zeilen – Abbruch")  # --allow-empty: run.py, Quelle meldet selbst 0 Stellen
            d = [j for j in d if not of(src, j)]
            # >>> AGY [2026-12-18] RawReplace (ecb/eib): Delta + 2-Tage-Bestätigung statt hartem Freeze
            if src in ("ecb", "eib") and "--force" not in a:
                live_keys = {key(src, x) for x in new}
                missing_old = [o for k, o in old.items() if k not in live_keys]
                res = reconcile_missing(missing_old, len(old), len(live_keys), today)
                if res.kept:
                    new.extend(res.kept)
                    print(f"{src}: vorgemerkt {len(res.kept)} ({res.decision.reason})")
            # <<< AGY
            newkeys = {key(src, x) for x in new}
            hist.extend(to_hist(o, k, today) for k, o in old.items() if k not in newkeys)
            if src == "eu-extra":  # schon im EU-Portal geführt: Agentur-Datensatz weglassen (weder weggefallen noch neu)
                portal = {j["id"]: j for j in d if of("eu", j)}
                paare = finde_dubletten(list(portal.values()), new)
                for x in new:
                    if x["id"] in paare:
                        p = portal[paare[x["id"]]]; p["dub"] = x["id"]
                        if not p.get("l2"): p["l2"] = x.get("l", "")  # Direktlink nur ergänzen, nie ersetzen
                new = [x for x in new if x["id"] not in paare]
                if paare: print(f"eu-extra: {len(paare)} schon im EU-Portal, weggelassen: " + ", ".join(f"{a} = {b}" for a, b in paare.items()))
            for x in new:
                if key(src, x) in old:
                    o = old[key(src, x)]
                    if src in ("ecb", "eib") and not x.get("_frozen"):  # bekannte Stelle: bereinigte Felder behalten, nur Frist/Laufzeit (und fehlendes pd) aktualisieren
                        f_new, u_new, pd_new = x.get("f", ""), x.get("u", ""), x.get("pd", ""); x.clear(); x.update(o); x["f"] = f_new; x["u"] = u_new
                        if pd_new and not o.get("pd"): x["pd"] = pd_new
                    # >>> AGY [2026-12-14] Item 3 + [2026-12-17] salInfo/_salMeta/_salChecked beim replace bewahren
                    for f in ("pd", "pv", "rp", "sal", "salInfo", "_salMeta", "_salChecked"):
                        if o.get(f) and not x.get(f): x[f] = o[f]
                    # <<< AGY
                    x["fs"] = o.get("fs") or x.get("fs") or BASE_FS
                else:
                    x["fs"] = x.get("fs") or today; fresh.append(x)
        else:
            new = [x for x in new if key(src, x) not in old]
            for x in new: x["fs"] = today; fresh.append(x)
        # Agentur-Datensatz, der bisher als Dublette eines Portal-Eintrags weggelassen war: fs des Portal-Eintrags gilt weiter
        als_dub = {p["dub"]: p for p in [*hist, *(j for j in d if of("eu", j))] if p.get("dub")} if src == "eu-extra" else {}
        for x in fresh:  # Wiederauftauchen (gleicher Schlüssel in history.json): fs aus der Historie, sonst deren pd bzw. ls – nicht den Lauftag
            h = hk.get(key(src, x))
            if h:
                x["fs"] = h.get("fs") or h.get("pd") or h.get("ls") or x["fs"]
                if h.get("pd") and not x.get("pd"): x["pd"] = h["pd"]
                back.add(id(x))
                hist = [e for e in hist if e is not h]
            elif x["id"] in als_dub:
                x["fs"] = als_dub[x["id"]].get("fs") or x["fs"]; back.add(id(x))
        cur_all = d + new
        for x in new:
            # >>> run.py: eingefrorene Datensätze (Teil-Quelle gesperrt, gescheitert oder in 2-Tage-Karenz) behalten altes ls & _miss
            if not x.pop("_frozen", False):
                x["ls"] = today
                x.pop("_miss", None)
            # <<< run.py
            apply_dauer(x, today)
        nrp = 0
        for x in fresh:
            r = find_rp(x, key(src, x), cur_all, hist, today)
            if r: x["rp"] = r; nrp += 1
            else: x.pop("rp", None)
        d.extend(new); renumber(d)
        dup, bad = maengel(d)
        if dup or bad: raise SystemExit(f"Abbruch: {src} nicht gespeichert – doppelt {dup[:10]}, ohne Titel, Rubrik oder Kategorie {bad[:10]}")
        save(d); save_hist(hist, today)
        nwa = len(back)
        print(f"{src}: {len(new)} {'ersetzt' if cmd == 'replace' else 'hinzugefügt'}, davon neu {len(fresh)} (wieder aufgetaucht {nwa}), Neu-Ausschreibungen {nrp}, Daueraufrufe {sum(1 for x in new if x.get('dauer'))}")
        for x in fresh: print("   +", key(src, x), "|", x.get("t", "")[:70], "| f", x.get("f") or "–", "| pd", x.get("pd") or "–", "| p", x.get("p", "–"), ("| rp " + x["rp"]) if x.get("rp") else "", ("| wieder aufgetaucht (fs " + x["fs"] + ")") if id(x) in back else "")
    elif cmd == "finalize":
        day = datetime.date.fromisoformat(a[1]); d = load()
        # >>> AGY [2026-12-14] Ausgeschlossene Berufsfelder auch bei finalize entfernen & Schlüssel in excluded.json sichern
        ex_dropped = [j for j in d if is_excluded(j)]
        if ex_dropped:
            ex = load_excl()
            for j in ex_dropped:
                ex.setdefault(quelle(j), []).append(key(quelle(j), j))
            save_excl(ex)
            d = [j for j in d if not is_excluded(j)]
            renumber(d)
            print(f"Ausgeschlossen entfernt (Pflege/Medizin/Psychologie/Lehramt/Anwalt): {len(ex_dropped)} (→ {EXCL_FILE})")
        # <<< AGY
        gone = expire(d, day)
        if gone: d = [j for j in d if j not in gone]
        MON = ["Jänner", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
        with open(H, encoding="utf-8") as f:
            h = f.read()
        h = re.sub(r"Stand \d{1,2}\. [A-ZÄÖÜa-zäöü]+ \d{4}", f"Stand {day.day}. {MON[day.month - 1]} {day.year}", h)
        h = re.sub(r"Stand \d{1,2}\. \d{1,2}\. \d{4}", f"Stand {day.day}. {day.month}. {day.year}", h)
        with open(H, "w", encoding="utf-8") as f:
            f.write(h)
        # Daueraufrufe (zentrale Regel) und EU-Altersstufe pb täglich neu bestimmen
        nofs = [j["id"] for j in d if not j.get("fs")]
        for j in d:
            for lk in ("l", "l2"):  # HTML-Entities aus Links (z. B. &amp;) entfernen
                if j.get(lk) and "&" in j[lk]: j[lk] = html.unescape(j[lk])
            # >>> AGY [2026-12-16] HTML-Entities auch aus Titeln entfernen (z. B. oegk-2165 &amp;)
            if j.get("t") and "&" in j["t"]: j["t"] = html.unescape(j["t"])
            # <<< AGY
            apply_dauer(j, a[1])
            if "p" not in j: j["p"] = calc_p(j)
            if j.get("id", "").startswith("eu-"):
                if normdate(j.get("pd")): j["pb"] = stufe(j["pd"], day)
                elif normdate(j.get("pv")): j["pb"] = stufe(j["pv"], day)  # Stufe des Mindestalters (pv = spätestens veröffentlicht)
                else: j.pop("pb", None)
            # >>> AGY [2026-12-14] Item 6: EU-Befristung bei Bestandsdaten in finalize nachziehen
            if j.get("tr") == "EU" and not j.get("bef") and eu_is_bef(j.get("d"), j.get("t"), j.get("u")):
                j["bef"] = True
            # <<< AGY
            if j.get("tr") == "Bund":  # hier statt beim Einlesen: gilt so auch für bekannte Stellen, die kein Lauf neu liest
                if j.get("sal"): j["sal"] = ohne_doppelte_einstufung(j["sal"])
                if j.get("u"): j["u"] = ohne_leere_angabe(j["u"])
        # >>> AGY [2026-12-17] Deterministische White-/Blue-Collar-Einordnung (wc 0..100 & wcInfo) bei jedem finalize berechnen
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from fetch import collar as _collar
        _cst = _collar.apply_collar(d)
        print(f"White-/Blue-Collar: White={_cst['white']} | Gemischt={_cst['mixed']} | Blue={_cst['blue']}")
        # <<< AGY
        apply_ort(d)  # Ortsregel (Wien oder Remote): setzt nur das Feld os, entfernt nichts
        print(ort_bericht(d))
        apply_einstieg(d)  # Einstiegsart: Angabe der Quelle, sonst eindeutige Wörter im Titel
        print(einstieg_bericht(d))
        hist = load_hist()  # Verlauf der Seite folgt derselben Regel; vorhandene Werte stammen von der offenen Stelle
        apply_ort([h for h in hist if not h.get("os")])
        hist = save_hist(hist, a[1])
        save(d)
        # >>> AGY [2026-12-14] Lokaler file://-Fallback: jobs-data.js (inkl. history) neben jobs.json mitaktualisieren
        js_path = os.path.join(os.path.dirname(J) or ".", "jobs-data.js")
        js_safe = lambda obj: json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
        with open(js_path, "w", encoding="utf-8") as f:
            f.write("window.__JOBS__=" + js_safe(d) + ";\nwindow.__HIST__=" + js_safe(hist) + ";\n")
        # <<< AGY
        # Prüfungen Veröffentlichungsdatum (nur Warnungen)
        warn = []
        for j in d:
            for f in ("pd", "pv", "ls", "rp", "fs"):
                v = j.get(f)
                if v and normdate(v) != v: warn.append(f"{j['id']}: {f}={v!r} ungültiges Format")
            p = j.get("pd")
            if not p or normdate(p) != p: continue
            pdd = datetime.date.fromisoformat(p)
            if pdd > day: warn.append(f"{j['id']}: pd {p} liegt in der Zukunft")
            if j.get("fs") and normdate(j["fs"]) == j["fs"] and p > j["fs"]: warn.append(f"{j['id']}: pd {p} nach fs {j['fs']}")
            fd = fdate(j.get("f", ""))
            if fd and pdd > fd: warn.append(f"{j['id']}: pd {p} nach Frist {j['f']}")
        if nofs: warn.insert(0, f"{len(nofs)} Datensätze ohne fs (Erfassungsdatum): {nofs[:5]}")
        for w in warn[:40]: print("WARNUNG", w)
        if len(warn) > 40: print(f"WARNUNG … und {len(warn) - 40} weitere")
        cov = collections.Counter((j["tr"], "pd" if j.get("pd") else "pv" if j.get("pv") else "–") for j in d)
        print("Veröffentlichungsdatum je Rubrik (pd / pv / ohne):", {t: f"{cov[(t, 'pd')]}/{cov[(t, 'pv')]}/{cov[(t, '–')]}" for t in sorted({j['tr'] for j in d})})
        print(f"Daueraufrufe {sum(1 for j in d if j.get('dauer'))} | Neu-Ausschreibungen (rp) {sum(1 for j in d if j.get('rp'))} | ohne ls {sum(1 for j in d if not j.get('ls'))}")
        # Prüfungen
        dup, bad = maengel(d)
        exp = [j["id"] for j in d if isdate(j.get("f", "")) and datetime.date(*map(int, reversed(j["f"].split(".")))) < day]
        print("Gesamt", len(d), dict(collections.Counter(j["tr"] for j in d)))
        nw = [j for j in d if j.get("fs") == a[1]]
        def fresh(j):  # gleiche Regel wie index.html: pd höchstens 7 Tage vor fs, ohne pd nur außerhalb der Erst-Erfassung der Quelle
            if j.get("pd"): return j["pd"] >= (datetime.date.fromisoformat(j["fs"]) - datetime.timedelta(days=7)).isoformat()
            return j["fs"] > BASE_FS_TR.get(j["tr"], BASE_FS)
        nn = [j for j in nw if fresh(j)]
        print(f"Neu an diesem Tag (fs={a[1]}): {len(nn)} neu", dict(collections.Counter(j["tr"] for j in nn)), f"| zusätzlich neu erfasst (ältere Veröffentlichung): {len(nw) - len(nn)}")
        print(f"Profilbezug p≥1 gesamt {sum(1 for j in d if (j.get('p') or 0) >= 1)}, davon p=2 {sum(1 for j in d if j.get('p') == 2)}")
        print("Duplikate", dup[:10], "| unvollständig", bad[:10], f"| Frist abgelaufen aber noch online: {len(exp)}")
        if dup or bad: raise SystemExit("Prüfung fehlgeschlagen")
    else:
        raise SystemExit(__doc__)

if __name__ == "__main__":
    main(sys.argv[1:] or ["help"])
