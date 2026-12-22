# Tageslauf 2026-12-22

- Quellen: 39, davon übersprungen: 2
- finalize: ok
- Dauer der Abrufe: 442 s

## Übersprungene Quellen (Daten unverändert)

### wohnen
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
BIG: HTTP 403 bei https://jobs.big.at/Jobs/1?lang=ger&Reset=G
---
GESIBA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
Wiener Wohnen Hausbetreuung: 11 Stellen live, bisher 11; neu 1, weggefallen 1, geändert 0
WrWKS: 17 Stellen live, bisher 9; neu 1, weggefallen 1, geändert 0, nicht im Filter 8
SOZIALBAU: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ÖSW: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
IMV Immobilien: 16 Stellen live, bisher 16; neu 0, weggefallen 0, geändert 0
Rustler Gruppe: 11 Stellen live, bisher 11; neu 0, weggefallen 0, geändert 0
BWSG: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
Heimat Österreich: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
CA Immo: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
manual:Wohnen & Immobilien: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wohnen & Immobilien: 68 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
   + wwhb-1380276257 | Mitarbeiter*in Zentrallager | f – | pd – | p 0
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
| bund | ok | 11 | Liste: 258 Stellen, #total	258 |
| wien | ok | 106 | Liste: 193 von 193 Stellen |
| eu | ok | 7 | Liste: 138 Stellen; #total	139 / #excluded	1 / # gemeldet 142, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/20/2/0 |
| ezb | ok | 8 | ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0 |
| eib | ok | 12 | eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json) |
| eu-extra | ok | 43 | ESMA: 2 Stellen live, bisher 1; neu 1, weggefallen 0, geändert 0 |
| fma | ok | 3 | FMA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0 |
| oenb | ok | 1 | OeNB: 7 Stellen live, bisher 7; neu 0, weggefallen 0, geändert 0 |
| e-control | ok | 1 | E-Control: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0 |
| rtr | ok | 1 | RTR: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| statistik | ok | 1 | Statistik Austria: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0 |
| oebfa | ok | 1 | OeBFA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| schienen-control | ok | 1 | Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0 |
| int-org | ok | 41 | UN Wien: 17 Stellen live, bisher 17; neu 5, weggefallen 5, geändert 0 |
| wohnen | übersprungen | 77 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| wiener-stadtwerke | ok | 2 | Wiener Stadtwerke: 63 Stellen live, bisher 67; neu 1, weggefallen 5, geändert 0 |
| wien-holding | ok | 1 | Wien Holding: 14 Stellen live, bisher 15; neu 1, weggefallen 2, geändert 0 |
| brz | ok | 1 | BRZ: 47 Stellen live, bisher 46; neu 2, weggefallen 1, geändert 0 |
| oebb | ok | 8 | ÖBB: 339 Stellen live, bisher 327; neu 18, weggefallen 6, geändert 0 |
| asfinag | ok | 14 | ASFINAG: 24 Stellen live, bisher 17; neu 8, weggefallen 1, geändert 0 |
| post | ok | 7 | Post & bank99: 429 Stellen live, bisher 81; neu 2, weggefallen 1, geändert 0, nicht im Filter 347 |
| verbund | ok | 2 | VERBUND: 40 Stellen live, bisher 40; neu 0, weggefallen 0, geändert 0 |
| orf | ok | 9 | ORF: 10 Stellen live, bisher 9; neu 1, weggefallen 1, geändert 0, nicht im Filter 1 |
| flughafen-wien | ok | 5 | Flughafen Wien (VIE): 24 Stellen live, bisher 24; neu 0, weggefallen 0, geändert 0 |
| omv | ok | 8 | OMV: 14 Stellen live, bisher 15; neu 1, weggefallen 2, geändert 0 |
| a1 | ok | 1 | A1 Telekom Austria: 51 Stellen live, bisher 45; neu 8, weggefallen 2, geändert 0 |
| lotterien | ok | 2 | Österr. Lotterien / Casinos Austria: 73 Stellen live, bisher 73; neu 2, weggefallen 2, geändert 0 |
| evn | ok | 1 | EVN: 30 Stellen live, bisher 29; neu 1, weggefallen 0, geändert 0 |
| oesd | ok | 1 | Österr. Staatsdruckerei (OeSD): 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| muenze | ok | 1 | Münze Österreich: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| sozialversicherung | übersprungen | 9 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| ak-wien | ok | 3 | AK Wien: 7 Stellen live, bisher 6; neu 1, weggefallen 0, geändert 0 |
| at-banken | ok | 3 | Erste Group: 24 Stellen live, bisher 20; neu 0, weggefallen 0, geändert 0, nicht im Filter 4 |
| big4 | ok | 18 | Deloitte: 110 Stellen live, bisher 108; neu 8, weggefallen 6, geändert 0 |
| ai | ok | 2 | 30 passende Stellen |
| krypto | ok | 12 | 102 passende Stellen |
| fintech | ok | 2 | 135 passende Stellen |
| coinfinity | ok | 0 | Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| gehaelter | ok | 15 | Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok / Skalen-Gehälter: UN=36, UNIDO=8, EU=138, EZB=14, OSZE=7 / Details: 26 geprüft (Intl +2, AT +23) / Gesamt mit Gehalt: 1151/1948 |

