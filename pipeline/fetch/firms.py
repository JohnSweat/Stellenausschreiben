"""AI-, Krypto- und FinTech-Firmen über ihre öffentlichen Job-APIs (Greenhouse, Ashby, Lever, Workable).

Python-Fassung des Snippets aus RUNBOOK Abschnitt 8, mit den Ergänzungen aus Abschnitt 11b.7.
Filter und Firmenliste sind dieselben. Schlüssel jeder Stelle ist ihr Link.
SmartRecruiters (Wise, Scalable Capital): die robots.txt von api.smartrecruiters.com sperrt Programme. Der Nutzer hat am
15.12.2026 entschieden, trotzdem abzurufen (private Nutzung). Nur diese Abrufe laufen ohne robots.txt-Prüfung.
"""
from __future__ import annotations

import re

from .common import Http, SourceError, clean, iso_vienna

EUUK = re.compile(r"austria|vienna|wien|belgium|brussels|bulgaria|croatia|cyprus|czech|prague|denmark|copenhagen|estonia|tallinn|finland|helsinki|france|paris|germany|berlin|munich|frankfurt|hamburg|greece|athens|hungary|budapest|ireland|dublin|italy|milan|latvia|riga|lithuania|vilnius|luxembourg|malta|sliema|netherlands|amsterdam|poland|warsaw|krakow|portugal|lisbon|romania|bucharest|slovakia|slovenia|spain|madrid|barcelona|sweden|stockholm|europe|emea|\beu\b|london|\buk\b|united kingdom|england|edinburgh|zurich|zürich|zug|switzerland|geneva", re.I)
VIE = re.compile(r"vienna|wien|austria", re.I)
KW_AI = re.compile(r"trust|safety|safeguard|fraud|anti-money|\baml\b|compliance|sanction|\bkyc\b|investigat|threat|abuse|integrity|risk|privacy|governance|bot detection", re.I)
NO_AI = re.compile(r"Data Centre Safety|System(s)? Safety", re.I)
KW_CR = re.compile(r"compliance|\baml\b|anti-money|financial crime|fincrime|kyc|kyb|sanction|fraud|risk|investigat|intelligence|on-?chain|forensic|mlro|amlo|regulat|surveillance|due diligence|screening|audit|legal|counsel|privacy", re.I)
WIEN_NAME = re.compile(r"Bitpanda|Bybit|Scalable")


def _gh(http, b):
    j = http.json(f"https://boards-api.greenhouse.io/v1/boards/{b}/jobs")
    if j["meta"]["total"] != len(j["jobs"]):
        raise SourceError(f"Greenhouse {b}: {len(j['jobs'])} gelesen, API meldet {j['meta']['total']}")
    return [dict(t=clean(x["title"]), l=(x.get("location") or {}).get("name") or "", u=x["absolute_url"], p=iso_vienna(x.get("first_published"))) for x in j["jobs"]]


def _ash(http, b):
    j = http.json(f"https://api.ashbyhq.com/posting-api/job-board/{b}")
    return [dict(t=clean(x["title"]), l="; ".join(v for v in [x.get("location")] + [s.get("location") for s in x.get("secondaryLocations") or []] if v),
                 u=x["jobUrl"], p=iso_vienna(x.get("publishedAt"))) for x in j["jobs"]]


def _lev(http, b):
    j = http.json(f"https://api.lever.co/v0/postings/{b}?mode=json")
    out = []
    for x in j:
        c = x.get("categories") or {}
        locs = c.get("allLocations") or [c.get("location")]
        out.append(dict(t=x["text"].strip(), l="; ".join(v for v in locs if v), u=x["hostedUrl"], p=iso_vienna(x.get("createdAt"))))
    return out


def _wk(http, b):
    j = http.json(f"https://apply.workable.com/api/v1/widget/accounts/{b}")
    return [dict(t=x["title"], l=", ".join(v for v in [x.get("city"), x.get("country")] if v) + (" (remote)" if x.get("telecommuting") else ""),
                 u=x["url"], p=iso_vienna(x.get("published_on") or x.get("created_at"))) for x in j["jobs"]]


