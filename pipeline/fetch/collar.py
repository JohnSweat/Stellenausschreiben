# >>> AGY [2026-12-17] Deterministische, erweiterbare White-/Blue-Collar-Bewertung (ohne KI)
"""Deterministische, regelbasierte Einordnung von Stellen nach White-Collar- vs. Blue-Collar-Anteil.

Ergebnis je Stelle:
  - wc (int 0..100): White-Collar-Anteil in % (0 = rein Blue Collar / Handwerk & Praxis,
    100 = rein White Collar / Büro, IT & Akademisch; Mischstellen in sauberen 10-%-Stufen 20..80).
  - wcInfo (str): kurze, nachvollziehbare Begründung der erkannten Signale (für Tooltip).

Aufbau bewusst deklarativ und leicht ausbaubar:
  Neue Berufe, Fachbegriffe, Besoldungsgruppen oder Arbeitgeber-Gewichte können einfach in den
  Regeltabellen unten ergänzt werden; der nächste Tageslauf / `tool.py finalize` berechnet alle
  Stellen automatisch neu.
"""
from __future__ import annotations

import re

# ---------- 1. Deklarative Regeltabellen (leicht erweiter- & anpassbar) ----------

# Explizite Misch-/Brückenrollen: (Name, Regex auf Titel, White-Gewicht, Blue-Gewicht)
HYBRID_ROLES: list[tuple[str, re.Pattern, float, float]] = [
    # ~70 % White / 30 % Blue (überwiegend Planung/Leitung/Koordination mit Baustellen-/Anlagenanteil)
    ("Bauleitung/ÖBA", re.compile(r"bauleit|bauaufsicht|\böba\b|bauprojekt|bauherr|baumanag|bautechnik\w*\s*(?:projekt|plan|kalkul|ausschreib)", re.I), 4.4, 1.9),
    ("Facility/Objektmanagement", re.compile(r"facility\s*manag|objektmanag|immobilienverwalt|hausverwalt|gebäudemanag", re.I), 4.2, 1.8),
    ("Sicherheit/Brandschutz", re.compile(r"sicherheitsfachkraft|brandschutzbeauftrag|arbeitssicherheit|hse[\-\s]|ehs[\-\s]", re.I), 4.0, 1.8),
    ("OT/Leitstelle/Netzplanung", re.compile(r"\bot[\-\s](?:security|admin|engineer|technik)|netzplan|energiemanag|anlagenprojekt", re.I), 4.2, 1.8),
    ("Techn. Einkauf/Kalkulation", re.compile(r"kalkulant|technisch\w*\s*einkauf|bauabrechn|massenermittl", re.I), 4.2, 1.6),

    # ~50 % White / 50 % Blue (ausgewogene Mischung aus Organisation/Doku/Kunde & praktischer Technik/Betrieb)
    ("Meister/Polier/Werkmeister", re.compile(r"werkmeister|bauhofleit|autobahnmeister|betriebsmeister|bühnenmeister|gärtnermeister|(?<!wagen)(?<!haus)meister(?::?in|\*in)?\b|polier\b", re.I), 3.0, 3.0),
    ("Field/Servicetechnik", re.compile(r"service[\-\s]?techni|field\s*(?:service|engineer|technician)|außendienst[\-\s]?techni|kundendienst[\-\s]?techni|inbetriebnahm", re.I), 2.8, 3.2),
    ("Prüf-/Mess-/Labortechnik", re.compile(r"prüftechni|messtechni|labortechni|strahlenschutz|vermessungstechni|qualitätsprüf|werkstoffprüf|chemielabor", re.I), 3.0, 3.0),
    ("Leitstelle/Disposition", re.compile(r"fahrdienstleit|leitstelle|notruf.*leitstelle|disponent|disposition|betriebsleit|verkehrsleit", re.I), 3.2, 2.8),
    ("IT-Vor-Ort/Infrastruktur", re.compile(r"arbeitsplatz[\-\s]?support|onsite[\-\s]?support|it[\-\s]?systemtechni|hardware[\-\s]?techni|netzwerk[\-\s]?techni.*vor\s*ort|funktechni", re.I), 3.2, 2.8),
    ("Objekt-/Anlagenbetreuung", re.compile(r"objektbetreu|technisch\w*\s*gebäud|hkls[\-\s]?(?:plan|projekt|technik)|energie[\-\s]?berater", re.I), 2.8, 3.2),

    # ~30 % White / 70 % Blue (überwiegend Praxis/Anlage/Werkstatt mit Führungs- oder Dokuanteil)
    ("Vorarbeiter/Schichtleitung", re.compile(r"vorarbeiter|schichtleit|partieführ|teamleit\w*\s*(?:instandhalt|werkstatt|betrieb|reinig|lager|montage|bau)", re.I), 1.9, 4.3),
    ("Haustechnik/Betriebstechnik", re.compile(r"haustechni|betriebstechni|instandhaltungs[\-\s]?koordinat|wartungs[\-\s]?koordinat|mautstelle", re.I), 1.8, 4.2),
]

