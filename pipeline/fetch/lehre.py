"""Angaben zu Lehre, Ausbildung und Quereinstieg aus dem Klartext eines Inserats (Feld `leh`). Reine Funktionen ohne Abruf.

  lj     Einkommen je Lehrjahr: [[1, "1.102,60"], [2, "1.300,80"]], nur genannte Lehrjahre
  dau    Dauer, zum Beispiel „3 Jahre“ oder „22 Monate“
  beg    Beginn, zum Beispiel „01.09.2027“ oder „September 2027“
  ab     Mindestalter, bis = Höchstalter, jedes = Inserat lädt Lehrstellen-Suchende jeden Alters ein

Keine Vermutung: Was das Inserat nicht nennt, fehlt im Ergebnis. Werte einer Stelle gelten nie für eine andere.
"""
from __future__ import annotations

import re
from typing import Any, Callable, Mapping, Sequence

from .common import SourceError
from .einstieg import einstieg
from .ortsregel import ort_status

ARTEN_MIT_ANGABEN = ("Lehre", "Ausbildung", "Quereinstieg")

# ---------- Einkommen je Lehrjahr ----------
_ORDNUNG = {"erst": 1, "zweit": 2, "dritt": 3, "viert": 4}
_LEHRJAHR = r"(?:(?<![\d.,])([1-4])\.\s*|\b(erst|zweit|dritt|viert)e[ns]?\s+)(?:Lehrjahr\b|Lj\b)"
_ZAHL = r"(\d{1,3}(?:[. ]\d{3})+|\d{3,4})(?:,(\d{1,2})|,-+)?(?![\d.]*\d)"
_BETRAG = rf"(?:(?:€|EUR\b|Euro\b)\s*{_ZAHL}|(?<![\d.,]){_ZAHL}\s*(?:€|EUR\b|Euro\b))"
# Ein einziger Durchgang von links: So gehört in „€ 996,90 (1. Lehrjahr) € 1.240,70 (2. Lehrjahr)“ jeder Betrag zum richtigen Jahr.
_EINKOMMEN = re.compile(rf"{_BETRAG}\s*(?:brutto\s*)?(?:\(|im\s+){_LEHRJAHR}|{_LEHRJAHR}[.:\s]*[^\d€.;()]{{0,25}}?{_BETRAG}", re.I)


def _betrag(ganz: str, cent: str | None) -> str:
    text = f"{int(re.sub(r'[^0-9]', '', ganz)):,}".replace(",", ".")
    cent = (cent or "").ljust(2, "0")
    return text if cent == "00" else f"{text},{cent}"


def _einkommen(text: str) -> list[list[Any]]:
    """Der erste Betrag je Lehrjahr zählt: Danach folgen Sonderfälle, zum Beispiel das höhere Einkommen mit Matura."""
    gefunden: dict[int, str] = {}
    for m in _EINKOMMEN.finditer(text):
        betrag_vorn, jahre, betrag_hinten = m.groups()[:4], m.groups()[4:8], m.groups()[8:]
        ziffer, wort = jahre[:2] if any(jahre[:2]) else jahre[2:]
        ganz, cent, ganz_2, cent_2 = betrag_vorn if any(betrag_vorn) else betrag_hinten
        jahr = int(ziffer) if ziffer else _ORDNUNG[wort.lower()]
        gefunden.setdefault(jahr, _betrag(ganz or ganz_2, cent or cent_2))
    return [[jahr, gefunden[jahr]] for jahr in sorted(gefunden)]


