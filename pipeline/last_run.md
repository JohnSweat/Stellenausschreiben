# Tageslauf 2026-12-21

- Quellen: 39, davon übersprungen: 3
- finalize: ok
- Dauer der Abrufe: 739 s

## Übersprungene Quellen (Daten unverändert)

### wohnen
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
BIG: HTTP 403 bei https://jobs.big.at/Jobs/1?lang=ger&Reset=G
Rustler Gruppe: Netzfehler bei https://rustler.eu/karriere/offene-stellen/: HTTPSConnectionPool(host='rustler.eu', port=443): Read timed out. (read timeout=45)
---
GESIBA: 2 Stellen live, bisher 3; neu 0, weggefallen 1, geändert 0
Wiener Wohnen Hausbetreuung: 11 Stellen live, bisher 11; neu 0, weggefallen 0, geändert 0
WrWKS: 17 Stellen live, bisher 8; neu 2, weggefallen 0, geändert 0, nicht im Filter 7
SOZIALBAU: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ÖSW: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
IMV Immobilien: 16 Stellen live, bisher 16; neu 0, weggefallen 0, geändert 0
BWSG: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
Heimat Österreich: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
CA Immo: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
manual:Wohnen & Immobilien: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wohnen & Immobilien: 69 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
   + wrwks-hkls-technikerin | HKLS-Techniker*in | f – | pd 2026-12-21 | p 0
