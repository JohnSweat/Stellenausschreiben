"""Österreichische Aufsicht & Agenturen (RUNBOOK 7, 11b.3): FMA, OeNB, E-Control, RTR, Statistik Austria, OeBFA, Schienen-Control.

Bekannte Stellen behalten beim Abgleich ihre gepflegten Felder (Gruppe g, Kategorie c …), siehe base.merge.
Neue Stellen bekommen nur, was die Seite hergibt; die Gruppe g ist dann der Bereich laut Seite oder der Name des Trägers.
"""
from __future__ import annotations

import re
import urllib.parse

from .common import Http, SourceError, clean, dmy, iso_vienna, jsonld_jobposting, parse_date
from . import cat


def rec(**kw):
    base = dict(id="", t="", d="", f="", o="Wien", a="", m="", b="", s="", u="", bef=False, c="", g="", l="")
    base.update({k: v for k, v in kw.items() if v is not None})
    if not base["c"]:
        base["c"] = cat.guess(base["t"])
    if not base["bef"]:
        base["bef"] = bool(re.search(r"befrist|Praktik|Karenz", base["t"] + " " + base["u"], re.I))
    return base


# ---------- FMA ----------
def fma(ctx):
    http: Http = ctx.http
    s = http.soup("https://karriere.fma.gv.at/de/")
    ids = sorted({re.search(r"yid=(\d+)", a["href"])[1] for a in s.select('a[href*="yid="]')})
    if not ids:
        raise SourceError("FMA: keine Stellen-Links (yid=) gefunden")
    out = []
    for y in ids:
        o = jsonld_jobposting(http.get(f"https://karriere.fma.gv.at/de/?yid={y}").text)
        if not o.get("title"):
            raise SourceError(f"FMA yid={y}: kein JSON-LD JobPosting")
        vt = o.get("validThrough") or ""
        out.append(rec(id=y, t=clean(o["title"]), d="Finanzmarktaufsicht (FMA)", f=dmy(parse_date(vt)) if vt else "", b="Aufsicht",
                       a=clean(o.get("employmentType") if isinstance(o.get("employmentType"), str) else ", ".join(o.get("employmentType") or [])),
                       g="Finanzmarktaufsicht (FMA)", l=f"https://www.fma.gv.at/de/ueber-die-fma/karriere/offene-stellen.html?yid={y}",
                       pd=iso_vienna(o.get("datePosted"))))
    return out


# ---------- eRecruiter (OeNB, BRZ): eingebettetes JSON-Array im HTML ----------
def erecruiter_list(http: Http, url: str):
    import json
    t = http.get(url).text
    m = re.search(r'(\[\{"Id":.*?\}\])\s*[,;)]', t, re.S)
    if not m:
        raise SourceError(f"{url}: eingebettete Stellenliste nicht gefunden")
    arr = json.loads(m[1])
    n = re.search(r"Derzeit gibt es (\d+) offene", t)
    if n and int(n[1]) != len(arr):
        raise SourceError(f"{url}: {len(arr)} Stellen gelesen, Seite meldet {n[1]}")
    return arr


def oenb(ctx):
    out = []
    for x in erecruiter_list(ctx.http, "https://karriere.oenb.at/Jobs"):
        t = clean(x["Title"])
        out.append(rec(id=str(x["Id"]), t=t, d="Oesterreichische Nationalbank (OeNB)", o=clean(x.get("Location")) or "Wien",
                       a=clean(re.sub(r"\s*\(.*\)$", "", x.get("SubTitle") or "")), u=clean((re.search(r"\((Befristung[^)]*)\)", x.get("SubTitle") or "") or [None, ""])[1]),
                       b="Praktika" if re.search(r"Praktik", t) else "", g="Oesterreichische Nationalbank (OeNB)",
                       l=f"https://karriere.oenb.at/Job/{x['Id']}", pd=iso_vienna(x.get("OnlineDateCorrected", "").strip("/Date()") or "")))
    return out


# ---------- E-Control ----------
def econtrol(ctx):
    s = ctx.http.soup("https://www.e-control.at/stellenangebote")
    items = s.select(".accordion-item")
    out = []
    for it in items:
        h = it.select_one("h2.accordion-title")
        if not h:
            continue
        bid = (it.select_one("button[id]") or {}).get("id") if it.select_one("button[id]") else ""
        t = clean(h.get_text())
        txt = it.get_text(" ", strip=True)
        out.append(rec(id="ec-" + (bid or re.sub(r"\W+", "-", t.lower())[:40]), t=t, d="E-Control (Energieregulator)", b="Regulierung",
                       a="Vollzeit" if re.search(r"auf Vollzeitbasis", txt) else "", g="E-Control (Energieregulator)",
                       l="https://www.e-control.at/stellenangebote"))
    if not out:
        raise SourceError("E-Control: keine Stellen (accordion-item) gefunden")
    return out


