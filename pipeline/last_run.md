# Tageslauf 2026-12-20

- Quellen: 39, davon übersprungen: 5
- finalize: ok
- Dauer der Abrufe: 837 s

## Übersprungene Quellen (Daten unverändert)

### eu
```
tool.py prune eu /tmp/lauf-ayp2284q/cur_eu.tsv: Abbruch: Liste für eu hat 57 Schlüssel, die Quelle meldet 133 – Liste unvollständig, nichts gelöscht
```
### wohnen
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
BIG: HTTP 403 bei https://jobs.big.at/Jobs/1?lang=ger&Reset=G
BWSG: Netzfehler bei https://www.bwsg.at/unternehmen/offene-stellen/: HTTPSConnectionPool(host='www.bwsg.at', port=443): Max retries exceeded with url: /unternehmen/offene-stellen/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.bwsg.at', port=443) at 0x7efc2bd460f0>, 'Connection to www.bwsg.at timed out. (connect timeout=45)'))
---
GESIBA: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
Wiener Wohnen Hausbetreuung: 11 Stellen live, bisher 11; neu 0, weggefallen 0, geändert 0
WrWKS: 15 Stellen live, bisher 8; neu 0, weggefallen 0, geändert 0, nicht im Filter 7
SOZIALBAU: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ÖSW: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
IMV Immobilien: 16 Stellen live, bisher 16; neu 0, weggefallen 0, geändert 0
Rustler Gruppe: 11 Stellen live, bisher 11; neu 0, weggefallen 0, geändert 0
Heimat Österreich: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
CA Immo: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
manual:Wohnen & Immobilien: 69 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
```
### wien-holding
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
Wien Holding: Netzfehler bei https://who-rexx.wienholding.at/de/: HTTPSConnectionPool(host='who-rexx.wienholding.at', port=443): Max retries exceeded with url: /de/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='who-rexx.wienholding.at', port=443) at 0x7efc2bf3a7e0>, 'Connection to who-rexx.wienholding.at timed out. (connect timeout=45)'))
---
manual:Wien Holding: 16 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### orf
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
ORF: Skriptfehler TimeoutError('ElementHandle.click: Timeout 120000ms exceeded.\nCall log:\n  - attempting click action\n  -     2 × waiting for element to be visible, enabled and stable\n  -       - element is visible, enabled and stable\n  -       - scrolling into view if needed\n  -       - done scrolling\n  -       - <div id="didomi-popup" class="didomi-popup-backdrop didomi-notice-popup didomi-popup__backdrop">…</div> from <div lang="de" id="didomi-host" class="didomi-host" data-lang-dir="ltr" data-nosnippet="true">…</div> subtree intercepts pointer events\n  -     - retrying click action\n  -     - waiting 20ms\n  -     2 × waiting for element to be visible, enabled and stable\n  -       - element is visible, enabled and stable\n  -       - scrolling into view if needed\n  -       - done scrolling\n  -       - <div id="didomi-popup" class="didomi-popup-backdrop didomi-notice-popup didomi-popup__backdrop">…</div> from <div lang="de" id="didomi-host" class="didomi-host" data-lang-dir="ltr" data-nosnippet="true">…</div> subtree intercepts pointer events\n  -     - retrying click action\n  -       - waiting 100ms\n  -     232 × waiting for element to be visible, enabled and stable\n  -         - element is visible, enabled and stable\n  -         - scrolling into view if needed\n  -         - done scrolling\n  -         - <div id="didomi-popup" class="didomi-popup-backdrop didomi-notice-popup didomi-popup__backdrop">…</div> from <div lang="de" id="didomi-host" class="didomi-host" data-lang-dir="ltr" data-nosnippet="true">…</div> subtree intercepts pointer events\n  -       - retrying click action\n  -         - waiting 500ms\n')
---
manual:ORF: 9 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### sozialversicherung
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
ÖGK: HTTP 403 bei https://recruitingapp-5692.de.umantis.com/XMLExport/180?Key=fbc5aef3-be5f-4726-9e0d-25f122eee1d9
PVA: HTTP 403 bei https://karriere.pv.at/Jobs/All
AUVA: HTTP 403 bei https://recruitingapp-5637.de.umantis.com/Jobs/All
---
BVAEB: 14 Stellen live, bisher 3; neu 10, weggefallen 0, geändert 0, nicht im Filter 1
SVS: 17 Stellen live, bisher 4; neu 8, weggefallen 0, geändert 0, nicht im Filter 5
ITSV: 11 Stellen live, bisher 10; neu 0, weggefallen 0, geändert 0, nicht im Filter 1
manual:Sozialversicherung: 18 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Sozialversicherung: 93 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```

