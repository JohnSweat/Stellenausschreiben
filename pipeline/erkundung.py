import json, sys
sys.path.insert(0, "pipeline")
from fetch.common import Http, Browser, clean
http = Http(); br = Browser(http.robots)
for j in json.load(open("jobs.json")):
    if j["id"] not in ("a1-9101", "ams-j84ze5vu"): continue
    try:
        p = br.page(j["l"], 9000)
        print("\n###", j["id"], p.url)
        for f in p.frames: print("--", f.url[:120], "|", clean(f.evaluate("document.body?document.body.innerText:''"))[:5000])
    except Exception as e: print("\n###", j["id"], "FEHLER", repr(e)[:300])
print("gesperrt", br.gesperrt)
br.close()