## Details

### bund
```
Liste: 258 Stellen, #total	258
# bund: aktuell 258, bekannt 137, ausgeschlossen 111, neu 15, weggefallen 5
bund: 5 entfernt (→ history.json), ls=2026-12-22 für 132
bund: 10 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
bund: 5 hinzugefügt, davon neu 5 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 0050568463D31FD1BED9D57E293CE000 | Sachbearbeiter:in Vollzugsstelle - Justizanstalt Wien-Josefstadt | f 05.01.2027 | pd 2026-12-21 | p 0  
   + 0050568463D31FD1BFA4C75C5A966000 | Verwaltungspraktikum (Vorbereitungsausbildung) im Bereich Datenschutz  | f 12.01.2027 | pd 2026-12-21 | p 0  
   + 00505684ED691FD1BEDB5D1AD29F0000 | Sachbearbeiter:in Wirtschaftsstelle - Justizanstalt Wien-Josefstadt | f 05.01.2027 | pd 2026-12-21 | p 0  
   + 00505684ED691FD1BFA6B9E16AABA000 | Administrator/in, Referat IV/DDS/10/b – Zentraler Support und Anlagenm | f 04.01.2027 | pd 2026-12-21 | p 0  
   + 00505684ED691FD1BFBA762ECEB9C000 | Sekretariatsdienst am BG/BRG Korneuburg | f 08.01.2027 | pd 2026-12-22 | p 0
bund: 0 aktualisiert
```
### wien
```
Liste: 193 von 193 Stellen
# wien: aktuell 193, bekannt 52, ausgeschlossen 135, neu 10, weggefallen 4
wien: 4 entfernt (→ history.json), ls=2026-12-22 für 48
wien: 7 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
wien: 3 hinzugefügt, davon neu 3 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 60621 | Teamleitung der Blutgruppenserologie und Transfusionsmedizin - Ambulan | f 12.01.2027 | pd 2026-12-22 | p 0  
   + 60625 | Referent*in/ fachliche Stv. Dezernatsleitung - Rahmenvertragssupport | f 12.01.2027 | pd 2026-12-22 | p 0  
   + 60627 | Bautechniker*in - Fokus Befundung und Wartung | f 26.12.2026 | pd 2026-12-22 | p 0
wien: 1 aktualisiert
   60129 | Betriebssystem-Architekt*in Schwerpunkt Cloud | f 28.12.2026 → 12.01.2027
```
### eu
```
Liste: 138 Stellen; #total	139 | #excluded	1 | # gemeldet 142, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/20/2/0
# eu: aktuell 138, bekannt 128, ausgeschlossen 9, neu 9, weggefallen 8
eu: 8 entfernt (→ history.json), ls=2026-12-22 für 120
eu: 9 hinzugefügt, davon neu 9 (wieder aufgetaucht 1), Neu-Ausschreibungen 0, Daueraufrufe 0
   + assistant-3_en | Assistant - Internal Audit | f 28.01.2027 | pd 2026-12-21 | p 1  
   + communication-specialist_en | Communication Specialist - Programme Information and Reporting Assista | f 31.01.2027 | pd 2026-12-21 | p 0  
   + finance-and-contracts-assistant-7_en | Finance and Contracts Assistant - Team Leader - Finance and Contracts  | f 14.01.2027 | pd 2026-12-21 | p 0  | wieder aufgetaucht (fs 2026-12-11)
   + finance-specialist-mf_en | Finance Specialist (M/F) | f 26.01.2027 | pd 2026-12-21 | p 0  
   + hrm-assistant-3_en | HRM Assistant - HR Correspondent Team | f 08.01.2027 | pd 2026-12-21 | p 0  
   + hrm-assistant-4_en | HRM Assistant - Personnel policy & processes | f 12.01.2027 | pd 2026-12-21 | p 0  
   + programme-assistant-2_en | Programme Assistant | f 13.01.2027 | pd 2026-12-22 | p 0  
   + seconded-national-expert-sne-15_en | Seconded national expert (SNE) - Seconded National Expert - Analyst | f 15.02.2027 | pd 2026-12-21 | p 0  
   + supervision-officer_en | Supervision Officer | f 22.01.2027 | pd 2026-12-21 | p 1
eu: 1 aktualisiert
   seconded-national-expert-sne-3_en | Seconded national expert (SNE) | f – → 31.12.2027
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
ESMA: 2 Stellen live, bisher 1; neu 1, weggefallen 0, geändert 0
Europol: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ESM: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0
EPPO: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
FRA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0
AMLA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
EBA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
EIOPA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
SRB: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ACER: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0
ENISA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 1
eu-LISA: 5 Stellen live, bisher 5; neu 0, weggefallen 0, geändert 0
eu-extra: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eu-extra: 25 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 2
   + esma-114 | Supervision Officer | f – | pd – | p 1
```
### fma
```
FMA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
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
UN Wien: 17 Stellen live, bisher 17; neu 5, weggefallen 5, geändert 0
UNIDO: 9 Stellen live, bisher 7; neu 2, weggefallen 0, geändert 0
OPEC Fund: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0
OSZE: 9 Stellen live, bisher 8; neu 1, weggefallen 0, geändert 0
IAEA: 16 Stellen live, bisher 9; neu 7, weggefallen 0, geändert 0
CTBTO: 10 Stellen live, bisher 10; neu 0, weggefallen 0, geändert 0
ICMPD: 5 Stellen live, bisher 5; neu 0, weggefallen 0, geändert 0
OPEC Sekretariat: nicht abgerufen (Cloudflare-WAF (HTTP 403 auf Cloud-IPs)); 0 Einträge unverändert
EPO: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0
IIASA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
manual:Internationale Org.: 10 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Internationale Org.: 65 ersetzt, davon neu 7 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + un-290751 | Stakeholders Engagement and Environmental Projects Specialist - Level  | f 31.12.2026 | pd 2026-12-21 | p 0  
   + un-290859 | Team Development and Facilitation Consultant - Level B | f 31.12.2026 | pd 2026-12-21 | p 0  
   + un-290885 | Consultant for GlobE/Tax | f 30.12.2026 | pd 2026-12-21 | p 1  
   + un-290789 | Individual Contractor (Organized Fraud) | f 31.12.2026 | pd 2026-12-21 | p 1  
   + unido-1381875855 | Industrial Development Officer | f – | pd – | p 0  
   + osce-head-of-field-office-s3-5214 | Head of Field Office (S3) | f – | pd – | p 0  
   + iaea-1395114 | Internship - Nuclear Medicine and Diagnostic Imaging Database | f 28.12.2026 | pd – | p 0
```
### wiener-stadtwerke
```
Wiener Stadtwerke: 63 Stellen live, bisher 67; neu 1, weggefallen 5, geändert 0
manual:Wiener Stadtwerke: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wiener Stadtwerke: 62 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### wien-holding
```
Wien Holding: 14 Stellen live, bisher 15; neu 1, weggefallen 2, geändert 0
manual:Wien Holding: 14 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + wh-3556 | Studentische Supportkraft (m/w/d) | f – | pd – | p 0
```
### brz
```
BRZ: 47 Stellen live, bisher 46; neu 2, weggefallen 1, geändert 0
manual:BRZ: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:BRZ: 46 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + brz-3385 | Praktikant:in (w/m/d) im Bereich Justiz Firmenbuch | f – | pd 2026-12-21 | p 0
```
### oebb
```
ÖBB: 339 Stellen live, bisher 327; neu 18, weggefallen 6, geändert 0
manual:ÖBB: 6 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ÖBB: 333 ersetzt, davon neu 12 (wieder aufgetaucht 0), Neu-Ausschreibungen 1, Daueraufrufe 0
   + oebb-11c6dcd2-66eb-4975-8834-4bec03cb7e2c | Baumanager für Elektrotechnik Anlagen (50Hz) & Fernwirktechnik - Junio | f – | pd – | p 0  
   + oebb-5c5dda70-8b75-4adc-8938-7f7eb6707b4b | Mitarbeiter:in Projektleitung regionales Technikmanagement Fahrwegtech | f – | pd – | p 0  
   + oebb-c666ee9e-6a2f-47b9-beea-ba184c10de4a | Pflichtpraktikant:in Gastronomie Wien | f – | pd – | p 0  
   + oebb-bec644d3-fb80-49f2-8d30-1ce00de82ca5 | Lokführer:in Quereinstieg, Oberösterreich | f – | pd – | p 0 | rp 2026-12-14 
   + oebb-70ec6a01-1f3a-4d55-a487-cbef4f0f0094 | Wohnungsmanager:in | f – | pd – | p 0  
   + oebb-b593ccbb-7d72-45b7-96a6-cca596046171 | Bautechniker:in Projektmanagement Bahninfrastruktur im Team der PL Wie | f – | pd – | p 0  
   + oebb-ade6ec36-1939-40d1-bb2e-bb0ca1cff92e | Ausbilder:in für den Lehrberuf Metalltechnik | f – | pd – | p 0  
   + oebb-fc5dd60b-67f4-4dbe-a930-497da6f4fd0d | Ausbilder:in für den Lehrberuf Elektrotechnik/Mechatronik | f – | pd – | p 0  
   + oebb-b5baad78-5bdc-4fa7-8ec6-def9684a6e2b | Netzwerkarchitekt:in Datennetz und Automatisierung | f – | pd – | p 0  
   + oebb-9ca7aede-ae23-466e-ad4c-fdd9e2af2842 | Bereitstellungslokführer:in Quereinstieg, Wien | f – | pd – | p 0  
   + oebb-e6f89061-cc87-498f-bd81-5e8fc46c1049 | Buslenker:in, Horn (Voll- und Teilzeit) | f – | pd – | p 0  
   + oebb-66021742-bb6f-4714-bbbb-7e88f6b6dabf | Assistent:in des Geschäftsbereichsleiters ÖBB Bahnsysteme | f – | pd – | p 0
