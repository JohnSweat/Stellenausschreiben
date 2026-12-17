# Tageslauf 2026-12-17

- Quellen: 31, davon übersprungen: 4
- finalize: ok
- Dauer der Abrufe: 282 s

## Übersprungene Quellen (Daten unverändert)

### fma
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
FMA: nur 5 gegenüber 7 bekannten Stellen (< 85 %)
---
manual:FMA: 7 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### statistik
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
Statistik Austria: nur 4 gegenüber 5 bekannten Stellen (< 85 %)
---
manual:Statistik Austria: 5 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### wohnen
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
GESIBA: nur 4 gegenüber 5 bekannten Stellen (< 85 %)
Wiener Wohnen Hausbetreuung: nur 11 gegenüber 13 bekannten Stellen (< 85 %)
BIG: HTTP 403 bei https://jobs.big.at/Jobs/1?lang=ger&Reset=G
---
WrWKS: 18 Stellen live, bisher 8; neu 2, weggefallen 0, geändert 0, nicht im Filter 8
SOZIALBAU: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ÖSW: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
manual:Wohnen & Immobilien: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wohnen & Immobilien: 39 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
```
### sozialversicherung
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
ÖGK: HTTP 403 bei https://recruitingapp-5692.de.umantis.com/XMLExport/180?Key=fbc5aef3-be5f-4726-9e0d-25f122eee1d9
PVA: HTTP 403 bei https://karriere.pv.at/Jobs/All
AUVA: HTTP 403 bei https://recruitingapp-5637.de.umantis.com/Jobs/All
---
BVAEB: 13 Stellen live, bisher 3; neu 9, weggefallen 0, geändert 0, nicht im Filter 1
SVS: 16 Stellen live, bisher 2; neu 9, weggefallen 0, geändert 0, nicht im Filter 5
ITSV: 11 Stellen live, bisher 9; neu 1, weggefallen 0, geändert 0, nicht im Filter 1
manual:Sozialversicherung: 17 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Sozialversicherung: 92 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + svs-1381331555 | Sachbearbeiter:in im GesundheitsService (m/w/d) | f – | pd 2026-12-17 | p 0  
   + itsv-1381177855 | AI SOLUTIONS CONSULTANT (W/M/D) | f – | pd – | p 0
```

## Quellen

| Quelle | Status | Sekunden | Ergebnis |
|---|---|---:|---|
| bund | ok | 13 | Liste: 256 Stellen, #total	256 |
| wien | ok | 101 | Liste: 173 von 173 Stellen |
| eu | ok | 9 | Liste: 134 Stellen; #total	135 / #excluded	1 / # gemeldet 138, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/18/0 |
| ezb | ok | 8 | ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0 |
| eib | ok | 10 | eib: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json) |
| eu-extra | ok | 21 | ESMA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0 |
| fma | übersprungen | 2 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| oenb | ok | 1 | OeNB: 7 Stellen live, bisher 6; neu 1, weggefallen 0, geändert 0 |
| e-control | ok | 1 | E-Control: 4 Stellen live, bisher 2; neu 2, weggefallen 0, geändert 0 |
| rtr | ok | 1 | RTR: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0 |
| statistik | übersprungen | 1 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| oebfa | ok | 1 | OeBFA: 0 Stellen live, bisher 1; neu 0, weggefallen 1, geändert 0 |
| schienen-control | ok | 1 | Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0 |
| int-org | ok | 5 | UN Wien: 15 Stellen live, bisher 10; neu 8, weggefallen 3, geändert 0 |
| wohnen | übersprungen | 31 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| wiener-stadtwerke | ok | 2 | Wiener Stadtwerke: 72 Stellen live, bisher 74; neu 4, weggefallen 6, geändert 0 |
| wien-holding | ok | 1 | Wien Holding: 15 Stellen live, bisher 13; neu 2, weggefallen 0, geändert 0 |
| brz | ok | 2 | BRZ: 50 Stellen live, bisher 47; neu 4, weggefallen 1, geändert 0 |
| oebb | ok | 8 | ÖBB: 329 Stellen live, bisher 338; neu 13, weggefallen 22, geändert 2 |
| asfinag | ok | 11 | ASFINAG: 17 Stellen live, bisher 15; neu 3, weggefallen 1, geändert 0 |
| post | ok | 7 | Post & bank99: 435 Stellen live, bisher 78; neu 11, weggefallen 3, geändert 0, nicht im Filter 349 |
| verbund | ok | 2 | VERBUND: 40 Stellen live, bisher 42; neu 0, weggefallen 2, geändert 0 |
| orf | ok | 8 | ORF: 9 Stellen live, bisher 8; neu 1, weggefallen 1, geändert 0, nicht im Filter 1 |
| sozialversicherung | übersprungen | 6 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| ak-wien | ok | 2 | AK Wien: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0 |
| at-banken | ok | 3 | Erste Group: 23 Stellen live, bisher 22; neu 0, weggefallen 3, geändert 0, nicht im Filter 4 |
| big4 | ok | 12 | Deloitte: 116 Stellen live, bisher 116; neu 5, weggefallen 5, geändert 0 |
| ai | ok | 1 | 26 passende Stellen |
| krypto | ok | 10 | 105 passende Stellen |
| fintech | ok | 3 | 146 passende Stellen |
| coinfinity | ok | 0 | Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |

