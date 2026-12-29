"""Gehalt aus dem Klartext eines Inserats lesen (Wiener Stadtwerke, ÖBB). Reine Funktionen ohne Abruf.

Die Einheit stammt nur aus dem Text. Nennt er keine, bleibt sie weg: Der Betrag allein beweist nicht „pro Monat“.
"""
from __future__ import annotations

import re

_BETRAG = re.compile(r"(?:€|EUR\b|Euro\b)\s*(\d{1,3}(?:[. ]\d{3})+|\d{3,6})(?:,(\d{1,2})(?!\d))?(?![\d.]*\d)")
_KEIN_GEHALT = re.compile(r"prämie|bonus|zuschuss|gutschein|bis zu|(?<!inkl\. )überzahlung", re.I)
_IST_GEHALT = re.compile(r"entgelt|gehalt|lohn|einkommen|verdien", re.I)
_LEHRJAHR = re.compile(r"(?:\b(\d)\.|\b(erste[ns]?))\s*Lehrjahr\b[^€\d]{0,30}$", re.I)
# „Lehrjahr“ ist keine Einheit: Vor „Jahr“ und „Monat“ darf kein Buchstabe stehen.
_JE = r"(?:/|\bpro|\bim)\s*"
_JAHR = re.compile(rf"{_JE}Jahr\b|\bjährlich\b|\bJahresbrutto", re.I)
_MONAT = re.compile(rf"{_JE}Monat\b|\bmonatlich(?:e[nrs]?)?\b|\bMonatsbrutto", re.I)
_KLAMMER_MIT_BETRAG = re.compile(r"\([^)]*\d[^)]*\)")  # „(bzw. € 3.057,65 monatlich x 14)“ gehört nicht zum Betrag davor
_ZEICHEN_DAVOR = 60
_ZEICHEN_DANACH = 45
_ZEICHEN_LEHRJAHRE = 130  # die Einheit steht vor oder hinter der Liste aller Lehrjahre


def _einheit(davor: str, danach: str) -> str:
    """Die Angabe hinter dem Betrag gilt vor der Angabe davor; dahinter zählt die nächstgelegene."""
    jahr, monat = _JAHR.search(danach), _MONAT.search(danach)
    if jahr and (not monat or jahr.start() < monat.start()):
        return " /Jahr"
    if monat or _MONAT.search(davor):
        return " /Mo."
    return " /Jahr" if _JAHR.search(davor) else ""


def lies_gehalt(text: str) -> str:
    """Erster Betrag, der ein Gehalt ist, zum Beispiel „€ 2.603,24 /Mo.“; bei Lehrstellen der des 1. Lehrjahres. Sonst „“."""
    text = re.sub(r"\s+", " ", text or "")
    ende_vorher = 0
    for m in _BETRAG.finditer(text):
        davor = text[max(ende_vorher, m.start() - _ZEICHEN_DAVOR):m.start()]
        ende_vorher = m.end()
        lehrjahr = _LEHRJAHR.search(davor)
        if _KEIN_GEHALT.search(davor) or (lehrjahr and (lehrjahr[1] or "1") != "1"):
            continue
        ganz = int(re.sub(r"\D", "", m[1]))
        betrag = f"€ {ganz:,}".replace(",", ".") + (f",{m[2]}" if m[2] else "")
        if lehrjahr:
            umfeld = text[max(0, m.start() - _ZEICHEN_LEHRJAHRE):m.end() + _ZEICHEN_LEHRJAHRE]
            return betrag + (" /Mo." if _MONAT.search(umfeld) else "") + " im 1. Lehrjahr"
        danach = _KLAMMER_MIT_BETRAG.sub("", text[m.end():m.end() + 2 * _ZEICHEN_DANACH])[:_ZEICHEN_DANACH]
        einheit = _einheit(davor, danach)
        if einheit or _IST_GEHALT.search(davor):
            return betrag + einheit
    return ""
