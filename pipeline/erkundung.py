import json, re, sys, pathlib, collections
sys.path.insert(0, "pipeline")
from bs4 import BeautifulSoup
from fetch.common import Http, Browser, clean
from fetch.portals import BUND_URL
from fetch.salary import _detail_url_for
RX = re.compile(r"Lehrjahr|Lehrzeit|Lehrdauer|Ausbildungsdauer|dauert|Dauer\b|\bJahre\b|jährige|Monate\b|Lehrbeginn|Ausbildungsbeginn|Ausbildungsstart|Beginn\b|Start\b|\bab (?:sofort|\d|Sept|Aug|Herbst|Sommer)|Erwachsen|Alter\b|\bAlters|zweite[rn]? Bildungsweg|Quereinst|Implacement|AQUA|volljährig|Pflichtschul|18\. Lebensjahr|€|EUR\b|Euro\b", re.I)
def schnipsel(t):
    t = clean(t); iv = []
    for m in RX.finditer(t):
        a, b = max(0, m.start()-90), min(len(t), m.end()+90)
        if iv and a <= iv[-1][1]: iv[-1][1] = b
        else: iv.append([a, b])
    return [t[a:b] for a, b in iv]
def text(h):
    s = BeautifulSoup(h, "lxml")
    for x in s(["script", "style", "noscript", "nav", "footer"]): x.decompose()
    return s.get_text(" ")
J = json.load(open("jobs.json"))
S = [j for j in J if j.get("os") != "aus" and j.get("ea") in ("Lehre", "Quereinstieg", "Ausbildung")]
http = Http(); br = Browser(http.robots); seen = collections.Counter()
def zeig(j, t):
    print(f"\n### {j['id']} | {j['tr']} | {j['ea']} | {j['t'][:80]} | {len(clean(t))} Zeichen")
    for x in schnipsel(t):
        seen[x] += 1
        if seen[x] == 1: print("  -", x[:700])
try:
    pg = br.page(BUND_URL, 5000); first = True
    for j in [j for j in S if j["tr"] == "Bund"]:
        x = pg.evaluate("async g=>{const r=await fetch(`/sap/opu/odata/sap/ZGW_EREC_JOBSUCHE_SRV/Jobs('${g}')?$format=json`,{headers:{Accept:'application/json'}});return r.ok?(await r.json()).d:{fehler:r.status}}", j["id"])
        if first: print({k: len(str(v)) for k, v in x.items()}); first = False
        zeig(j, " || ".join(f"[{k}] " + text(str(v)) for k, v in x.items() if isinstance(v, str) and v and k not in ("PinstGuid",)))
except Exception as e: print("BUND", repr(e))
for j in S:
    if j["tr"] == "Bund": continue
    u = j.get("l") or "https://jobs.wien.gv.at/stellenangebote/details.html?jobId=" + j["id"]
    try:
        if "jobs.wien.gv.at" in u:
            p = br.page(u, 9000); t = p.inner_text("body"); p.close()
        else:
            t = text(http.get(_detail_url_for(j) if j.get("l") else u).content)
        zeig(j, t)
    except Exception as e: print("\n###", j["id"], "FEHLER", repr(e)[:200])
br.close()