## Details

### bund
```
Liste: 256 Stellen, #total	256
# bund: aktuell 256, bekannt 139, ausgeschlossen 109, neu 19, weggefallen 11
bund: 11 entfernt (→ history.json), ls=2026-12-17 für 128
bund: 7 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
bund: 12 hinzugefügt, davon neu 12 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 0050568463D31FD1BE8BE55595BA0000 | Kraftfahrerin oder Kraftfahrer B bei der Amtswirtschaftsstelle (Wertig | f 27.01.2027 | pd 2026-12-16 | p 0  
   + 0050568463D31FD1BE8C37103DD6C000 | Kraftfahrerin oder Kraftfahrer B bei der Amtswirtschaftsstelle (Wertig | f 27.01.2027 | pd 2026-12-16 | p 0  
   + 0050568463D31FD1BEA6F055A7796000 | Verwaltungspraktikum in der Evidenzstelle des Bundesverwaltungsgericht | f 06.01.2027 | pd 2026-12-16 | p 0  
   + 0050568463D31FD1BEA8FFA9E2AEC000 | Verwaltungspraktikum v3 | f 05.01.2027 | pd 2026-12-16 | p 0  
   + 0050568463D31FD1BEAA7EC20FB48000 | Verwaltungspraktikum (Vorbereitungsausbildung, v2) beim Oberlandesgeri | f 15.01.2027 | pd 2026-12-17 | p 0  
   + 00505684E5641FD1B1F6C9892F43C000 | Dienststellenleiterin/Dienststellenleiter der Dienststelle Wien II im  | f 18.01.2027 | pd 2026-12-16 | p 0  
   + 00505684E5641FD1B4F0505E7500C000 | Lehre als Verwaltungsassistent:in - Lehre mit Matura möglich | f 31.01.2027 | pd 2026-12-16 | p 0  
   + 00505684E5641FD1BEA527CF619F4000 | Verwaltungspraktikum (Vorbereitungsausbildung) in der Abteilung VI/5 i | f 03.01.2027 | pd 2026-12-16 | p 0  
   + 00505684E5641FD1BEA870F79F8FE000 | Interessentensuche, Referent/in, Abt. Präs/5; Wertigkeit A 2/3, v2/3;  | f 30.12.2026 | pd 2026-12-16 | p 0  
   + 00505684E5641FD1BEBBBC784548C000 | Lehrlinge im Lehrberuf Sicherheitsverwaltungsassistent/in | f 17.01.2027 | pd 2026-12-17 | p 0  
   + 00505684ED691FD1BCF7B63645200000 | 2 Haustechniker (m/w/d) für die Abteilung Präs. 3 (Infrastruktur, Umwe | f 13.01.2027 | pd 2026-12-16 | p 0  
   + 00505684ED691FD1BE8F134243E2C000 | Technische:r Referent:in in der Abteilung Technik im Fernmeldebüro | f 30.12.2026 | pd 2026-12-16 | p 0
bund: 1 aktualisiert
   00505684E5641FD1B98187D7158F0000 | Ausbildung mit Zukunft: Lehrlinge für das Zollamt Österreich | f – → 20.12.2026
```
### wien
```
Liste: 173 von 173 Stellen
# wien: aktuell 173, bekannt 44, ausgeschlossen 115, neu 16, weggefallen 2
wien: 2 entfernt (→ history.json), ls=2026-12-17 für 42
wien: 10 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
wien: 6 hinzugefügt, davon neu 6 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 60471 | Controller*in Abteilung Finanz | f 12.01.2027 | pd 2026-12-15 | p 0  
   + 60478 | Ferialpraktikum bei Wien Digital | f 31.01.2027 | pd 2026-12-16 | p 0  
   + 60480 | Referent*in der Stabstelle Finanzmanagement | f 01.01.2027 | pd 2026-12-16 | p 0  
   + 60489 | Saisontechniker*in im Team Donaukanal | f 03.01.2027 | pd 2026-12-16 | p 0  
   + 60494 | System Engineer für Microsoft Exchange | f 31.12.2026 | pd 2026-12-16 | p 0  
   + 60503 | Referent*in Personalorganisation und Dienstrecht | f 23.12.2026 | pd 2026-12-17 | p 0
wien: 0 aktualisiert
```
### eu
```
Liste: 134 Stellen; #total	135 | #excluded	1 | # gemeldet 138, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/18/0
# eu: aktuell 134, bekannt 121, ausgeschlossen 6, neu 10, weggefallen 3
eu: 3 entfernt (→ history.json), ls=2026-12-17 für 118
eu: 3 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eu: 7 hinzugefügt, davon neu 7 (wieder aufgetaucht 1), Neu-Ausschreibungen 0, Daueraufrufe 0
   + information-and-communication-assistant-1_en | Information and Communication Assistant | f 15.01.2027 | pd 2026-12-16 | p 0  
   + information-and-communication-assistant-2_en | Information and Communication Assistant | f 15.01.2027 | pd 2026-12-16 | p 0  
   + interpreter-3_en | Interpreter - in the Spanish Unit | f 18.12.2026 | pd 2026-12-16 | p 0  | wieder aufgetaucht (fs 2026-12-11)
   + policy-assistant-5_en | Policy Assistant | f 07.01.2027 | pd 2026-12-16 | p 0  
   + policy-officer-31_en | Policy Officer - Fusion Energy | f 08.01.2027 | pd 2026-12-16 | p 0  
   + policy-officer-32_en | Policy Officer | f 13.01.2027 | pd 2026-12-16 | p 0  
   + secretary-42_en | Secretary | f 07.01.2027 | pd 2026-12-16 | p 0
eu: 0 aktualisiert
```
### ezb
```
ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### eib
```
eib: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eib: 24 ersetzt, davon neu 3 (wieder aufgetaucht 0), Neu-Ausschreibungen 3, Daueraufrufe 0
   + eib-111932 | Group Chief Risk Officer | f 04.01.2027 | pd 2026-12-16 | p 1 | rp 2026-11-25 
   + eib-111846 | Head of Artificial Intelligence Division (AI) | f 11.01.2027 | pd 2026-12-16 | p 0 | rp 2026-11-24 
   + eib-111904 | Head of Corporate Real Estate Department | f 04.01.2027 | pd 2026-12-16 | p 0 | rp 2026-11-24
