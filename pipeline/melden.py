#!/usr/bin/env python3
"""Meldungen des Tageslaufs: ein Issue, nur bei anhaltenden Fehlern eine neue Nachricht.

Aufruf im Workflow, nach „Ergebnis speichern“ (GH_TOKEN, GITHUB_REPOSITORY und LAUF_URL gesetzt):
    python pipeline/melden.py <alter Bericht> <neuer Bericht> [--teillauf]

Regeln:
- Quelle fällt in einem Lauf aus: Warnung am Lauf, der Bericht steht in der Zusammenfassung. Keine Nachricht.
- Dieselbe Quelle fällt auch im nächsten Lauf aus: Issue öffnen oder Kommentar. Danach für diese Quelle keine weitere
  Nachricht, bis sie wieder lief. Der Text des Issues zeigt immer den aktuellen Stand.
- Ein voller Lauf ohne Ausfall schließt das Issue. Ein Teillauf ändert nur den Stand der abgerufenen Quellen.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys

TITEL = "Tageslauf: Quellen übersprungen oder Fehler"
MARKE = re.compile(r"<!-- gemeldet: (.*?) -->")


def status(bericht: str) -> dict[str, bool]:
    """Tabelle „## Quellen“ aus last_run.md -> {Quelle: ok?}. Fehlt die Tabelle, ist der Bericht unbrauchbar."""
    m = re.search(r"^## Quellen\n(.*?)(?=^## |\Z)", bericht, re.S | re.M)
    out = {}
    for zeile in (m[1] if m else "").splitlines():
        z = re.match(r"\| ([^|]+?) \| (ok|übersprungen) \|", zeile)
        if z:
            out[z[1]] = z[2] == "ok"
    return out


def entscheide(alt: dict, neu: dict, gemeldet: set, teillauf: bool = False):
    """-> (noch offene gemeldete Quellen, davon neu zu melden, Issue schließen?)"""
    aus = {q for q, ok in neu.items() if not ok}
    anhaltend = {q for q in aus if alt.get(q) is False}
    offen = {q for q in gemeldet if q in aus or (teillauf and q not in neu)} | anhaltend
    return offen, offen - gemeldet, not aus and not offen and not teillauf


def gh(*args, eingabe=None) -> str:
    return subprocess.run(["gh", *args], input=eingabe, text=True, capture_output=True, check=True).stdout


def main(argv):
    teillauf = "--teillauf" in argv
    alt_p, neu_p = [pathlib.Path(a) for a in argv if not a.startswith("--")]
    bericht = neu_p.read_text(encoding="utf-8")
    neu = status(bericht)
    if not neu:
        raise SystemExit("Bericht ohne Quellen-Tabelle – kann nicht auswerten")
    alt = status(alt_p.read_text(encoding="utf-8")) if alt_p.exists() else {}
    aus = sorted(q for q, ok in neu.items() if not ok)
    if aus:
        print(f"::warning title=Quellen übersprungen::{', '.join(aus)} – alte Daten bleiben, Rest ist gespeichert.")

    repo = os.environ["GITHUB_REPOSITORY"]
    issues = json.loads(gh("api", f"repos/{repo}/issues?state=open&creator=github-actions[bot]&per_page=100"))
    issue = next((i for i in issues if i["title"] == TITEL), None)
    m = MARKE.search((issue or {}).get("body") or "")
    gemeldet = {q for q in m[1].split(",") if q} if m else set()
    offen, melden, schliessen = entscheide(alt, neu, gemeldet, teillauf)

    lauf = f"Lauf: {os.environ['LAUF_URL']}"
    text = (f"<!-- gemeldet: {','.join(sorted(offen))} -->\n{lauf}\n\n"
            f"Anhaltend ausgefallen: {', '.join(sorted(offen)) or 'keine'}\n\n{bericht[:60000]}")
    if issue is None:
        if melden:
            gh("api", f"repos/{repo}/issues", "--input", "-",
               eingabe=json.dumps({"title": TITEL, "body": text, "assignees": [repo.split("/")[0]]}))
        return
    nr = f"repos/{repo}/issues/{issue['number']}"
    if schliessen:
        gh("api", f"{nr}/comments", "-f", f"body=Alle Quellen laufen wieder. {lauf}")
        gh("api", "-X", "PATCH", nr, "-f", "state=closed")
        return
    gh("api", "-X", "PATCH", nr, "--input", "-", eingabe=json.dumps({"body": text}))
    if melden:
        gh("api", f"{nr}/comments", "-f", f"body=Zweimal nacheinander ausgefallen: {', '.join(sorted(melden))}. {lauf}")


if __name__ == "__main__":
    main(sys.argv[1:])
