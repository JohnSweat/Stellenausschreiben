"""Gehalt aus dem Klartext eines Inserats lesen. Reine Funktionen ohne Abruf, gemeinsam für alle Quellen mit Inseratstext.

Die Einheit stammt nur aus dem Text. Nennt er keine, bleibt sie weg: Der Betrag allein beweist nicht „pro Monat“.
Einzige Ausnahme: Ab _SICHER_JAHR kann ein Betrag nur ein Jahresgehalt sein.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_ZAHL = (r"(?:\d{1,3}(?:[. ]\d{3})+(?:,\d{1,3})?"   # 3.954,00 · 55 307,00 · 56 894,320 (Tippfehler bei BRZ)
         r"|\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?"        # 2,619.73 (englisch)
         r"|\d{1,6}(?:,\d{1,2})?)")
_WAEHRUNG = r"(?:€|EUR\b|Euro\b)"
_STRICH = r"(?:\s?[,.]?\s?[-–]+)?"                    # „3.100,-“, „47.600 ,-“, „5.444,--“
_BETRAG = re.compile(rf"{_WAEHRUNG}\s*(?P<nach>{_ZAHL})(?![\d.,]*\d)|(?<![\d.,])(?P<vor>{_ZAHL}){_STRICH}\s*{_WAEHRUNG}", re.I)
_BIS_DAVOR = re.compile(rf"(?<![\d.,])({_ZAHL}){_STRICH}\s*(?:bis|–|-)\s*$", re.I)
_BIS_DANACH = re.compile(rf"^{_STRICH}\s*(?:\([^)]{{0,20}}\)\s*)?(bis|und|and|to|–|-)\s*{_WAEHRUNG}?\s*({_ZAHL})(?![\d.,]*\d)", re.I)
_ZWISCHEN = re.compile(r"\b(?:zwischen|between)\s*$", re.I)

_KEIN_GEHALT = re.compile(
    r"prämie|bonus|zuschuss|gutschein|bis zu\b|up to\b|(?<!inkl\. )überzahlung|essens|voucher|savings|ersparnis|einzahlung|pauschale"
    r"|nebenbez|zulage|budget|geringfügigkeitsgrenze|verkehrswert|umsatz|bezug|förder|ausbildungsgehalt|umfassenden ausbildung verdienst", re.I)
_KEIN_GEHALT_DANACH = re.compile(
    r"^\W*(?:billion|million|mio|mrd|m\b|k\b|netto\b|in meal|essens|ersparnis|zuschuss|prämie|bonus|gutschein|lidl gutschein)", re.I)
_IST_GEHALT = re.compile(r"entgelt|gehalt|lohn|einkommen|verdien|brutto|\bgross\b|salary|remuneration|compensation|bezahlung|vergütung"
                         r"|taschengeld|ausbildungsbe(?:trag|itrag)|contribution|wieviel\?", re.I)
# Reicht nur bei Beträgen, die ein Jahresgehalt sein müssen: „… liegt über dem Kollektivvertrag und startet ab 95.000 EUR (All-In)“
_IST_JAHRESGEHALT = re.compile(r"kollektivvertrag|\bKV\b|collective agreement|startet ab", re.I)

_LEHRJAHR = re.compile(r"(?:\b(\d)\.|\b(erste[ns]?))\s*(?:Lehrjahr\b|Lj\b)[^€\d]{0,30}$", re.I)
# „Lehrjahr“ ist keine Einheit: Vor „Jahr“ und „Monat“ darf kein Buchstabe stehen.
_JE = r"(?:/\s*|\b(?:pro|im|per)\s+)"
_JAHR = re.compile(rf"{_JE}(?:Jahr|year)\b|\bjährlich\b|\bJahres(?:brutto|gehalt)|Bruttojahres|\bannual|\bp\.\s?a\.", re.I)
_MONAT = re.compile(rf"{_JE}(?:Monat|month)\b|\bmonatlich(?:e[nrs]?)?\b|\bMonats(?:brutto|gehalt)|Bruttomonats|\bmonthly\b|\bp\.\s?m\.", re.I)
_STUNDE = re.compile(rf"^\W*(?:brutto\s*)?{_JE}(?:Stunde|Std|hour)\b", re.I)
_OFT_IM_JAHR = re.compile(r"\b1[24]\s?(?:x|×|-?\s?mal)\s*(?:jährlich|pro Jahr|im Jahr)", re.I)  # Zahl der Auszahlungen, keine Einheit
_KLAMMER_MIT_BETRAG = re.compile(r"\([^)]*\d[^)]*\)")  # „(bzw. € 3.057,65 monatlich x 14)“ gehört nicht zum Betrag davor
_TEILZEIT = re.compile(r"^\W*(?:brutto\s*)?(?:(?:/|pro\b|im\b)\s*Monat\s*)?(?:(?:für|bei)\s+)?(\d{1,2}(?:,\d)?)\s*(?:Wochens|S)tunden", re.I)
_VOLLZEIT_AB_STUNDEN = 35  # kürzeste Vollzeit in den gelesenen Kollektivverträgen

_ZEICHEN_DAVOR = 140  # ITSV: „Monatsbruttogehalt für Angestellte im ITKV für 38,5 Wochenstunden beginnt für diese Position bei EUR 3954“
_ZEICHEN_DANACH = 45
_ZEICHEN_LEHRJAHRE = 130  # die Einheit steht vor oder hinter der Liste aller Lehrjahre
_SICHER_JAHR = 20_000
_MINDESTENS = {" /Mo.": 400, " /Jahr": 5_000, "": 400}  # darunter: Zuschüsse und Rabatte, kein Gehalt


@dataclass(frozen=True)
class _Fund:
    betrag: str
    einheit: str
    davor: str


def _zahl(roh: str) -> tuple[float, str]:
    """Betrag als Zahl und in österreichischer Schreibweise; Nachkommastellen wie in der Quelle."""
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?", roh):  # englisch
        roh = roh.replace(",", "").replace(".", ",")
    ganz, _, rest = roh.partition(",")
    ganz, rest = re.sub(r"\D", "", ganz), rest[:2]
    return float(f"{ganz}.{rest or 0}"), f"{int(ganz):,}".replace(",", ".") + (f",{rest}" if rest else "")


def _letzte(muster: re.Pattern, text: str) -> int:
    """Wo der letzte Treffer endet; -1 ohne Treffer."""
    return max((m.end() for m in muster.finditer(text)), default=-1)


def _einheit(davor: str, danach: str, wert: float) -> str:
    """Die Angabe hinter dem Betrag gilt vor der Angabe davor; auf jeder Seite zählt die nächstgelegene."""
    if _STUNDE.search(danach):
        return " /Std."
    danach = _KLAMMER_MIT_BETRAG.sub("", _OFT_IM_JAHR.sub("", danach))[:_ZEICHEN_DANACH]
    jahr, monat = _JAHR.search(danach), _MONAT.search(danach)
    if jahr and (not monat or jahr.start() < monat.start()):
        return " /Jahr"
    if monat and wert < _SICHER_JAHR:
        return " /Mo."
    jahr_davor, monat_davor = _letzte(_JAHR, davor), _letzte(_MONAT, davor)
    if wert >= _SICHER_JAHR or jahr_davor > monat_davor:
        return " /Jahr"
    return " /Mo." if monat_davor >= 0 else ""


def _spanne(roh: str, davor: str, danach: str) -> tuple[float, str]:
    """Betrag, bei „x bis y“ beide Grenzen; gewertet wird die untere."""
    wert, text = _zahl(roh)
    unten = _BIS_DAVOR.search(davor)
    if unten and _zahl(unten[1])[0] < wert:
        return _zahl(unten[1])[0], f"{_zahl(unten[1])[1]}–{text}"
    oben = _BIS_DANACH.search(danach)
    if oben and (oben[1].lower() not in ("und", "and") or _ZWISCHEN.search(davor)) and _zahl(oben[2])[0] > wert:
        return wert, f"{text}–{_zahl(oben[2])[1]}"
    return wert, text


def _funde(text: str):
    """Alle Beträge, die ein Gehalt sind, in der Reihenfolge des Textes."""
    ende_vorher = 0
    for m in _BETRAG.finditer(text):
        davor = text[max(ende_vorher, m.start() - _ZEICHEN_DAVOR):m.start()]
        danach = text[m.end():m.end() + 3 * _ZEICHEN_DANACH]
        ende_vorher = m.end()
        wert, betrag = _spanne(m["nach"] or m["vor"], davor, danach)
        # Das letzte Wort vor dem Betrag entscheidet: „… Prämien. Das Mindestgehalt beträgt € …“ ist ein Gehalt.
        lehrjahr = _LEHRJAHR.search(davor)
        if lehrjahr:
            if (lehrjahr[1] or "1") == "1" and not _KEIN_GEHALT.search(lehrjahr[0]):
                umfeld = text[max(0, m.start() - _ZEICHEN_LEHRJAHRE):m.end() + _ZEICHEN_LEHRJAHRE]
                yield _Fund(betrag, (" /Mo." if _MONAT.search(umfeld) else "") + " im 1. Lehrjahr", davor)
            continue
        gehalt, anderes = _letzte(_IST_GEHALT, davor), _letzte(_KEIN_GEHALT, davor)
        if anderes >= max(gehalt, 0) or _KEIN_GEHALT_DANACH.search(danach):
            continue
        einheit = _einheit(davor, danach, wert)
        nah = danach[:_ZEICHEN_DANACH]
        belegt = gehalt >= 0 or _MONAT.search(nah) or _JAHR.search(nah) or (wert >= _SICHER_JAHR and _IST_JAHRESGEHALT.search(davor))
        if not belegt or wert < _MINDESTENS.get(einheit, 0):
            continue
        stunden = _TEILZEIT.search(re.sub(rf"^{_STRICH}", "", danach))
        if stunden and float(stunden[1].replace(",", ".")) < _VOLLZEIT_AB_STUNDEN:
            einheit += f" bei {stunden[1]} Std./Woche"
        yield _Fund(betrag, einheit, davor)


def lies_gehalt(text: str) -> str:
    """Erster Betrag, der ein Gehalt ist, zum Beispiel „€ 2.603,24 /Mo.“; bei Lehrstellen der des 1. Lehrjahres. Sonst „“.
    Praktika mit eigenem Entgelt für Schüler:innen und Studierende zeigen beide."""
    funde = list(_funde(re.sub(r"\s+", " ", (text or "").replace("\xad", ""))))
    if not funde:
        return ""
    erster = funde[0]
    if "Schüler" in erster.davor:
        studierende = next((f for f in funde[1:] if "Studierende" in f.davor), None)
        if studierende:
            return f"€ {erster.betrag}{erster.einheit} (Schüler:innen), € {studierende.betrag}{studierende.einheit} (Studierende)"
    return f"€ {erster.betrag}{erster.einheit}"