```
### eu-extra
```
ESMA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
Europol: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ESM: 4 Stellen live, bisher 2; neu 3, weggefallen 1, geändert 0
EPPO: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0
FRA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0
eu-extra: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eu-extra: 5 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + esm-390 | Experienced Facilities Manager - Workplace Services and Mobility | f 31.01.2027 | pd – | p 0  
   + esm-389 | Traineeship - Facilities Management | f 12.01.2027 | pd – | p 0
```
### oenb
```
OeNB: 7 Stellen live, bisher 6; neu 1, weggefallen 0, geändert 0
manual:OeNB: 7 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 5171 | Praktikum im Bereich Ein- und Verkaufsmanagement (w/m/d) | f – | pd 2026-12-15 | p 0
```
### e-control
```
E-Control: 4 Stellen live, bisher 2; neu 2, weggefallen 0, geändert 0
manual:E-Control: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:E-Control: 2 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### rtr
```
RTR: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0
manual:RTR: 4 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oebfa
```
OeBFA: 0 Stellen live, bisher 1; neu 0, weggefallen 1, geändert 0
manual:OeBFA: 0 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### schienen-control
```
Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
manual:Schienen-Control: 1 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### int-org
```
UN Wien: 15 Stellen live, bisher 10; neu 8, weggefallen 3, geändert 0
UNIDO: 8 Stellen live, bisher 8; neu 2, weggefallen 2, geändert 0
OPEC Fund: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
OSZE: 9 Stellen live, bisher 8; neu 1, weggefallen 0, geändert 0
manual:Internationale Org.: 3 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Internationale Org.: 32 ersetzt, davon neu 8 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + un-290525 | Local Consultant Expert in the design, facilitation and systematizatio | f 28.12.2026 | pd 2026-12-16 | p 0  
   + un-290379 | Internship - Operations | f 28.12.2026 | pd 2026-12-16 | p 0  
   + un-290536 | Individual Contractor – Support to the Chief and the Substantive Offic | f 28.12.2026 | pd 2026-12-16 | p 0  
   + un-290381 | Internship - Project Management | f 28.12.2026 | pd 2026-12-16 | p 0  
   + un-290470 | International Consultant – Lions Quest Skills for Growing, Lions Quest | f 27.12.2026 | pd 2026-12-16 | p 0  
   + un-289824 | Consultant (e-commerce, paperless trade) | f 28.12.2026 | pd 2026-12-16 | p 0  
   + un-290300 | Library Assistant - Temporary, G4 | f 22.12.2026 | pd 2026-12-15 | p 0  
   + unido-1381091655 | Awareness & Communications Expert | f – | pd – | p 0