```
### asfinag
```
ASFINAG: 24 Stellen live, bisher 17; neu 8, weggefallen 1, geändert 0
manual:ASFINAG: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ASFINAG: 23 ersetzt, davon neu 7 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + asfinag-5961 | Saisonmitarbeiter:in Verkauf Mautprodukte Grenzstation Suben | f – | pd – | p 0  
   + asfinag-5960 | Saisonmitarbeiter:in Mauteinhebung Mautstelle Bosruck | f – | pd – | p 0  
   + asfinag-5964 | Saisonmitarbeiter:in Mauteinhebung Mautstelle Karawanken | f – | pd – | p 0  
   + asfinag-5880 | Mitarbeiter:in Straßenerhaltung Plon | f – | pd – | p 0  
   + asfinag-5978 | Saisonmitarbeiter:in Mauteinhebung Mautstelle Brenner | f – | pd – | p 0  
   + asfinag-5962 | Saisonmitarbeiter:in Mauteinhebung Mautstelle Tauern / Katschberg | f – | pd – | p 0  
   + asfinag-5957 | Saisonmitarbeiter:in Mauteinhebung Mautstelle Gleinalm | f – | pd – | p 0
```
### post
```
Post & bank99: 429 Stellen live, bisher 81; neu 2, weggefallen 1, geändert 0, nicht im Filter 347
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
ORF: 10 Stellen live, bisher 9; neu 1, weggefallen 1, geändert 0, nicht im Filter 1
manual:ORF: 9 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + orf-1177 | BUCHHALTER:IN | f – | pd – | p 0
```
### flughafen-wien
```
Flughafen Wien (VIE): 24 Stellen live, bisher 24; neu 0, weggefallen 0, geändert 0
manual:Flughafen Wien: 24 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### omv
```
OMV: 14 Stellen live, bisher 15; neu 1, weggefallen 2, geändert 0
manual:OMV: 14 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + omv-1458541233 | Senior Expert Insurance Management (gn) | f – | pd 2026-12-17 | p 0
```
### a1
```
A1 Telekom Austria: 51 Stellen live, bisher 45; neu 8, weggefallen 2, geändert 0
manual:A1 Telekom Austria: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:A1 Telekom Austria: 50 ersetzt, davon neu 7 (wieder aufgetaucht 1), Neu-Ausschreibungen 0, Daueraufrufe 0
   + a1-9653 | Praktikum People & Culture mit Schwerpunkt Learning & Development (w/m | f – | pd – | p 0  | wieder aufgetaucht (fs 2026-12-17)
   + a1-9713 | Senior Security Automation Engineer (m/f/d) | f – | pd – | p 0  
   + a1-9714 | Senior Technical Security Architect (m/f/d) | f – | pd – | p 0  
   + a1-9715 | Senior Vulnerability Management Expert (m/f/d) | f – | pd – | p 0  
   + a1-9712 | Senior CTI Analyst (m/f/d) | f – | pd – | p 0  
   + a1-9711 | Senior Splunk Engineer (m/f/d) | f – | pd – | p 0  
   + a1-9716 | Produktmanager:in Cloud Communication (w/m/d) | f – | pd – | p 0
```
### lotterien
```
Österr. Lotterien / Casinos Austria: 73 Stellen live, bisher 73; neu 2, weggefallen 2, geändert 0
manual:Lotterien & Casinos: 73 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + lot-876206 | Teamlead Online Casino Studio (all genders) | f – | pd 2026-12-21 | p 0  
   + lot-876205 | Teamlead Online Casino Studio (all genders) - Quality, Training & Prod | f – | pd 2026-12-21 | p 0
```
### evn
```
EVN: 30 Stellen live, bisher 29; neu 1, weggefallen 0, geändert 0
manual:EVN: 30 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + evn-2297 | Junior Cyber Security Analyst (m/w/d) | f – | pd 2026-12-22 | p 0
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
AK Wien: 7 Stellen live, bisher 6; neu 1, weggefallen 0, geändert 0
manual:AK Wien: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AK Wien: 6 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
```
### at-banken
```
Erste Group: 24 Stellen live, bisher 20; neu 0, weggefallen 0, geändert 0, nicht im Filter 4
RBI: 15 Stellen live, bisher 11; neu 1, weggefallen 1, geändert 0, nicht im Filter 4
manual:AT-Banken: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AT-Banken: 30 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### big4
```
Deloitte: 110 Stellen live, bisher 108; neu 8, weggefallen 6, geändert 0
EY: 38 Stellen live, bisher 33; neu 2, weggefallen 0, geändert 0, nicht im Filter 3
KPMG: 67 Stellen live, bisher 62; neu 2, weggefallen 1, geändert 0, nicht im Filter 4
PwC: 50 Stellen live, bisher 49; neu 2, weggefallen 1, geändert 0
manual:Big 4: 9 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Big 4: 249 ersetzt, davon neu 5 (wieder aufgetaucht 0), Neu-Ausschreibungen 2, Daueraufrufe 0
   + deloitte-744000168239061 | (Senior) Manager (all genders) Forensic Investigation | f – | pd 2026-12-21 | p 2  
   + deloitte-744000168219399 | Junior Buchhalter:in (all genders) | f – | pd 2026-12-21 | p 1  
   + deloitte-744000168217880 | Junior Personalverrechner:in (all genders) | f – | pd 2026-12-21 | p 1 | rp 2026-12-14 
   + deloitte-744000168218479 | (Junior) Personalverrechner:in (all genders) | f – | pd 2026-12-21 | p 1 | rp 2026-12-17 
   + ey-1468288933 | (Junior) Accountant I Buchhalter:in | f – | pd – | p 0
