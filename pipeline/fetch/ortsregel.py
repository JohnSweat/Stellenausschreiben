"""Ortsregel: welche Stellen die Seite zeigt. Einzige Stelle für diese Regel (finalize in tool.py schreibt das Ergebnis in `os`).

  wien    Arbeitsort Wien, auch als einer von mehreren Orten (Hybrid in Wien passt)            -> gezeigt
  remote  volles Remote laut Ort oder Modus, nicht auf ein anderes Land beschränkt             -> gezeigt
  unklar  Ort fehlt, ist ungenau oder der Ortsname ist hier nicht bekannt                       -> gezeigt mit „Ort unklar“
  aus     ein anderer Arbeitsort ist belegt                                                     -> ausgeblendet

Ausgeblendete Stellen bleiben in jobs.json. So zählt die Vollständigkeitsprüfung je Quelle alle Stellen, und Merkliste und
Notizen behalten ihren Bezug. „aus“ braucht immer einen Beleg: ein unbekannter Ortsname ergibt „unklar“, nie „aus“.
Reine Funktionen, keine I/O.
"""
from __future__ import annotations

import collections
import re
from typing import Any, Mapping, Sequence

ZEIGEN = ("wien", "remote", "unklar")

# „bei Wien“, „Flughafen Wien“ (Schwechat) und „/ Raum Wien“ nennen Wien nur als Nachbarn: vor der Wien-Prüfung entfernen.
NACHBAR = re.compile(r"\b(?:bei|nahe|nächst)\s+wien\b|\bflughafen\s+wien\b|/\s*raum\s+wien\b", re.I)
RAUM_WIEN = re.compile(r"\b(?:groß)?raum\s+wien\b", re.I)
# Wiener Postleitzahlen: 1000 bis 1239 und 1400 (UNO-City). 1300 ist der Flughafen in Schwechat.
WIEN = re.compile(r"\bwien\b|\bvienna\b|\bwienweit\b|\bwiener\s+bereich\b|\b1(?:[01]\d\d|2[0-3]\d|400)\b", re.I)
WIEN_BEZIRK = re.compile(r"^\s*(?:[1-9]|1\d|2[0-3])\.,\s*[A-ZÄÖÜ]")  # Magistrat: „22., Kierischitzweg 6“

REMOTE = re.compile(r"\bremote\b|\bhome-?\s?based\b|\bortsunabhängig\b", re.I)
TEILWEISE = re.compile(r"teilweise\s+remote|\bhybrid\b|partly\s+remote|vor ort|\bon-?site\b", re.I)
REMOTE_ODER = re.compile(r"\boder\s+(?:full\s+)?remote\b", re.I)  # „Graz oder remote“: Remote ist frei wählbar
REGION = re.compile(r"\b(?:emea|europe|europa|eu-?weit|worldwide|weltweit|global|anywhere|österreich|austria)\b", re.I)

# Angaben, die weitere, nicht genannte Orte offen lassen („verschiedende“ ist ein Tippfehler aus vorgelagerten Portalen)
OFFEN = re.compile(r"\bweitere\b|standorte\s+verfügbar|\ballen\s+standorten\b|\bmehrere\b|\bverschiedend?e\b|"
                   r"\boffice-wide\b|\bemea\b|\beurope\b|\beuropa\b|österreichweit", re.I)

