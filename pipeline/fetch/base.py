"""Quellen-Typen für den Tageslauf.

DiffSource    große Quellen mit Schlüssel-Liste: diff -> Details nur für neue Stellen -> prune -> add -> update (RUNBOOK 1–3, 8)
RawReplace    Quellen, die tool.py komplett ersetzt und selbst normalisiert (EZB, EIB; RUNBOOK 4–5)
RecordGroup   Quellen mit fertigen Datensätzen (manual:*, eu-extra, krypto-manual). Mehrere Teil-Quellen (Parts) teilen sich
              eine Rubrik. Scheitert ein Part oder ist er gesperrt, bleiben seine bisherigen Datensätze unverändert stehen.
"""
from __future__ import annotations

import json
import re
import time
from collections import Counter
from dataclasses import dataclass, field
from typing import Callable

from .common import BELEGE, SourceError, today as vienna_today
from .reconcile import UNBELEGT, clear_miss_flag, reconcile_missing

REF = re.compile(r"\b[A-Za-z]+/\d{4}/[A-Za-z0-9]+(?:/[A-Za-z0-9]+)*")


def ntitle(t):
    s = re.sub(r"\((?:[^()]*\b(?:m|w|d|f|x|all genders?|alle geschlechter)\b[^()]*)\)", " ", t or "", flags=re.I)
    s = re.sub(r"[*:_/]\s?(?:in|innen|r|e|n)\b", "", s.lower())
    return re.sub(r"[^a-z0-9äöüß]+", " ", s).strip()


def merke(ctx, name: str, fehler: str = "", warnung: str = "") -> None:
    """Ergebnis einer Teil-Quelle oder Firma für pipeline/melden.py festhalten („Gruppe/Name“)."""
    teile = getattr(ctx, "teile", None)
    if teile is not None:
        teile[name] = {"fehler": fehler, "warnung": warnung}


def _rundate(ctx) -> str:
    env = getattr(ctx, "env", None) or {}
    return env.get("RUNDATE") or vienna_today()


def _trenne_fehler(zeilen: list[str]) -> tuple[list[str], list[str]]:
    """JSONL-Zeilen der Detailseiten in gelesene Datensätze und Fehlertexte trennen."""
    gelesen, fehler = [], []
    for zeile in zeilen:
        satz = json.loads(zeile)
        if isinstance(satz, dict) and "fehler" in satz:
            fehler.append(satz["fehler"])
        else:
            gelesen.append(zeile)
    return gelesen, fehler


@dataclass
class DiffSource:
    name: str                      # Name für Aufruf und Bericht
    src: str                       # Quelle in tool.py
    listing: Callable              # ctx -> (tsv_text, info, protect_keys)
    details: Callable              # (ctx, new_keys) -> jsonl_text, je neuer Stelle eine Zeile: der Datensatz oder {"k", "fehler"}
    update: bool = True

    def run(self, ctx) -> str:
        tsv, info, protect = self.listing(ctx)
        cur = ctx.write(f"cur_{self.src}.tsv", tsv)
        out = ctx.tool("diff", self.src, cur)
        new = json.loads(out.splitlines()[0])
        stat = [l for l in out.splitlines() if l.startswith("#")]
        msgs = [info] if info else []
        msgs += stat
        jl, ausgelassen = None, ""
        if new:
            zeilen = [l for l in self.details(ctx, new).splitlines() if l.strip()]
            if len(zeilen) != len(new):
                raise SourceError(f"Details: {len(zeilen)} von {len(new)} neuen Stellen geholt")
            gelesen, fehler = _trenne_fehler(zeilen)
            if fehler:  # nicht gespeichert, also beim nächsten Lauf wieder „neu“
                ausgelassen = f"{len(fehler)} von {len(new)} neuen Stellen ausgelassen, Detailseite nicht lesbar: " + "; ".join(fehler)
                msgs.append(ausgelassen)
                merke(ctx, self.name, fehler=ausgelassen)
            if gelesen:
                jl = ctx.write(f"new_{self.src}.jsonl", "\n".join(gelesen) + "\n")
        if protect:  # Stellen von Firmen, deren API scheiterte: weder weggefallen noch heute gesehen (prune lässt sie unverändert)
            live = {l.split("\t")[0] for l in tsv.splitlines()}
            cur = ctx.write(f"cur_{self.src}_prune.tsv", tsv.rstrip("\n") + "\n" + "".join(f"{k}\t#geschützt\n" for k in protect if k not in live))
        pr = ctx.tool("prune", self.src, cur).strip()
        msgs.append(pr)
        if "vorgemerkt" in pr:
            merke(ctx, self.name, fehler=ausgelassen, warnung=pr.splitlines()[0])
        if jl:
            msgs.append(ctx.tool("add", self.src, jl).strip())
        if self.update:
            msgs.append(ctx.tool("update", self.src, ctx.work / f"cur_{self.src}.tsv").strip())
        return "\n".join(m for m in msgs if m)


