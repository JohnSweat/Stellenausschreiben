# Tageslauf 2026-12-22

- Quellen: 39, davon übersprungen: 3
- finalize: ok
- Dauer der Abrufe: 1334 s

## Übersprungene Quellen (Daten unverändert)

### wohnen
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
BWSG: Netzfehler bei https://www.bwsg.at/unternehmen/offene-stellen/: HTTPSConnectionPool(host='www.bwsg.at', port=443): Max retries exceeded with url: /unternehmen/offene-stellen/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.bwsg.at', port=443) at 0x7f400c4ee450>, 'Connection to www.bwsg.at timed out. (connect timeout=45)'))
---
GESIBA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
Wiener Wohnen Hausbetreuung: 11 Stellen live, bisher 11; neu 0, weggefallen 0, geändert 0
WrWKS: 16 Stellen live, bisher 7; neu 1, weggefallen 0, geändert 0, nicht im Filter 8
BIG: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt
SOZIALBAU: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ÖSW: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
IMV Immobilien: 16 Stellen live, bisher 16; neu 0, weggefallen 0, geändert 0
Rustler Gruppe: 11 Stellen live, bisher 11; neu 0, weggefallen 0, geändert 0
Heimat Österreich: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
CA Immo: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
manual:Wohnen & Immobilien: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wohnen & Immobilien: 58 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
```
### wien-holding
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
Wien Holding: Netzfehler bei https://who-rexx.wienholding.at/de/: HTTPSConnectionPool(host='who-rexx.wienholding.at', port=443): Max retries exceeded with url: /de/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='who-rexx.wienholding.at', port=443) at 0x7f400be6b200>, 'Connection to who-rexx.wienholding.at timed out. (connect timeout=45)'))
---
manual:Wien Holding: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### asfinag
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
ASFINAG: https://karriere.asfinag.at/go/Alle-Stellenangebote/5055101/: 11 Stellen gelesen, Seite meldet 25
---
manual:ASFINAG: 24 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```

## Quellen

| Quelle | Status | Sekunden | Ergebnis |
|---|---|---:|---|
| bund | ok | 16 | Liste: 262 Stellen, #total	262 |
| wien | ok | 111 | Liste: 198 von 198 Stellen |
| eu | ok | 12 | Liste: 136 Stellen; #total	137 / #excluded	1 / # gemeldet 140, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/20/0 |
| ezb | ok | 13 | ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0 |
| eib | ok | 18 | eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json) |
| eu-extra | ok | 55 | ESMA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0 |
| fma | ok | 2 | FMA: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| oenb | ok | 1 | OeNB: 7 Stellen live, bisher 7; neu 0, weggefallen 0, geändert 0 |
| e-control | ok | 1 | E-Control: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0 |
| rtr | ok | 1 | RTR: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| statistik | ok | 1 | Statistik Austria: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0 |
| oebfa | ok | 1 | OeBFA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| schienen-control | ok | 1 | Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0 |
| int-org | ok | 52 | UN Wien: 17 Stellen live, bisher 16; neu 1, weggefallen 0, geändert 0 |
| wohnen | übersprungen | 403 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| wiener-stadtwerke | ok | 2 | Wiener Stadtwerke: 62 Stellen live, bisher 61; neu 1, weggefallen 0, geändert 0 |
| wien-holding | übersprungen | 347 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| brz | ok | 1 | BRZ: 45 Stellen live, bisher 45; neu 1, weggefallen 1, geändert 0 |
| oebb | ok | 14 | ÖBB: 340 Stellen live, bisher 334; neu 8, weggefallen 2, geändert 39 |
| asfinag | übersprungen | 63 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| post | ok | 62 | Post & bank99: 432 Stellen live, bisher 80; neu 2, weggefallen 0, geändert 0, nicht im Filter 350 |
| verbund | ok | 2 | VERBUND: 40 Stellen live, bisher 40; neu 0, weggefallen 0, geändert 0 |
| orf | ok | 11 | ORF: 10 Stellen live, bisher 9; neu 0, weggefallen 0, geändert 0, nicht im Filter 1 |
| flughafen-wien | ok | 6 | Flughafen Wien (VIE): 24 Stellen live, bisher 24; neu 0, weggefallen 0, geändert 0 |
| omv | ok | 29 | OMV: 14 Stellen live, bisher 14; neu 0, weggefallen 0, geändert 0 |
| a1 | ok | 2 | A1 Telekom Austria: 50 Stellen live, bisher 50; neu 1, weggefallen 1, geändert 0 |
| lotterien | ok | 2 | Österr. Lotterien / Casinos Austria: 73 Stellen live, bisher 73; neu 0, weggefallen 0, geändert 0 |
| evn | ok | 1 | EVN: 30 Stellen live, bisher 30; neu 0, weggefallen 0, geändert 0 |
| oesd | ok | 1 | Österr. Staatsdruckerei (OeSD): 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| muenze | ok | 1 | Münze Österreich: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| sozialversicherung | ok | 7 | ÖGK: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt |
| ak-wien | ok | 4 | AK Wien: 7 Stellen live, bisher 6; neu 1, weggefallen 0, geändert 0 |
| at-banken | ok | 3 | Erste Group: 24 Stellen live, bisher 20; neu 0, weggefallen 0, geändert 0, nicht im Filter 4 |
| big4 | ok | 30 | Deloitte: 110 Stellen live, bisher 106; neu 4, weggefallen 0, geändert 0 |
| ai | ok | 1 | 30 passende Stellen |
| krypto | ok | 29 | 102 passende Stellen |
| fintech | ok | 3 | 132 passende Stellen |
| coinfinity | ok | 0 | Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| gehaelter | ok | 23 | Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok / Skalen-Gehälter: UN=36, UNIDO=9, EU=129, EZB=14, OSZE=7 / Details: 0 geprüft (Intl +0, AT +0) / Gesamt mit Gehalt: 1148/1857 |

