"""Vorübergehend: nur den Schritt Lehrangaben ausführen und das Ergebnis zeigen."""
import pathlib, shutil, sys
sys.path.insert(0, "pipeline")
from types import SimpleNamespace
from fetch.common import Http, Browser
from fetch import lehre_abruf
http = Http(); ctx = SimpleNamespace(http=http, browser=Browser(http.robots), teile={})
shutil.copy("jobs.json", "/tmp/jobs.json")
print("ERGEBNIS"); print(lehre_abruf.lauf(ctx, pathlib.Path("/tmp/jobs.json"))); print({k: v for k, v in ctx.teile.items() if v["fehler"]})
print("ENDE"); ctx.browser.close()
