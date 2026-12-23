# Tageslauf 2026-12-23

- Quellen: 43, davon übersprungen: 2
- finalize: ok
- Dauer der Abrufe: 1191 s

## Übersprungene Quellen (Daten unverändert)

### wien
```
Wien-Liste unvollständig: {'done': True, 'n': 189, 'total': '199', 'log': ['20: kein Zuwachs nach Klick 1', '20: kein Zuwachs nach Klick 2', '20: kein Zuwachs nach Klick 3', 'ende 21']}
2. Versuch: Wien-Liste unvollständig: {'done': True, 'n': 189, 'total': '199', 'log': ['20: kein Zuwachs nach Klick 1', '20: kein Zuwachs nach Klick 2', '20: kein Zuwachs nach Klick 3', 'ende 21']}
```
### wohnen
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
Rustler Gruppe: Netzfehler bei https://rustler.eu/karriere/offene-stellen/: HTTPSConnectionPool(host='rustler.eu', port=443): Max retries exceeded with url: /karriere/offene-stellen/ (Caused by ConnectTimeoutError(<HTTPSConnection(host='rustler.eu', port=443) at 0x7fc7d945a7e0>, 'Connection to rustler.eu timed out. (connect timeout=15)'))
---
GESIBA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
Wiener Wohnen Hausbetreuung: 12 Stellen live, bisher 11; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
WrWKS: 16 Stellen live, bisher 7; neu 2, weggefallen 1, geändert 0, nicht im Filter 8; Gesamtzahl geprüft
BIG: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt
SOZIALBAU: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
ÖSW: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
IMV Immobilien: 16 Stellen live, bisher 16; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
BWSG: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
Heimat Österreich: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
CA Immo: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:Wohnen & Immobilien: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wohnen & Immobilien: 55 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
   + wwhb-1380926357 | Abteilungsleitung Objekttechnik | f – | pd – | p 0  
   + wrwks-architekturplanerin-hochbau | Architekturplaner*in Hochbau | f – | pd 2026-12-23 | p 0