@dataclass
class RawReplace:
    name: str
    src: str
    fetch: Callable                # ctx -> tsv_text
    min_rows: int = 1

    def run(self, ctx) -> str:
        tsv = self.fetch(ctx).strip()
        n = len([l for l in tsv.splitlines() if l.strip()])
        if n < self.min_rows:
            raise SourceError(f"nur {n} Zeilen geliefert")
        f = ctx.write(f"{self.src}.tsv", tsv + "\n")
        return ctx.tool("replace", self.src, f).strip()


@dataclass
class Part:
    """Teil-Quelle einer RecordGroup.
    fetch: ctx -> list[dict] (fertige Datensätze mit id, t, d, f, o, a, m, b, s, u, bef, c, g, l, optional pd, sal …)
    prefixes: id-Präfixe dieser Teil-Quelle (für eingefrorene Datensätze bei Fehler/Sperre)
    blocked: Grund, warum nicht abgerufen wird (z. B. robots.txt). Dann bleiben die Datensätze eingefroren.
    drop: nur mit blocked: bisherige Datensätze entfernen statt einfrieren (→ history.json), damit keine
          veralteten Links stehen bleiben. Der Lauf zählt das nicht als Fehler.
    Vertrag für fetch: eine leere Liste nur zurückgeben, wenn die Seite das Fehlen offener Stellen selbst belegt
    (z. B. Text „derzeit keine offenen Stellen“ oder gemeldete Anzahl 0). Sonst SourceError auslösen."""
    name: str
    prefixes: tuple
    fetch: Callable | None = None
    blocked: str = ""
    drop: bool = False


PFLICHT = ("id", "t", "c")  # fehlt eine Angabe, wird nur diese Teil-Quelle übersprungen, nicht der ganze Lauf


# >>> AGY [2026-12-18] Imperative Shell: Delta-Abgleich + 2-Tage-Bestätigung statt starrem 85-%-Freeze
def _reconcile_part(mine, recs, keep_fields, update_fields, today_iso, dub_ids=frozenset(), belegt=True):
    """Kombiniert merge (neue Stellen immer sofort) mit rein funktionalem reconcile_missing.
    dub_ids: Stellen dieses Teils, die als Dublette eines EU-Portal-Eintrags nicht in jobs.json stehen. Sie zählen als
    bekannt (Rückgangs-Prüfung), gelten nicht als neu und werden nicht über Link/Titel anderen Stellen zugeordnet."""
    dub_ids = set(dub_ids) - {j["id"] for j in mine}
    dubs = [x for x in recs if x["id"] in dub_ids]
    merged, ch = merge(mine, [x for x in recs if x["id"] not in dub_ids], keep_fields, update_fields)
    merged += [clear_miss_flag(x) for x in dubs]
    if dubs:
        ch += f", bisher über das EU-Portal geführt {len(dubs)}"
    live_ids = {x["id"] for x in merged}
    missing = [j for j in mine if j["id"] not in live_ids]
    res = reconcile_missing(missing, len(mine) + len(dub_ids), len(recs), today_iso, belegt=belegt)
    combined = merged + list(res.kept)
    if not res.kept:
        return combined, ch
    if res.decision.reason == UNBELEGT:  # üblicher Wechsel, kein Verdacht: eigene Wörter, damit niemand einen Ausfall vermutet
        return combined, f"{ch}, {len(res.kept)} fehlen heute und bleiben bis zur Bestätigung morgen"
    return combined, f"{ch}, vorgemerkt {len(res.kept)} ({res.decision.reason})"