## Quellen

| Quelle | Status | Sekunden | Ergebnis |
|---|---|---:|---|
| bund | ok | 11 | Liste: 253 Stellen, #total	253 |
| wien | ok | 121 | Liste: 190 von 190 Stellen |
| eu | übersprungen | 7 | tool.py prune eu /tmp/lauf-ayp2284q/cur_eu.tsv: Abbruch: Liste für eu hat 57 Schlüssel, die Quelle meldet 133 – Liste unvollständig, nichts gelöscht |
| ezb | ok | 7 | ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0 |
| eib | ok | 12 | eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json) |
| eu-extra | ok | 35 | ESMA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0 |
| fma | ok | 2 | FMA: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0 |
| oenb | ok | 1 | OeNB: 7 Stellen live, bisher 7; neu 0, weggefallen 0, geändert 0 |
| e-control | ok | 1 | E-Control: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0 |
| rtr | ok | 1 | RTR: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| statistik | ok | 1 | Statistik Austria: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0 |
| oebfa | ok | 1 | OeBFA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| schienen-control | ok | 1 | Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0 |
| int-org | ok | 37 | UN Wien: 18 Stellen live, bisher 17; neu 1, weggefallen 0, geändert 0 |
| wohnen | übersprungen | 217 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| wiener-stadtwerke | ok | 2 | Wiener Stadtwerke: 69 Stellen live, bisher 68; neu 1, weggefallen 0, geändert 0 |
| wien-holding | übersprungen | 173 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| brz | ok | 1 | BRZ: 47 Stellen live, bisher 46; neu 1, weggefallen 0, geändert 0 |
| oebb | ok | 7 | ÖBB: 332 Stellen live, bisher 327; neu 5, weggefallen 0, geändert 0 |
| asfinag | ok | 11 | ASFINAG: 18 Stellen live, bisher 16; neu 2, weggefallen 0, geändert 0 |
| post | ok | 6 | Post & bank99: 430 Stellen live, bisher 81; neu 2, weggefallen 0, geändert 0, nicht im Filter 347 |
| verbund | ok | 1 | VERBUND: 40 Stellen live, bisher 40; neu 0, weggefallen 0, geändert 0 |
| orf | übersprungen | 128 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| flughafen-wien | ok | 5 | Flughafen Wien (VIE): 24 Stellen live, bisher 24; neu 0, weggefallen 0, geändert 0 |
| omv | ok | 5 | OMV: 15 Stellen live, bisher 15; neu 0, weggefallen 0, geändert 0 |
| a1 | ok | 1 | A1 Telekom Austria: 46 Stellen live, bisher 46; neu 0, weggefallen 0, geändert 0 |
| lotterien | ok | 1 | Österr. Lotterien / Casinos Austria: 72 Stellen live, bisher 72; neu 0, weggefallen 0, geändert 0 |
| evn | ok | 1 | EVN: 29 Stellen live, bisher 29; neu 0, weggefallen 0, geändert 0 |
| oesd | ok | 1 | Österr. Staatsdruckerei (OeSD): 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| muenze | ok | 1 | Münze Österreich: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| sozialversicherung | übersprungen | 6 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| ak-wien | ok | 2 | AK Wien: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0 |
| at-banken | ok | 2 | Erste Group: 24 Stellen live, bisher 20; neu 0, weggefallen 0, geändert 0, nicht im Filter 4 |
| big4 | ok | 11 | Deloitte: 112 Stellen live, bisher 108; neu 4, weggefallen 0, geändert 0 |
| ai | ok | 1 | 28 passende Stellen |
| krypto | ok | 2 | 102 passende Stellen |
| fintech | ok | 2 | 146 passende Stellen |
| coinfinity | ok | 0 | Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| gehaelter | ok | 11 | Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok / Skalen-Gehälter: UN=36, UNIDO=7, EU=132, EZB=14, OSZE=6 / Details: 0 geprüft (Intl +0, AT +0) / Gesamt mit Gehalt: 1132/1949 |

## Details