# Starke White-Collar-Signale im Titel (+5.0)
WHITE_STRONG: list[tuple[str, re.Pattern]] = [
    ("IT/Software", re.compile(r"software|developer|entwickler|programmer|devops|cloud\s*(?:arch|eng|spec)|data\s*(?:sci|eng|anal)|machine\s*learning|\bai\b|\bki\b|cyber\s*sec|infosec|sap\s*(?:berater|consult|arch|dev|eng)|frontend|backend|fullstack|full-stack|scrum|product\s*owner|ux|ui[\-\s]?design|web[\-\s]?dev|applikationsentwickl|informatik|it[\-\s]?(?:arch|consult|manag|proj|sec|gov|audit|control|berater|spezialist|koordinator|admin)", re.I)),
    ("Finanz/Steuer/Audit", re.compile(r"controll|buchhalt|bilanz|accountant|accounting|steuerberat|tax\b|wirtschaftsprüf|audit|revision|treasury|finance|finanz(?:referent|expert|analyst|manag|buchhalt)|payroll|personalverrechn|lohnverrechn|kredit(?:risiko|analyst|prüf)|actuar|aktuar", re.I)),
    ("Compliance/Risk/Recht", re.compile(r"compliance|\baml\b|\bkyc\b|fraud|betrugsbekämpf|geldwäsche|risk|risikomanag|jurist|legal|recht(?:s|lich)|datenschutz|privacy|gdpr|dsgvo|regulat|aufsicht|governance|vertragsmanag|vergaberecht|procurement|einkäufer|claim\s*manag", re.I)),
    ("Beratung/Analyse/Strategie", re.compile(r"consultant|berater|advisor|analyst|strateg|research|wissenschaft|economist|ökonom|statist|policy\s*officer|programme?\s*officer|project\s*officer|business\s*anal|requirements\s*eng|transformation|enablement", re.I)),
    ("Büro/Verwaltung/Management", re.compile(r"sachbearbeit|referent|sekretariat|secretary|assistenz(?!schulwart)|assistent(?!\w*schulwart)|assistant(?!\s*(?:cook|chef|mechanic|electrician))|büro(?:kauf|kraft|mitarbeit|organis)|verwalt|administration|administrative|office\s*manag|back[\-\s]?office|kundenservice|kundenbetreu|call[\-\s]?center|servicecenter|kassa|hr\b|human\s*resources|recruit|personal(?:entwickl|manag|referent|betreu)|marketing|kommunikation|communications|pressesprech|redakt|journalist|übersetz|translator|interpreter|bibliothekar|library\s*assistant|archivar|director|head\s+of|abteilungsleit|bereichsleit|geschäftsführ|projektmanag|projektleit|produktmanag|product\s*manag|wohnungsmanag|travelmanag|produktionsplan|koordinator|key\s*account|sales\s*(?:manag|rep|exec)|vertrieb(?:s|sinnendienst)", re.I)),
    ("Akademisch/Trainee/Büro-Lehre", re.compile(r"verwaltungspraktik|ferialpraktik\w*\s*(?:admin|finanz|büro|it)|summer\s*analyst|graduate\s*program|blue\s*book|trainee|intern(?:ship)?\b|lehre\s*(?:büro|einkauf|finanz|bank|applikationsentwickl|it|informationstechnolog|medien|verwalt|spedition)", re.I)),
]

