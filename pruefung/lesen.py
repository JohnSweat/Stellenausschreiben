"""Vorübergehend (nicht für main): Geldstellen aus den Inseraten der sichtbaren Stellen ins Protokoll schreiben."""
import io, json, pathlib, re, sys, collections, concurrent.futures, threading, time, urllib.parse
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from bs4 import BeautifulSoup
from fetch.common import Http, Browser, SourceError, clean, jsonld_jobposting
from fetch import salary

GELD = re.compile(r"€|\bEUR\b|\bEuro\b|brutto|gehalt|entgelt|lehrlingseinkommen|lehrjahr|\bsalary\b|remuneration|compensation|\bUSD\b|\bKV\b|kollektivvertrag|bezahlung|verdien|einstufung|\bstipend", re.I)
http = Http(); schloss = collections.defaultdict(threading.Lock)

def text(html):
    s = BeautifulSoup(html, "lxml")
    for x in s(["script", "style", "noscript"]): x.decompose()
    return clean(s.get_text(" ").replace("\xad", ""))

def stellen(t, n=170):
    out, ende = [], -1
    for m in GELD.finditer(t):
        a, b = max(0, m.start() - n), min(len(t), m.end() + n)
        if a <= ende and out: out[-1][1] = b
        else: out.append([a, b])
        ende = b
    s = [t[a:b] for a, b in out]
    s.sort(key=lambda x: not re.search(r"(€|EUR|Euro)[^.]{0,8}\d|\d[^.]{0,5}(€|EUR|Euro)", x))
    return [x[:900] for x in s[:5]]

def html_seite(url):
    r = http.get(url, tries=2)
    if url.lower().split("?")[0].endswith(".pdf") or r.content[:4] == b"%PDF":
        import pypdf
        t = clean(" ".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(r.content)).pages))
        return t, {"pdf": len(t)}
    ld = jsonld_jobposting(r.text)
    t = text(r.text)
    extra = {"len": len(t)}
    if ld.get("baseSalary"): extra["baseSalary"] = ld["baseSalary"]
    if ld.get("description"): t += " ##LD## " + text(text(str(ld["description"])) if "&lt;" in str(ld["description"]) else str(ld["description"]))
    ifr = [f.get("src") for f in BeautifulSoup(r.text, "lxml").select("iframe[src]")]
    if ifr: extra["iframe"] = ifr[:4]
    return t, extra

def hole(j):
    i, url = j["id"], salary._detail_url_for(j)
    if j["tr"] == "OeNB" and i.isdigit(): url = f"https://karriere.oenb.at/Job/{i}"
    m = re.match(r"https://jobs\.smartrecruiters\.com/(\w+)/(\d+)", url)
    if m:
        x = http.json(f"https://api.smartrecruiters.com/v1/companies/{m[1]}/postings/{m[2]}")
        return text(json.dumps(x.get("jobAd"), ensure_ascii=False).replace("\\n", " ")), {"compensation": x.get("compensation")}
    m = re.match(r"https://job-boards(\.eu)?\.greenhouse\.io/(\w+)/jobs/(\d+)", url)
    if m:
        x = http.json(f"https://boards-api.greenhouse.io/v1/boards/{m[2]}/jobs/{m[3]}?pay_transparency=true")
        import html as h
        return text(h.unescape(x.get("content") or "")), {"pay": x.get("pay_input_ranges"), "meta": [q for q in x.get("metadata") or [] if q.get("value")][:6]}
    m = re.match(r"https://jobs\.ashbyhq\.com/([^/]+)/([\w-]+)", url)
    if m:
        with schloss["ashby"]:
            brett = ASHBY.get(m[1]) or ASHBY.setdefault(m[1], http.json(f"https://api.ashbyhq.com/posting-api/job-board/{m[1]}?includeCompensation=true"))
        x = next(q for q in brett["jobs"] if q["id"] == m[2])
        return x.get("descriptionPlain") or "", {"compensation": x.get("compensation")}
    return html_seite(url)
ASHBY = {}

def eins(j):
    d = {"id": j["id"], "tr": j["tr"], "t": j["t"][:70], "sal": j.get("sal", "")}
    try:
        with schloss[urllib.parse.urlsplit(j.get("l") or j["tr"]).netloc]:
            t, extra = hole(j); time.sleep(0.4)
        d.update(extra); d["s"] = stellen(t)
        if not d["s"]: d["kopf"] = t[:200]
    except Exception as e:
        d["fehler"] = f"{type(e).__name__}: {str(e)[:200]}"
    return d

def raus(d): print("@@" + json.dumps(d, ensure_ascii=False), flush=True)

def browser(jobs):
    b = Browser(http.robots)
    try:
        for j in jobs:
            d = {"id": j["id"], "tr": j["tr"], "t": j["t"][:70], "sal": j.get("sal", ""), "weg": "browser"}
            url = j.get("l") or f"https://jobs.wien.gv.at/stellenangebote/details.html?jobId={j['id']}"
            try:
                pg = b.page(url, 2500)
                for _ in range(16):
                    t = clean(pg.inner_text("body"))
                    if len(t) > 1500 and (GELD.search(t) or "Beschäftigungsausmaß" in t): break
                    pg.wait_for_timeout(500)
                d["len"] = len(t); d["s"] = stellen(t)
                if not d["s"]: d["kopf"] = t[:300]
                d["frames"] = [f.url for f in pg.frames][1:4]
                pg.close()
            except Exception as e:
                d["fehler"] = f"{type(e).__name__}: {str(e)[:200]}"
            raus(d)
        print("robots gesperrt im Browser:", collections.Counter(b.gesperrt).most_common(10))
    finally: b.close()

J = json.loads((ROOT / "jobs.json").read_text(encoding="utf-8"))
V = [j for j in J if j.get("os") != "aus" and j["tr"] not in ("Bund",)]
FERTIG = set(json.loads((ROOT / "pruefung/fertig.json").read_text()))
teil, i, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
W = [j for j in V if j["tr"].startswith("Wien ·") or j["id"].startswith("pwc-")]
if teil == "browser":
    browser(W[i::n])
else:
    H = [j for j in V if j not in W and j["id"] not in FERTIG and not j["id"].startswith(("un-", "gesiba-"))]
    with concurrent.futures.ThreadPoolExecutor(12) as ex:
        for a in concurrent.futures.as_completed([ex.submit(eins, j) for j in H]): raus(a.result())