### bund
```
Liste: 253 Stellen, #total	253
# bund: aktuell 253, bekannt 131, ausgeschlossen 121, neu 1, weggefallen 0
bund: 0 entfernt (→ history.json), ls=2026-12-20 für 131
bund: 1 hinzugefügt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 00505684E5641FD1BCF907D4D99F0000 | Akademiker (m/w/d) für die Abteilung IV/7 (Lohnsteuer) im Bundesminist | f 18.01.2027 | pd 2026-12-20 | p 1
bund: 0 aktualisiert
```
### wien
```
Liste: 190 von 190 Stellen
# wien: aktuell 190, bekannt 53, ausgeschlossen 137, neu 0, weggefallen 0
wien: 0 entfernt (→ history.json), ls=2026-12-20 für 53
wien: 0 aktualisiert
```
### ezb
```
ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### eib
```
eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eib: 24 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### eu-extra
```
ESMA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
Europol: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ESM: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0
EPPO: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
FRA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0
AMLA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
EBA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
EIOPA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
SRB: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ACER: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0
ENISA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
eu-LISA: 5 Stellen live, bisher 5; neu 0, weggefallen 0, geändert 0
eu-extra: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eu-extra: 25 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 2
```
### fma
```
FMA: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0
manual:FMA: 4 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oenb
```
OeNB: 7 Stellen live, bisher 7; neu 0, weggefallen 0, geändert 0
manual:OeNB: 7 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### e-control
```
E-Control: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0
manual:E-Control: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:E-Control: 2 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### rtr
```
RTR: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
manual:RTR: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### statistik
```
Statistik Austria: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0
manual:Statistik Austria: 4 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oebfa
```
OeBFA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0
keine offenen Stellen
```
### schienen-control
```
Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
manual:Schienen-Control: 1 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### int-org
```
UN Wien: 18 Stellen live, bisher 17; neu 1, weggefallen 0, geändert 0
UNIDO: 8 Stellen live, bisher 7; neu 1, weggefallen 0, geändert 0
OPEC Fund: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
OSZE: 9 Stellen live, bisher 8; neu 1, weggefallen 0, geändert 0
IAEA: 14 Stellen live, bisher 9; neu 5, weggefallen 0, geändert 0
CTBTO: 10 Stellen live, bisher 10; neu 0, weggefallen 0, geändert 0
ICMPD: 5 Stellen live, bisher 4; neu 1, weggefallen 0, geändert 0
OPEC Sekretariat: nicht abgerufen (Cloudflare-WAF (HTTP 403 auf Cloud-IPs)); 0 Einträge unverändert
EPO: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0
IIASA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
manual:Internationale Org.: 9 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Internationale Org.: 63 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + icmpd-1267 | Project Manager (IP3) | f 04.01.2027 | pd 2026-12-20 | p 0
```
### wiener-stadtwerke
```
Wiener Stadtwerke: 69 Stellen live, bisher 68; neu 1, weggefallen 0, geändert 0
manual:Wiener Stadtwerke: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wiener Stadtwerke: 68 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### brz
```
BRZ: 47 Stellen live, bisher 46; neu 1, weggefallen 0, geändert 0
manual:BRZ: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:BRZ: 46 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oebb
```
ÖBB: 332 Stellen live, bisher 327; neu 5, weggefallen 0, geändert 0
manual:ÖBB: 5 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ÖBB: 327 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### asfinag
```
ASFINAG: 18 Stellen live, bisher 16; neu 2, weggefallen 0, geändert 0
manual:ASFINAG: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ASFINAG: 16 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### post
```
Post & bank99: 430 Stellen live, bisher 81; neu 2, weggefallen 0, geändert 0, nicht im Filter 347
manual:Österreichische Post: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Österreichische Post: 81 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### verbund
```
VERBUND: 40 Stellen live, bisher 40; neu 0, weggefallen 0, geändert 0
manual:VERBUND: 40 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### flughafen-wien
```
Flughafen Wien (VIE): 24 Stellen live, bisher 24; neu 0, weggefallen 0, geändert 0
manual:Flughafen Wien: 24 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### omv
```
OMV: 15 Stellen live, bisher 15; neu 0, weggefallen 0, geändert 0
manual:OMV: 15 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### a1
```
A1 Telekom Austria: 46 Stellen live, bisher 46; neu 0, weggefallen 0, geändert 0
manual:A1 Telekom Austria: 46 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### lotterien
```
Österr. Lotterien / Casinos Austria: 72 Stellen live, bisher 72; neu 0, weggefallen 0, geändert 0
manual:Lotterien & Casinos: 72 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### evn
```
EVN: 29 Stellen live, bisher 29; neu 0, weggefallen 0, geändert 0
manual:EVN: 29 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oesd
```
Österr. Staatsdruckerei (OeSD): 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0
keine offenen Stellen
```
### muenze
```
Münze Österreich: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0
keine offenen Stellen
```
### ak-wien
```
AK Wien: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0
manual:AK Wien: 6 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
```
### at-banken
```
Erste Group: 24 Stellen live, bisher 20; neu 0, weggefallen 0, geändert 0, nicht im Filter 4
RBI: 16 Stellen live, bisher 10; neu 1, weggefallen 0, geändert 0, nicht im Filter 5
manual:AT-Banken: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AT-Banken: 30 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### big4
```
Deloitte: 112 Stellen live, bisher 108; neu 4, weggefallen 0, geändert 0
EY: 37 Stellen live, bisher 48; neu 1, weggefallen 15, geändert 0, nicht im Filter 3
KPMG: 68 Stellen live, bisher 62; neu 2, weggefallen 0, geändert 0, nicht im Filter 4
PwC: 52 Stellen live, bisher 50; neu 2, weggefallen 0, geändert 0
manual:Big 4: 9 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Big 4: 253 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### ai
```
28 passende Stellen
# ai: aktuell 28, bekannt 25, ausgeschlossen 3, neu 0, weggefallen 0
ai: 0 entfernt (→ history.json), ls=2026-12-20 für 25
```
### krypto
```
102 passende Stellen
# krypto: aktuell 102, bekannt 93, ausgeschlossen 9, neu 0, weggefallen 0
krypto: 0 entfernt (→ history.json), ls=2026-12-20 für 93
```
### fintech
```
146 passende Stellen
# fintech: aktuell 146, bekannt 133, ausgeschlossen 13, neu 0, weggefallen 0
fintech: 0 entfernt (→ history.json), ls=2026-12-20 für 133
```
### coinfinity
```
Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
krypto-manual: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### gehaelter
```
Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok | Skalen-Gehälter: UN=36, UNIDO=7, EU=132, EZB=14, OSZE=6 | Details: 0 geprüft (Intl +0, AT +0) | Gesamt mit Gehalt: 1132/1949
```