# Starke Blue-Collar-Signale im Titel (+5.2)
BLUE_STRONG: list[tuple[str, re.Pattern]] = [
    ("Elektro/Installation", re.compile(r"elektriker|elektroinstallat|elektromonteur|elektrotechnik\w*(?!.*(?:studium|ingenieur|projektmanag|architekt))|starkstrom|schwachstrom|oberleitung|fahrleitung|kabelmont|energietechnik\w*\s*(?:lehr|mont|instand)", re.I)),
    ("Mechanik/Metall/KFZ", re.compile(r"mechaniker|schlosser|metalltechnik|kfz|kraftfahrzeug|karosserie|spengler|lackierer|schweißer|dreher|fräser|zerspan|mechatronik\w*(?!.*(?:ingenieur|projekt|entwickl|architekt))|fahrzeugtechnik|triebwagen|schienenfahrzeug|wagenmeister", re.I)),
    ("Bau/Holz/Handwerk", re.compile(r"tischler|zimmerer|maurer|maler(?:in|\*in|:in)?\b|dachdecker|fliesenleger|installateur|\bhkls\b|heizung|lüftung|sanitär|rohrbau|tiefbau|hochbau|gleisbau|oberbau|betonbau|gerüstbau|bühnentechnik|veranstaltungstechnik|handwerk|facharbeiter|hilfsarbeiter|angelernte\w*\s*arbeiter", re.I)),
    ("Fahren/Betrieb/Bahn", re.compile(r"triebfahrzeugführ|lokführer|verschub|buslenker|straßenbahnfahr|u-bahn-fahr|berufskraftfahr|kraftfahr|chauffeur|lkw[\-\s]?fahr|zustellfahr|lenker(?:in|\*in|:in)?\b|matrose|schiffsführ|streckenwart|winterdienst|straßenerhalt|bahnsteig|zugbegleit|mähbootfahr", re.I)),
    ("Reinigung/Haus/Garten", re.compile(r"reinigung|raumpfleg|stubenpersonal|hausmeister|hausbetreu|hausarbeit|schulwart|friedhofsarbeit|portier|wachdienst|objektschutz|sicherheitsdienst|gärtner(?!meister)|gartenbau|grünraum|baumpfleg|forst(?:arbeit|wirt)|landschaftsgärt", re.I)),
    ("Lager/Logistik/Post", re.compile(r"lagerarbeit|lagermitarbeit|stapler|kommissionier|verlad|zusteller|paketzustell|briefträger|postbote|post[\-\s]?wertlogistik|magazinier|güterumschlag|transportarbeit|bauhof|abfall|müll|kanal(?:arbeit|reinig)", re.I)),
    ("Küche/Gastronomie", re.compile(r"\bkoch\b|köchin|oberköch|küchenhilfe|küchenmitarbeit|catering|kellner|gastronomie|abwäscher|bäcker|fleischer", re.I)),
    ("Montage/Instandhaltung", re.compile(r"monteur|instandhalt(?:er|ungstechni|ungsmitarbeit)|wartungstechni|entstör|störungsdienst|reparatur|werkstatt(?:mitarbeit|techni)|maschinenführ|anlagenbedien|produktionsmitarbeit|produktionsarbeit|schichtarbeit", re.I)),
]

# Mittlere White-Collar-Signale (+2.2 Titel / +1.2 Kontext)
WHITE_MED: list[tuple[str, re.Pattern]] = [
    ("Digital/Daten/Systeme", re.compile(r"\bit\b|digital|daten|data|cloud|software|system(?:anal|arch|betreu|admin)|portal|erp|crm|bi\b|power\s*bi|excel|analytics|ki-portal", re.I)),
    ("Konzept/Planung/Steuerung", re.compile(r"konzept|planung|steuerung|prozess|qualität|organisation|reporting|bericht|strategie|koordination|projektabwickl|beratung|training|schulung|einkauf|vertrag", re.I)),
    ("Ingenieur/Akademie", re.compile(r"ingenieur|dipl\.-?ing|architekt(?!ur.*handwerk)|wissenschaft|ökonom|akademi|spezialist|expert", re.I)),
]

