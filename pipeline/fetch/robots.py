"""Regeln einer robots.txt lesen und anwenden, nach RFC 9309 (https://www.rfc-editor.org/rfc/rfc9309).

Eigene Fassung, weil urllib.robotparser in Python 3.12 die Platzhalter * und $ nicht versteht und die erste statt der
längsten passenden Regel nimmt. Reine Funktionen; den Abruf macht common.Robots.
"""
from __future__ import annotations

import re
import urllib.parse
from dataclasses import dataclass

# Hosts, die ohne Prüfung abgerufen werden (private Nutzung). Entscheidung des Nutzers am 15.12.2026 (gesperrt) und
# am 25.12.2026 (ENISA); neue Ausnahmen entscheidet nur er.
AUSNAHMEN = frozenset({
    "esmacareers.adequasys.com",         # ESMA
    "gesiba.pi-asp.de",                  # GESIBA
    "recruitingapp-5692.de.umantis.com",  # ÖGK
    "api.smartrecruiters.com",           # Wise, Scalable Capital, Deloitte
    "opportunities.enisa.europa.eu",     # ENISA: keine Sperre bekannt, robots.txt antwortet mit HTTP 500
})


@dataclass(frozen=True)
class Regel:
    frei: bool
    pfad: str

    def passt(self, pfad: str) -> bool:
        ende = self.pfad.endswith("$")
        muster = ".*".join(re.escape(teil) for teil in self.pfad.removesuffix("$").split("*"))
        return re.match(muster + (r"\Z" if ende else ""), pfad, re.S) is not None


def _kodiert(pfad: str) -> str:
    """Umlaute und Leerzeichen einheitlich als %XX schreiben, vorhandene %XX in Großbuchstaben."""
    return re.sub(r"%[0-9a-fA-F]{2}", lambda m: m[0].upper(), urllib.parse.quote(pfad, safe="%/?#[]@!$&'()*+,;=:~"))


def lies(text: str) -> tuple[Regel, ...]:
    """Alle Regeln der Gruppen für „User-agent: *“."""
    regeln: list[Regel] = []
    fuer_alle = kopf_offen = False
    for zeile in text.lstrip("\ufeff").splitlines():
        feld, trenner, wert = zeile.split("#", 1)[0].partition(":")
        feld, wert = feld.strip().lower(), wert.strip()
        if not trenner:
            continue
        if feld == "user-agent":
            fuer_alle = (kopf_offen and fuer_alle) or wert == "*"
            kopf_offen = True
        elif feld in ("allow", "disallow"):
            kopf_offen = False
            if fuer_alle and wert:
                regeln.append(Regel(feld == "allow", _kodiert(wert)))
    return tuple(regeln)


def erlaubt(regeln: tuple[Regel, ...], url: str) -> bool:
    """Die längste passende Regel gilt, bei gleicher Länge die Erlaubnis. Ohne passende Regel ist der Abruf erlaubt."""
    teile = urllib.parse.urlsplit(url)
    pfad = _kodiert((teile.path or "/") + (f"?{teile.query}" if teile.query else ""))
    passend = [r for r in regeln if r.passt(pfad)]
    return max(passend, key=lambda r: (len(r.pfad), r.frei)).frei if passend else True