```
### wiener-stadtwerke
```
Wiener Stadtwerke: 72 Stellen live, bisher 74; neu 4, weggefallen 6, geändert 0
manual:Wiener Stadtwerke: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wiener Stadtwerke: 71 ersetzt, davon neu 3 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + wstw-28573 | Mitarbeiter*in Controlling & Einkauf | f – | pd 2026-12-14 | p 0  
   + wstw-28579 | Security & Business Continuity Manager*in (m/w/d) | f – | pd 2026-12-16 | p 0  
   + wstw-28578 | Teamleitung FM Technische Services (w/m/d) | f – | pd 2026-12-16 | p 0
```
### wien-holding
```
Wien Holding: 15 Stellen live, bisher 13; neu 2, weggefallen 0, geändert 0
manual:Wien Holding: 15 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + wh-3552 | Lehrlingsausbildung zur*m Speditionskauffrau*mann | f – | pd – | p 0  
   + wh-3551 | Schlosser:in (m/w/d, Vollzeit) | f – | pd – | p 0
```
### brz
```
BRZ: 50 Stellen live, bisher 47; neu 4, weggefallen 1, geändert 0
manual:BRZ: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:BRZ: 49 ersetzt, davon neu 3 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + brz-3401 | Domänenarchitekt:in (w/m/d) | f – | pd 2026-12-15 | p 0  
   + brz-3404 | Site Reliability Engineer (w/m/d) | f – | pd 2026-12-15 | p 0  
   + brz-3405 | DevOps Platform Engineer (w/m/d) | f – | pd 2026-12-15 | p 0