# <<< AGY


@dataclass
class RecordGroup:
    name: str
    src: str
    parts: list = field(default_factory=list)
    # pd wird bei bekannten Stellen nie nachgetragen: manche Portale zeigen ein Datum, das bei Neu-Veröffentlichung springt
    keep_fields: tuple = ("t", "g", "d", "b", "c", "a", "m", "s", "u", "o", "bef", "p", "l", "l2", "pd", "pv")
    update_fields: tuple = ("f",)

    def owner(self, j):
        for p in self.parts:
            if any(j["id"].startswith(x) for x in p.prefixes):
                return p.name
        return None

    def run(self, ctx) -> str:
        src_tr = self.src.split(":", 1)[1] if self.src.startswith("manual:") else None
        jobs = ctx.jobs()
        old = [j for j in jobs if _of(self.src, j, src_tr)]
        dub_ids = [j["dub"] for j in jobs if j.get("dub")] if self.src == "eu-extra" else []
        today_iso = _rundate(ctx)
        final, msgs, failed = [], [], []
        orphan = [j for j in old if self.owner(j) is None]
        if orphan:
            msgs.append(f"{len(orphan)} Datensätze ohne Teil-Quelle bleiben unverändert: {[j['id'] for j in orphan][:8]}")
            final += [dict(j, _frozen=True) for j in orphan]
        for p in self.parts:
            mine = [j for j in old if self.owner(j) == p.name]
            if p.blocked and p.drop:
                msgs.append(f"{p.name}: nicht abgerufen ({p.blocked}); {len(mine)} Einträge entfernt")
                continue
            if p.blocked:
                final += [dict(j, _frozen=True) for j in mine]
                msgs.append(f"{p.name}: nicht abgerufen ({p.blocked}); {len(mine)} Einträge unverändert")
                continue
            try:
                recs = _fetch_retry(p, ctx)  # Vertrag: [] nur, wenn die Seite selbst „keine Stellen“ sagt; sonst SourceError
                if not isinstance(recs, list):
                    raise SourceError(f"ungültige Rückgabe von fetch: {type(recs).__name__}")
                leer = [x.get("id") or x.get("l") for x in recs if not all(x.get(f) for f in PFLICHT)]
                if leer:
                    raise SourceError(f"Datensätze ohne Kennung, Titel oder Kategorie: {leer[:10]}")
                merged, ch = _reconcile_part(mine, recs, self.keep_fields, self.update_fields, today_iso,
                                             {i for i in dub_ids if self.owner({"id": i}) == p.name}, belegt=bool(BELEGE))
                ch += "; Gesamtzahl geprüft" if BELEGE else f"; {UNBELEGT}"
                final += merged
                msgs.append(f"{p.name}: {len(recs)} Stellen live, bisher {len(mine)}; {ch}")
                merke(ctx, f"{self.name}/{p.name}", warnung=ch if "vorgemerkt" in ch else "")
            except SourceError as e:
                failed.append(f"{p.name}: {e}")
                merke(ctx, f"{self.name}/{p.name}", fehler=str(e))
                final += [dict(j, _frozen=True) for j in mine]
            except Exception as e:
                failed.append(f"{p.name}: Skriptfehler {e!r}")
                merke(ctx, f"{self.name}/{p.name}", fehler=f"Skriptfehler {e!r}")
                final += [dict(j, _frozen=True) for j in mine]
        dup = sorted({x["id"] for x in final if sum(1 for y in final if y["id"] == x["id"]) > 1})
        if dup:  # würde finalize scheitern lassen -> lieber nur diese Gruppe überspringen
            raise SourceError(f"doppelte ids nach dem Abgleich: {dup[:10]} – nichts geändert")
        if not final and not old:
            return "\n".join(msgs + ["keine offenen Stellen"])
        f = ctx.write(f"{_fname(self.src)}.jsonl", "\n".join(json.dumps(x, ensure_ascii=False) for x in final) + "\n")
        msgs.append(ctx.tool("replace", self.src, f, *(["--allow-empty"] if not final else [])).strip())
        if failed:
            raise SourceError("Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):\n" + "\n".join(failed) + "\n---\n" + "\n".join(msgs))
        return "\n".join(msgs)


