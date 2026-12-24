# Tageslauf 2026-12-24

- Quellen: 43, davon übersprungen: 7
- finalize: ok
- Dauer der Abrufe: 1764 s

## Übersprungene Quellen (Daten unverändert)

### rtr
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
RTR: Netzfehler bei https://www.rtr.at/rtr/was_wir_tun/Arbeiten_in_der_RTR/karriere_3/Karriere.de.html: HTTPSConnectionPool(host='www.rtr.at', port=443): Max retries exceeded with url: /rtr/was_wir_tun/Arbeiten_in_der_RTR/karriere_3/Karriere.de.html (Caused by NewConnectionError("HTTPSConnection(host='www.rtr.at', port=443): Failed to establish a new connection: [Errno 101] Network is unreachable"))
---
manual:RTR: 1 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### wohnen
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
Rustler Gruppe: Netzfehler bei https://rustler.eu/karriere/offene-stellen/: HTTPSConnectionPool(host='rustler.eu', port=443): Max retries exceeded with url: /karriere/offene-stellen/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='rustler.eu', port=443) at 0x7f103be694f0>, 'Connection to rustler.eu timed out. (connect timeout=15)'))
BWSG: Netzfehler bei https://www.bwsg.at/unternehmen/offene-stellen/: HTTPSConnectionPool(host='www.bwsg.at', port=443): Max retries exceeded with url: /unternehmen/offene-stellen/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='www.bwsg.at', port=443) at 0x7f103be6bb30>, 'Connection to www.bwsg.at timed out. (connect timeout=15)'))
---
GESIBA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
Wiener Wohnen Hausbetreuung: 12 Stellen live, bisher 12; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
WrWKS: 16 Stellen live, bisher 7; neu 1, weggefallen 0, geändert 0, nicht im Filter 8; Gesamtzahl geprüft
BIG: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt
SOZIALBAU: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
ÖSW: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
IMV Immobilien: 16 Stellen live, bisher 16; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
Heimat Österreich: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
CA Immo: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:Wohnen & Immobilien: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wohnen & Immobilien: 55 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
```
### wien-holding
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
Wien Holding: Netzfehler bei https://who-rexx.wienholding.at/de/: HTTPSConnectionPool(host='who-rexx.wienholding.at', port=443): Max retries exceeded with url: /de/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='who-rexx.wienholding.at', port=443) at 0x7f103b853980>, 'Connection to who-rexx.wienholding.at timed out. (connect timeout=15)'))
---
manual:Wien Holding: 16 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### asfinag
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
ASFINAG: Skriptfehler Error('Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://karriere.asfinag.at/go/Alle-Stellenangebote/5055101/?pageNumber=0&sortBy=date\nCall log:\n  - navigating to "https://karriere.asfinag.at/go/Alle-Stellenangebote/5055101/?pageNumber=0&sortBy=date", waiting until "domcontentloaded"\n')
---
manual:ASFINAG: 22 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### omv
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
OMV: Netzfehler bei https://careers.omv.com/search/?q=&locale=de_DE&optionsFacetsDD_country=AT: HTTPSConnectionPool(host='careers.omv.com', port=443): Max retries exceeded with url: /search/?q=&locale=de_DE&optionsFacetsDD_country=AT (Caused by ConnectTimeoutError(<HTTPSConnection(host='careers.omv.com', port=443) at 0x7f103b768d70>, 'Connection to careers.omv.com timed out. (connect timeout=15)'))
---
manual:OMV: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### at-banken
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
Erste Group: Netzfehler bei https://erstegroup-careers.com/erste-group-austria/search/?q=&locationsearch=Wien: HTTPSConnectionPool(host='erstegroup-careers.com', port=443): Max retries exceeded with url: /erste-group-austria/search/?q=&locationsearch=Wien (Caused by ConnectTimeoutError(<HTTPSConnection(host='erstegroup-careers.com', port=443) at 0x7f103a52bc50>, 'Connection to erstegroup-careers.com timed out. (connect timeout=15)'))
---
RBI: 16 Stellen live, bisher 11; neu 1, weggefallen 0, geändert 0, nicht im Filter 4; Gesamtzahl geprüft
Volksbank: 51 Stellen live, bisher 41; neu 2, weggefallen 0, geändert 0, nicht im Filter 8; Gesamtzahl geprüft
manual:AT-Banken: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AT-Banken: 74 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + volksbank-69600103 | Mitarbeiterin / Mitarbeiter Unternehmenskommunikation (w/m/d) | f – | pd 2026-12-23 | p 0  
   + volksbank-68939071 | Mitarbeiterin / Mitarbeiter (w/m/d) im Electronic Banking Support (Kun | f – | pd 2026-12-23 | p 0
```
### big4
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
EY: Netzfehler bei https://careers.ey.com/ey/search/?q=&optionsFacetsDD_country=AT: HTTPSConnectionPool(host='careers.ey.com', port=443): Max retries exceeded with url: /ey/search/?q=&optionsFacetsDD_country=AT (Caused by ConnectTimeoutError(<HTTPSConnection(host='careers.ey.com', port=443) at 0x7f103a211790>, 'Connection to careers.ey.com timed out. (connect timeout=15)'))
---
Deloitte: 108 Stellen live, bisher 104; neu 4, weggefallen 0, geändert 0; Gesamtzahl geprüft
KPMG: 72 Stellen live, bisher 66; neu 2, weggefallen 0, geändert 0, nicht im Filter 4; Gesamtzahl geprüft
PwC: 52 Stellen live, bisher 50; neu 3, weggefallen 1, geändert 0, 1 fehlen heute und bleiben bis zur Bestätigung morgen; Quelle nennt keine Gesamtzahl
manual:Big 4: 9 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Big 4: 254 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```

## Quellen

| Quelle | Status | Sekunden | Ergebnis |
|---|---|---:|---|
| bund | ok | 17 | Liste: 276 Stellen, #total	276 |
| wien | ok | 116 | Liste: 194 von 194 Stellen |
| eu | ok | 15 | (2. Versuch) Liste: 131 Stellen; #total	132 / #excluded	1 / # gemeldet 135, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/15 |
| ezb | ok | 13 | ecb: 13 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0 |
| eib | ok | 17 | eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json) |
| eu-extra | ok | 42 | ESMA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| fma | ok | 2 | FMA: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| oenb | ok | 1 | OeNB: 7 Stellen live, bisher 7; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| e-control | ok | 1 | E-Control: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| rtr | übersprungen | 166 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| statistik | ok | 1 | Statistik Austria: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| oebfa | ok | 1 | OeBFA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| schienen-control | ok | 1 | Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| int-org | ok | 20 | UN Wien: 21 Stellen live, bisher 16; neu 5, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| wohnen | übersprungen | 370 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| wiener-stadtwerke | ok | 2 | Wiener Stadtwerke: 58 Stellen live, bisher 61; neu 0, weggefallen 3, geändert 0, 2 fehlen heute und bleiben bis zur Bestätigung morgen; Quelle nennt keine Gesamtzahl |
| wien-holding | übersprungen | 166 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| brz | ok | 1 | BRZ: 45 Stellen live, bisher 41; neu 5, weggefallen 1, geändert 0; Gesamtzahl geprüft |
| oebb | ok | 19 | ÖBB: 345 Stellen live, bisher 338; neu 8, weggefallen 1, geändert 0; Gesamtzahl geprüft |
| asfinag | übersprungen | 141 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| post | ok | 7 | Post & bank99: 448 Stellen live, bisher 89; neu 3, weggefallen 0, geändert 0, nicht im Filter 356; Gesamtzahl geprüft |
| verbund | ok | 1 | VERBUND: 40 Stellen live, bisher 40; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| orf | ok | 10 | ORF: 9 Stellen live, bisher 9; neu 0, weggefallen 1, geändert 0, nicht im Filter 1; Gesamtzahl geprüft |
| flughafen-wien | ok | 8 | Flughafen Wien (VIE): 31 Stellen live, bisher 29; neu 2, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| omv | übersprungen | 166 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| a1 | ok | 1 | A1 Telekom Austria: 47 Stellen live, bisher 46; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| lotterien | ok | 2 | Österr. Lotterien / Casinos Austria: 73 Stellen live, bisher 73; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| evn | ok | 2 | EVN: 30 Stellen live, bisher 30; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| oesd | ok | 2 | Österr. Staatsdruckerei (OeSD): 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| muenze | ok | 1 | Münze Österreich: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| sozialversicherung | ok | 7 | ÖGK: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt |
| ak-wien | ok | 4 | AK Wien: 7 Stellen live, bisher 6; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| at-banken | übersprungen | 169 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| waff | ok | 2 | waff: 13 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0, nicht im Filter 9; Gesamtzahl geprüft |
| ams | ok | 27 | AMS: 21 Stellen live, bisher 18; neu 1, weggefallen 2, geändert 0, nicht im Filter 4; Gesamtzahl geprüft |
| lidl | ok | 5 | Lidl Wien: 408 Stellen live, bisher 43; neu 0, weggefallen 0, geändert 0, nicht im Filter 365; Gesamtzahl geprüft |
| wiener-staedtische | ok | 1 | Wiener Städtische: 25 Stellen live, bisher 24; neu 1, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| big4 | übersprungen | 186 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| ai | ok | 1 | 30 passende Stellen |
| krypto | ok | 19 | 102 passende Stellen |
| fintech | ok | 3 | 117 passende Stellen |
| coinfinity | ok | 0 | Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| gehaelter | ok | 24 | Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok / Skalen-Gehälter: UN=27, UNIDO=10, EU=125, EZB=13, OSZE=29 / Details: 8 geprüft (Intl +0, AT +7) / Gesamt mit Gehalt: 1201/2029 |

## Details

### bund
```
Liste: 276 Stellen, #total	276
# bund: aktuell 276, bekannt 150, ausgeschlossen 130, neu 4, weggefallen 8
bund: 8 entfernt (→ history.json), ls=2026-12-24 für 142
bund: 4 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
bund: 0 hinzugefügt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
bund: 0 aktualisiert
```
### wien
```
Liste: 194 von 194 Stellen
# wien: aktuell 194, bekannt 52, ausgeschlossen 142, neu 4, weggefallen 4
wien: 4 entfernt (→ history.json), ls=2026-12-24 für 48
wien: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
wien: 2 hinzugefügt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 60675 | Verwaltungspraktikum im Baumschutz | f 06.01.2027 | pd 2026-12-23 | p 0  
   + 60676 | Verwaltungspraktikum in einer Gartenregion | f 06.01.2027 | pd 2026-12-23 | p 0