```

## Quellen

| Quelle | Status | Sekunden | Ergebnis |
|---|---|---:|---|
| bund | ok | 17 | Liste: 283 Stellen, #total	283 |
| wien | übersprungen | 714 | Wien-Liste unvollständig: {'done': True, 'n': 189, 'total': '199', 'log': ['20: kein Zuwachs nach Klick 1', '20: kein Zuwachs nach Klick 2', '20: kein Zuwachs nach Klick 3', 'ende 21']} |
| eu | ok | 11 | Liste: 133 Stellen; #total	134 / #excluded	1 / # gemeldet 137, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/17 |
| ezb | ok | 12 | ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0 |
| eib | ok | 17 | eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json) |
| eu-extra | ok | 38 | ESMA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| fma | ok | 2 | FMA: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| oenb | ok | 1 | OeNB: 7 Stellen live, bisher 7; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| e-control | ok | 1 | E-Control: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| rtr | ok | 1 | RTR: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| statistik | ok | 1 | Statistik Austria: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| oebfa | ok | 1 | OeBFA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| schienen-control | ok | 1 | Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| int-org | ok | 18 | UN Wien: 17 Stellen live, bisher 16; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| wohnen | übersprungen | 209 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| wiener-stadtwerke | ok | 2 | Wiener Stadtwerke: 60 Stellen live, bisher 61; neu 0, weggefallen 1, geändert 1, 1 fehlen heute und bleiben bis zur Bestätigung morgen; Quelle nennt keine Gesamtzahl |
| wien-holding | ok | 1 | Wien Holding: 16 Stellen live, bisher 14; neu 2, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| brz | ok | 1 | BRZ: 42 Stellen live, bisher 41; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| oebb | ok | 16 | ÖBB: 345 Stellen live, bisher 340; neu 11, weggefallen 6, geändert 0; Gesamtzahl geprüft |
| asfinag | ok | 8 | ASFINAG: 23 Stellen live, bisher 24; neu 1, weggefallen 2, geändert 0; Gesamtzahl geprüft |
| post | ok | 5 | Post & bank99: 446 Stellen live, bisher 82; neu 10, weggefallen 1, geändert 0, nicht im Filter 355; Gesamtzahl geprüft |
| verbund | ok | 2 | VERBUND: 40 Stellen live, bisher 40; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| orf | ok | 9 | ORF: 10 Stellen live, bisher 9; neu 0, weggefallen 0, geändert 0, nicht im Filter 1; Gesamtzahl geprüft |
| flughafen-wien | ok | 5 | Flughafen Wien (VIE): 29 Stellen live, bisher 25; neu 4, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| omv | ok | 5 | OMV: 14 Stellen live, bisher 14; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| a1 | ok | 1 | A1 Telekom Austria: 47 Stellen live, bisher 48; neu 1, weggefallen 2, geändert 0; Gesamtzahl geprüft |
| lotterien | ok | 2 | Österr. Lotterien / Casinos Austria: 73 Stellen live, bisher 73; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| evn | ok | 1 | EVN: 30 Stellen live, bisher 30; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| oesd | ok | 1 | Österr. Staatsdruckerei (OeSD): 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| muenze | ok | 1 | Münze Österreich: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| sozialversicherung | ok | 6 | ÖGK: nicht abgerufen (Portal sperrt Abrufe aus GitHub Actions (HTTP 403 seit 17.12.2026)); 0 Einträge entfernt |
| ak-wien | ok | 3 | AK Wien: 7 Stellen live, bisher 6; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft |
| at-banken | ok | 4 | Erste Group: 24 Stellen live, bisher 21; neu 0, weggefallen 1, geändert 0, nicht im Filter 4; Gesamtzahl geprüft |
| waff | ok | 1 | waff: 13 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0, nicht im Filter 9; Gesamtzahl geprüft |
| ams | ok | 23 | AMS: 24 Stellen live, bisher 17; neu 3, weggefallen 0, geändert 0, nicht im Filter 4; Gesamtzahl geprüft |
| lidl | ok | 5 | Lidl Wien: 412 Stellen live, bisher 43; neu 0, weggefallen 0, geändert 0, nicht im Filter 369; Gesamtzahl geprüft |
| wiener-staedtische | ok | 1 | Wiener Städtische: 24 Stellen live, bisher 22; neu 2, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| big4 | ok | 19 | Deloitte: 108 Stellen live, bisher 105; neu 5, weggefallen 2, geändert 0; Gesamtzahl geprüft |
| ai | ok | 1 | 29 passende Stellen |
| krypto | ok | 2 | 103 passende Stellen |
| fintech | ok | 2 | 128 passende Stellen |
| coinfinity | ok | 0 | Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl |
| gehaelter | ok | 21 | Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok / Skalen-Gehälter: UN=25, UNIDO=10, EU=128, EZB=14, OSZE=29 / Details: 16 geprüft (Intl +0, AT +14) / Gesamt mit Gehalt: 1205/20 |

## Details

### bund
```
Liste: 283 Stellen, #total	283
# bund: aktuell 283, bekannt 141, ausgeschlossen 123, neu 19, weggefallen 0
bund: 0 entfernt (→ history.json), ls=2026-12-23 für 141
bund: 10 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
bund: 9 hinzugefügt, davon neu 9 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 00505684E5641FD1BFBB5A4EFAA8C000 | Ausschreibung des Arbeitsplatzes der:des Leiterin:Leiters der Einbring | f 24.01.2027 | pd 2026-12-23 | p 0  
   + 00505684E5641FD1BFBC1E6A43874000 | Ausschreibung des Arbeitsplatzes der:des Stellvertreterin:Stellvertret | f 24.01.2027 | pd 2026-12-23 | p 0  
   + 00505684E5641FD1BFBDB1FF3CBCA000 | Sachbearbeiter:in Vollzugsstelle - Justizanstalt Eisenstadt | f 13.01.2027 | pd 2026-12-23 | p 0  
   + 00505684E5641FD1BFD2789D6E31E000 | Verwaltungspraktikum bei der Sicherheits- und Verwaltungspolizeilichen | f 07.01.2027 | pd 2026-12-23 | p 0  
   + 00505684E5641FD1BFD2F1D3D9CCC000 | Facharbeiter:in im erlernten Lehrberuf - Bereich Hausverwaltung bei de | f 22.01.2027 | pd 2026-12-23 | p 0  
   + 00505684E5641FD1BFD623068159C000 | Lehrling für den Lehrberuf Verwaltungsassistent*in | f 04.02.2027 | pd 2026-12-23 | p 0  
   + 00505684ED691FD1BBDC7ACF786CC000 | IT-Leitbediener:in beim Landesgericht für Strafsachen Wien | f 06.01.2027 | pd 2026-12-23 | p 0  
   + 00505684ED691FD1BFA5CD342BD60000 | Sachbearbeiter:in Vollzugsstelle - Forensisch-therapeutisches Zentrum  | f 13.01.2027 | pd 2026-12-23 | p 0  
   + 00505684ED691FD1BFD4C39446758000 | System Engineer Regular (RIVIT 4) im Bereich technische Infrastruktur  | f 15.01.2027 | pd 2026-12-23 | p 0