```
### oebb
```
ÖBB: 329 Stellen live, bisher 338; neu 13, weggefallen 22, geändert 2
manual:ÖBB: 4 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ÖBB: 325 ersetzt, davon neu 9 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + oebb-bb470cc8-bfac-42df-a8a8-fb2b5574e284 | Senior Spezialist:in - Elektrotechnik 50Hz - Elektrifizierungen | f – | pd – | p 0  
   + oebb-79afc985-bb5d-4921-aa1a-6c60d3e32756 | Mitarbeiter:in für Kosten Termine Risiken | f – | pd – | p 0  
   + oebb-e1ff19da-7f51-4ad4-811f-074e69f148aa | Senior Bauprojektkoordinator:in Bahninfrastruktur im Team PL Wien Nied | f – | pd – | p 0  
   + oebb-7098cd4c-01de-46e7-84cf-2d68e90679b2 | Senior Bauprojektkoordinator:in Bahninfrastruktur im Team PL Niederöst | f – | pd – | p 0  
   + oebb-169d8586-aec4-4fd9-b3dc-80e64fbbc26f | Skibuslenker:innen Wintersaison 2026/27 - Tirol | f – | pd – | p 0  
   + oebb-aa062e8c-ac93-4346-8d4b-4dce652a3081 | InfoPoint Mitarbeiter:in Graz Hbf (Teilzeit) | f – | pd – | p 0  
   + oebb-3a117580-2afb-423c-bb3d-18d248201604 | Mitarbeiter:in Qualität & Prozessmanagement | f – | pd – | p 0  
   + oebb-c507ef8d-b4d0-4a25-8e16-c4d1b28ee05f | Ausbilder:in für den Lehrberuf Kältetechnik | f – | pd – | p 0  
   + oebb-936d9bd0-5978-49f2-bba9-8d6f43e63272 | Pflichtpraktikum für Schüler:innen im Bereich Elektronik und Mechatron | f – | pd – | p 0
```
### asfinag
```
ASFINAG: 17 Stellen live, bisher 15; neu 3, weggefallen 1, geändert 0
manual:ASFINAG: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ASFINAG: 15 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + asfinag-5927 | Projektingenieur:in | f – | pd – | p 0
```
### post
```
Post & bank99: 435 Stellen live, bisher 78; neu 11, weggefallen 3, geändert 0, nicht im Filter 349
manual:Österreichische Post: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Österreichische Post: 84 ersetzt, davon neu 9 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + post-1466697633 | Sortimentsmanager*in für Retail Sortiment (m/w/d) | f – | pd – | p 0  
   + post-1466335233 | Lehre Einzelhandelskauffrau*mann (w/m/d) 5310 Mondsee | f – | pd – | p 0  
   + post-1466336033 | Lehre Einzelhandelskauffrau*mann (w/m/d) 4840 Vöcklabruck | f – | pd – | p 0  
   + post-1466336433 | Lehre Einzelhandelskauffrau*mann (w/m/d) 4400 Steyr | f – | pd – | p 0  
   + post-1466338933 | Lehre Einzelhandelskauffrau*mann (w/m/d) 4320 Perg | f – | pd – | p 0  
   + post-1466335833 | Lehre Einzelhandelskauffrau*mann (w/m/d) 5280 Braunau | f – | pd – | p 0  
   + post-1466339133 | Lehre Einzelhandelskauffrau*mann (w/m/d) 4240 Freistadt | f – | pd – | p 0  
   + post-1466339933 | Lehre Einzelhandelskauffrau*mann (w/m/d) 2320 Schwechat | f – | pd – | p 0  
   + post-1466336233 | Lehre Einzelhandelskauffrau*mann (w/m/d) 4780 Schärding | f – | pd – | p 0