# ---------- RTR ----------
def rtr(ctx):
    base = "https://www.rtr.at/rtr/was_wir_tun/Arbeiten_in_der_RTR/karriere_3/Karriere.de.html"
    s = ctx.http.soup(base)
    out = []
    for a in s.select('a[href*="Stellenangebote_aktiv/"]'):
        txt = clean(a.get_text(" "))
        parts = [clean(p) for p in re.split(r"\|", txt)]
        head = parts[0]
        m = re.match(r"(.*\))\s*-\s*(.+)$", head)
        t, ausm = (m[1], m[2]) if m else (head, "")
        out.append(rec(id="rtr-" + a["href"].rsplit("/", 1)[-1].replace(".de.html", ""), t=t, d="RTR (Medien-, Telekom- und Postregulator)",
                       o=parts[1] if len(parts) > 1 else "Wien", a=ausm, s=parts[2] if len(parts) > 2 else "", b="Regulierung",
                       g="RTR (Medien-, Telekom- und Postregulator)", l=urllib.parse.urljoin(base, a["href"])))
    seen = {}
    for x in out:
        seen.setdefault(x["l"], x)
    if not seen and not re.search(r"keine offene|derzeit keine", s.get_text(" "), re.I):
        raise SourceError("RTR: weder Stellen-Links noch Hinweis „keine offene Stelle“ gefunden")
    return list(seen.values())


# ---------- Statistik Austria ----------
def statistik(ctx):
    s = ctx.http.soup("https://www.statistik.at/ueber-uns/karriere/jobangebote")
    out = []
    for row in s.select('div.joboffer__row[role="row"]'):
        c = row.select('[role="cell"]')
        if len(c) < 2:
            continue
        nr = clean(c[0].get_text())
        a = row.select_one('a[href$=".pdf"]')
        if not nr.isdigit() or not a:
            continue
        t = clean(row.select_one(".col-md-6, .col-lg-7").get_text()) if row.select_one(".col-md-6, .col-lg-7") else ""
        out.append(rec(id=nr, t=t, d="Statistik Austria", b="Statistik", g="Statistik Austria",
                       l=urllib.parse.urljoin("https://www.statistik.at/", a["href"])))
    n = re.search(r"Derzeit gibt es (\d+) offene Stellen", s.get_text(" "))
    if n and int(n[1]) != len(out):
        raise SourceError(f"Statistik Austria: {len(out)} gelesen, Seite meldet {n[1]}")
    return out


# ---------- OeBFA ----------
def oebfa(ctx):
    url = "https://www.oebfa.at/Karriere/Aktuelle-Stellenangebote.html"
    s = ctx.http.soup(url)
    main = s.select_one("main") or s.body
    txt = main.get_text(" ", strip=True)
    out = [rec(id="oebfa-" + re.sub(r"\W+", "-", clean(a.get_text()).lower())[:50], t=clean(a.get_text()), d="OeBFA (Bundesfinanzierungsagentur)",
               b="Finanzierung", g="OeBFA (Bundesfinanzierungsagentur)", l=url)
           for a in main.select('a.download[href$=".pdf"]') if not re.search(r"Initiativ", a.get_text(), re.I)]
    if not out and not re.search(r"keine offene|derzeit keine", txt, re.I):
        raise SourceError("OeBFA: weder Stellen-PDF noch Hinweis „keine offene Stelle“ gefunden")
    return out


# ---------- Schienen-Control ----------
def schienencontrol(ctx):
    url = "https://www.schienencontrol.gv.at/jobs"
    s = ctx.http.soup(url)
    out = [rec(id="sc-" + re.sub(r"\W+", "-", clean(b.get_text()).lower())[:50], t=clean(b.get_text()), d="Schienen-Control GmbH",
               b="Regulierung", g="Schienen-Control (Wien)", l=url) for b in s.select("button.toggler")]
    if not out and not re.search(r"keine offene|derzeit keine", s.get_text(" "), re.I):
        raise SourceError("Schienen-Control: weder Stellen noch Hinweis „keine offene Stelle“ gefunden")
    return out