```
### ai
```
30 passende Stellen
# ai: aktuell 30, bekannt 25, ausgeschlossen 3, neu 2, weggefallen 0
ai: 0 entfernt (→ history.json), ls=2026-12-22 für 25
ai: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
ai: 1 hinzugefügt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + https://job-boards.greenhouse.io/anthropic/jobs/5515838008 | Privacy Governance Lead | f – | pd 2026-12-21 | p 0
```
### krypto
```
102 passende Stellen
# krypto: aktuell 102, bekannt 93, ausgeschlossen 9, neu 3, weggefallen 3
krypto: 3 entfernt (→ history.json), ls=2026-12-22 für 90
krypto: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
krypto: 1 hinzugefügt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + https://job-boards.eu.greenhouse.io/bybit/jobs/5085936101 | Regulatory Legal Counsel - Payments | f – | pd 2026-12-22 | p 1
```
### fintech
```
135 passende Stellen
# fintech: aktuell 135, bekannt 126, ausgeschlossen 13, neu 1, weggefallen 5
fintech: 5 entfernt (→ history.json), ls=2026-12-22 für 121
fintech: 1 hinzugefügt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + https://job-boards.greenhouse.io/monzo/jobs/8367351 | Senior Manager, Supplier Performance, FinCrime, Fraud & Disputes | f – | pd 2026-11-10 | p 1
```
### coinfinity
```
Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
krypto-manual: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### gehaelter
```
Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok | Skalen-Gehälter: UN=36, UNIDO=8, EU=138, EZB=14, OSZE=7 | Details: 26 geprüft (Intl +2, AT +23) | Gesamt mit Gehalt: 1151/1948
```

