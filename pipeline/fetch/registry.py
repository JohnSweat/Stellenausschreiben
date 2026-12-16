"""Alle Quellen des Tageslaufs, in der Reihenfolge des RUNBOOK.

Name        tool.py-Quelle                Art
bund        bund                          DiffSource (Snippet RUNBOOK 1, Headless-Chromium)
wien        wien                          DiffSource (Snippet RUNBOOK 2)
eu          eu                            DiffSource (Snippet RUNBOOK 3)
ezb         ecb                           RawReplace (Snippet RUNBOOK 4)
eib         eib                           RawReplace (Snippet RUNBOOK 5)
ai/krypto/fintech                         DiffSource (öffentliche Job-APIs, RUNBOOK 8 + 11b.7)
übrige      manual:*, eu-extra, krypto-manual   RecordGroup (fertige Datensätze, bekannte Stellen behalten ihre Felder)
"""
from __future__ import annotations

import json

# >>> AGY [2026-12-16] Big 4 Österreich
from . import aufsicht, big4, firms, portals, traeger
# <<< AGY
from .base import DiffSource, Part, RawReplace, RecordGroup


def _firms(which, src):
    cache = {}

    def listing(ctx):
        rows, err = firms.fetch(ctx.http, which)
        cache["rows"] = {r[3]: r for r in rows}
        protect = []
        if err:  # RUNBOOK 8: Stellen von Firmen mit API-Fehler nicht löschen
            bad = {co for co, _ in err}
            protect = [j["l"] for j in ctx.jobs() if j["tr"] == {"ai": "AI-Unternehmen", "krypto": "Krypto-Firmen", "fintech": "FinTech & RegTech"}[which]
                       and any(j.get("g", "").startswith(b) for b in bad)]
        info = f"{len(rows)} passende Stellen" + (f"; API-Fehler (Stellen bleiben): {err}" if err else "")
        return "\n".join(r[3] for r in rows) + "\n", info, protect

    def details(ctx, new):
        return "\n".join(json.dumps(cache["rows"][k], ensure_ascii=False) for k in new)

    return DiffSource(which, src, listing, details, update=False)


def _oebb(ctx):
    recs = traeger.oebb(ctx)
    known = {j["id"] for j in ctx.jobs() if j["tr"] == "ÖBB"}
    traeger.oebb_details(ctx, [r for r in recs if r["id"] not in known])
    return recs


SOURCES = [
    DiffSource("bund", "bund", portals.bund_list, portals.bund_details),
    DiffSource("wien", "wien", portals.wien_list, portals.wien_details),
    DiffSource("eu", "eu", portals.eu_list, portals.eu_details),
    RawReplace("ezb", "ecb", portals.ecb),
    RawReplace("eib", "eib", portals.eib),
    RecordGroup("eu-extra", "eu-extra", [
        Part("ESMA", ("esma-",), traeger.esma),
        Part("Europol", ("europol-",), traeger.europol),
        Part("ESM", ("esm-",), traeger.esm),
        Part("EPPO", ("eppo-",), traeger.eppo),
        Part("FRA", ("fra-",), traeger.fra),
    ]),
    RecordGroup("fma", "manual:FMA", [Part("FMA", ("",), aufsicht.fma)]),
    RecordGroup("oenb", "manual:OeNB", [Part("OeNB", ("",), aufsicht.oenb)]),
    RecordGroup("e-control", "manual:E-Control", [Part("E-Control", ("",), aufsicht.econtrol)]),
    RecordGroup("rtr", "manual:RTR", [Part("RTR", ("",), aufsicht.rtr)]),
    RecordGroup("statistik", "manual:Statistik Austria", [Part("Statistik Austria", ("",), aufsicht.statistik)]),
    RecordGroup("oebfa", "manual:OeBFA", [Part("OeBFA", ("",), aufsicht.oebfa)]),
    RecordGroup("schienen-control", "manual:Schienen-Control", [Part("Schienen-Control", ("",), aufsicht.schienencontrol)]),
    RecordGroup("int-org", "manual:Internationale Org.", [
        Part("UN Wien", ("un-",), traeger.un),
        Part("UNIDO", ("unido-",), traeger.unido),
        Part("OPEC Fund", ("ofid-",), traeger.ofid),
        Part("OSZE", ("osce-",), traeger.osce),
    ]),
    RecordGroup("wohnen", "manual:Wohnen & Immobilien", [
        Part("GESIBA", ("gesiba-",), traeger.gesiba),
        Part("Wiener Wohnen Hausbetreuung", ("wwhb-",), traeger.wwhb),
        Part("WrWKS", ("wrwks-",), traeger.wrwks),
        Part("BIG", ("big-",), traeger.big),
        Part("SOZIALBAU", ("sozialbau-",), traeger.sozialbau),
        Part("ÖSW", ("oesw-",), traeger.oesw),
    ]),
    RecordGroup("wiener-stadtwerke", "manual:Wiener Stadtwerke", [Part("Wiener Stadtwerke", ("wstw-",), traeger.wstw)]),
    RecordGroup("wien-holding", "manual:Wien Holding", [Part("Wien Holding", ("wh-",), traeger.wienholding)]),
    RecordGroup("brz", "manual:BRZ", [Part("BRZ", ("brz-",), traeger.brz)]),
    RecordGroup("oebb", "manual:ÖBB", [Part("ÖBB", ("oebb-",), _oebb)]),
    RecordGroup("asfinag", "manual:ASFINAG", [Part("ASFINAG", ("asfinag-",), traeger.asfinag)]),
    RecordGroup("post", "manual:Österreichische Post", [Part("Post & bank99", ("post-",), traeger.post)]),
    RecordGroup("verbund", "manual:VERBUND", [Part("VERBUND", ("verbund-",), traeger.verbund)]),
    RecordGroup("orf", "manual:ORF", [Part("ORF", ("orf-",), traeger.orf)]),
    RecordGroup("sozialversicherung", "manual:Sozialversicherung", [
        Part("ÖGK", ("oegk-",), traeger.oegk),
        Part("PVA", ("pva-",), traeger.pva),
        Part("AUVA", ("auva-",), traeger.auva),
        Part("BVAEB", ("bvaeb-",), traeger.bvaeb),
        Part("SVS", ("svs-",), traeger.svs),
        Part("ITSV", ("itsv-",), traeger.itsv),
    ]),
    RecordGroup("ak-wien", "manual:AK Wien", [Part("AK Wien", ("akwien-",), traeger.akwien)]),
    RecordGroup("at-banken", "manual:AT-Banken", [
        Part("Erste Group", ("erste-",), traeger.erste),
        Part("RBI", ("rbi-",), traeger.rbi),
    ]),
    # >>> AGY [2026-12-16] Big 4 Österreich (Deloitte, EY, KPMG, PwC)
    RecordGroup("big4", "manual:Big 4", [
        Part("Deloitte", ("deloitte-",), big4.deloitte),
        Part("EY", ("ey-",), big4.ey),
        Part("KPMG", ("kpmg-",), big4.kpmg),
        Part("PwC", ("pwc-",), big4.pwc),
    ]),
    # <<< AGY
    _firms("ai", "ai"),
    _firms("krypto", "krypto"),
    _firms("fintech", "fintech"),
    RecordGroup("coinfinity", "krypto-manual", [Part("Coinfinity", ("coinfinity-",), traeger.coinfinity)]),
]