wien: 0 aktualisiert
```
### eu
```
(2. Versuch) Liste: 131 Stellen; #total	132 | #excluded	1 | # gemeldet 135, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/15
# eu: aktuell 131, bekannt 125, ausgeschlossen 8, neu 1, weggefallen 3
eu: 3 entfernt (→ history.json), ls=2026-12-24 für 122
eu: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eu: 0 hinzugefügt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
eu: 0 aktualisiert
1. Versuch: tool.py prune eu /tmp/lauf-fvl50g4o/cur_eu.tsv: Abbruch: Liste für eu hat 111 Schlüssel, die Quelle meldet 131 – Liste unvollständig, nichts gelöscht
```
### ezb
```
ecb: 13 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### eib
```
eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eib: 25 ersetzt, davon neu 3 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + eib-112025 | Associate Credit Analyst | f 21.01.2027 | pd 2026-12-23 | p 0  
   + eib-112023 | Environmental and Social Complaints Officer | f 22.01.2027 | pd 2026-12-23 | p 1  
   + eib-112027 | Senior/Principal Operational Assistant | f 11.01.2027 | pd 2026-12-23 | p 0
```
### eu-extra
```
ESMA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
Europol: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
ESM: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
EPPO: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
FRA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
AMLA: 1 Stellen live, bisher 2; neu 0, weggefallen 1, geändert 0; Gesamtzahl geprüft
EBA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
EIOPA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
SRB: 1 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0, bisher über das EU-Portal geführt 1; Quelle nennt keine Gesamtzahl
ACER: 5 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0, bisher über das EU-Portal geführt 2; Gesamtzahl geprüft
ENISA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
eu-LISA: 5 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0, bisher über das EU-Portal geführt 2; Quelle nennt keine Gesamtzahl
eu-extra: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eu-extra: 5 schon im EU-Portal, weggelassen: srb-administrative-specialist = eu-administrative-specialist_en, acer-2026-13 = eu-human-resources-officer_en, acer-2026-12 = eu-policy-officer-23_en, eulisa-240 = eu-security-officer-1_en, eulisa-238 = eu-security-officer_en
eu-extra: 19 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 2
```
### fma
```
FMA: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
manual:FMA: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oenb
```
OeNB: 7 Stellen live, bisher 7; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:OeNB: 7 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### e-control
```
E-Control: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
manual:E-Control: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:E-Control: 2 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### statistik
```
Statistik Austria: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:Statistik Austria: 4 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oebfa
```
OeBFA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
keine offenen Stellen
```
### schienen-control
```
Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
manual:Schienen-Control: 1 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### int-org
```
UN Wien: 21 Stellen live, bisher 16; neu 5, weggefallen 0, geändert 0; Gesamtzahl geprüft
UNIDO: 11 Stellen live, bisher 10; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
OPEC Fund: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
OSZE: 52 Stellen live, bisher 49; neu 3, weggefallen 0, geändert 0; Gesamtzahl geprüft
IAEA: 13 Stellen live, bisher 9; neu 5, weggefallen 1, geändert 0, 1 fehlen heute und bleiben bis zur Bestätigung morgen; Quelle nennt keine Gesamtzahl
CTBTO: nicht abgerufen (robots.txt sperrt den Abruf, Quelle am 22.12.2026 entfernt); 0 Einträge entfernt
ICMPD: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
OPEC Sekretariat: nicht abgerufen (Cloudflare-WAF (HTTP 403 auf Cloud-IPs)); 0 Einträge unverändert
EPO: nicht abgerufen (robots.txt sperrt den Abruf, Quelle am 22.12.2026 entfernt); 0 Einträge entfernt
IIASA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:Internationale Org.: 11 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Internationale Org.: 99 ersetzt, davon neu 4 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + un-290965 | French Interpreters | Recruitment for Global Language Register for Whe | f 06.01.2027 | pd 2026-12-23 | p 0  
   + un-290418 | Crime Prevention and Criminal Justice Officer (Anti-Corruption), P4 | f 22.01.2027 | pd 2026-12-23 | p 2  
   + un-290967 | English Interpreters | Recruitment for Global Language Register for Wh | f 06.01.2027 | pd 2026-12-23 | p 0  
   + un-290473 | Space4Youth Consultant | f 08.01.2027 | pd 2026-12-23 | p 0