def _sr(http, b):
    out, off, total = [], 0, None
    while total is None or off < total:
        j = http.json(f"https://api.smartrecruiters.com/v1/companies/{b}/postings?limit=100&offset={off}", check_robots=False)
        total = j["totalFound"]
        if not j["content"]:
            break
        for x in j["content"]:
            loc = x.get("location") or {}
            l = ", ".join(v for v in [loc.get("city"), loc.get("fullLocation", "").split(",")[-1].strip()] if v)
            if loc.get("remote"):
                l += " (remote)"
            out.append(dict(t=clean(x["name"]), l=l, u=f"https://jobs.smartrecruiters.com/{b}/{x['id']}", p=iso_vienna(x.get("releasedDate"))))
        off += len(j["content"])
    if len(out) != total:
        raise SourceError(f"SmartRecruiters {b}: {len(out)} gelesen, API meldet {total}")
    return out


GH, ASH, LEV, WK, SR = _gh, _ash, _lev, _wk, _sr
AI = [("Anthropic", GH, "anthropic"), ("OpenAI", ASH, "openai"), ("Mistral AI", ASH, "mistral.ai"), ("Perplexity", ASH, "perplexity"),
      ("Cohere", ASH, "cohere"), ("Hugging Face", WK, "huggingface"),
      # Ergänzung 11b.7
      ("DeepL", ASH, "deepl"), ("ElevenLabs", ASH, "elevenlabs"), ("Synthesia", ASH, "synthesia"), ("Scale AI", GH, "scaleai"),
      ("Harvey AI", ASH, "harvey"), ("Black Forest Labs", ASH, "black-forest-labs"), ("Wayve", ASH, "wayve")]
CR = [("Bitpanda", GH, "bitpanda"), ("Bybit EU", GH, "bybit"), ("Coinbase", GH, "coinbase"), ("OKX", GH, "okx"), ("Blockchain.com", GH, "blockchain"),
      ("Ripple", GH, "ripple"), ("Consensys", GH, "consensys"), ("Gemini", GH, "gemini"), ("Fireblocks", GH, "fireblocks"), ("Kraken", ASH, "kraken.com"),
      ("Bitvavo", ASH, "bitvavo"), ("Ledger", ASH, "ledger"), ("Paxos", ASH, "paxos"), ("Elliptic", ASH, "elliptic"), ("TRM Labs", ASH, "trm-labs"),
      ("Upvest", ASH, "upvest"), ("Circle", ASH, "circle"), ("Chainalysis", ASH, "chainalysis-careers"), ("MoonPay", LEV, "moonpay"),
      ("Anchorage", LEV, "anchorage"),
      # Ergänzung 11b.7
      ("Crypto.com", LEV, "crypto"), ("Binance", LEV, "binance"), ("Copper", GH, "copperco")]
FT = [("ComplyAdvantage", GH, "complyadvantage"), ("Veriff", GH, "veriff"), ("N26", GH, "n26"), ("Stripe", GH, "stripe"), ("Adyen", GH, "adyen"),
      ("Monzo", GH, "monzo"), ("Hawk AI", ASH, "hawk"), ("Notabene", ASH, "notabene"), ("Sardine", ASH, "sardine"), ("Mollie", ASH, "mollie"),
      ("Wise", SR, "Wise"), ("Scalable Capital", SR, "ScalableGmbH")]


FIRMEN = {"ai": AI, "krypto": CR, "fintech": FT}


def _loc(l):
    return "; ".join([x for x in re.split(r";\s*", l) if EUUK.search(x)][:6])


def fetch(http: Http, which: str):
    """-> (rows, errors). rows: [firma, titel, orte, link, veröffentlicht] wie im Snippet; errors: [(Firma, Grund)] für Firmen, deren API scheiterte."""
    firms = FIRMEN[which]
    rows, err = [], []
    for co, f, b in firms:
        try:
            jobs = f(http, b)
        except (SourceError, KeyError, ValueError) as e:
            err.append((co, str(e)[:160]))
            continue
        for x in jobs:
            l = x["l"] or ""
            if which == "ai":
                if EUUK.search(l) and KW_AI.search(x["t"]) and not NO_AI.search(x["t"]):
                    rows.append([co, x["t"], _loc(l) or l, x["u"], x["p"]])
            else:
                v = bool(VIE.search(l))
                if v or (EUUK.search(l) and KW_CR.search(x["t"])):
                    rows.append([co + " (Wien)" if v and WIEN_NAME.search(co) else co, x["t"], _loc(l) or l, x["u"], x["p"]])
    seen, uniq = set(), []
    for r in rows:
        if r[3] not in seen:
            seen.add(r[3]); uniq.append(r)
    return uniq, err
