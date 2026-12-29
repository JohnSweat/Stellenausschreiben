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

# >>> AGY [2026-12-18] Big 4 + Paket 1/2/4 + Hausverwaltung & Immobilien (immo)
from . import at_leitbetriebe, aufsicht, big4, einstieg_quellen, eu_agencies, firms, hausverwaltungen, immo, intorg_extra, portals, traeger
# <<< AGY
from .base import DiffSource, Part, RawReplace, RecordGroup, merke


def _firms(which, src):
    cache = {}

    def listing(ctx):
        rows, err = firms.fetch(ctx.http, which)
        cache["rows"] = {r[3]: r for r in rows}
        grund = dict(err)
        for co, _, _ in firms.FIRMEN[which]:  # API-Fehler einer Firma: Gruppe bleibt „ok“, die Firma zählt als Ausfall
            merke(ctx, f"{which}/{co}", fehler=grund.get(co, ""))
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
    traeger.oebb_orte(ctx, recs)
    return recs


# Umantis-Portale (BIG, ÖGK, PVA, AUVA) lehnen seit 17.12.2026 Abrufe aus GitHub Actions mit HTTP 403 ab;
# im normalen Browser laden sie. Keine Umgehung der Sperre. Nutzerentscheidung 20.12.2026: nicht abrufen,
# bisherige Stellen entfernen (keine veralteten Links). Zum Wiederaufnehmen blocked/drop entfernen.
UMANTIS_403 = "Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)"