```
### wiener-stadtwerke
```
Wiener Stadtwerke: 58 Stellen live, bisher 61; neu 0, weggefallen 3, geändert 0, 2 fehlen heute und bleiben bis zur Bestätigung morgen; Quelle nennt keine Gesamtzahl
manual:Wiener Stadtwerke: 60 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### brz
```
BRZ: 45 Stellen live, bisher 41; neu 5, weggefallen 1, geändert 0; Gesamtzahl geprüft
manual:BRZ: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:BRZ: 44 ersetzt, davon neu 4 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + brz-3356 | Senior Software Tester:in (w/m/d) AI & Quality Assurance | f – | pd 2026-12-23 | p 1  
   + brz-3410 | System Manager (w/m/d) CI/CD | f – | pd 2026-12-23 | p 0  
   + brz-3408 | Operations Manager (w/m/d) Trust Center | f – | pd 2026-12-23 | p 0  
   + brz-3409 | Application Manager (w/m/d) für den Betrieb von KI- und LLM-Services | f – | pd 2026-12-23 | p 0
```
### oebb
```
ÖBB: 345 Stellen live, bisher 338; neu 8, weggefallen 1, geändert 0; Gesamtzahl geprüft
manual:ÖBB: 7 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ÖBB: 338 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
   + oebb-d2012628-8e0d-48b3-bc35-1f737419c2bc | Fahrzeugvorbereiter:in Quereinstieg, Selzthal | f – | pd – | p 0
```
### post
```
Post & bank99: 448 Stellen live, bisher 89; neu 3, weggefallen 0, geändert 0, nicht im Filter 356; Gesamtzahl geprüft
manual:Österreichische Post: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Österreichische Post: 90 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + post-1455879933 | Teilzeit Mitarbeiter*in (w/m/d) Filialverstärker Gleisdorf befristet b | f – | pd – | p 0
```
### verbund
```
VERBUND: 40 Stellen live, bisher 40; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:VERBUND: 40 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### orf
```
ORF: 9 Stellen live, bisher 9; neu 0, weggefallen 1, geändert 0, nicht im Filter 1; Gesamtzahl geprüft
manual:ORF: 8 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### flughafen-wien
```
Flughafen Wien (VIE): 31 Stellen live, bisher 29; neu 2, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:Flughafen Wien: 31 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + vie-8a90835e7fb5796101806fee1796295a | Reinigungskraft (w/m/d) Gebäudereinigung mit Entwicklungsmöglichkeit | f – | pd – | p 0  
   + vie-8a90835ea23c064401a29c961f714e69 | UI/UX Designer (w/m/d) | f – | pd – | p 0
```
### a1
```
A1 Telekom Austria: 47 Stellen live, bisher 46; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:A1 Telekom Austria: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:A1 Telekom Austria: 46 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### lotterien
```
Österr. Lotterien / Casinos Austria: 73 Stellen live, bisher 73; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
manual:Lotterien & Casinos: 73 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### evn
```
EVN: 30 Stellen live, bisher 30; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
manual:EVN: 30 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oesd
```
Österr. Staatsdruckerei (OeSD): 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
keine offenen Stellen
```
### muenze
```
Münze Österreich: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
keine offenen Stellen
```
### sozialversicherung
```
ÖGK: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt
PVA: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt
AUVA: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt
BVAEB: 14 Stellen live, bisher 3; neu 10, weggefallen 0, geändert 0, nicht im Filter 1; Gesamtzahl geprüft
SVS: 17 Stellen live, bisher 4; neu 8, weggefallen 0, geändert 0, nicht im Filter 5; Gesamtzahl geprüft
ITSV: 12 Stellen live, bisher 11; neu 0, weggefallen 0, geändert 0, nicht im Filter 1; Gesamtzahl geprüft
manual:Sozialversicherung: 18 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Sozialversicherung: 18 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### ak-wien
```
AK Wien: 7 Stellen live, bisher 6; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:AK Wien: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AK Wien: 6 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
```
### waff
```
waff: 13 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0, nicht im Filter 9; Gesamtzahl geprüft
manual:waff: 4 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### ams
```
AMS: 21 Stellen live, bisher 18; neu 1, weggefallen 2, geändert 0, nicht im Filter 4; Gesamtzahl geprüft
manual:AMS: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AMS: 16 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### lidl
```
Lidl Wien: 408 Stellen live, bisher 43; neu 0, weggefallen 0, geändert 0, nicht im Filter 365; Gesamtzahl geprüft
manual:Lidl: 43 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### wiener-staedtische
```
Wiener Städtische: 25 Stellen live, bisher 24; neu 1, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
manual:Wiener Städtische: 25 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + wstaedt-mitarbeiter-in-der-verrechnung-krankenversicherung-wmd-1 | Mitarbeiter in der Verrechnung Krankenversicherung (w|m|d) | f – | pd – | p 0
```
### ai
```
30 passende Stellen
# ai: aktuell 30, bekannt 26, ausgeschlossen 4, neu 1, weggefallen 1
ai: 1 entfernt (→ history.json), ls=2026-12-24 für 25
ai: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
ai: 0 hinzugefügt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### krypto
```
102 passende Stellen
# krypto: aktuell 102, bekannt 94, ausgeschlossen 12, neu 0, weggefallen 4
krypto: 3 entfernt (→ history.json), 1 fehlen heute und bleiben bis zur Bestätigung morgen, ls=2026-12-24 für 90
```
### fintech
```
117 passende Stellen
# fintech: aktuell 117, bekannt 117, ausgeschlossen 13, neu 0, weggefallen 13
fintech: 2 entfernt (→ history.json), 11 fehlen heute und bleiben bis zur Bestätigung morgen, ls=2026-12-24 für 104
```
### coinfinity
```
Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
krypto-manual: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### gehaelter
```
Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok | Skalen-Gehälter: UN=27, UNIDO=10, EU=125, EZB=13, OSZE=29 | Details: 8 geprüft (Intl +0, AT +7) | Gesamt mit Gehalt: 1201/2029
```

## finalize
```
Frist abgelaufen, entfernt: 2 ['iaea-1380536', 'wstw-28518']
White-/Blue-Collar: White=1655 | Gemischt=74 | Blue=298
Ortsregel: gezeigt 967 von 2027 (Wien 907, Remote 8, Ort unklar 52), ausgeblendet 1060
  ÖBB: 215 ausgeblendet, 10 unklar, 123 gezeigt von 338
  Big 4: 55 ausgeblendet, 14 unklar, 199 gezeigt von 254
  EU: 179 ausgeblendet, 0 unklar, 0 gezeigt von 179
  Bund: 67 ausgeblendet, 4 unklar, 75 gezeigt von 142
  FinTech & RegTech: 112 ausgeblendet, 0 unklar, 3 gezeigt von 115
  Internationale Org.: 33 ausgeblendet, 1 unklar, 65 gezeigt von 98
  Krypto-Firmen: 41 ausgeblendet, 7 unklar, 53 gezeigt von 94
  Österreichische Post: 52 ausgeblendet, 0 unklar, 38 gezeigt von 90
  AT-Banken: 36 ausgeblendet, 0 unklar, 38 gezeigt von 74
  Lotterien & Casinos: 54 ausgeblendet, 0 unklar, 19 gezeigt von 73
  Wiener Stadtwerke: 0 ausgeblendet, 4 unklar, 59 gezeigt von 59
  Wohnen & Immobilien: 16 ausgeblendet, 5 unklar, 39 gezeigt von 55
  A1 Telekom Austria: 23 ausgeblendet, 3 unklar, 23 gezeigt von 46
  VERBUND: 28 ausgeblendet, 0 unklar, 12 gezeigt von 40
  Flughafen Wien: 31 ausgeblendet, 0 unklar, 0 gezeigt von 31
  EVN: 30 ausgeblendet, 0 unklar, 0 gezeigt von 30
  Wien · Magistrat: 2 ausgeblendet, 0 unklar, 25 gezeigt von 27
  AI-Unternehmen: 25 ausgeblendet, 0 unklar, 0 gezeigt von 25
  Wiener Städtische: 18 ausgeblendet, 0 unklar, 7 gezeigt von 25
  ASFINAG: 18 ausgeblendet, 0 unklar, 4 gezeigt von 22
  Wien · Gesundheitsverbund: 0 ausgeblendet, 4 unklar, 21 gezeigt von 21
  Sozialversicherung: 6 ausgeblendet, 0 unklar, 12 gezeigt von 18
  Wien Holding: 1 ausgeblendet, 0 unklar, 15 gezeigt von 16
  AMS: 13 ausgeblendet, 0 unklar, 3 gezeigt von 16
  OMV: 4 ausgeblendet, 0 unklar, 10 gezeigt von 14
  OeNB: 1 ausgeblendet, 0 unklar, 6 gezeigt von 7
  Ort unklar: 59336 | Lehrausbildung als Einkäufer*in im Wiener Gesundheitsverbund | ungenaue oder unbekannte Ortsangabe: verschiedende Dienststellen des Wiener Gesundheitsver
  Ort unklar: 59465 | Lehrausbildung zur Verwaltungsassistenz im Gesundheitswesen | ungenaue oder unbekannte Ortsangabe: verschiedene Dienststellen des Wiener Gesundheitsverb
  Ort unklar: 59962 | Ferialpraktikum - Einblick in die Technik einer Klinik | ungenaue oder unbekannte Ortsangabe: Verschiedene Dienststellen des Wiener Gesundheitsverb
  Ort unklar: 60143 | Ferialpraktikum - Einblick in die Verwaltung im Gesundheitsw | ungenaue oder unbekannte Ortsangabe: Verschiedene Dienststellen des Wiener Gesundheitsverb
  Ort unklar: D53228BFE6EF1FD197D0C16A5871C11B | Stellenausschreibung im Justizwachdienst - Justizanstalten W | ungenaue Ortsangabe: Raum Wien, Niederösterreich und Burgenland
  Ort unklar: cr29 | Blockchain Intelligence Analyst, Transnational Crime Organiz | ungenaue oder unbekannte Ortsangabe: London, EMEA (auch USA)
  Ort unklar: cr30 | Threat Intelligence Analyst, Crypto (Transnational Crime Org | ungenaue oder unbekannte Ortsangabe: London, EMEA (auch USA)
  Ort unklar: cr31 | Senior / Staff Threat Intelligence Analyst, Hacks | ungenaue oder unbekannte Ortsangabe: London, EMEA (auch USA, Asien)
  Ort unklar: cr34 | Solutions Architect, Onchain Compliance - EMEA | ungenaue oder unbekannte Ortsangabe: EMEA
  Ort unklar: cr50 | Senior Business Analytics Manager - Compliance | ungenaue oder unbekannte Ortsangabe: EMEA, Malta
  Ort unklar: cr51 | Head of Compliance, EU & UK | ungenaue oder unbekannte Ortsangabe: EMEA
  Ort unklar: cr56 | Head of Intergovernmental & Regulatory Affairs - EU & UK | ungenaue oder unbekannte Ortsangabe: EMEA
  Ort unklar: 0050568463D31FD1BEBCA84D383E4000 | Referentin bzw. Referent für Protokoll & Betreuung von inter | Quelle nennt keinen Ort
  Ort unklar: 00505684E5641FD1BFBECEAB47304000 | BHÖ; Verwaltungspraktikum | ungenaue oder unbekannte Ortsangabe: Regierungsgebäude
  Ort unklar: 00505684ED691FD1BFA5CD342BD60000 | Sachbearbeiter:in Vollzugsstelle - Forensisch-therapeutische | ungenaue oder unbekannte Ortsangabe: Göllersdorf
  Ort unklar: osce-associate-programme-officer-roma-and-sinti-issues-s-5187 | Associate Programme Officer, Roma and Sinti Issues (S) | ungenaue oder unbekannte Ortsangabe: ODI - Office for Democratic Institutions and Human Ri
  Ort unklar: wwhb-1376788657 | Lehrling ab September 27 gesucht: Schädlingsbekämpfer*in (3  | ungenaue Ortsangabe: Raum Wien
  Ort unklar: wwhb-1376788557 | Lehrlinge für September 27 gesucht: Metalltechniker*in/Metal | ungenaue Ortsangabe: Raum Wien
  Ort unklar: wwhb-1376788857 | Lehrlinge ab September 27 gesucht: Elektrotechniker*in/Elekt | ungenaue Ortsangabe: Raum Wien
  Ort unklar: wwhb-1376788957 | Lehrlinge ab September 27 gesucht: Doppellehre Bürokauffrau* | ungenaue Ortsangabe: Raum Wien
  Ort unklar: rustler-senior-buchhalter-immobilienverwaltung-m-w-d | Senior Buchhalter Immobilienverwaltung (m/w/d) | ungenaue oder unbekannte Ortsangabe: österreichweit
  Ort unklar: wstw-28105 | Lehrberuf Gleisbautechnik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: wstw-28108 | Lehrberuf Maschinenbautechnik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: wstw-28110 | Lehrberuf Nutzfahrzeugtechnik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: wstw-28084 | Lehrberuf Angewandte Elektronik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: oebb-bad9e84c-3633-4f97-b306-dd90b3936bc7 | Initiativbewerbung | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: oebb-c4f77a6b-d23a-4769-a811-0b116b733299 | Senior Mitarbeiter:in Sicherheitsmanagement – Risiko- & Resi | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: oebb-fa87adf1-3122-4d1a-a7df-8cb1e61472d8 | Buslenker:in Schienenersatzverkehr österreichweit: Mobilität | ungenaue oder unbekannte Ortsangabe: 10 Standorte verfügbar
  Ort unklar: oebb-28f585d5-8528-400e-8e06-e07199acb27e | Praktikant:innen mit wirtschaftlichem und rechtlichem Schwer | ungenaue oder unbekannte Ortsangabe: 4 Standorte verfügbar
  Ort unklar: oebb-9bee5c53-801a-420e-b9ed-c0acfd84c93c | Praktikant:innen im Baubereich | ungenaue oder unbekannte Ortsangabe: 8 Standorte verfügbar
  Ort unklar: oebb-982615a6-392f-4322-976e-5da72f00f783 | Praktikant:innen mit technischem Schwerpunkt | ungenaue oder unbekannte Ortsangabe: 8 Standorte verfügbar
  Ort unklar: oebb-a8b5833a-caca-497e-8de7-cc9eea96cafc | Ausgebildete:r Lokführer:in mit Erfahrung | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: oebb-a86a6a18-9e25-4d1e-a054-c375eb61af1b | Servicetechniker:in betriebliche Telefonie | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: oebb-aebcd6ec-f7d6-4b1b-979c-9a528d68dd63 | Prüftechniker:in – BFZ für Eisenbahnsicherungstechnik- Betri | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: oebb-2b00aa85-99ac-4167-9bea-e3766ea6c337 | ÖBB Job Shop - Bewerbung vor Ort | ungenaue oder unbekannte Ortsangabe: Österreich, Österreich, Österreich
  Ort unklar: a1-9716 | Produktmanager:in Cloud Communication (w/m/d) | ungenaue oder unbekannte Ortsangabe: Österreich
  Ort unklar: a1-9646 | Produktmanager Conversational AI (w/m/d) | ungenaue oder unbekannte Ortsangabe: Österreich
  Ort unklar: a1-9349 | UC-Expert Mitel OpenScape Enterprise österreichweit (w/m/d) | ungenaue oder unbekannte Ortsangabe: Österreich
  Ort unklar: deloitte-744000162540539 | (Senior) Consultant (all genders) SAP Analytics & Reporting | ungenaue oder unbekannte Ortsangabe: An allen Standorten
  Ort unklar: deloitte-744000162539410 | (Senior) Manager (all genders) SAP Analytics & Reporting | ungenaue oder unbekannte Ortsangabe: An allen Standorten
  Ort unklar: deloitte-744000162538430 | (Senior) Manager (all genders) SAP Logistics | ungenaue oder unbekannte Ortsangabe: An allen Standorten
  Ort unklar: deloitte-744000162538787 | (Senior) Consultant (all genders) SAP Logistics | ungena
```