## Details

### bund
```
Liste: 262 Stellen, #total	262
# bund: aktuell 262, bekannt 139, ausgeschlossen 122, neu 1, weggefallen 0
bund: 0 entfernt (→ history.json), ls=2026-12-22 für 139
bund: 1 hinzugefügt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 00505684ED691FD1B0F4B9C4E0F20000 | Sachbearbeiter*in in der Personalabteilung | f 06.01.2027 | pd 2026-12-22 | p 0
bund: 0 aktualisiert
```
### wien
```
Liste: 198 von 198 Stellen
# wien: aktuell 198, bekannt 52, ausgeschlossen 146, neu 0, weggefallen 0
wien: 0 entfernt (→ history.json), ls=2026-12-22 für 52
wien: 0 aktualisiert
```
### eu
```
Liste: 136 Stellen; #total	137 | #excluded	1 | # gemeldet 140, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/20/0
# eu: aktuell 136, bekannt 127, ausgeschlossen 8, neu 1, weggefallen 0
eu: 0 entfernt (→ history.json), ls=2026-12-22 für 127
eu: 1 hinzugefügt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + language-editor-montenegrin-language_en | Language Editor - Montenegrin Language | f 25.01.2027 | pd 2026-12-22 | p 0
eu: 0 aktualisiert
```
### ezb
```
ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### eib
```
eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eib: 23 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### eu-extra
```
ESMA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
Europol: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ESM: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0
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
eu-extra: 8 schon im EU-Portal, weggelassen: amla-915 = eu-aml-expert_en, eba-29 = eu-senior-policy-expert_en, srb-administrative-specialist = eu-administrative-specialist_en, acer-2026-13 = eu-human-resources-officer_en, acer-2026-11 = eu-team-leader-3_en, acer-2026-12 = eu-policy-officer-23_en, eulisa-240 = eu-security-officer-1_en, eulisa-238 = eu-security-officer_en
eu-extra: 17 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 2
```
### fma
```
FMA: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
manual:FMA: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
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
UN Wien: 17 Stellen live, bisher 16; neu 1, weggefallen 0, geändert 0
UNIDO: 10 Stellen live, bisher 9; neu 1, weggefallen 0, geändert 0
OPEC Fund: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0
OSZE: 9 Stellen live, bisher 9; neu 0, weggefallen 0, geändert 0
IAEA: 16 Stellen live, bisher 10; neu 6, weggefallen 0, geändert 0
CTBTO: 10 Stellen live, bisher 10; neu 0, weggefallen 0, geändert 0
ICMPD: 5 Stellen live, bisher 5; neu 0, weggefallen 0, geändert 0
OPEC Sekretariat: nicht abgerufen (Cloudflare-WAF (HTTP 403 auf Cloud-IPs)); 0 Einträge unverändert
EPO: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0
IIASA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
manual:Internationale Org.: 10 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Internationale Org.: 67 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### wiener-stadtwerke
```
Wiener Stadtwerke: 62 Stellen live, bisher 61; neu 1, weggefallen 0, geändert 0
manual:Wiener Stadtwerke: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wiener Stadtwerke: 61 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### brz
```
BRZ: 45 Stellen live, bisher 45; neu 1, weggefallen 1, geändert 0
manual:BRZ: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:BRZ: 44 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oebb
```
ÖBB: 340 Stellen live, bisher 334; neu 8, weggefallen 2, geändert 39
manual:ÖBB: 6 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ÖBB: 334 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + oebb-f6917c0d-09e8-4b66-a3c2-5b5d061ad8d9 | Zentrale:r Junior Servicemanager:in – Bereich Nachrichtentechnik | f – | pd – | p 0  
   + oebb-32152e1b-4041-4a88-a526-dfa4e4a479cb | Leiter:in Bahnhofs- & Liegenschaftsmanagement Niederösterreich-Ost & B | f – | pd – | p 0
