"""Einmalige Erkundung: Erreichbarkeit der Quellen aus GitHub Actions (wird vor dem PR entfernt)."""
import sys, os, json, time, urllib.parse, requests
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
rep = []; hosts = set()
for line in open(sys.argv[1]):
    if not line.strip(): continue
    name, url = line.rstrip("\n").split("\t")
    meth = "GET"
    if url.startswith("POST "): meth, url = "POST", url[5:]
    hosts.add(urllib.parse.urlsplit(url).netloc)
    t = time.time()
    try:
        if meth == "POST":
            r = requests.post(url, json={"filterConfig": {"ds": ["VIENNA"]}, "pagination": {"page": 0, "itemPerPage": 50, "sortBy": "startDate", "sortDirection": -1}}, headers={"User-Agent": UA}, timeout=40)
        else:
            r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "de-AT,de;q=0.9,en;q=0.8"}, timeout=40)
        open(f"{out}/{name}.raw", "wb").write(r.content[:2_500_000])
        rep.append({"name": name, "status": r.status_code, "url": r.url, "bytes": len(r.content), "ct": r.headers.get("content-type", ""), "s": round(time.time() - t, 1)})
    except Exception as e:
        rep.append({"name": name, "error": repr(e)[:300]})
for h in sorted(hosts):
    try:
        r = requests.get(f"https://{h}/robots.txt", headers={"User-Agent": UA}, timeout=20)
        open(f"{out}/robots_{h}.txt", "w").write(f"# status {r.status_code}\n" + r.text[:20000])
    except Exception as e:
        open(f"{out}/robots_{h}.txt", "w").write("# error " + repr(e))
json.dump(rep, open(f"{out}/_report.json", "w"), indent=1)