# robots.txt sperrt den Abruf (CTBTO: career2.successfactors.eu, EPO: jobs.epo.org/services/). Nutzerentscheidung 22.12.2026:
# entfernen. Die beiden Einträge ohne Abruf entfernen die bisherigen Stellen beim nächsten Lauf.
ROBOTS_ENTFERNT = "robots.txt sperrt den Abruf, Quelle am 22.12.2026 entfernt"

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
        # >>> AGY [2026-12-17] Paket 2: EU-Finanz- & Schlüsselagenturen
        Part("AMLA", ("amla-",), eu_agencies.amla),
        Part("EBA", ("eba-",), eu_agencies.eba),
        Part("EIOPA", ("eiopa-",), eu_agencies.eiopa),
        Part("SRB", ("srb-",), eu_agencies.srb),
        Part("ACER", ("acer-",), eu_agencies.acer),
        Part("ENISA", ("enisa-",), eu_agencies.enisa),
        Part("eu-LISA", ("eulisa-",), eu_agencies.eulisa),
        # <<< AGY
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
        # >>> AGY [2026-12-17] Paket 1: Internationale Organisationen Wien
        Part("IAEA", ("iaea-",), intorg_extra.iaea),
        Part("CTBTO", ("ctbto-",), blocked=ROBOTS_ENTFERNT, drop=True),
        Part("ICMPD", ("icmpd-",), intorg_extra.icmpd),
        Part("OPEC Sekretariat", ("opec-",), intorg_extra.opec, blocked="Cloudflare-WAF (HTTP 403 auf Cloud-IPs)"),
        Part("EPO", ("epo-",), blocked=ROBOTS_ENTFERNT, drop=True),
        Part("IIASA", ("iiasa-",), intorg_extra.iiasa),
        # <<< AGY
    ]),
    RecordGroup("wohnen", "manual:Wohnen & Immobilien", [
        Part("GESIBA", ("gesiba-",), traeger.gesiba),
        Part("Wiener Wohnen Hausbetreuung", ("wwhb-",), traeger.wwhb),
        Part("WrWKS", ("wrwks-",), traeger.wrwks),
        Part("BIG", ("big-",), traeger.big, blocked=UMANTIS_403, drop=True),
        Part("SOZIALBAU", ("sozialbau-",), traeger.sozialbau),
        Part("ÖSW", ("oesw-",), traeger.oesw),
        # >>> AGY [2026-12-18] Hausverwaltung & Immobilien-Erweiterung
        Part("IMV Immobilien", ("imv-",), immo.imv),
        Part("Rustler Gruppe", ("rustler-",), immo.rustler),
        Part("BWSG", ("bwsg-",), immo.bwsg),
        Part("Heimat Österreich", ("ho-",), immo.heimat_oe),
        Part("CA Immo", ("caimmo-",), immo.caimmo),
        # <<< AGY
        # Kleine und mittlere Hausverwaltungen (Vorgabe von Jake, 25.12.2026)
        Part("ViennaEstate", ("viennaestate-",), hausverwaltungen.viennaestate),
        Part("Limberg", ("limberg-",), hausverwaltungen.limberg),
        Part("STRAUSS", ("strauss-",), hausverwaltungen.strauss),
        Part("Obermeier", ("obermeier-",), hausverwaltungen.obermeier),
        Part("Krenauer", ("krenauer-",), hausverwaltungen.krenauer),
        Part("Otto Friedrich & Partner", ("friedrich-",), hausverwaltungen.friedrich),
    ]),
    RecordGroup("wiener-stadtwerke", "manual:Wiener Stadtwerke", [Part("Wiener Stadtwerke", ("wstw-",), traeger.wstw)],
                update_fields=("f", "sal")),  # die Liste enthält das Gehalt jeder Stelle: bei bekannten Stellen aktuell halten
    RecordGroup("wien-holding", "manual:Wien Holding", [Part("Wien Holding", ("wh-",), traeger.wienholding)]),
    RecordGroup("brz", "manual:BRZ", [Part("BRZ", ("brz-",), traeger.brz)]),
    RecordGroup("oebb", "manual:ÖBB", [Part("ÖBB", ("oebb-",), _oebb)], update_fields=("f", "o", "orte")),
    RecordGroup("asfinag", "manual:ASFINAG", [Part("ASFINAG", ("asfinag-",), traeger.asfinag)]),
    RecordGroup("post", "manual:Österreichische Post", [Part("Post & bank99", ("post-",), traeger.post)]),
    RecordGroup("verbund", "manual:VERBUND", [Part("VERBUND", ("verbund-",), traeger.verbund)]),
    RecordGroup("orf", "manual:ORF", [Part("ORF", ("orf-",), traeger.orf)]),
    # >>> AGY [2026-12-17] Paket 4: Staatsnahe & große Wiener Leitbetriebe
    RecordGroup("flughafen-wien", "manual:Flughafen Wien", [Part("Flughafen Wien (VIE)", ("vie-",), at_leitbetriebe.vie)], update_fields=("f", "o", "sal")),
    RecordGroup("omv", "manual:OMV", [Part("OMV", ("omv-",), at_leitbetriebe.omv)], update_fields=("f", "sal")),
    RecordGroup("a1", "manual:A1 Telekom Austria", [Part("A1 Telekom Austria", ("a1-",), at_leitbetriebe.a1)]),
    RecordGroup("lotterien", "manual:Lotterien & Casinos", [Part("Österr. Lotterien / Casinos Austria", ("lot-",), at_leitbetriebe.lotterien)]),
    RecordGroup("evn", "manual:EVN", [Part("EVN", ("evn-",), at_leitbetriebe.evn)], update_fields=("f", "o", "sal")),
    RecordGroup("oesd", "manual:OeSD", [Part("Österr. Staatsdruckerei (OeSD)", ("oesd-",), at_leitbetriebe.oesd)]),
    RecordGroup("muenze", "manual:Münze Österreich", [Part("Münze Österreich", ("muenze-",), at_leitbetriebe.muenze)]),
    # <<< AGY
    RecordGroup("sozialversicherung", "manual:Sozialversicherung", [
        Part("ÖGK", ("oegk-",), traeger.oegk, blocked=UMANTIS_403, drop=True),
        Part("PVA", ("pva-",), traeger.pva, blocked=UMANTIS_403, drop=True),
        Part("AUVA", ("auva-",), traeger.auva, blocked=UMANTIS_403, drop=True),
        Part("BVAEB", ("bvaeb-",), traeger.bvaeb),
        Part("SVS", ("svs-",), traeger.svs),
        Part("ITSV", ("itsv-",), traeger.itsv),
    ]),
    RecordGroup("ak-wien", "manual:AK Wien", [Part("AK Wien", ("akwien-",), traeger.akwien)]),
    RecordGroup("at-banken", "manual:AT-Banken", [
        Part("Erste Group", ("erste-",), traeger.erste),
        Part("RBI", ("rbi-",), traeger.rbi),
        Part("Volksbank", ("volksbank-",), einstieg_quellen.volksbank),
    ]),
    # Quereinstieg, Ausbildung, Lehre und Wiener Arbeitgeber (Vorgabe von Jake, 22.12.2026)
    RecordGroup("waff", "manual:waff", [Part("waff", ("waff-",), einstieg_quellen.waff)], update_fields=("f", "sal")),
    RecordGroup("ams", "manual:AMS", [Part("AMS", ("ams-",), einstieg_quellen.ams)]),
    RecordGroup("lidl", "manual:Lidl", [Part("Lidl Wien", ("lidl-",), einstieg_quellen.lidl)], update_fields=("f", "sal")),
    RecordGroup("wiener-staedtische", "manual:Wiener Städtische", [Part("Wiener Städtische", ("wstaedt-",), einstieg_quellen.wstaedtische)]),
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
    RecordGroup("coinfinity", "krypto-manual", [Part("Coinfinity", ("coinfinity-",), traeger.coinfinity)], update_fields=("f", "sal")),
]