BUNDESLAND = (r"niederösterreich|\bnö\b|oberösterreich|\boö\b|steiermark|\bstmk\b|\b(?:ost)?tirol\b|kärnten|vorarlberg|\bt/vbg\b|burgenland|\bsalzburg\b")
ORT_AT = (r"(?:st\.?|sankt)\s*pölten|neunkirchen|w(?:r\.?|iener)\s*neustadt|mödling|\bbaden\b|\bkrems\b|amstetten|klosterneuburg|schwechat|seibersdorf|korneuburg|tulln|"
          r"mistelbach|hollabrunn|zwettl|gmünd|\bhorn\b|\bmelk\b|gloggnitz|seitenstetten|hagenbrunn|wieselburg|altenwörth|greifenstein|"
          r"st\.?\s*valentin|gänserndorf|waidhofen|vösendorf|laxenburg|ybbs|\bstein\b|purkersdorf|maria enzersdorf|gerasdorf|ebergassing|"
          r"\blinz\b|\bwels\b|\bsteyr\b|braunau|vöcklabruck|gmunden|\bried\b|schärding|rohrbach|eferding|marchtrenk|allhaming|ansfelden|freistadt|"
          r"\bperg\b|kirchdorf|bad\s*schallerbach|bad\s*hall|engelhartszell|ottensheim|ingling|obernberg|frauenstein|st\.?\s*florian|attnang|"
          r"mondsee|grieskirchen|pasching|"
          r"\bgraz\b|leoben|kapfenberg|knittelfeld|deutschlandsberg|hartberg|murau|ardning|kalsdorf|fernitz|arnstein|hieflau|bodendorf|lebring|"
          r"sölk|seiersberg|pernegg|stainach|wildalpen|"
          r"innsbruck|kufstein|wörgl|schwaz|hall\s*in\s*tirol|\bimst\b|reutte|lienz|kitzbühel|landeck|inzing|\bvomp\b|mayrhofen|\bebbs\b|absam|thaur|"
          r"hallein|bischofshofen|zell\s*am\s*see|tamsweg|altenmarkt|kaprun|schwarzach|radstadt|elixhausen|maishofen|st\.?\s*johann|pongau|lungau|"
          r"klagenfurt|villach|wolfsberg|spittal|velden|steindorf|kolbnitz|krumpendorf|feistritz|"
          r"bregenz|dornbirn|feldkirch|bludenz|hohenems|götzis|wolfurt|dalaas|"
          r"eisenstadt|großpetersdorf|oberwart|"
          r"göllersdorf")
PLZ_AT = r"(?<![\d.])(?:1300|[2-9]\d{3})(?!\d)"  # nur im Ort, nicht im Titel (dort auch Jahreszahlen)
LAND = (r"deutschland|germany|belgien|belgium|frankreich|france|niederlande|netherlands|luxemb(?:o)?urg|vereinigtes königreich|united kingdom|"
        r"\buk\b|irland|ireland|\bspain\b|spanien|hungary|ungarn|poland|polen|estland|estonia|slowenien|slovenia|schweden|sweden|italien|italy|"
        r"tschechien|\bczech|\bmalta\b|griechenland|greece|afghanistan|\bcuba\b|\bkuba\b|lithuania|litauen|portugal|zypern|cyprus|schweiz|"
        r"switzerland|rumänien|romania|bulgarien|bulgaria|dänemark|denmark|finnland|finland|slowakei|slovakia|kroatien|croatia|lettland|latvia|"
        r"norwegen|norway")
ORT_AUSLAND = (r"frankfurt|berlin|münchen|munich|hamburg|\bbonn\b|freiburg|leonberg|brüssel|brussels|paris|straßburg|strasbourg|amsterdam|den haag|"
               r"the hague|petten|london|cardiff|edinburgh|dublin|madrid|barcelona|budapest|warschau|warsaw|tallinn|ljubljana|stockholm|ispra|parma|"
               r"\bprag\b|prague|florence|florenz|valletta|sliema|athen|\bkabul\b|havana|\bturin\b|zürich|zurich|bukarest|bucharest|vilnius|töging|"
               # OSZE-Büros vor Ort und ODIHR (Warschau); das Sekretariat nennt „Vienna“
               r"osce (?:mission|programme office|presence|project co|centre)|\bodihr\b|office for democratic institutions and human rights")
