"""EU-Dubletten: dieselbe Stelle im EU-Portal (id eu-…) und auf der Seite der Agentur (eu-extra, z. B. amla-915).

Der Portal-Eintrag bleibt (stabile id), der Agentur-Datensatz wird weggelassen. Reine Funktionen, keine I/O.
Im Zweifel nicht zusammenführen: eine Dublette ist besser als eine verlorene Stelle.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any, Mapping, Sequence
from urllib.parse import urlsplit

ROEM = {"I": 1, "II": 2, "III": 3, "IV": 4}
GRAD = re.compile(r"\b(AST[-/]SC|AST|AD|FG)\s?(\d{1,2}|IV|I{1,3})\b(?:\s?[-–]\s?(?:(?:AST[-/]SC|AST|AD|FG)\s?)?(\d{1,2}|IV|I{1,3})\b)?", re.I)
KLAMMER = re.compile(r"\s*\(([^()]*)\)$")
AKTENZEICHEN = re.compile(r"[^\s/]+(?:/[^\s/]+){2,}")  # z. B. SRB/AST/2026/001


def agentur(j: Mapping[str, Any]) -> str:
    """Kürzel der Agentur: erster Teil von d („eu-LISA · …“), bei Portal und Agentur gleich."""
    return (j.get("d") or "").split(" · ")[0].strip().casefold()


def titel(t: str) -> tuple[str, str]:
    """(normalisierter Titel, Aktenzeichen am Ende oder ''). Entfernt am Ende nur Klammern mit Aktenzeichen oder Grad."""
    s = unicodedata.normalize("NFKC", t or "").casefold()
    s = re.sub(r"\s+", " ", re.sub(r"\s*[-‐‑‒–—−]\s*", "-", s)).strip()
    ref = ""
    while m := KLAMMER.search(s):
        if AKTENZEICHEN.fullmatch(m[1]) and re.search(r"\d", m[1]):
            ref = m[1]
        elif not GRAD.fullmatch(m[1]):
            break
        s = s[:m.start()]
    return s, ref


def grad(j: Mapping[str, Any]) -> tuple[str, int, int] | None:
    """Einstufung (Laufbahn, von, bis) aus d, sonst aus dem Titel; None, wenn keine genannt ist."""
    m = GRAD.search(j.get("d") or "") or GRAD.search(j.get("t") or "")
    if not m:
        return None
    n = [ROEM.get(x.upper()) or int(x) for x in (m[2], m[3] or m[2])]
    return m[1].upper().replace("-", "/"), min(n), max(n)


def grad_passt(a, b) -> bool:
    """Beide ohne Angabe oder gleiche Laufbahn mit überlappendem Bereich (AD 7 passt zu AD 7–9). Einseitig fehlend: nein."""
    if a is None or b is None:
        return a is b
    return a[0] == b[0] and a[1] <= b[2] and b[1] <= a[2]


def link_widerspricht(l2: str, l: str) -> bool:
    """True, wenn der Direktlink des Portals auf demselben Server eine andere Stellennummer nennt."""
    a, b = urlsplit(l2 or ""), urlsplit(l or "")
    x, y = (set(re.findall(r"\d+", u.path + "?" + u.query)) for u in (a, b))
    return a.netloc == b.netloc and bool(x and y) and x != y


def gleiche_stelle(portal: Mapping[str, Any], x: Mapping[str, Any]) -> bool:
    (tp, rp), (tx, rx) = titel(portal.get("t")), titel(x.get("t"))
    return (
        bool(x.get("f")) and portal.get("f") == x["f"]
        and bool(agentur(x)) and agentur(portal) == agentur(x)
        and bool(tx) and tp == tx and not (rp and rx and rp != rx)
        and not re.search(r"\brestricted\b|\binternal for\b", f"{x.get('d')} {x.get('t')}", re.I)
        and grad_passt(grad(portal), grad(x))
        and not link_widerspricht(portal.get("l2"), x.get("l"))
    )


def finde_dubletten(portal: Sequence[Mapping[str, Any]], extra: Sequence[Mapping[str, Any]]) -> dict[str, str]:
    """{Agentur-id: Portal-id}, nur bei beidseitig eindeutigem Treffer. Einträge derselben Quelle werden nie verglichen."""
    paare = [(x["id"], p["id"]) for x in extra for p in portal if gleiche_stelle(p, x)]
    xs, ps = [a for a, _ in paare], [b for _, b in paare]
    return {a: b for a, b in paare if xs.count(a) == 1 and ps.count(b) == 1}
