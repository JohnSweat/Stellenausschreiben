#!/usr/bin/env python3
"""Meldungen des Tageslaufs: Stand je Teil-Quelle und je Firma, Nachricht nur bei wiederholten Ausfällen.

run.py schreibt den Stand in pipeline/status.json. Der Workflow ruft nach „Ergebnis speichern“ auf
(GH_TOKEN, GITHUB_REPOSITORY und LAUF_URL gesetzt):
    python pipeline/melden.py [--teillauf]
Spätere Starte eines Tages fragen vorher, welche Quellen im Tageslauf ausfielen (ohne Umgebung, eine Zeile, leer = keine):
    python pipeline/melden.py --offen

Regeln:
- Jeder Ausfall und jeder starke Rückgang (2-Tage-Prüfung): Warnung am Lauf.
- 2 Ausfälle in den letzten 5 Läufen, auch mit einem Erfolg dazwischen: Issue öffnen oder Kommentar. Danach für diese
  Quelle keine weitere Nachricht, bis sie zweimal nacheinander lief. Der Text des Issues zeigt immer den aktuellen Stand.
- Ein voller Lauf ohne Ausfall und ohne offene Quelle schließt das Issue. Teilläufe zählen nur für ihre Quellen.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys

STATUS = "pipeline/status.json"
TITEL = "Tageslauf: Quellen übersprungen oder Fehler"
MARKE = re.compile(r"<!-- gemeldet: (.*?) -->")
LAEUFE = 5
FEST = re.compile(r"HTTP 4(?!29)\d\d|robots\.txt sperrt")  # Die Quelle lehnt den Abruf ab: nicht nachholen (429 „zu viele Anfragen“ ist vorübergehend)

KEINE_QUELLE = {"gehaelter", "lehrangaben"}  # Schritte, die jeder Lauf ohnehin wiederholt; run.py kennt sie nicht als Quelle


def ergebnisse(report, teile: dict) -> dict:
    """Bericht je Quelle (name, status, text, sekunden) + Teil-Ergebnisse -> ein Eintrag je Quelle, Teil-Quelle, Firma."""
    out = dict(teile)
    for name, st, text, _ in report:
        teil_schuld = any(k.startswith(name + "/") and t["fehler"] for k, t in teile.items())
        eigen = teile.get(name, {})  # auch eine gelesene Quelle kann einzelne neue Stellen auslassen: dann später nachholen
        out[name] = {"fehler": eigen.get("fehler", "") if st == "ok" or teil_schuld else (text or "ohne Meldung"),
                     "warnung": eigen.get("warnung", "")}
    return out


def warnung(name: str, t: dict) -> str:
    art = "Quelle ausgefallen" if t["fehler"] else "Starker Rückgang"
    text = " ".join((t["fehler"] or t["warnung"]).split())[:300].replace("%", "%25")
    return f"::warning title={art}::{name}: {text}"


def nachzuholen(stand: dict) -> list:
    """Quellen (Namen für run.py), die im letzten Lauf ganz oder teilweise ausfielen und den Abruf nicht selbst ablehnen."""
    return sorted({k.split("/")[0] for k, v in stand.items() if v["verlauf"].endswith("F") and not FEST.search(v["grund"])} - KEINE_QUELLE)


def neuer_stand(alt: dict, teile: dict, datum: str, voll: bool, nachholen: bool = False) -> dict:
    """verlauf: letzte Läufe, ältester zuerst (o = ok, F = Ausfall).
    nachholen: zweiter Abruf am selben Tag. Er ersetzt das Ergebnis des Tages, statt als eigener Lauf zu zählen; was am
    selben Tag schon gelang, bleibt gelungen."""
    out = {}
    for k, v in alt.items():
        # Voller Lauf: entfernte Quellen vergessen. Fiel die ganze Gruppe aus, behalten ihre Teile den alten Stand.
        if not voll or teile.get(k.split("/")[0], {}).get("fehler"):
            out[k] = v
    for k, t in teile.items():
        v, aus = alt.get(k, {}), bool(t["fehler"])
        if nachholen and v.get("verlauf"):
            if aus:
                out[k] = v if v["verlauf"].endswith("o") else dict(v, grund=" ".join(t["fehler"].split())[:300])
                continue
            v = dict(v, verlauf=v["verlauf"][:-1])
        out[k] = {"letzter_erfolg": v.get("letzter_erfolg", "") if aus else datum,
                  "fehler_in_folge": v.get("fehler_in_folge", 0) + 1 if aus else 0,
                  "fehler_seit": (v.get("fehler_seit") or datum) if aus else "",
                  "verlauf": (v.get("verlauf", "") + ("F" if aus else "o"))[-LAEUFE:],
                  "grund": " ".join(t["fehler"].split())[:300]}
    return dict(sorted(out.items()))


def lesen(p: pathlib.Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def fortschreiben(p: pathlib.Path, teile: dict, datum: str, voll: bool, zeit: str, nachholen: bool = False) -> None:
    """status.json: lauf = letzter gespeicherter voller Lauf, quellen = Stand je Quelle, „Gruppe/Teil-Quelle“ und „Gruppe/Firma“."""
    alt = lesen(p)
    neu = {"lauf": zeit if voll else alt.get("lauf", ""), "quellen": neuer_stand(alt.get("quellen", {}), teile, datum, voll, nachholen)}
    p.write_text(json.dumps(neu, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def offene(stand: dict) -> set:
    return {k for k, v in stand.items() if v["verlauf"].count("F") >= 2 and not v["verlauf"].endswith("oo")}


def tabelle(stand: dict) -> str:
    z = ["| Quelle | Letzter Erfolg | Letzte Läufe (o = ok, F = Ausfall) | Grund |", "|---|---|---|---|"]
    for k, v in stand.items():
        if k in offene(stand) or v["verlauf"].endswith("F"):
            z.append(f"| {k} | {v['letzter_erfolg'] or 'keiner erfasst'} | {v['verlauf']} | {v['grund'].replace('|', '/') or '–'} |")
    return "\n".join(z)


def gh(*args, eingabe=None) -> str:
    return subprocess.run(["gh", *args], input=eingabe, text=True, capture_output=True, check=True).stdout


def main(argv):
    stand = lesen(pathlib.Path(__file__).resolve().parent.parent / STATUS).get("quellen")
    if not stand:
        raise SystemExit(f"{STATUS} fehlt oder ist leer")
    if "--offen" in argv:
        print(" ".join(nachzuholen(stand)))
        return
    repo = os.environ["GITHUB_REPOSITORY"]
    issues = json.loads(gh("api", f"repos/{repo}/issues?state=open&creator=github-actions[bot]&per_page=100"))
    issue = next((i for i in issues if i["title"] == TITEL), None)
    m = MARKE.search((issue or {}).get("body") or "")
    gemeldet = {q for q in m[1].split(";") if q} if m else set()
    offen = offene(stand)
    neu = offen - gemeldet
    ausfall = any(v["verlauf"].endswith("F") for v in stand.values())

    lauf = f"Lauf: {os.environ['LAUF_URL']}"
    text = f"<!-- gemeldet: {';'.join(sorted(offen))} -->\n{lauf}\n\n{tabelle(stand)}"[:60000]
    if issue is None:
        if neu:
            gh("api", f"repos/{repo}/issues", "--input", "-",
               eingabe=json.dumps({"title": TITEL, "body": text, "assignees": [repo.split("/")[0]]}))
        return
    nr = f"repos/{repo}/issues/{issue['number']}"
    if not offen and not ausfall and "--teillauf" not in argv:
        gh("api", f"{nr}/comments", "-f", f"body=Alle Quellen laufen wieder. {lauf}")
        gh("api", "-X", "PATCH", nr, "-f", "state=closed")
        return
    gh("api", "-X", "PATCH", nr, "--input", "-", eingabe=json.dumps({"body": text}))
    if neu:
        gh("api", f"{nr}/comments", "-f", f"body=Wiederholt ausgefallen: {', '.join(sorted(neu))}. {lauf}")


if __name__ == "__main__":
    main(sys.argv[1:])