bund: 0 aktualisiert
```
### eu
```
Liste: 133 Stellen; #total	134 | #excluded	1 | # gemeldet 137, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/17
# eu: aktuell 133, bekannt 130, ausgeschlossen 8, neu 4, weggefallen 9
eu: 9 entfernt (→ history.json), ls=2026-12-23 für 121
eu: 4 hinzugefügt, davon neu 4 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + administrative-agent-helpdesk-rights-salaries_en | Administrative Agent - Helpdesk Rights & Salaries | f 12.01.2027 | pd 2026-12-23 | p 0  
   + communication-assistant_en | Communication Assistant | f 22.01.2027 | pd 2026-12-23 | p 0  
   + head-unit_en | Head of Unit - Head of Data and AI Unit | f 14.01.2027 | pd 2026-12-23 | p 2  
   + internal-control-coordinator_en | Internal Control Coordinator | f 14.01.2027 | pd 2026-12-23 | p 1
eu: 0 aktualisiert
```
### ezb
```
ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### eib
```
eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eib: 22 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### eu-extra
```
ESMA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
Europol: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
ESM: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
EPPO: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
FRA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
AMLA: 2 Stellen live, bisher 1; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
EBA: 3 Stellen live, bisher 1; neu 1, weggefallen 0, geändert 0, bisher über das EU-Portal geführt 1; Quelle nennt keine Gesamtzahl
EIOPA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
SRB: 1 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0, bisher über das EU-Portal geführt 1; Quelle nennt keine Gesamtzahl
ACER: 5 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0, bisher über das EU-Portal geführt 2; Gesamtzahl geprüft
ENISA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
eu-LISA: 5 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0, bisher über das EU-Portal geführt 2; Quelle nennt keine Gesamtzahl
eu-extra: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eu-extra: 6 schon im EU-Portal, weggelassen: eba-29 = eu-senior-policy-expert_en, srb-administrative-specialist = eu-administrative-specialist_en, acer-2026-13 = eu-human-resources-officer_en, acer-2026-12 = eu-policy-officer-23_en, eulisa-240 = eu-security-officer-1_en, eulisa-238 = eu-security-officer_en
eu-extra: 20 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 2
   + amla-912 | Head of Data and AI Unit | f 14.01.2027 | pd – | p 0  
   + eba-30 | Communications Assistant | f 22.01.2027 | pd – | p 0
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
### rtr
```
RTR: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
manual:RTR: 1 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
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
UN Wien: 17 Stellen live, bisher 16; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
UNIDO: 11 Stellen live, bisher 10; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
OPEC Fund: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
OSZE: 52 Stellen live, bisher 49; neu 3, weggefallen 0, geändert 0; Gesamtzahl geprüft
IAEA: 15 Stellen live, bisher 9; neu 6, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
CTBTO: nicht abgerufen (robots.txt sperrt den Abruf, Quelle am 22.12.2026 entfernt); 0 Einträge entfernt
ICMPD: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
OPEC Sekretariat: nicht abgerufen (Cloudflare-WAF (HTTP 403 auf Cloud-IPs)); 0 Einträge unverändert
EPO: nicht abgerufen (robots.txt sperrt den Abruf, Quelle am 22.12.2026 entfernt); 0 Einträge entfernt
IIASA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:Internationale Org.: 12 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Internationale Org.: 95 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### wiener-stadtwerke
```
Wiener Stadtwerke: 60 Stellen live, bisher 61; neu 0, weggefallen 1, geändert 1, 1 fehlen heute und bleiben bis zur Bestätigung morgen; Quelle nennt keine Gesamtzahl
manual:Wiener Stadtwerke: 61 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### wien-holding
```
Wien Holding: 16 Stellen live, bisher 14; neu 2, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
manual:Wien Holding: 16 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + wh-3557 | Orchestermusiker*in für das Instrument Wechselposaune (m/w/d) | f – | pd – | p 0  
   + wh-3558 | Orchestermusiker*innen für das Instrument Horn (m/w/d) | f – | pd – | p 0
```
### brz
```
BRZ: 42 Stellen live, bisher 41; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:BRZ: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:BRZ: 41 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oebb
```
ÖBB: 345 Stellen live, bisher 340; neu 11, weggefallen 6, geändert 0; Gesamtzahl geprüft
manual:ÖBB: 7 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ÖBB: 338 ersetzt, davon neu 4 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
   + oebb-bad9e84c-3633-4f97-b306-dd90b3936bc7 | Initiativbewerbung | f – | pd – | p 0  
   + oebb-f04c41cc-464a-4ae4-b7e9-c14205511186 | Buslenker:in, St. Pölten (Voll-und Teilzeit) | f – | pd – | p 0  
   + oebb-738da34a-4390-432a-a04a-1934ecd2b073 | Junior Raum- & Flächenmanager:in (geringfügige Beschäftigung) | f – | pd – | p 0  
   + oebb-bf8002a7-3e98-4c78-8675-5a7c0d0944e3 | Senior Spezialist:in Data Science & Predictive Maintenance für Schiene | f – | pd – | p 0