```
### post
```
Post & bank99: 432 Stellen live, bisher 80; neu 2, weggefallen 0, geändert 0, nicht im Filter 350
manual:Österreichische Post: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Österreichische Post: 80 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### verbund
```
VERBUND: 40 Stellen live, bisher 40; neu 0, weggefallen 0, geändert 0
manual:VERBUND: 40 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### orf
```
ORF: 10 Stellen live, bisher 9; neu 0, weggefallen 0, geändert 0, nicht im Filter 1
manual:ORF: 9 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### flughafen-wien
```
Flughafen Wien (VIE): 24 Stellen live, bisher 24; neu 0, weggefallen 0, geändert 0
manual:Flughafen Wien: 24 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### omv
```
OMV: 14 Stellen live, bisher 14; neu 0, weggefallen 0, geändert 0
manual:OMV: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### a1
```
A1 Telekom Austria: 50 Stellen live, bisher 50; neu 1, weggefallen 1, geändert 0
manual:A1 Telekom Austria: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:A1 Telekom Austria: 49 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### lotterien
```
Österr. Lotterien / Casinos Austria: 73 Stellen live, bisher 73; neu 0, weggefallen 0, geändert 0
manual:Lotterien & Casinos: 73 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### evn
```
EVN: 30 Stellen live, bisher 30; neu 0, weggefallen 0, geändert 0
manual:EVN: 30 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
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
### sozialversicherung
```
ÖGK: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt
PVA: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt
AUVA: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt
BVAEB: 14 Stellen live, bisher 3; neu 10, weggefallen 0, geändert 0, nicht im Filter 1
SVS: 17 Stellen live, bisher 4; neu 8, weggefallen 0, geändert 0, nicht im Filter 5
ITSV: 11 Stellen live, bisher 10; neu 0, weggefallen 0, geändert 0, nicht im Filter 1
manual:Sozialversicherung: 18 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Sozialversicherung: 17 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### ak-wien
```
AK Wien: 7 Stellen live, bisher 6; neu 1, weggefallen 0, geändert 0
manual:AK Wien: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AK Wien: 6 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
```
### at-banken
```
Erste Group: 24 Stellen live, bisher 20; neu 0, weggefallen 0, geändert 0, nicht im Filter 4
RBI: 15 Stellen live, bisher 10; neu 1, weggefallen 0, geändert 0, nicht im Filter 4
manual:AT-Banken: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AT-Banken: 30 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### big4
```
Deloitte: 110 Stellen live, bisher 106; neu 4, weggefallen 0, geändert 0
EY: 38 Stellen live, bisher 34; neu 1, weggefallen 0, geändert 0, nicht im Filter 3
KPMG: 68 Stellen live, bisher 62; neu 2, weggefallen 0, geändert 0, nicht im Filter 4
PwC: 51 Stellen live, bisher 49; neu 2, weggefallen 0, geändert 0
manual:Big 4: 9 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Big 4: 251 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### ai
```
30 passende Stellen
# ai: aktuell 30, bekannt 26, ausgeschlossen 4, neu 0, weggefallen 0
ai: 0 entfernt (→ history.json), ls=2026-12-22 für 26
```
### krypto
```
102 passende Stellen
# krypto: aktuell 102, bekannt 90, ausgeschlossen 11, neu 1, weggefallen 0
krypto: 0 entfernt (→ history.json), ls=2026-12-22 für 90
krypto: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
krypto: 0 hinzugefügt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### fintech
```
132 passende Stellen
# fintech: aktuell 132, bekannt 120, ausgeschlossen 13, neu 1, weggefallen 2
fintech: 2 entfernt (→ history.json), ls=2026-12-22 für 118
fintech: 1 hinzugefügt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + https://stripe.com/jobs/search?gh_jid=8301256 | Chief Risk Officer, Stripe Technology Europe Limited | f – | pd 2026-11-13 | p 1
```
### coinfinity
```
Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
krypto-manual: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### gehaelter
```
Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok | Skalen-Gehälter: UN=36, UNIDO=9, EU=129, EZB=14, OSZE=7 | Details: 0 geprüft (Intl +0, AT +0) | Gesamt mit Gehalt: 1148/1857
```