```
### orf
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
ORF: Skriptfehler TimeoutError('ElementHandle.click: Timeout 120000ms exceeded.\nCall log:\n  - attempting click action\n  -     2 × waiting for element to be visible, enabled and stable\n  -       - element is visible, enabled and stable\n  -       - scrolling into view if needed\n  -       - done scrolling\n  -       - <div id="didomi-popup" class="didomi-popup-backdrop didomi-notice-popup didomi-popup__backdrop">…</div> from <div lang="de" id="didomi-host" aria-hidden="true" class="didomi-host" data-lang-dir="ltr" data-nosnippet="true">…</div> subtree intercepts pointer events\n  -     - retrying click action\n  -     - waiting 20ms\n  -     2 × waiting for element to be visible, enabled and stable\n  -       - element is visible, enabled and stable\n  -       - scrolling into view if needed\n  -       - done scrolling\n  -       - <div id="didomi-popup" class="didomi-popup-backdrop didomi-notice-popup didomi-popup__backdrop">…</div> from <div lang="de" id="didomi-host" aria-hidden="true" class="didomi-host" data-lang-dir="ltr" data-nosnippet="true">…</div> subtree intercepts pointer events\n  -     - retrying click action\n  -       - waiting 100ms\n  -     232 × waiting for element to be visible, enabled and stable\n  -         - element is visible, enabled and stable\n  -         - scrolling into view if needed\n  -         - done scrolling\n  -         - <div id="didomi-popup" class="didomi-popup-backdrop didomi-notice-popup didomi-popup__backdrop">…</div> from <div lang="de" id="didomi-host" aria-hidden="true" class="didomi-host" data-lang-dir="ltr" data-nosnippet="true">…</div> subtree intercepts pointer events\n  -       - retrying click action\n  -         - waiting 500ms\n')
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
| bund | ok | 13 | Liste: 252 Stellen, #total	252 |
| wien | ok | 117 | Liste: 190 von 190 Stellen |
| eu | ok | 11 | Liste: 341 Stellen; #total	138 / #excluded	1 / # gemeldet 141, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/20/1/17/17/17/17/17/17/17/17/17/17/17/17 |
| ezb | ok | 8 | ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0 |
| eib | ok | 13 | eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json) |
| eu-extra | ok | 62 | ESMA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0 |
| fma | ok | 2 | FMA: 2 Stellen live, bisher 4; neu 0, weggefallen 2, geändert 0 |
| oenb | ok | 1 | OeNB: 7 Stellen live, bisher 7; neu 0, weggefallen 0, geändert 0 |
| e-control | ok | 1 | E-Control: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0 |
| rtr | ok | 1 | RTR: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| statistik | ok | 1 | Statistik Austria: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0 |
| oebfa | ok | 1 | OeBFA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| schienen-control | ok | 2 | Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0 |
| int-org | ok | 46 | UN Wien: 14 Stellen live, bisher 17; neu 1, weggefallen 4, geändert 0, vorgemerkt 4 (nur 14/17 (< 85%, 2-Tage-Prüfung)) |
| wohnen | übersprungen | 217 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| wiener-stadtwerke | ok | 3 | Wiener Stadtwerke: 68 Stellen live, bisher 68; neu 1, weggefallen 1, geändert 0 |
| wien-holding | ok | 1 | Wien Holding: 15 Stellen live, bisher 16; neu 1, weggefallen 2, geändert 0 |
| brz | ok | 2 | BRZ: 47 Stellen live, bisher 46; neu 1, weggefallen 0, geändert 0 |
| oebb | ok | 7 | ÖBB: 332 Stellen live, bisher 327; neu 6, weggefallen 1, geändert 0 |
| asfinag | ok | 12 | ASFINAG: 18 Stellen live, bisher 16; neu 2, weggefallen 0, geändert 0 |
| post | ok | 7 | Post & bank99: 429 Stellen live, bisher 81; neu 2, weggefallen 0, geändert 0, nicht im Filter 346 |
| verbund | ok | 1 | VERBUND: 40 Stellen live, bisher 40; neu 0, weggefallen 0, geändert 0 |
| orf | übersprungen | 129 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| flughafen-wien | ok | 6 | Flughafen Wien (VIE): 24 Stellen live, bisher 24; neu 0, weggefallen 0, geändert 0 |
| omv | ok | 7 | OMV: 15 Stellen live, bisher 15; neu 0, weggefallen 0, geändert 0 |
| a1 | ok | 1 | A1 Telekom Austria: 45 Stellen live, bisher 46; neu 1, weggefallen 2, geändert 0 |
| lotterien | ok | 2 | Österr. Lotterien / Casinos Austria: 73 Stellen live, bisher 72; neu 1, weggefallen 0, geändert 0 |
| evn | ok | 2 | EVN: 29 Stellen live, bisher 29; neu 0, weggefallen 0, geändert 0 |
| oesd | ok | 1 | Österr. Staatsdruckerei (OeSD): 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| muenze | ok | 1 | Münze Österreich: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| sozialversicherung | übersprungen | 8 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| ak-wien | ok | 3 | AK Wien: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0 |
| at-banken | ok | 3 | Erste Group: 24 Stellen live, bisher 20; neu 0, weggefallen 0, geändert 0, nicht im Filter 4 |
| big4 | ok | 16 | Deloitte: 112 Stellen live, bisher 108; neu 4, weggefallen 0, geändert 0 |
| ai | ok | 2 | 28 passende Stellen |
| krypto | ok | 2 | 102 passende Stellen |
| fintech | ok | 3 | 139 passende Stellen |
| coinfinity | ok | 0 | Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| gehaelter | ok | 23 | Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok / Skalen-Gehälter: UN=36, UNIDO=7, EU=137, EZB=14, OSZE=6 / Details: 7 geprüft (Intl +2, AT +5) / Gesamt mit Gehalt: 1141/1947 |

## Details

### bund
```
Liste: 252 Stellen, #total	252
# bund: aktuell 252, bekannt 132, ausgeschlossen 113, neu 9, weggefallen 2
bund: 2 entfernt (→ history.json), ls=2026-12-21 für 130
bund: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
bund: 7 hinzugefügt, davon neu 7 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 0050568463D31FD1BEDC299E7573C000 | Junior Software Engineer in der Direktion Staatsschutz und Nachrichten | f 04.01.2027 | pd 2026-12-21 | p 0  
   + 0050568463D31FD1BEDC432D2A270000 | Referatsleiter/in in der Direktion Staatsschutz und Nachrichtendienst  | f 04.01.2027 | pd 2026-12-21 | p 0  
   + 00505684E5641FD1BEC1CD3125122000 | angelernter Arbeiter / angelernte Arbeiterin | f 07.01.2027 | pd 2026-12-21 | p 0  
   + 00505684E5641FD1BFA262FE3DF96000 | Facharbeiter:in im Bereich Gartenbau, Land- oder Forstwirtschaft | f 18.01.2027 | pd 2026-12-21 | p 0  
   + 00505684ED691FD1BF9F71B90D000000 | Sachbearbeiterin/Sachbearbeiter | f 15.01.2027 | pd 2026-12-21 | p 0  
   + 00505684ED691FD1BFA1311FA9228000 | Indexführer/in | f 15.01.2027 | pd 2026-12-21 | p 0  
   + 00505684ED691FD1BFA24A5D7342A000 | Mitarbeiter:in in der Abteilung Schulen, Zentren für Lehre und Forschu | f 04.01.2027 | pd 2026-12-21 | p 0