```
### asfinag
```
ASFINAG: 23 Stellen live, bisher 24; neu 1, weggefallen 2, geändert 0; Gesamtzahl geprüft
manual:ASFINAG: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ASFINAG: 22 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### post
```
Post & bank99: 446 Stellen live, bisher 82; neu 10, weggefallen 1, geändert 0, nicht im Filter 355; Gesamtzahl geprüft
manual:Österreichische Post: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Österreichische Post: 89 ersetzt, davon neu 8 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + post-1468988033 | M&A Expert*in Finanzen (w/m/d) | f – | pd – | p 0  
   + post-1469027933 | Mitarbeiter*in Customer Service - Post Business Solutions (m/w/d) | f – | pd – | p 0  
   + post-1469035633 | Lehre Brief- und Paketlogistik Schwerpunkt Distribution (w/m/d) 4870 V | f – | pd – | p 0  
   + post-1469035933 | Lehre Brief- und Paketlogistik Schwerpunkt Distribution (w/m/d) 4121 A | f – | pd – | p 0  
   + post-1469034533 | Lehre Brief- und Paketlogistik Schwerpunkt Distribution (w/m/d) 4600 W | f – | pd – | p 0  
   + post-1469053933 | Lehre Brief- und Paketlogistik Schwerpunkt Distribution (w/m/d) 4020 L | f – | pd – | p 0  
   + post-1469053333 | Lehre Brief- und Paketlogistik Schwerpunkt Distribution (w/m/d) 5231 S | f – | pd – | p 0  
   + post-1469053733 | Lehre Brief- und Paketlogistik Schwerpunkt Distribution (w/m/d) 4040 L | f – | pd – | p 0
```
### verbund
```
VERBUND: 40 Stellen live, bisher 40; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:VERBUND: 40 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### orf
```
ORF: 10 Stellen live, bisher 9; neu 0, weggefallen 0, geändert 0, nicht im Filter 1; Gesamtzahl geprüft
manual:ORF: 9 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### flughafen-wien
```
Flughafen Wien (VIE): 29 Stellen live, bisher 25; neu 4, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:Flughafen Wien: 29 ersetzt, davon neu 4 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + vie-8a90835ea23c064401a298cb83b2583c | Duty Officer - Vorarbeiter:in Food Market (w/m/d) | f – | pd – | p 0  
   + vie-8a90835ea23c064401a298d3d29758a8 | Food Market Mitarbeiter:in - Spülkraft (w/m/d) | f – | pd – | p 0  
   + vie-8a90835ea23c064401a298d1f2cf585d | Food Market Mitarbeiter:in – Host & Runner (w/m/d) | f – | pd – | p 0  
   + vie-8a90835ea23c064401a27d98f3426328 | SAP FI/CO Modulbetreuer (w/m/d) | f – | pd – | p 0
```
### omv
```
OMV: 14 Stellen live, bisher 14; neu 0, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:OMV: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### a1
```
A1 Telekom Austria: 47 Stellen live, bisher 48; neu 1, weggefallen 2, geändert 0; Gesamtzahl geprüft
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
ITSV: 12 Stellen live, bisher 10; neu 1, weggefallen 0, geändert 0, nicht im Filter 1; Gesamtzahl geprüft
manual:Sozialversicherung: 18 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Sozialversicherung: 18 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + itsv-1381316855 | QUALITÄTSMANAGER:IN (W/M/X) | f – | pd – | p 0
```
### ak-wien
```
AK Wien: 7 Stellen live, bisher 6; neu 1, weggefallen 0, geändert 0; Gesamtzahl geprüft
manual:AK Wien: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AK Wien: 6 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
```
### at-banken
```
Erste Group: 24 Stellen live, bisher 21; neu 0, weggefallen 1, geändert 0, nicht im Filter 4; Gesamtzahl geprüft
RBI: 16 Stellen live, bisher 11; neu 1, weggefallen 0, geändert 0, nicht im Filter 4; Gesamtzahl geprüft
Volksbank: 49 Stellen live, bisher 45; neu 0, weggefallen 4, geändert 0, nicht im Filter 8; Gesamtzahl geprüft
manual:AT-Banken: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AT-Banken: 72 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### waff
```
waff: 13 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0, nicht im Filter 9; Gesamtzahl geprüft
manual:waff: 4 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### ams
```
AMS: 24 Stellen live, bisher 17; neu 3, weggefallen 0, geändert 0, nicht im Filter 4; Gesamtzahl geprüft
manual:AMS: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AMS: 18 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + ams-6zofciei | Berater:in für Arbeitsuchende im Erst-Service - Teilzeit | f – | pd 2026-12-23 | p 0
```
### lidl
```
Lidl Wien: 412 Stellen live, bisher 43; neu 0, weggefallen 0, geändert 0, nicht im Filter 369; Gesamtzahl geprüft
manual:Lidl: 43 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### wiener-staedtische
```
Wiener Städtische: 24 Stellen live, bisher 22; neu 2, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
manual:Wiener Städtische: 24 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + wstaedt-mitarbeiter-backoffice-vertriebsunterstuetzung-im-partnervertrieb-wmd | Mitarbeiter Backoffice & Vertriebsunterstützung im Partnervertrieb (w| | f – | pd – | p 0  
   + wstaedt-mitarbeiter-in-der-verrechnung-krankenversicherung-wmd | Mitarbeiter in der Verrechnung Krankenversicherung (w|m|d) | f – | pd – | p 0
```
### big4
```
Deloitte: 108 Stellen live, bisher 105; neu 5, weggefallen 2, geändert 0; Gesamtzahl geprüft
EY: 38 Stellen live, bisher 34; neu 1, weggefallen 0, geändert 0, nicht im Filter 3; Gesamtzahl geprüft
KPMG: 72 Stellen live, bisher 63; neu 6, weggefallen 1, geändert 0, nicht im Filter 4; Gesamtzahl geprüft
PwC: 53 Stellen live, bisher 50; neu 3, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
manual:Big 4: 10 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Big 4: 254 ersetzt, davon neu 5 (wieder aufgetaucht 1), Neu-Ausschreibungen 0, Daueraufrufe 0
   + deloitte-744000168731700 | Director (all genders) HR-Transformation | f – | pd 2026-12-23 | p 0  
   + kpmg-1163 | Assistenz im Office Management | f – | pd 2026-12-23 | p 0  | wieder aufgetaucht (fs 2026-12-16)
   + kpmg-1188 | Manager:in Forensic & Internal Audit | f – | pd 2026-12-23 | p 1  
   + kpmg-1189 | Senior Associate Forensic & Internal Audit | f – | pd 2026-12-23 | p 1  
   + kpmg-1186 | VIE Senior Associate/Assistant Manager:in - Global Mobility Services | f – | pd 2026-12-23 | p 1
```
### ai
```
29 passende Stellen
# ai: aktuell 29, bekannt 26, ausgeschlossen 4, neu 0, weggefallen 1
ai: 0 entfernt (→ history.json), 1 fehlen heute und bleiben bis zur Bestätigung morgen, ls=2026-12-23 für 25
```
### krypto
```
103 passende Stellen
# krypto: aktuell 103, bekannt 92, ausgeschlossen 12, neu 2, weggefallen 3
krypto: 0 entfernt (→ history.json), 3 fehlen heute und bleiben bis zur Bestätigung morgen, ls=2026-12-23 für 89
krypto: 2 hinzugefügt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + https://job-boards.eu.greenhouse.io/bybit/jobs/5072031101 | IT Application Manager | f – | pd 2026-12-23 | p 0  
   + https://job-boards.eu.greenhouse.io/bybit/jobs/5086993101 | Senior Business Data Analys - Finance | f – | pd 2026-12-23 | p 0
```
### fintech
```
128 passende Stellen
# fintech: aktuell 128, bekannt 117, ausgeschlossen 13, neu 0, weggefallen 2
fintech: 0 entfernt (→ history.json), 2 fehlen heute und bleiben bis zur Bestätigung morgen, ls=2026-12-23 für 115
```
### coinfinity
```
Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0; Quelle nennt keine Gesamtzahl
krypto-manual: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### gehaelter
```
Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok | Skalen-Gehälter: UN=25, UNIDO=10, EU=128, EZB=14, OSZE=29 | Details: 16 geprüft (Intl +0, AT +14) | Gesamt mit Gehalt: 1205/2037
```

## finalize
```
White-/Blue-Collar: White=1664 | Gemischt=72 | Blue=301
Ortsregel: gezeigt 968 von 2037 (Wien 908, Remote 8, Ort unklar 52), ausgeblendet 1069
  ÖBB: 215 ausgeblendet, 10 unklar, 123 gezeigt von 338
  Big 4: 55 ausgeblendet, 14 unklar, 199 gezeigt von 254
  EU: 181 ausgeblendet, 0 unklar, 0 gezeigt von 181
  Bund: 71 ausgeblendet, 4 unklar, 79 gezeigt von 150
  FinTech & RegTech: 114 ausgeblendet, 0 unklar, 3 gezeigt von 117
  Krypto-Firmen: 42 ausgeblendet, 7 unklar, 55 gezeigt von 97
  Internationale Org.: 33 ausgeblendet, 1 unklar, 62 gezeigt von 95
  Österreichische Post: 51 ausgeblendet, 0 unklar, 38 gezeigt von 89
  Lotterien & Casinos: 54 ausgeblendet, 0 unklar, 19 gezeigt von 73
  AT-Banken: 36 ausgeblendet, 0 unklar, 36 gezeigt von 72
  Wiener Stadtwerke: 0 ausgeblendet, 4 unklar, 61 gezeigt von 61
  Wohnen & Immobilien: 16 ausgeblendet, 5 unklar, 39 gezeigt von 55
  A1 Telekom Austria: 23 ausgeblendet, 3 unklar, 23 gezeigt von 46
  VERBUND: 28 ausgeblendet, 0 unklar, 12 gezeigt von 40
  EVN: 30 ausgeblendet, 0 unklar, 0 gezeigt von 30
  Flughafen Wien: 29 ausgeblendet, 0 unklar, 0 gezeigt von 29
  Wien · Magistrat: 2 ausgeblendet, 0 unklar, 25 gezeigt von 27
  AI-Unternehmen: 26 ausgeblendet, 0 unklar, 0 gezeigt von 26
  Wiener Städtische: 18 ausgeblendet, 0 unklar, 6 gezeigt von 24
  Wien · Gesundheitsverbund: 0 ausgeblendet, 4 unklar, 22 gezeigt von 22
  ASFINAG: 18 ausgeblendet, 0 unklar, 4 gezeigt von 22
  Sozialversicherung: 6 ausgeblendet, 0 unklar, 12 gezeigt von 18
  AMS: 15 ausgeblendet, 0 unklar, 3 gezeigt von 18
  Wien Holding: 1 ausgeblendet, 0 unklar, 15 gezeigt von 16
  OMV: 4 ausgeblendet, 0 unklar, 10 gezeigt von 14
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
  Ort unklar: 00505684E5641FD1BFBECEAB47304000 | BHÖ; Verwaltungspraktikum | ungenaue oder unbekannte Ortsangabe: Regierungsgebäude
  Ort unklar: 00505684ED691FD1BFA5CD342BD60000 | Sachbearbeiter:in Vollzugsstelle - Forensisch-therapeutische | ungenaue oder unbekannte Ortsangabe: Göllersdorf
  Ort unklar: osce-associate-programme-officer-roma-and-sinti-issues-s-5187 | Associate Programme Officer, Roma and Sinti Issues (S) | ungenaue oder unbekannte Ortsangabe: ODI - Office for Democratic Institutions and Human Ri
  Ort unklar: wwhb-1376788857 | Lehrlinge ab September 27 gesucht: Elektrotechniker*in/Elekt | ungenaue Ortsangabe: Raum Wien
  Ort unklar: wwhb-1376788657 | Lehrling ab September 27 gesucht: Schädlingsbekämpfer*in (3  | ungenaue Ortsangabe: Raum Wien
  Ort unklar: wwhb-1376788957 | Lehrlinge ab September 27 gesucht: Doppellehre Bürokauffrau* | ungenaue Ortsangabe: Raum Wien
  Ort unklar: wwhb-1376788557 | Lehrlinge für September 27 gesucht: Metalltechniker*in/Metal | ungenaue Ortsangabe: Raum Wien
  Ort unklar: rustler-senior-buchhalter-immobilienverwaltung-m-w-d | Senior Buchhalter Immobilienverwaltung (m/w/d) | ungenaue oder unbekannte Ortsangabe: österreichweit
  Ort unklar: wstw-28084 | Lehrberuf Angewandte Elektronik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: wstw-28105 | Lehrberuf Gleisbautechnik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: wstw-28108 | Lehrberuf Maschinenbautechnik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
  Ort unklar: wstw-28110 | Lehrberuf Nutzfahrzeugtechnik | ungenaue oder unbekannte Ortsangabe: Wiener Stadtwerke- Gruppe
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
  Ort unklar: deloitte-744000162538787 | (Senior) Consultant (all genders) SAP Logistics | ungenaue oder unbekannte Ortsangabe: An allen Standorten
  Ort unkl
```
