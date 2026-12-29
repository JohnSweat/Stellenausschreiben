"""Einstiegsart je Stelle. Einzige Stelle für diese Regel (finalize in tool.py schreibt das Ergebnis in `ea` und `erw`).

  ea   Quereinstieg | Ausbildung | Lehre | Trainee | Praktikum, "" = reguläre Stelle
  erw  true nur, wenn die Quelle selbst eine Lehre für Erwachsene oder den zweiten Bildungsweg nennt

Keine Vermutung: Es zählt nur, was die Ausschreibung nennt. Zwei Belege sind möglich:
  1. Angabe der Quelle in `eaq` / `erwq` (z. B. Feld „Lehre“ im Portal, Text „Quereinsteiger/innen willkommen“).
  2. eindeutige Wörter im Titel (Muster unten).
`ea` und `erw` werden bei jedem finalize neu bestimmt. So wirkt eine Korrektur der Muster auch auf bekannte Stellen.
Reine Funktionen, keine I/O.
"""
from __future__ import annotations

import collections
import re
from typing import Any, Mapping, Sequence

ARTEN = ("Quereinstieg", "Ausbildung", "Lehre", "Trainee", "Praktikum")

# Stellen, die von Lehre oder Ausbildung nur handeln: Ausbilder:in, „im erlernten Lehrberuf“, „mit Lehrabschluss“, „Lehre und Forschung“
KEINE_LEHRE = re.compile(r"\bausbild(?:er|ner)|\berlernten\s+lehrberuf|\blehre\s+(?:und|&|/)\s+forschung|\bforschung\s*(?:,|und|&|/)\s*(?:der\s+)?lehre|"
                         r"\blehrlings(?:beauftragt|betreu|koordin|management|wesen)|\bfür\s+lehrlinge\b", re.I)
QUER = re.compile(r"\bquereinst(?:ieg|eig)", re.I)
LEHRE = re.compile(r"\blehrling(?:e|en|s|sausbildung)?\b|\blehrberuf|\blehrstelle|\blehrausbildung|\blehre\b", re.I)
# „im Justizwachdienst“: Die Ausschreibungen nennen „freie Ausbildungsplätze“ und die einjährige Grundausbildung (geprüft 22.12.2026)
AUSBILDUNG = re.compile(r"ausschreibung im justizwachdienst|\bvorbereitungsausbildung|\bgrundausbildung|\bausbildung\s+zu[mr]\b|\bin\s+ausbildung\b", re.I)
TRAINEE = re.compile(r"\btrainee(?:s|ships?|programm\w*)?\b|\bgraduate\s+programme?\b", re.I)
# „Interne:r“ und „intern“ als deutsches Wort zählen nicht: das englische „Intern“ nur mit großem I
PRAKTIKUM = re.compile(r"(?i:praktik(?:um|a|ant)|\binternships?\b|\bferialjob|\bferialarbeit)|\bInterns?\b(?!e)")


def titel_art(t: str) -> str:
    """Einstiegsart laut Titel oder "" (Titel nennt keine)."""
    t = t or ""
    if QUER.search(t):
        return "Quereinstieg"
    if AUSBILDUNG.search(t) and not KEINE_LEHRE.search(t) and not LEHRE.search(t):
        return "Ausbildung"
    if LEHRE.search(t) and not KEINE_LEHRE.search(t):
        return "Lehre"
    if PRAKTIKUM.search(t):
        return "Praktikum"
    if TRAINEE.search(t):
        return "Trainee"
    return ""


def einstieg(j: Mapping[str, Any]) -> tuple[str, bool]:
    """(ea, erw) einer Stelle. Die Angabe der Quelle geht vor dem Titel. Für Erwachsene ist eine Lehre auch, wenn das Inserat
    Lehrstellen-Suchende jeden Alters einlädt (leh.jedes, fetch/lehre.py). Eine fehlende Altersgrenze ist kein Beleg."""
    art = j.get("eaq") or titel_art(str(j.get("t") or ""))
    if art and art not in ARTEN:
        raise ValueError(f"unbekannte Einstiegsart {art!r} bei {j.get('id')}")
    jedes_alter = art == "Lehre" and bool((j.get("leh") or {}).get("jedes"))
    return art, bool(j.get("erwq")) or jedes_alter


def apply_einstieg(d: Sequence[dict[str, Any]]) -> None:
    """Felder `ea` und `erw` für alle Stellen neu setzen. `ea` hat jede Stelle: Die Seite erkennt daran, dass "" regulär heißt."""
    for j in d:
        j["ea"], erw = einstieg(j)
        if erw:
            j["erw"] = True
        else:
            j.pop("erw", None)


def bericht(d: Sequence[Mapping[str, Any]]) -> str:
    n = collections.Counter(j.get("ea") or "regulär" for j in d if j.get("os") != "aus")
    return ("Einstiegsart (gezeigte Stellen): " + ", ".join(f"{a} {n[a]}" for a in (*ARTEN, "regulär"))
            + f", davon für Erwachsene {sum(1 for j in d if j.get('erw') and j.get('os') != 'aus')}")