# ---------- Dauer ----------
_WORTZAHL = {"ein": "1", "eines": "1", "zwei": "2", "zweieinhalb": "2,5", "drei": "3", "dreieinhalb": "3,5", "vier": "4", "zwölf": "12"}
_N = r"(\d{1,2}(?:,5)?|" + "|".join(sorted(_WORTZAHL, key=len, reverse=True)) + ")"
_STRICH = "[-\u2010\u2011–]"
_BILDUNG = r"(?:Lehre|Lehrzeit|Lehrausbildung|Ausbildung|Grundausbildung)"
_DAUER = (
    re.compile(rf"\b(?:Lehrzeit|Ausbildung|Lehre)\b[^.,;:\d]{{0,70}}?\b(?:beträgt|dauert|von)\s+()()(?:insgesamt\s+)?{_N}\s+(Jahre?|Monate?)n?\b", re.I),
    re.compile(rf"\bDauer der (?:Ausbildung|Lehre):?\s+()(){_N}\s+(Jahre?|Monate?)\b", re.I),
    re.compile(rf"(?<!abgeschlossene )(?<!abgeschlossenen )(?<!abgeschlossener )()()\b{_N}\s*{_STRICH}?\s*(jährige)[nr]?,?\s+(?:\w+e[nr]?\s+)?{_BILDUNG}\b", re.I),
    re.compile(rf"\bAusbildung\s+\((ca\.\s*)?(){_N}\s+(Jahre?|Monate?|Wochen)\b", re.I),
    re.compile(rf"\(()(?:{_N}\s*{_STRICH}\s*)?{_N}\s+(Jahre)\)", re.I),
    re.compile(rf"\b(maximal)\s+(?:auf\s+)?(){_N}\s+(Monate)\s+befristet", re.I),
    re.compile(rf"\bfür die ()()Dauer {_N}\s+(Jahres)\b", re.I),
)


def _dauer(text: str) -> str:
    treffer = min((m for rx in _DAUER if (m := rx.search(text))), key=lambda m: m.start(), default=None)
    if not treffer:
        return ""
    zusatz, von, n, einheit = treffer.groups()
    n = _WORTZAHL.get(n.lower(), n)
    wort = "Jahr" if einheit.lower().startswith("j") else "Monat" if einheit.lower().startswith("m") else "Woche"
    mehrzahl = "" if n == "1" else "n" if wort == "Woche" else "e"
    vorsatz = "" if not zusatz else "ca. " if zusatz.lower().startswith("ca") else "max. "
    return f"{vorsatz}{von + '–' if von else ''}{n} {wort}{mehrzahl}"