IM_AUSLAND = re.compile(f"{LAND}|{ORT_AUSLAND}", re.I)
ANDERSWO = re.compile(f"{BUNDESLAND}|{ORT_AT}|{PLZ_AT}|{LAND}|{ORT_AUSLAND}", re.I)
# Im Titel nur eindeutige Namen: Wörter wie „Horn“, „Stein“ oder „Ried“ können dort auch Personen oder Sachen meinen.
ANDERSWO_TITEL = re.compile(BUNDESLAND + r"|innsbruck|\bgraz\b|\blinz\b|klagenfurt|villach|bregenz|bludenz|wolfurt|dornbirn|pongau|lungau|zwettl|wörgl|\bmalta\b", re.I)


def ort_text(j: Mapping[str, Any]) -> str:
    """Genaueste Ortsangabe: `orte` (Einzelorte der Detailseite), solange `o` nur „N Standorte verfügbar“ nennt; sonst `o`."""
    o = str(j.get("o") or "")
    if j.get("orte") and re.search(r"standorte\s+verfügbar", o, re.I):
        o = str(j["orte"])
    return re.sub(r"\s+", " ", o).strip()


def _nennt_wien(text: str) -> bool:
    return bool(WIEN.search(RAUM_WIEN.sub(" ", NACHBAR.sub(" ", text))))


def _ist_remote(o: str, m: str) -> bool:
    if REMOTE_ODER.search(o):
        return True
    text = f"{o} {m}"
    if not REMOTE.search(text) or TEILWEISE.search(text):
        return False
    return not (IM_AUSLAND.search(o) and not REGION.search(re.sub(r"niederösterreich|oberösterreich", " ", o, flags=re.I)))


def ort_status(j: Mapping[str, Any]) -> tuple[str, str]:
    """(Status, Grund) einer Stelle nach der Ortsregel."""
    o, m, t = ort_text(j), str(j.get("m") or ""), str(j.get("t") or "")
    if _nennt_wien(o) or WIEN_BEZIRK.search(o):
        return "wien", "Ort nennt Wien"
    if _ist_remote(o, m):
        return "remote", "volles Remote laut Ort oder Modus"
    if RAUM_WIEN.search(NACHBAR.sub(" ", o)):
        return "unklar", f"ungenaue Ortsangabe: {o}"
    if o and not OFFEN.search(o) and ANDERSWO.search(o):
        return "aus", f"anderer Ort: {o}"
    if _nennt_wien(t):
        return "wien", "Titel nennt Wien"
    if ANDERSWO_TITEL.search(t):
        return "aus", f"anderer Ort laut Titel: {t}"
    if not o:
        return "unklar", "Quelle nennt keinen Ort"
    return "unklar", f"ungenaue oder unbekannte Ortsangabe: {o}"


def apply_ort(d: Sequence[dict[str, Any]]) -> None:
    """Feld `os` (Ortsstatus) für alle Stellen neu setzen. Entfernt nichts."""
    for j in d:
        j["os"] = ort_status(j)[0]


def bericht(d: Sequence[Mapping[str, Any]]) -> str:
    """Zahlen je Rubrik und alle unklaren Stellen für den Laufbericht (braucht `os`, siehe apply_ort)."""
    n = collections.Counter((j["tr"], j["os"]) for j in d)
    alle = collections.Counter(j["tr"] for j in d)
    s = collections.Counter(j["os"] for j in d)
    zeilen = [f"Ortsregel: gezeigt {len(d) - s['aus']} von {len(d)} (Wien {s['wien']}, Remote {s['remote']}, Ort unklar {s['unklar']}), "
              f"ausgeblendet {s['aus']}"]
    for tr, ges in alle.most_common():
        aus, unklar = n[(tr, "aus")], n[(tr, "unklar")]
        if aus or unklar:
            zeilen.append(f"  {tr}: {aus} ausgeblendet, {unklar} unklar, {ges - aus} gezeigt von {ges}")
    zeilen += [f"  Ort unklar: {j.get('id')} | {str(j.get('t') or '')[:60]} | {ort_status(j)[1][:90]}" for j in d if j["os"] == "unklar"]
    return "\n".join(zeilen)