bund: 0 aktualisiert
```
### wien
```
Liste: 190 von 190 Stellen
# wien: aktuell 190, bekannt 53, ausgeschlossen 130, neu 10, weggefallen 3
wien: 3 entfernt (→ history.json), ls=2026-12-21 für 50
wien: 8 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
wien: 2 hinzugefügt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 60558 | Referent*in Forschung, Technologie und Innovation (FTI) | f 23.12.2026 | pd 2026-12-21 | p 0  
   + 60590 | Mitarbeiter*in KAD - Ambulanzsekretariat der Onkologie Abteilung | f 28.12.2026 | pd 2026-12-21 | p 0
wien: 0 aktualisiert
```
### eu
```
Liste: 341 Stellen; #total	138 | #excluded	1 | # gemeldet 141, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/20/1/17/17/17/17/17/17/17/17/17/17/17/17
# eu: aktuell 137, bekannt 123, ausgeschlossen 9, neu 5, weggefallen 0
eu: 0 entfernt (→ history.json), ls=2026-12-21 für 123
eu: 5 hinzugefügt, davon neu 5 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + document-management-officer-0_en | Document Management Officer - Information Management Officer | f 11.01.2027 | pd 2026-12-21 | p 0  
   + policy-officer-35_en | Policy Officer - Defence Innovation | f 08.01.2027 | pd 2026-12-21 | p 0  
   + policy-officer-36_en | Policy Officer | f 11.01.2027 | pd 2026-12-21 | p 0  
   + registry-control-officer_en | Registry Control Officer | f 15.01.2027 | pd 2026-12-21 | p 0  
   + security-assistant-0_en | Security Assistant | f 29.01.2027 | pd 2026-12-21 | p 0
eu: 1 aktualisiert
   programme-officer-2_en | Programme Officer | f 23.12.2026 → 04.01.2027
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
ESM: 3 Stellen live, bisher 3; neu 1, weggefallen 1, geändert 0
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
eu-extra: 24 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 2
```
### fma
```
FMA: 2 Stellen live, bisher 4; neu 0, weggefallen 2, geändert 0
manual:FMA: 2 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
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
UN Wien: 14 Stellen live, bisher 17; neu 1, weggefallen 4, geändert 0, vorgemerkt 4 (nur 14/17 (< 85%, 2-Tage-Prüfung))
UNIDO: 8 Stellen live, bisher 7; neu 1, weggefallen 0, geändert 0
OPEC Fund: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0
OSZE: 9 Stellen live, bisher 8; neu 3, weggefallen 2, geändert 0
IAEA: 14 Stellen live, bisher 9; neu 5, weggefallen 0, geändert 0
CTBTO: 10 Stellen live, bisher 10; neu 0, weggefallen 0, geändert 0
ICMPD: 5 Stellen live, bisher 5; neu 0, weggefallen 0, geändert 0
OPEC Sekretariat: nicht abgerufen (Cloudflare-WAF (HTTP 403 auf Cloud-IPs)); 0 Einträge unverändert
EPO: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0
IIASA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
manual:Internationale Org.: 10 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Internationale Org.: 63 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + osce-environmental-affairs-adviser-s-5213 | Environmental Affairs Adviser (S) | f – | pd – | p 0  
   + osce-policy-and-co-ordination-officer-s-5212 | Policy and Co-ordination Officer (S) | f – | pd – | p 0