# ---------- Beginn ----------
_MONATE = ("Jänner", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember")
_MONAT = "(" + "|".join((*_MONATE, "Januar")) + ")"
_JAHRESZEIT = r"(Frühjahr|Frühling|Sommer|Herbst|Winter)"
_DATUM = rf"(?:(\d{{1,2}})\.\s*(?:{_MONAT}\s*|(\d{{1,2}})\.\s*)(20\d\d)|(?:{_MONAT}|{_JAHRESZEIT})\s+(20\d\d|\d\d)\b)"
_BEGINN = (
    re.compile(rf"\b(?:Lehrbeginn|Lehrstart|Ausbildungsbeginn|Ausbildungsstart|(?:Beginn|Start)\s+(?:der|deiner|Ihrer)\s+(?:[\w-]+\s+)?(?:Lehre|Ausbildung)|"
               rf"Lehrverhältnis\s+(?:startet|beginnt))\b:?\s*(?:(?:ist|erfolgt|am|mit|im|ab|\w+tag,)\s+){{0,3}}{_DATUM}", re.I),
    re.compile(rf"\bStart:\s*{_DATUM}"),
    re.compile(rf"\bstarte\s+(?:ab|am|im)\s+{_DATUM}", re.I),
    re.compile(rf"\bLehrling(?:e|en)?\s+(?:ab|für)\s+{_DATUM}", re.I),
    re.compile(rf"\bab\s+{_DATUM}\s+(?:\w+\s+)?Lehrling", re.I),
)


def _beginn(text: str) -> str:
    m = next((m for rx in _BEGINN if (m := rx.search(text))), None)
    if not m:
        return ""
    tag, monat, monat_nr, jahr, nur_monat, jahreszeit, jahr_kurz = m.groups()
    if tag:
        nr = int(monat_nr) if monat_nr else _monat_nr(monat)
        return f"{int(tag):02d}.{nr:02d}.{jahr}"
    jahr = jahr_kurz if len(jahr_kurz) == 4 else "20" + jahr_kurz
    return f"{_MONATE[_monat_nr(nur_monat) - 1] if nur_monat else jahreszeit.capitalize()} {jahr}"


def _monat_nr(name: str) -> int:
    name = name.capitalize()
    return 1 if name == "Januar" else _MONATE.index(name) + 1


# ---------- Alter ----------
_AB = re.compile(r"\bmindestens (\d\d) Jahre alt|\bMindestalter (?:von |beträgt |ist )?(\d\d) Jahre|\bLebensalter von mindestens (\d\d) Jahren|"
                 r"\bVollendung des (\d\d)\. Lebensjahr", re.I)
_BIS = re.compile(r"\bHöchstalter:? (?:von |beträgt |ist )?(\d\d) Jahre", re.I)
_JEDES = re.compile(r"\bLehr[\w-]+\s+jeden Alters\b", re.I)


def _alter(text: str) -> dict[str, Any]:
    ab, bis = _AB.search(text), _BIS.search(text)
    return {**({"ab": int(next(g for g in ab.groups() if g))} if ab else {}), **({"bis": int(bis[1])} if bis else {}),
            **({"jedes": True} if _JEDES.search(text) else {})}


def lies_lehre(text: str) -> dict[str, Any]:
    """Alle Angaben, die das Inserat nennt. Leeres Ergebnis: Es nennt keine."""
    text = re.sub(r"\s+", " ", (text or "").replace("\xad", ""))
    werte = {"lj": _einkommen(text), "dau": _dauer(text), "beg": _beginn(text)}
    return {**{k: v for k, v in werte.items() if v}, **_alter(text)}


# ---------- Abgleich ----------
_TITEL_ZEICHEN = 20  # genug, um das Inserat zu erkennen; dahinter weichen Titel in Liste und Inserat oft ab


def betrifft(j: Mapping[str, Any]) -> bool:
    """Gezeigte Stelle der drei Arten. Die Felder ea und os setzt erst finalize, neue Stellen haben sie noch nicht."""
    return einstieg(j)[0] in ARTEN_MIT_ANGABEN and ort_status(j)[0] != "aus"


def _ist_inserat(titel: str, text: str) -> bool:
    """Steht der Titel im Text? Sonst kam eine andere Seite (Übersicht, Fehlerseite, leere Hülle)."""
    kern = lambda s: re.sub(r"[\W_]+", "", re.sub(r"\([^()]*\)", " ", s.lower()))  # „(w/m/d)“ fehlt oft im Inserat
    return kern(titel)[:_TITEL_ZEICHEN] in kern(text)


def ergaenze(jobs: Sequence[Mapping[str, Any]], lies_text: Callable[[Mapping[str, Any]], str]) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """Feld `leh` für alle betroffenen Stellen neu lesen, auch für bekannte. Lässt sich ein Inserat nicht lesen, bleibt sein Stand.
    Ergebnis: (alle Stellen, {id: Fehlertext})."""
    out: list[dict[str, Any]] = []
    fehler: dict[str, str] = {}
    for j in jobs:
        if not betrifft(j):
            out.append(dict(j))
            continue
        try:
            text = lies_text(j)
            if not _ist_inserat(str(j["t"]), text):
                raise SourceError("Seite zeigt das Inserat nicht")
        except SourceError as e:
            fehler[str(j["id"])] = str(e)
            out.append(dict(j))
            continue
        angaben = lies_lehre(text)
        out.append({**{k: v for k, v in j.items() if k != "leh"}, **({"leh": angaben} if angaben else {})})
    return out, fehler
