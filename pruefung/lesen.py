"""Vorübergehend (nicht für main): neue Lesewege an echten Seiten zeigen."""
import json, pathlib, sys, types
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from fetch.common import Browser, Http
from fetch import salary, traeger, einstieg_quellen
http = Http(); ctx = types.SimpleNamespace(http=http)
for r in traeger.coinfinity(ctx): print("COIN", r["t"], "|", r["sal"])
for r in einstieg_quellen.lidl(ctx): print("LIDL", r["id"], r["t"], "|", r.get("sal"))
for r in einstieg_quellen.waff(ctx): print("WAFF", r["t"], "|", r.get("sal"))
J = json.loads((ROOT / "jobs.json").read_text(encoding="utf-8"))
W = [j for j in J if j["tr"].startswith("Wien ·")][:4] + [j for j in J if j["id"].startswith("pwc-")][:4] + [j for j in J if j["id"] == "pwc-770731WD"]
b = Browser(http.robots)
print(salary._lies_im_browser(W, b)); b.close()
A = [j for j in J if j["tr"] in ("Statistik Austria", "AK Wien", "OeNB", "AMS", "Wiener Städtische") or j["id"].startswith(("osce-", *salary.AT_DETAIL_PRAEFIXE)) or j["id"] == "wh-3552"]
A += [j for j in J if j["tr"] in ("BRZ", "ÖBB")][:12]
for j in A: j.pop("_salChecked", None); j["alt"] = j.get("sal", "")
print(salary.enrich_detail_salaries(A, {}, http.robots))
for j in W + A: print("STELLE", j["id"], j["t"][:50], "|", j.get("alt", ""), "|", j.get("sal"), "|", j.get("_salChecked"))
