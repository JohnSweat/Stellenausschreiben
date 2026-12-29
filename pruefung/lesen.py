"""Vorübergehend (nicht für main)."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from fetch.common import Http
from fetch import salary
A = [j for j in json.loads((ROOT / "jobs.json").read_text(encoding="utf-8")) if j["id"].startswith(("ams-", "oesw-"))]
for j in A: j.pop("_salChecked", None); j.pop("os", None)
print(salary.enrich_detail_salaries(A, {}, Http().robots))
for j in A: print("STELLE", j["id"], j["t"][:50], "|", j.get("sal"))