# Mittlere Blue-Collar-Signale (+2.2 Titel / +1.1 Kontext)
BLUE_MED: list[tuple[str, re.Pattern]] = [
    ("Anlage/Netz/Technik-Feld", re.compile(r"kraftwerk|umspannwerk|trafostation|hochspannung|fernwärme|rohrnetz|netzbetrieb|werkstätte|baustelle|fuhrpark|fahrzeug|schienen|gleis|tunnel|brücke|halle|gebäude(?:technik|reinig)|betriebsstandort", re.I)),
    ("Praxis/Schicht/Handwerk", re.compile(r"handwerk|werkstatt|montage|wartung|instandhaltung|reparatur|lager|transport|schichtdienst|nachtdienst|rufbereitschaft|außendienst", re.I)),
]

# Handwerkliche Lehrberufe (wenn "Lehre/Lehrling/Lehrberuf" vorkommt)
BLUE_LEHRE = re.compile(
    r"elektro|metall|kfz|kraftfahrzeug|fahrzeug|karosserie|mechatronik|gleisbau|tischler|schlosser|installateur|hkls|maler|maurer|koch|köchin|gärtner|matrose|betriebslogistik|lager|bühnen|hochbau|tiefbau|bautechnik|energietechnik|maschinenbau|zerspan|landmaschinen",
    re.I,
)
WHITE_LEHRE = re.compile(
    r"büro|einkauf|finanz|bank|verwaltung|applikationsentwickl|informationstechnolog|\bit\b|medien|spedition|handel|kaufmann|kauffrau|immobilien|steuer|rechtskanzlei|personal",
    re.I,
)

# Arbeitgeber, deren Stellen überwiegend White-Collar sind (sanfter Prior +2.0; explizite Blue-Signale im Titel überschreiben!)
WHITE_EMPLOYERS = {
    "EU", "Internationale Org.", "Big 4", "AI-Unternehmen", "Krypto-Firmen",
    "FinTech & RegTech", "AT-Banken", "BRZ", "FMA", "OeNB", "RTR",
    "E-Control", "Schienen-Control", "Statistik Austria", "OeBFA", "AK Wien",
}


def _snap_wc(raw: float) -> int:
    """Rundet auf saubere Stufen (0, 20, 30, 40, 50, 60, 70, 80, 100), damit Karten visuell klar bleiben."""
    if raw >= 88.0:
        return 100
    if raw <= 12.0:
        return 0
    step = int(round(raw / 10.0) * 10)
    return max(20, min(80, step))