```
### verbund
```
VERBUND: 40 Stellen live, bisher 42; neu 0, weggefallen 2, geändert 0
manual:VERBUND: 40 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### orf
```
ORF: 9 Stellen live, bisher 8; neu 1, weggefallen 1, geändert 0, nicht im Filter 1
manual:ORF: 8 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + orf-1198 | PRAKTIKUM MONITORING ORF Newsroom | f – | pd – | p 0
```
### ak-wien
```
AK Wien: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0
manual:AK Wien: 6 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
```
### at-banken
```
Erste Group: 23 Stellen live, bisher 22; neu 0, weggefallen 3, geändert 0, nicht im Filter 4
RBI: 14 Stellen live, bisher 7; neu 2, weggefallen 0, geändert 0, nicht im Filter 5
manual:AT-Banken: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AT-Banken: 27 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + rbi-1380340357 | Head of Group Cost & Real Estate Management (f/m/x) | f – | pd – | p 0
```
### big4
```
Deloitte: 116 Stellen live, bisher 116; neu 5, weggefallen 5, geändert 0
EY: 46 Stellen live, bisher 42; neu 1, weggefallen 0, geändert 0, nicht im Filter 3
KPMG: 69 Stellen live, bisher 62; neu 3, weggefallen 0, geändert 0, nicht im Filter 4
PwC: 54 Stellen live, bisher 52; neu 2, weggefallen 0, geändert 0
manual:Big 4: 8 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Big 4: 270 ersetzt, davon neu 3 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + deloitte-744000167614766 | Personalverrechner:innen (all genders) Schwerpunkt KMUs | f – | pd 2026-12-17 | p 1  
   + ey-1466706533 | Tax Advisor I Steuerberater:in | Unternehmensbesteuerung & Familienunt | f – | pd – | p 1  
   + kpmg-1179 | Berufseinsteiger:in - Global Mobility Services 1 | f – | pd 2026-12-16 | p 1
```
### ai
```
26 passende Stellen
# ai: aktuell 26, bekannt 22, ausgeschlossen 3, neu 1, weggefallen 0
ai: 0 entfernt (→ history.json), ls=2026-12-17 für 22
ai: 1 hinzugefügt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + https://jobs.ashbyhq.com/openai/46703db4-6023-4ac6-93a8-22dc95009945 | Software Engineer, Integrity Foundations - London | f – | pd 2026-12-16 | p 0
```
### krypto
```
105 passende Stellen
# krypto: aktuell 105, bekannt 95, ausgeschlossen 9, neu 5, weggefallen 4
krypto: 4 entfernt (→ history.json), ls=2026-12-17 für 91
krypto: 5 hinzugefügt, davon neu 5 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + https://job-boards.eu.greenhouse.io/bitpanda/jobs/5079306101 | Senior Account Manager, Partner Success | f – | pd 2026-12-15 | p 0  
   + https://job-boards.eu.greenhouse.io/bybit/jobs/4988000101 | [EU] AML Specialist, KYB | f – | pd 2026-10-08 | p 2  
   + https://job-boards.greenhouse.io/okx/jobs/8038802003 | Head of Compliance, UK (SMF16) | f – | pd 2026-12-15 | p 1  
   + https://job-boards.greenhouse.io/okx/jobs/8237348003 | Chief Compliance Officer, OKX's Planned Trust Charter Bank | f – | pd 2026-12-16 | p 2  
   + https://jobs.ashbyhq.com/elliptic/de30be24-eaa8-474c-81d3-28998b19b305 | Senior Investigator / Analyst | f – | pd 2026-12-15 | p 2
```
### fintech
```
146 passende Stellen
# fintech: aktuell 146, bekannt 134, ausgeschlossen 14, neu 14, weggefallen 16
fintech: 16 entfernt (→ history.json), ls=2026-12-17 für 118
fintech: 14 hinzugefügt, davon neu 14 (wieder aufgetaucht 0), Neu-Ausschreibungen 2, Daueraufrufe 0
   + https://job-boards.greenhouse.io/monzo/jobs/8476088 | Associate Lead Fincrime Analyst | f – | pd 2026-12-16 | p 0  
   + https://job-boards.greenhouse.io/monzo/jobs/8493925 | Compliance Advisory Manager - Investments | f – | pd 2026-12-16 | p 1  
   + https://job-boards.greenhouse.io/monzo/jobs/8494043 | Risk and Operational Controls Lead, 6 Month Fixed Term Contract | f – | pd 2026-12-16 | p 1  
   + https://job-boards.greenhouse.io/monzo/jobs/8494473 | Compliance Advisory Manager - Payments and Digital Assets | f – | pd 2026-12-16 | p 1  
   + https://jobs.smartrecruiters.com/Wise/744000167214277 | Senior Product Compliance Manager - FinCrime Risk Assessment | f – | pd 2026-12-15 | p 1  
   + https://jobs.smartrecruiters.com/Wise/744000167227649 | AI Implementation Manager [KYC & KYB] | f – | pd 2026-12-15 | p 2  
   + https://jobs.smartrecruiters.com/Wise/744000167438609 | Senior Software Engineer- Risk & Control Governance team | f – | pd 2026-12-16 | p 1  
   + https://jobs.smartrecruiters.com/Wise/744000167443599 | Design Director - Global KYC & Onboarding | f – | pd 2026-12-16 | p 2  
   + https://jobs.smartrecruiters.com/Wise/744000167534824 | Senior Software Engineer II - Risk Control & Governance | f – | pd 2026-12-17 | p 1 | rp 2026-12-04 
   + https://n26.com/en-eu/careers/positions/8456811?gh_jid=8456811 | Senior Fraud Risk Management Analyst | f – | pd 2026-12-15 | p 1  
   + https://n26.com/en-eu/careers/positions/8494459?gh_jid=8494459 | ICT GRC – Risk & Compliance Manager | f – | pd 2026-12-16 | p 1  
   + https://stripe.com/jobs/search?gh_jid=8477968 | Fraud Strategist | f – | pd 2026-12-16 | p 1  
   + https://stripe.com/jobs/search?gh_jid=8485426 | International People Risk & Compliance Lead | f – | pd 2026-12-16 | p 1  
   + https://stripe.com/jobs/search?gh_jid=8486948 | Payments Fraud Investigator | f – | pd 2026-12-15 | p 2 | rp 2026-01-26
```
### coinfinity
```
Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
krypto-manual: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```