## finalize
```
White-/Blue-Collar: White=1558 | Gemischt=74 | Blue=316
WARNUNG eu-finance-and-contracts-assistant-7_en: pd 2026-12-21 nach fs 2026-12-11
Veröffentlichungsdatum je Rubrik (pd / pv / ohne): {'A1 Telekom Austria': '0/0/50', 'AI-Unternehmen': '26/0/0', 'AK Wien': '0/0/6', 'ASFINAG': '0/0/23', 'AT-Banken': '0/0/30', 'BRZ': '46/0/0', 'Big 4': '215/0/34', 'Bund': '137/0/0', 'E-Control': '0/0/2', 'EU': '147/13/30', 'EVN': '30/0/0', 'FMA': '2/0/0', 'FinTech & RegTech': '122/0/0', 'Flughafen Wien': '0/0/24', 'Internationale Org.': '34/0/31', 'Krypto-Firmen': '91/0/3', 'Lotterien & Casinos': '73/0/0', 'OMV': '14/0/0', 'ORF': '0/0/9', 'OeNB': '7/0/0', 'RTR': '0/0/3', 'Schienen-Control': '0/0/1', 'Sozialversicherung': '47/0/46', 'Statistik Austria': '0/0/4', 'VERBUND': '0/0/40', 'Wien Holding': '0/0/14', 'Wien · Gesundheitsverbund': '22/0/0', 'Wien · Magistrat': '27/0/0', 'Wien · Wiener Wohnen': '2/0/0', 'Wiener Stadtwerke': '62/0/0', 'Wohnen & Immobilien': '47/0/21', 'ÖBB': '18/0/315', 'Österreichische Post': '0/0/80'}
Daueraufrufe 16 | Neu-Ausschreibungen (rp) 9 | ohne ls 0
Gesamt 1948 {'Wien · Gesundheitsverbund': 22, 'Wien · Magistrat': 27, 'Bund': 137, 'EU': 190, 'AI-Unternehmen': 26, 'Krypto-Firmen': 94, 'FinTech & RegTech': 122, 'Wien · Wiener Wohnen': 2, 'FMA': 2, 'OeNB': 7, 'E-Control': 2, 'RTR': 3, 'Statistik Austria': 4, 'Schienen-Control': 1, 'Internationale Org.': 65, 'Wohnen & Immobilien': 68, 'Wiener Stadtwerke': 62, 'Wien Holding': 14, 'BRZ': 46, 'ÖBB': 333, 'ASFINAG': 23, 'Österreichische Post': 80, 'VERBUND': 40, 'ORF': 9, 'Flughafen Wien': 24, 'OMV': 14, 'A1 Telekom Austria': 50, 'Lotterien & Casinos': 73, 'EVN': 30, 'Sozialversicherung': 93, 'AK Wien': 6, 'AT-Banken': 30, 'Big 4': 249}
Neu an diesem Tag (fs=2026-12-22): 64 neu {'Bund': 5, 'Wien · Gesundheitsverbund': 1, 'Wien · Wiener Wohnen': 2, 'EU': 9, 'Internationale Org.': 7, 'Wohnen & Immobilien': 1, 'Wien Holding': 1, 'BRZ': 1, 'ÖBB': 12, 'ASFINAG': 7, 'ORF': 1, 'OMV': 1, 'A1 Telekom Austria': 6, 'Lotterien & Casinos': 2, 'EVN': 1, 'Big 4': 5, 'AI-Unternehmen': 1, 'Krypto-Firmen': 1} | zusätzlich neu erfasst (ältere Veröffentlichung): 1
Profilbezug p≥1 gesamt 384, davon p=2 73
Duplikate [] | unvollständig [] | Frist abgelaufen aber noch online: 0
```