def classify(job: dict) -> tuple[int, str]:
    """Berechnet (wc_prozent, begruendung) deterministisch ohne KI."""
    title = str(job.get("t") or "")
    detail = str(job.get("d") or "")
    dept = str(job.get("b") or "")
    cat = str(job.get("c") or "")
    tr = str(job.get("tr") or "")
    mode = str(job.get("m") or "")
    sal = str(job.get("sal") or "")
    unit = str(job.get("unit") or "")
    ctx_txt = f"{detail} {dept} {unit}"

    w, b = 0.0, 0.0
    w_tags: list[str] = []
    b_tags: list[str] = []
    has_strong_w = False
    has_strong_b = False
    has_hybrid = False

    def add_w(pts: float, tag: str = ""):
        nonlocal w
        w += pts
        if tag and tag not in w_tags:
            w_tags.append(tag)

    def add_b(pts: float, tag: str = ""):
        nonlocal b
        b += pts
        if tag and tag not in b_tags:
            b_tags.append(tag)

    # 1. Explizite Misch-/Brückenrollen im Titel
    for label, rx, wp, bp in HYBRID_ROLES:
        if rx.search(title):
            add_w(wp, label)
            add_b(bp, label)
            has_hybrid = True

    # 2. Starke Titel-Signale
    for label, rx in WHITE_STRONG:
        if rx.search(title):
            add_w(5.0, label)
            has_strong_w = True

    for label, rx in BLUE_STRONG:
        if rx.search(title):
            add_b(5.4, label)
            has_strong_b = True

    # 3. Lehrberufe sauber unterscheiden (Büro-/IT-Lehre vs. Handwerks-Lehre)
    if re.search(r"\blehr(?:e|ling|beruf|ausbildung)\b", title, re.I):
        if BLUE_LEHRE.search(title):
            add_b(5.5, "Handwerks-Lehre")
            has_strong_b = True
        elif WHITE_LEHRE.search(title):
            add_w(5.0, "Büro/IT-Lehre")
            has_strong_w = True

    # 4. Mittlere Signale in Titel & Kontext (Fachbereich/Abteilung)
    for label, rx in WHITE_MED:
        if rx.search(title):
            add_w(2.2, label)
        elif rx.search(ctx_txt) and not has_strong_b:
            add_w(1.1, label)

    for label, rx in BLUE_MED:
        if rx.search(title):
            add_b(2.2, label)
        elif rx.search(ctx_txt) and not has_strong_w:
            add_b(1.0, label)

    # 5. Objektive Einstufungs-, Besoldungs- & Arbeitsmodus-Signale
    if re.search(r"\bh[1-5](?:/\d)?\b", sal, re.I):  # Österreichischer Bund: Handwerklicher Dienst h1–h5!
        add_b(5.8, "Handwerklicher Dienst (h)")
        has_strong_b = True
    elif re.search(r"\b(?:v[12]|a[12])(?:/\d)?\b|\bAD\s*\d|\bAST|\bFG\s*I|\bP-[1-5]|\bD-[12]|\bG-[1-7]|\bBand\s*[A-M]", f"{sal} {detail}"):
        add_w(4.2, "Akad./Verwaltungs-Schema")

    if re.search(r"\bremote\b|home\s*office|telearbeit", f"{mode} {title}", re.I):
        add_w(3.0, "Remote/Homeoffice")
    elif re.search(r"\bhybrid\b", mode, re.I) and not has_strong_b:
        add_w(1.6, "Hybrid")

    # 6. Kategorie- & Arbeitgeber-Priors (nur wenn kein eindeutiges gegenteiliges starkes Signal vorliegt)
    if cat == "Handwerk & Service" and not has_strong_w:
        add_b(2.8, "Handwerk & Service")
    elif cat in ("Finanz & Aufsicht", "Recht", "Verwaltung") and not has_strong_b and not has_hybrid:
        add_w(2.2, cat)
    elif cat == "Technik & IT" and not has_strong_b:
        if re.search(r"\bIT\b|Software|Data|Cyber|Cloud|Digital|SAP|AI|KI", f"{title} {ctx_txt}", re.I):
            add_w(2.0, "IT")

    if tr in WHITE_EMPLOYERS and not has_strong_b:
        add_w(2.0, "Büro/Institution")

    # 7. Berechnung & saubere Rundung
    tot = w + b
    if tot <= 0:
        wc = 100 if cat != "Handwerk & Service" else 0
    else:
        wc = _snap_wc(100.0 * w / tot)

    # Kompakte, transparente Begründung für Tooltip
    if wc == 100:
        info = f"White Collar (100 % Büro/IT) · {', '.join(w_tags[:3]) or cat or 'Büro'}"
    elif wc == 0:
        info = f"Blue Collar (100 % Handwerk/Praxis) · {', '.join(b_tags[:3]) or cat or 'Handwerk'}"
    else:
        bc = 100 - wc
        parts = []
        if w_tags:
            parts.append("Büro: " + ", ".join(w_tags[:2]))
        if b_tags:
            parts.append("Praxis: " + ", ".join(b_tags[:2]))
        info = f"Gemischt ({wc} % White / {bc} % Blue)" + (f" · {' | '.join(parts)}" if parts else "")
    return wc, info


def apply_collar(jobs: list[dict]) -> dict[str, int]:
    """Setzt wc (0..100) und wcInfo für alle Stellen und liefert eine Statistik."""
    stats = {"white": 0, "mixed": 0, "blue": 0}
    for j in jobs:
        wc, info = classify(j)
        j["wc"] = wc
        j["wcInfo"] = info
        if wc >= 80:
            stats["white"] += 1
        elif wc <= 20:
            stats["blue"] += 1
        else:
            stats["mixed"] += 1
    return stats
# <<< AGY