## finalize
```
White-/Blue-Collar: White=1566 | Gemischt=68 | Blue=315
Veröffentlichungsdatum je Rubrik (pd / pv / ohne): {'A1 Telekom Austria': '0/0/46', 'AI-Unternehmen': '25/0/0', 'AK Wien': '0/0/6', 'ASFINAG': '0/0/16', 'AT-Banken': '0/0/30', 'BRZ': '46/0/0', 'Big 4': '220/0/33', 'Bund': '132/0/0', 'E-Control': '0/0/2', 'EU': '143/13/30', 'EVN': '29/0/0', 'FMA': '4/0/0', 'FinTech & RegTech': '133/0/0', 'Flughafen Wien': '0/0/24', 'Internationale Org.': '35/0/28', 'Krypto-Firmen': '93/0/3', 'Lotterien & Casinos': '72/0/0', 'OMV': '15/0/0', 'ORF': '0/0/9', 'OeNB': '7/0/0', 'RTR': '0/0/3', 'Schienen-Control': '0/0/1', 'Sozialversicherung': '47/0/46', 'Statistik Austria': '0/0/4', 'VERBUND': '0/0/40', 'Wien Holding': '0/0/16', 'Wien · Gesundheitsverbund': '23/0/0', 'Wien · Magistrat': '28/0/0', 'Wien · Wiener Wohnen': '2/0/0', 'Wiener Stadtwerke': '68/0/0', 'Wohnen & Immobilien': '49/0/20', 'ÖBB': '18/0/309', 'Österreichische Post': '0/0/81'}
Daueraufrufe 16 | Neu-Ausschreibungen (rp) 7 | ohne ls 0
Gesamt 1949 {'Wien · Gesundheitsverbund': 23, 'Wien · Magistrat': 28, 'Wien · Wiener Wohnen': 2, 'Bund': 132, 'EU': 186, 'AI-Unternehmen': 25, 'Krypto-Firmen': 96, 'FinTech & RegTech': 133, 'FMA': 4, 'OeNB': 7, 'E-Control': 2, 'RTR': 3, 'Statistik Austria': 4, 'Schienen-Control': 1, 'Internationale Org.': 63, 'Wohnen & Immobilien': 69, 'Wiener Stadtwerke': 68, 'Wien Holding': 16, 'BRZ': 46, 'ÖBB': 327, 'ASFINAG': 16, 'Österreichische Post': 81, 'VERBUND': 40, 'ORF': 9, 'Flughafen Wien': 24, 'OMV': 15, 'A1 Telekom Austria': 46, 'Lotterien & Casinos': 72, 'EVN': 29, 'Sozialversicherung': 93, 'AK Wien': 6, 'AT-Banken': 30, 'Big 4': 253}
Neu an diesem Tag (fs=2026-12-20): 2 neu {'Bund': 1, 'Internationale Org.': 1} | zusätzlich neu erfasst (ältere Veröffentlichung): 0
Profilbezug p≥1 gesamt 394, davon p=2 77
Duplikate [] | unvollständig [] | Frist abgelaufen aber noch online: 0
```
