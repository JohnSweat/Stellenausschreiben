"""Quellen-Typen für den Tageslauf.

DiffSource    große Quellen mit Schlüssel-Liste: diff -> Details nur für neue Stellen -> prune -> add -> update (RUNBOOK 1–3, 8)
RawReplace    Quellen, die tool.py komplett ersetzt und selbst normalisiert (EZB, EIB; RUNBOOK 4–5)
RecordGroup   Quellen mit fertigen Datensätzen (manual:*, eu-extra, krypto-manual). Mehrere Teil-Quellen (Parts) teilen sich
              eine Rubrik. Scheitert ein Part oder ist er gesperrt, bleiben seine bisherigen Datensätze unverändert stehen.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Callable

from .common import SourceError

MIN_RATIO = 0.85
REF = re.compile(r"\b[A-Za-z]+/\d{4}/[A-Za-z0-9]+(?:/[A-Za-z0-9]+)*")  # wie prune: weniger als 85 % der bekannten Stellen -> Liste vermutlich unvollständig


def ntitle(t):
    s = re.sub(r"\((?:[^()]*\b(?:m|w|d|f|x|all genders?|alle geschlechter)\b[^()]*)\)", " ", t or "", flags=re.I)
    s = re.sub(r"[*:_/]\s?(?:in|innen|r|e|n)\b", "", s.lower())
    return re.sub(r"[^a-z0-9äöüß]+", " ", s).strip()


@dataclass
class DiffSource:
    name: str                      # Name für Aufruf und Bericht
    src: str                       # Quelle in tool.py
    listing: Callable              # ctx -> (tsv_text, info, protect_keys)
    details: Callable              # (ctx, new_keys) -> jsonl_text
    update: bool = True

    def run(self, ctx) -> str:
        tsv, info, protect = self.listing(ctx)
        cur = ctx.write(f"cur_{self.src}.tsv", tsv)
        out = ctx.tool("diff", self.src, cur)
        new = json.loads(out.splitlines()[0])
        stat = [l for l in out.splitlines() if l.startswith("#")]
        msgs = [info] if info else []
        msgs += stat
        jl = None
        if new:
            text = self.details(ctx, new).strip()
            got = len([l for l in text.splitlines() if l.strip()])
            if got != len(new):
                raise SourceError(f"Details: {got} von {len(new)} neuen Stellen geholt")
            jl = ctx.write(f"new_{self.src}.jsonl", text + "\n")
        if protect:  # Stellen von Firmen, deren API scheiterte: nicht als weggefallen behandeln
            cur = ctx.write(f"cur_{self.src}_prune.tsv", tsv.rstrip("\n") + "\n" + "\n".join(protect) + "\n")
        msgs.append(ctx.tool("prune", self.src, cur).strip())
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
        known = sum(1 for j in ctx.jobs() if j["id"].startswith(self.src + "-"))
        if n < self.min_rows:
            raise SourceError(f"nur {n} Zeilen geliefert")
        if known >= 4 and n < MIN_RATIO * known:
            raise SourceError(f"nur {n} Zeilen gegenüber {known} bekannten (< 85 %) – Liste vermutlich unvollständig")
        f = ctx.write(f"{self.src}.tsv", tsv + "\n")
        return ctx.tool("replace", self.src, f).strip()


@dataclass
class Part:
    """Teil-Quelle einer RecordGroup.
    fetch: ctx -> list[dict] (fertige Datensätze mit id, t, d, f, o, a, m, b, s, u, bef, c, g, l, optional pd, sal …)
    prefixes: id-Präfixe dieser Teil-Quelle (für eingefrorene Datensätze bei Fehler/Sperre)
    blocked: Grund, warum nicht abgerufen wird (z. B. robots.txt). Dann bleiben die Datensätze eingefroren.
    Vertrag für fetch: eine leere Liste nur zurückgeben, wenn die Seite das Fehlen offener Stellen selbst belegt
    (z. B. Text „derzeit keine offenen Stellen“ oder gemeldete Anzahl 0). Sonst SourceError auslösen."""
    name: str
    prefixes: tuple
    fetch: Callable | None = None
    blocked: str = ""


@dataclass
class RecordGroup:
    name: str
    src: str
    parts: list = field(default_factory=list)
    keep_fields: tuple = ("t", "g", "d", "b", "c", "a", "m", "s", "u", "o", "bef", "p", "l", "l2")
    update_fields: tuple = ("f",)

    def owner(self, j):
        for p in self.parts:
            if any(j["id"].startswith(x) for x in p.prefixes):
                return p.name
        return None

    def run(self, ctx) -> str:
        src_tr = self.src.split(":", 1)[1] if self.src.startswith("manual:") else None
        old = [j for j in ctx.jobs() if _of(self.src, j, src_tr)]
        final, msgs, failed = [], [], []
        orphan = [j for j in old if self.owner(j) is None]
        if orphan:
            msgs.append(f"{len(orphan)} Datensätze ohne Teil-Quelle bleiben unverändert: {[j['id'] for j in orphan][:8]}")
            final += [dict(j, _frozen=True) for j in orphan]
        for p in self.parts:
            mine = [j for j in old if self.owner(j) == p.name]
            if p.blocked:
                final += [dict(j, _frozen=True) for j in mine]
                msgs.append(f"{p.name}: nicht abgerufen ({p.blocked}); {len(mine)} Einträge unverändert")
                continue
            try:
                recs = p.fetch(ctx)  # Vertrag: [] nur, wenn die Seite selbst „keine Stellen“ sagt; sonst SourceError
                if len(mine) >= 4 and len(recs) < MIN_RATIO * len(mine):
                    raise SourceError(f"nur {len(recs)} gegenüber {len(mine)} bekannten Stellen (< 85 %)")
                merged, ch = merge(mine, recs, self.keep_fields, self.update_fields)
                final += merged
                msgs.append(f"{p.name}: {len(recs)} Stellen live, bisher {len(mine)}; {ch}")
            except SourceError as e:
                failed.append(f"{p.name}: {e}")
                final += [dict(j, _frozen=True) for j in mine]
            except Exception as e:
                failed.append(f"{p.name}: Skriptfehler {e!r}")
                final += [dict(j, _frozen=True) for j in mine]
        if not final and not old:
            return "\n".join(msgs + ["keine offenen Stellen"])
        f = ctx.write(f"{_fname(self.src)}.jsonl", "\n".join(json.dumps(x, ensure_ascii=False) for x in final) + "\n")
        msgs.append(ctx.tool("replace", self.src, f, *(["--allow-empty"] if not final else [])).strip())
        if failed:
            raise SourceError("Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):\n" + "\n".join(failed) + "\n---\n" + "\n".join(msgs))
        return "\n".join(msgs)


def _fname(src):
    return re.sub(r"[^A-Za-z0-9]+", "_", src).strip("_")


def _of(src, j, tr):
    if tr is not None:
        return j["tr"] == tr
    if src == "eu-extra":
        return j["id"].split("-")[0] in ("esma", "europol", "eppo", "fra", "esm")
    if src == "krypto-manual":
        return j["tr"] == "Krypto-Firmen" and (j.get("g") or "").startswith("Coinfinity")
    raise SourceError("unbekannte Quelle " + src)


def merge(old, new, keep_fields, update_fields):
    """Neue Datensätze mit bekannten abgleichen. Treffer über id, sonst Link, sonst normalisierten Titel, sonst Aktenzeichen (je eindeutig).
    Bekannte Stellen behalten ihre (teils von Hand gepflegten) Felder und ihre id; übernommen werden nur update_fields
    und Felder, die bisher leer waren (z. B. pd, sal). Rückgabe: (Datensätze, Kurztext der Änderungen)."""
    by_id = {j["id"]: j for j in old}
    links = {}
    for j in old:
        links.setdefault(j.get("l"), []).append(j)
    titles = {}
    for j in old:
        titles.setdefault(ntitle(j.get("t")), []).append(j)
    refs = {}
    for j in old:
        for r in REF.findall((j.get("d") or "") + " " + (j.get("t") or "")):
            refs.setdefault(r, []).append(j)
    used, out, n_new, n_upd, n_skip = set(), [], 0, 0, 0
    for x in new:
        o = by_id.get(x["id"])
        if o is None and x.get("l") and len(links.get(x["l"], [])) == 1:
            o = links[x["l"]][0]
        if o is None and len(titles.get(ntitle(x.get("t")), [])) == 1:
            o = titles[ntitle(x["t"])][0]
        if o is None:  # Aktenzeichen wie Europol/2026/TA/AD7/786
            hits = {id(j): j for r in REF.findall((x.get("d") or "") + " " + (x.get("t") or "")) for j in refs.get(r, [])}
            if len(hits) == 1:
                o = next(iter(hits.values()))
        if o is not None and o["id"] in used:
            o = None
        if o is None:
            if x.pop("_neu_ausfiltern", False):  # passt nicht zum Filter der Quelle: neue Stelle nicht aufnehmen
                n_skip += 1
                continue
            out.append(x); n_new += 1
            continue
        x.pop("_neu_ausfiltern", None)  # bekannte Stelle bleibt, auch wenn der Filter sie heute nicht wählen würde
        used.add(o["id"])
        y = dict(o)
        changed = False
        for f in update_fields:
            if x.get(f) and x[f] != y.get(f, ""):  # leerer neuer Wert löscht nichts (Skript hat ihn evtl. nicht gelesen)
                y[f] = x.get(f, ""); changed = True
        for f, v in x.items():
            if v not in ("", None, False) and not y.get(f) and f not in keep_fields:
                y[f] = v; changed = True
        n_upd += changed
        out.append(y)
    gone = len(old) - len(used)
    return out, f"neu {n_new}, weggefallen {gone}, geändert {n_upd}" + (f", nicht im Filter {n_skip}" if n_skip else "")