# Feste Antworten der Seite (HTTP 4xx außer 429 „zu viele Anfragen“, robots.txt): ein zweiter Versuch ändert nichts.
NO_RETRY = re.compile(r"HTTP 4(?!29)\d\d|robots\.txt sperrt")
RETRY_PAUSE_S = 20


def mit_sperren(e: Exception, neu_gesperrt: list[str]) -> str:
    """Fehlertext mit dem Hinweis, was der Browser dabei wegen robots.txt nicht geladen hat. Nur ein Hinweis: Es kann auch
    ein nebensächlicher Abruf sein (z. B. Zählung der Besuche bei KPMG und ORF), darum bleibt der zweite Versuch."""
    return f"{e} (wegen robots.txt nicht geladen: {neu_gesperrt[0]})" if neu_gesperrt else str(e)


def _fetch_retry(p, ctx):
    """Teil-Quelle abrufen; bei vorübergehendem Fehler (Netz, Zeitüberschreitung, unvollständige Seite) einmal wiederholen."""
    BELEGE.clear()
    try:
        return p.fetch(ctx)
    except Exception as e:
        if NO_RETRY.search(str(e)):
            raise
        print(f"  {p.name}: Fehler, zweiter Versuch in {RETRY_PAUSE_S} s: {str(e)[:200]}", flush=True)
        time.sleep(RETRY_PAUSE_S)
        BELEGE.clear()  # nur Belege des zweiten Versuchs zählen
        return p.fetch(ctx)


def _fname(src):
    return re.sub(r"[^A-Za-z0-9]+", "_", src).strip("_")


def _of(src, j, tr):
    if tr is not None:
        return j["tr"] == tr
    if src == "eu-extra":
        # >>> AGY [2026-12-17] Paket 2: AMLA, EBA, EIOPA, SRB, ACER, ENISA, eu-LISA
        return j["id"].split("-")[0] in (
            "esma", "europol", "eppo", "fra", "esm",
            "amla", "eba", "eiopa", "srb", "acer", "enisa", "eulisa",
        )
        # <<< AGY
    if src == "krypto-manual":
        return j["tr"] == "Krypto-Firmen" and (j.get("g") or "").startswith("Coinfinity")
    raise SourceError("unbekannte Quelle " + src)


GEPFLEGT = ("g", "b", "c")  # von Hand gepflegte Einordnung: gilt auch für die Neu-Ausschreibung einer Stelle


ERSATZORT = "Wien"  # bis 25.12.2026 von Skripten eingesetzt, wenn die Quelle keinen Ort nannte