## finalize
```
WARNUNG eu-interpreter-3_en: pd 2026-12-16 nach fs 2026-12-11
Veröffentlichungsdatum je Rubrik (pd / pv / ohne): {'AI-Unternehmen': '23/0/0', 'AK Wien': '0/0/6', 'ASFINAG': '0/0/15', 'AT-Banken': '0/0/27', 'BRZ': '49/0/0', 'Big 4': '227/0/43', 'Bund': '140/0/0', 'E-Control': '0/0/2', 'EU': '136/14/18', 'FMA': '7/0/0', 'FinTech & RegTech': '132/0/0', 'Internationale Org.': '14/0/18', 'Krypto-Firmen': '96/0/3', 'ORF': '0/0/8', 'OeNB': '7/0/0', 'RTR': '0/0/4', 'Schienen-Control': '0/0/1', 'Sozialversicherung': '46/0/46', 'Statistik Austria': '0/0/5', 'VERBUND': '0/0/40', 'Wien Holding': '0/0/15', 'Wien · Gesundheitsverbund': '18/0/0', 'Wien · Magistrat': '28/0/0', 'Wien · Wiener Wohnen': '2/0/0', 'Wiener Stadtwerke': '71/0/0', 'Wohnen & Immobilien': '26/0/13', 'ÖBB': '18/0/307', 'Österreichische Post': '0/0/84'}
Daueraufrufe 14 | Neu-Ausschreibungen (rp) 5 | ohne ls 0
Gesamt 1709 {'Wien · Gesundheitsverbund': 18, 'Wien · Magistrat': 28, 'Wien · Wiener Wohnen': 2, 'Bund': 140, 'EU': 168, 'AI-Unternehmen': 23, 'Krypto-Firmen': 99, 'FinTech & RegTech': 132, 'FMA': 7, 'OeNB': 7, 'E-Control': 2, 'RTR': 4, 'Statistik Austria': 5, 'Schienen-Control': 1, 'Internationale Org.': 32, 'Wohnen & Immobilien': 39, 'Wiener Stadtwerke': 71, 'Wien Holding': 15, 'BRZ': 49, 'ÖBB': 325, 'ASFINAG': 15, 'Österreichische Post': 84, 'VERBUND': 40, 'ORF': 8, 'Sozialversicherung': 92, 'AK Wien': 6, 'AT-Banken': 27, 'Big 4': 270}
Neu an diesem Tag (fs=2026-12-17): 91 neu {'Bund': 12, 'Wien · Gesundheitsverbund': 1, 'Wien · Magistrat': 5, 'EU': 11, 'OeNB': 1, 'Internationale Org.': 8, 'Wiener Stadtwerke': 3, 'Wien Holding': 2, 'BRZ': 3, 'ÖBB': 9, 'ASFINAG': 1, 'Österreichische Post': 9, 'ORF': 1, 'Sozialversicherung': 2, 'AT-Banken': 1, 'Big 4': 3, 'AI-Unternehmen': 1, 'Krypto-Firmen': 4, 'FinTech & RegTech': 14} | zusätzlich neu erfasst (ältere Veröffentlichung): 1
Profilbezug p≥1 gesamt 394, davon p=2 73
Duplikate [] | unvollständig [] | Frist abgelaufen aber noch online: 0
```