```
### wiener-stadtwerke
```
Wiener Stadtwerke: 68 Stellen live, bisher 68; neu 1, weggefallen 1, geändert 0
manual:Wiener Stadtwerke: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wiener Stadtwerke: 67 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### wien-holding
```
Wien Holding: 15 Stellen live, bisher 16; neu 1, weggefallen 2, geändert 0
manual:Wien Holding: 15 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + wh-3555 | Ferialpraktikant*in (m/w/d) | f – | pd – | p 0
```
### brz
```
BRZ: 47 Stellen live, bisher 46; neu 1, weggefallen 0, geändert 0
manual:BRZ: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:BRZ: 46 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oebb
```
ÖBB: 332 Stellen live, bisher 327; neu 6, weggefallen 1, geändert 0
manual:ÖBB: 5 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ÖBB: 327 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + oebb-f570c43f-1fcb-44fd-8c9f-43ef4e59c6e0 | Fachkraft Lager (m/w/x) | f – | pd – | p 0
```
### asfinag
```
ASFINAG: 18 Stellen live, bisher 16; neu 2, weggefallen 0, geändert 0
manual:ASFINAG: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ASFINAG: 17 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + asfinag-5954 | Techniker:in Instandhaltung St. Michael (Gleinalm-Tunnel Nord) | f – | pd – | p 0
```
### post
```
Post & bank99: 429 Stellen live, bisher 81; neu 2, weggefallen 0, geändert 0, nicht im Filter 346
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
A1 Telekom Austria: 45 Stellen live, bisher 46; neu 1, weggefallen 2, geändert 0
manual:A1 Telekom Austria: 45 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + a1-9600 | A1 Shop B2B Consultant @ A1 Shop SCS (w/m/d) | f – | pd – | p 0
```
### lotterien
```
Österr. Lotterien / Casinos Austria: 73 Stellen live, bisher 72; neu 1, weggefallen 0, geändert 0
manual:Lotterien & Casinos: 73 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + lot-875980 | Area Marketingspezialist:in (all genders) | f – | pd 2026-12-21 | p 0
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
RBI: 16 Stellen live, bisher 10; neu 2, weggefallen 0, geändert 0, nicht im Filter 4
manual:AT-Banken: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AT-Banken: 31 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + rbi-1380699457 | Studentenjob (w/m/x) - Financial Crime Management / Fraud Prevention ( | f – | pd – | p 2
```
### big4
```
Deloitte: 112 Stellen live, bisher 108; neu 4, weggefallen 0, geändert 0
EY: 37 Stellen live, bisher 33; neu 1, weggefallen 0, geändert 0, nicht im Filter 3
KPMG: 68 Stellen live, bisher 62; neu 2, weggefallen 0, geändert 0, nicht im Filter 4
PwC: 51 Stellen live, bisher 50; neu 2, weggefallen 1, geändert 0
manual:Big 4: 9 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Big 4: 252 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### ai
```
28 passende Stellen
# ai: aktuell 28, bekannt 25, ausgeschlossen 3, neu 0, weggefallen 0
ai: 0 entfernt (→ history.json), ls=2026-12-21 für 25
```
### krypto
```
102 passende Stellen
# krypto: aktuell 102, bekannt 93, ausgeschlossen 9, neu 1, weggefallen 1
krypto: 1 entfernt (→ history.json), ls=2026-12-21 für 92
krypto: 1 hinzugefügt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + https://job-boards.eu.greenhouse.io/bybit/jobs/5085158101 | Principle Blockchain Engineer | f – | pd 2026-12-21 | p 0
```
### fintech
```
139 passende Stellen
# fintech: aktuell 139, bekannt 133, ausgeschlossen 13, neu 0, weggefallen 7
fintech: 7 entfernt (→ history.json), ls=2026-12-21 für 126
```
### coinfinity
```
Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
krypto-manual: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### gehaelter
```
Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok | Skalen-Gehälter: UN=36, UNIDO=7, EU=137, EZB=14, OSZE=6 | Details: 7 geprüft (Intl +2, AT +5) | Gesamt mit Gehalt: 1141/1947
```

## finalize
```
White-/Blue-Collar: White=1561 | Gemischt=68 | Blue=318
Veröffentlichungsdatum je Rubrik (pd / pv / ohne): {'A1 Telekom Austria': '0/0/45', 'AI-Unternehmen': '25/0/0', 'AK Wien': '0/0/6', 'ASFINAG': '0/0/17', 'AT-Banken': '0/0/31', 'BRZ': '46/0/0', 'Big 4': '219/0/33', 'Bund': '137/0/0', 'E-Control': '0/0/2', 'EU': '148/13/29', 'EVN': '29/0/0', 'FMA': '2/0/0', 'FinTech & RegTech': '126/0/0', 'Flughafen Wien': '0/0/24', 'Internationale Org.': '35/0/28', 'Krypto-Firmen': '93/0/3', 'Lotterien & Casinos': '73/0/0', 'OMV': '15/0/0', 'ORF': '0/0/9', 'OeNB': '7/0/0', 'RTR': '0/0/3', 'Schienen-Control': '0/0/1', 'Sozialversicherung': '47/0/46', 'Statistik Austria': '0/0/4', 'VERBUND': '0/0/40', 'Wien Holding': '0/0/15', 'Wien · Gesundheitsverbund': '23/0/0', 'Wien · Magistrat': '29/0/0', 'Wiener Stadtwerke': '67/0/0', 'Wohnen & Immobilien': '49/0/20', 'ÖBB': '18/0/309', 'Österreichische Post': '0/0/81'}
Daueraufrufe 16 | Neu-Ausschreibungen (rp) 7 | ohne ls 0
Gesamt 1947 {'Wien · Gesundheitsverbund': 23, 'Wien · Magistrat': 29, 'Bund': 137, 'EU': 190, 'AI-Unternehmen': 25, 'Krypto-Firmen': 96, 'FinTech & RegTech': 126, 'FMA': 2, 'OeNB': 7, 'E-Control': 2, 'RTR': 3, 'Statistik Austria': 4, 'Schienen-Control': 1, 'Internationale Org.': 63, 'Wohnen & Immobilien': 69, 'Wiener Stadtwerke': 67, 'Wien Holding': 15, 'BRZ': 46, 'ÖBB': 327, 'ASFINAG': 17, 'Österreichische Post': 81, 'VERBUND': 40, 'ORF': 9, 'Flughafen Wien': 24, 'OMV': 15, 'A1 Telekom Austria': 45, 'Lotterien & Casinos': 73, 'EVN': 29, 'Sozialversicherung': 93, 'AK Wien': 6, 'AT-Banken': 31, 'Big 4': 252}
Neu an diesem Tag (fs=2026-12-21): 24 neu {'Bund': 7, 'Wien · Magistrat': 1, 'Wien · Gesundheitsverbund': 1, 'EU': 5, 'Internationale Org.': 2, 'Wohnen & Immobilien': 1, 'Wien Holding': 1, 'ÖBB': 1, 'ASFINAG': 1, 'A1 Telekom Austria': 1, 'Lotterien & Casinos': 1, 'AT-Banken': 1, 'Krypto-Firmen': 1} | zusätzlich neu erfasst (ältere Veröffentlichung): 0
Profilbezug p≥1 gesamt 387, davon p=2 75
Duplikate [] | unvollständig [] | Frist abgelaufen aber noch online: 0
```