## finalize
```
White-/Blue-Collar: White=1494 | Gemischt=69 | Blue=294
Ortsregel: gezeigt 911 von 1857 (Wien 829, Remote 8, Ort unklar 74), ausgeblendet 946
  ÖBB: 211 ausgeblendet, 9 unklar, 123 gezeigt von 334
  Big 4: 55 ausgeblendet, 14 unklar, 196 gezeigt von 251
  EU: 182 ausgeblendet, 0 unklar, 0 gezeigt von 182
  Bund: 66 ausgeblendet, 2 unklar, 74 gezeigt von 140
  FinTech & RegTech: 116 ausgeblendet, 0 unklar, 3 gezeigt von 119
  Krypto-Firmen: 41 ausgeblendet, 7 unklar, 52 gezeigt von 93
  Österreichische Post: 46 ausgeblendet, 0 unklar, 34 gezeigt von 80
  Lotterien & Casinos: 54 ausgeblendet, 0 unklar, 19 gezeigt von 73
  Internationale Org.: 3 ausgeblendet, 11 unklar, 64 gezeigt von 67
  Wiener Stadtwerke: 0 ausgeblendet, 4 unklar, 61 gezeigt von 61
  Wohnen & Immobilien: 19 ausgeblendet, 5 unklar, 39 gezeigt von 58
  A1 Telekom Austria: 23 ausgeblendet, 3 unklar, 26 gezeigt von 49
  VERBUND: 28 ausgeblendet, 0 unklar, 12 gezeigt von 40
  EVN: 30 ausgeblendet, 0 unklar, 0 gezeigt von 30
  Wien · Magistrat: 2 ausgeblendet, 0 unklar, 26 gezeigt von 28
  AI-Unternehmen: 26 ausgeblendet, 0 unklar, 0 gezeigt von 26
  ASFINAG: 8 ausgeblendet, 12 unklar, 16 gezeigt von 24
  Flughafen Wien: 24 ausgeblendet, 0 unklar, 0 gezeigt von 24
  Wien · Gesundheitsverbund: 0 ausgeblendet, 4 unklar, 22 gezeigt von 22
  Sozialversicherung: 6 ausgeblendet, 0 unklar, 11 gezeigt von 17
  Wien Holding: 1 ausgeblendet, 0 unklar, 13 gezeigt von 14
  OMV: 4 ausgeblendet, 0 unklar, 10 gezeigt von 14
  ORF: 0 ausgeblendet, 3 unklar, 9 gezeigt von 9
  OeNB: 1 ausgeblendet, 0 unklar, 6 gezeigt von 7
  Ort unklar: 59336 | Lehrausbildung als Einkäufer*in im Wiener Gesundheitsverbund | ungenaue oder unbekannte Ortsangabe: verschiedende Dienststellen des Wiener Gesundheitsver
  Ort unklar: 59465 | Lehrausbildung zur Verwaltungsassistenz im Gesundheitswesen | ungenaue oder unbekannte Ortsangabe: verschiedene Dienststellen des Wiener Gesundheitsverb
  Ort unklar: 59962 | Ferialpraktikum - Einblick in die Technik einer Klinik | ungenaue oder unbekannte Ortsangabe: Verschiedene Dienststellen des Wiener Gesundheitsverb
  Ort unklar: 60143 | Ferialpraktikum - Einblick in die Verwaltung im Gesundheitsw | ungenaue oder unbekannte Ortsangabe: Verschiedene Dienststellen des Wiener Gesundheitsverb
  Ort unklar: D53228BFE6EF1FD197D0C16A5871C11B | Stellenausschreibung im Justizwachdienst - Justizanstalten W | ungenaue Ortsangabe: Raum Wien, Niederösterreich und Burgenland
  Ort unklar: cr31 | Blockchain Intelligence Analyst, Transnational Crime Organiz | ungenaue oder unbekannte Ortsangabe: London, EMEA (auch USA)
  Ort unklar: cr32 | Threat Intelligence Analyst, Crypto (Transnational Crime Org | ungenaue oder unbekannte Ortsangabe: London, EMEA (auch USA)
  Ort unklar: cr33 | Senior / Staff Threat Intelligence Analyst, Hacks | ungenaue oder unbekannte Ortsangabe: London, EMEA (auch USA, Asien)
  Ort unklar: cr36 | Solutions Architect, Onchain Compliance - EMEA | ungenaue oder unbekannte Ortsangabe: EMEA
  Ort unklar: cr53 | Senior Business Analytics Manager - Compliance | ungenaue oder unbekannte Ortsangabe: EMEA, Malta
  Ort unklar: cr54 | Head of Compliance, EU & UK | ungenaue oder unbekannte Ortsangabe: EMEA
  Ort unklar: cr59 | Head of Intergovernmental & Regulatory Affairs - EU & UK | ungenaue oder unbekannte Ortsangabe: EMEA
  Ort unklar: 0050568463D31FD1BEBCA84D383E4000 | Referentin bzw. Referent für Protokoll & Betreuung von inter | Quelle nennt keinen Ort
  Ort unklar: osce-ict-assistant-deadline-extension-5215 | ICT Assistant (deadline extension) | Quelle nennt keinen Ort
  Ort unklar: osce-associate-programme-officer-roma-and-sinti-issues-s-5187 | Associate Programme Officer, Roma and Sinti Issues (S) | ungenaue oder unbekannte Ortsangabe: ODI - Office for Democratic Institutions and Human Ri
  Ort unklar: osce-head-of-field-office-s3-5214 | Head of Field Office (S3) | Quelle nennt keinen Ort
  Ort unklar: osce-environmental-affairs-adviser-s-5213 | Environmental Affairs Adviser (S) | Quelle nennt keinen Ort
  Ort unklar: osce-policy-and-co-ordination-officer-s-5212 | Policy and Co-ordination Officer (S) | Quelle nennt keinen Ort
  Ort unklar: osce-local-trainer-on-media-5211 | Local Trainer on Media | Quelle nennt keinen Ort
  Ort unklar: osce-deputy-head-office-of-strategic-co-ordination-s3-5210 | Deputy Head, Office of Strategic Co-ordination (S3) | Quelle nennt keinen Ort
  Ort unklar: osce-project-officer-p3-5209 | Project Officer (P3) | Quelle nennt keinen Ort
  Ort unklar: osce-national-human-resources-officer-np2-5208 | National Human Resources Officer (NP2) | Quelle nennt keinen Ort
  Ort unklar: epo-22665 | Digital Content and Outreach Coordinator | ungenaue oder unbekannte Ortsangabe: Office-wide, EPO
  Ort unklar: epo-22638 | Policy Advisor for EU Affairs | ungenaue oder unbekannte Ortsangabe: Office-wide, EPO
  Ort unklar: wwhb-1376788957 | Lehrlinge ab September 27 gesucht: Doppellehre Bürokauffrau* | ungenaue Ortsangabe: Raum Wien
  Ort unklar: wwhb-1376788557 | Lehrlinge für September 27 gesucht: Metalltechniker*in/Metal | ungenaue Ortsangabe: Raum Wien
  Ort unklar: wwhb-1376788857 | Lehrlinge ab September 27 gesucht: Elektrotechniker*in/Elekt | ungenaue Ortsangabe: Raum Wien
  Ort unklar: wwhb-1376788657 | Lehrling ab September 27 gesucht: Schädlingsbekämpfer*in (3  | ungenaue Ortsangabe: Raum Wien
  Ort unklar: rustler-senior-buchhalter-immobilienverwaltung-m-w-d | Senior Buchhalter Immobilienverwaltung (m/w/d) | ungenaue oder unbekannte Ortsangabe: österreichweit
  Ort unklar: wstw-28084 | Lehrberuf Angewandte Elektronik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: wstw-28105 | Lehrberuf Gleisbautechnik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: wstw-28108 | Lehrberuf Maschinenbautechnik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: wstw-28110 | Lehrberuf Nutzfahrzeugtechnik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: oebb-c4f77a6b-d23a-4769-a811-0b116b733299 | Senior Mitarbeiter:in Sicherheitsmanagement – Risiko- & Resi | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: oebb-fa87adf1-3122-4d1a-a7df-8cb1e61472d8 | Buslenker:in Schienenersatzverkehr österreichweit: Mobilität | ungenaue oder unbekannte Ortsangabe: 10 Standorte verfügbar
  Ort unklar: oebb-28f585d5-8528-400e-8e06-e07199acb27e | Praktikant:innen mit wirtschaftlichem und rechtlichem Schwer | ungenaue oder unbekannte Ortsangabe: 4 Standorte verfügbar
  Ort unklar: oebb-9bee5c53-801a-420e-b9ed-c0acfd84c93c | Praktikant:innen im Baubereich | ungenaue oder unbekannte Ortsangabe: 8 Standorte verfügbar
  Ort unklar: oebb-982615a6-392f-4322-976e-5da72f00f783 | Praktikant:innen mit technischem Schwerpunkt | ungenaue oder unbekannte Ortsangabe: 8 Standorte verfügbar
  Ort unklar: oebb-a8b5833a-caca-497e-8de7-cc9eea96cafc | Ausgebildete:r Lokführer:in mit Erfahrung | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: oebb-a86a6a18-9e25-4d1e-a054-c375eb61af1b | Servicetechniker:in betriebliche Telefonie | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: oebb-aebcd6ec-f7d6-4b1b-979c-9a528d68dd63 | Prüftechniker:in – BFZ für Eisenbahnsicherungstechnik- Betri | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: oebb-2b00aa85-99ac-4167-9bea-e3766ea6c337 | ÖBB Job Shop - Bewerbung vor Ort | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: asfinag-5927 | Projektingenieur:in | Quelle nennt keinen Ort
  Ort unklar: asfinag-5956 | Autobahnmeister:in Haag | Quelle nennt keinen Ort
  Ort unklar: asfinag-5961 | Saisonmitarbeiter:in Verkauf Mautprodukte Grenzstation Suben | Quelle nennt keinen Ort
  Ort unklar: asfinag-5960 | Saisonmitarbeiter:in Mauteinhebung Mautstelle Bosruck | Quelle nennt keinen Ort
  Ort unkl
```