def merge(old, new, keep_fields, update_fields):
    """Neue Datensätze mit bekannten abgleichen (immutabel — Eingaben werden nicht verändert).

    Gleiche id, gleicher Link mit gleichem Titel oder gleiches Aktenzeichen: dieselbe Stelle, sie behält ihre gepflegten Felder.
    Nur gleicher Titel: Neu-Ausschreibung. Sie ist eine neue Stelle mit id, Link, Ort und Frist der Quelle; die alte gilt als
    weggefallen, denn ihr Link führt nicht zur neuen. Die Einordnung (GEPFLEGT) geht nur bei eindeutigem Titel über."""
    by_id = {j["id"]: j for j in old}
    live_ids = {x["id"] for x in new}
    pool = [j for j in old if j["id"] not in live_ids]  # Kandidaten für die Zuordnung ohne gleiche id

    def index(key):
        m = {}
        for j in pool:
            for k in key(j):
                if k:
                    m.setdefault(k, []).append(j)
        return m
    links = index(lambda j: [(j["l"], ntitle(j.get("t")))] if j.get("l") else [])  # Titel nötig: manche Quellen haben einen Link für alle Stellen
    titles = index(lambda j: [ntitle(j.get("t"))])
    refs = index(lambda j: REF.findall((j.get("d") or "") + " " + (j.get("t") or "")))
    used, pairs = set(), []
    for x in new:  # 1. gleiche id
        o = by_id.get(x["id"])
        if o is not None:
            used.add(o["id"])
        pairs.append([x, o])
    for pr in pairs:  # 2. Link, Titel, Aktenzeichen
        x = pr[0]
        if pr[1] is not None:
            continue
        for cands in (links.get((x.get("l"), ntitle(x.get("t")))) or [],
                      list({id(j): j for r in REF.findall((x.get("d") or "") + " " + (x.get("t") or "")) for j in refs.get(r, [])}.values())):
            free = [j for j in cands if j["id"] not in used]
            if len(cands) == 1 and free:
                pr[1] = free[0]; used.add(free[0]["id"])
                break
    neue_titel = Counter(ntitle(x.get("t")) for x, o in pairs if o is None)

    def einordnung(x):
        """Gepflegte Einordnung der Vorgängerin, wenn genau eine alte und eine neue Stelle diesen Titel haben."""
        titel = ntitle(x.get("t"))
        alte = [j for j in titles.get(titel, []) if j["id"] not in used]
        if len(alte) != 1 or neue_titel[titel] != 1:
            return {}
        return {f: alte[0][f] for f in GEPFLEGT if alte[0].get(f)}
    out, n_new, n_upd, n_skip, ohne_beleg = [], 0, 0, 0, []
    for x, o in pairs:
        clean_x = {k: v for k, v in x.items() if k != "_neu_ausfiltern"}
        if o is None:
            if x.get("_neu_ausfiltern", False):  # passt nicht zum Filter der Quelle: neue Stelle nicht aufnehmen
                n_skip += 1
                continue
            out.append(clear_miss_flag({**clean_x, **einordnung(x)})); n_new += 1
            continue
        y = clear_miss_flag(o)
        changed = False
        for f in update_fields:
            if clean_x.get(f) and clean_x[f] != y.get(f, ""):  # leerer neuer Wert löscht nichts
                y[f] = clean_x[f]; changed = True
        for f, v in clean_x.items():
            if v not in ("", None, False) and not y.get(f) and (f not in keep_fields or f in ("o", "l")):  # fehlenden Ort/Link immer ergänzen
                y[f] = v; changed = True
        if y.get("o") == ERSATZORT and not clean_x.get("o"):  # lieber „Ort unklar“ als ein Ort, den die Quelle nicht nennt
            y["o"] = ""; changed = True
            ohne_beleg.append(y["id"])
        n_upd += changed
        out.append(y)
    gone = len(old) - len(used)
    return out, f"neu {n_new}, weggefallen {gone}, geändert {n_upd}" + (f", nicht im Filter {n_skip}" if n_skip else "") + \
        (f", „{ERSATZORT}“ ohne Beleg geleert {len(ohne_beleg)} ({', '.join(ohne_beleg)})" if ohne_beleg else "")
