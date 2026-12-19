# Tageslauf 2026-12-19

- Quellen: 39, davon übersprungen: 3
- finalize: ok
- Dauer der Abrufe: 568 s

## Übersprungene Quellen (Daten unverändert)

### wohnen
```
Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert):
BIG: HTTP 403 bei https://jobs.big.at/Jobs/1?lang=ger&Reset=G
---
GESIBA: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
Wiener Wohnen Hausbetreuung: 11 Stellen live, bisher 11; neu 0, weggefallen 0, geändert 0
WrWKS: 15 Stellen live, bisher 8; neu 0, weggefallen 0, geändert 0, nicht im Filter 7
SOZIALBAU: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ÖSW: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
IMV Immobilien: 16 Stellen live, bisher 16; neu 0, weggefallen 0, geändert 0
Rustler Gruppe: 11 Stellen live, bisher 11; neu 0, weggefallen 0, geändert 0
BWSG: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
Heimat Österreich: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
CA Immo: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
manual:Wohnen & Immobilien: 69 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 1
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
| bund | ok | 10 | Liste: 252 Stellen, #total	252 |
| wien | ok | 96 | Liste: 191 von 191 Stellen |
| eu | ok | 7 | Liste: 132 Stellen; #total	133 / #excluded	1 / # gemeldet 136, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/16/0 |
| ezb | ok | 8 | ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0 |
| eib | ok | 11 | eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json) |
| eu-extra | ok | 38 | ESMA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0 |
| fma | ok | 2 | FMA: 4 Stellen live, bisher 5; neu 0, weggefallen 1, geändert 0 |
| oenb | ok | 1 | OeNB: 7 Stellen live, bisher 7; neu 0, weggefallen 0, geändert 0 |
| e-control | ok | 1 | E-Control: 3 Stellen live, bisher 2; neu 1, weggefallen 0, geändert 0 |
| rtr | ok | 1 | RTR: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| statistik | ok | 1 | Statistik Austria: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0 |
| oebfa | ok | 1 | OeBFA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| schienen-control | ok | 1 | Schienen-Control: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0 |
| int-org | ok | 36 | UN Wien: 18 Stellen live, bisher 16; neu 2, weggefallen 0, geändert 0 |
| wohnen | übersprungen | 48 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| wiener-stadtwerke | ok | 2 | Wiener Stadtwerke: 69 Stellen live, bisher 69; neu 2, weggefallen 2, geändert 0 |
| wien-holding | ok | 1 | Wien Holding: 16 Stellen live, bisher 16; neu 1, weggefallen 1, geändert 0 |
| brz | ok | 2 | BRZ: 47 Stellen live, bisher 46; neu 1, weggefallen 0, geändert 0 |
| oebb | ok | 8 | ÖBB: 332 Stellen live, bisher 325; neu 12, weggefallen 5, geändert 0 |
| asfinag | ok | 11 | ASFINAG: 18 Stellen live, bisher 16; neu 2, weggefallen 0, geändert 0 |
| post | ok | 6 | Post & bank99: 430 Stellen live, bisher 82; neu 3, weggefallen 2, geändert 0, nicht im Filter 347 |
| verbund | ok | 1 | VERBUND: 40 Stellen live, bisher 41; neu 0, weggefallen 1, geändert 0 |
| orf | übersprungen | 129 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| flughafen-wien | ok | 5 | Flughafen Wien (VIE): 24 Stellen live, bisher 25; neu 0, weggefallen 1, geändert 0 |
| omv | ok | 5 | OMV: 15 Stellen live, bisher 14; neu 2, weggefallen 1, geändert 0 |
| a1 | ok | 1 | A1 Telekom Austria: 46 Stellen live, bisher 46; neu 0, weggefallen 0, geändert 0 |
| lotterien | ok | 2 | Österr. Lotterien / Casinos Austria: 72 Stellen live, bisher 73; neu 2, weggefallen 3, geändert 0 |
| evn | ok | 1 | EVN: 29 Stellen live, bisher 29; neu 0, weggefallen 0, geändert 0 |
| oesd | ok | 1 | Österr. Staatsdruckerei (OeSD): 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| muenze | ok | 1 | Münze Österreich: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0 |
| sozialversicherung | übersprungen | 6 | Teil-Quellen übersprungen (Daten dort unverändert, Rest aktualisiert): |
| ak-wien | ok | 2 | AK Wien: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0 |
| at-banken | ok | 2 | Erste Group: 24 Stellen live, bisher 19; neu 1, weggefallen 0, geändert 0, nicht im Filter 4 |
| big4 | ok | 86 | Deloitte: 112 Stellen live, bisher 107; neu 5, weggefallen 0, geändert 0 |
| ai | ok | 2 | 28 passende Stellen |
| krypto | ok | 3 | 102 passende Stellen |
| fintech | ok | 2 | 146 passende Stellen |
| coinfinity | ok | 0 | Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0 |
| gehaelter | ok | 29 | Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok / Skalen-Gehälter: UN=36, UNIDO=7, EU=132, EZB=14, OSZE=6 / Details: 10 geprüft (Intl +2, AT +5) / Gesamt mit Gehalt: 1145/1962 |

## Details

### bund
```
Liste: 252 Stellen, #total	252
# bund: aktuell 252, bekannt 142, ausgeschlossen 118, neu 4, weggefallen 12
bund: 12 entfernt (→ history.json), ls=2026-12-19 für 130
bund: 3 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
bund: 1 hinzugefügt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 0050568463D31FD1BEDA32FAB5134000 | Sekretariatskraft (Assistenz) in der Schulpsychologie und Schulärztlic | f 05.01.2027 | pd 2026-12-18 | p 0
bund: 0 aktualisiert
```
### wien
```
Liste: 191 von 191 Stellen
# wien: aktuell 191, bekannt 53, ausgeschlossen 133, neu 8, weggefallen 3
wien: 3 entfernt (→ history.json), ls=2026-12-19 für 50
wien: 5 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
wien: 3 hinzugefügt, davon neu 3 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + 60563 | Werkmeister*in HKLS | f 31.01.2027 | pd 2026-12-18 | p 0  
   + 60567 | Leitende*r MAB - Obduktionsassistent*in | f 08.01.2027 | pd 2026-12-18 | p 0  
   + 60575 | Referent*in für die Stellenplanung | f 23.12.2026 | pd 2026-12-18 | p 0
wien: 0 aktualisiert
```
### eu
```
Liste: 132 Stellen; #total	133 | #excluded	1 | # gemeldet 136, davon abgelaufen/unsichtbar 3, je Seite 17/20/20/20/20/20/16/0
# eu: aktuell 132, bekannt 129, ausgeschlossen 8, neu 6, weggefallen 11
eu: 11 entfernt (→ history.json), ls=2026-12-19 für 118
eu: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eu: 5 hinzugefügt, davon neu 5 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + administrative-agent-37_en | Administrative Agent - Secretary to the Childcare Services | f 08.01.2027 | pd 2026-12-18 | p 0  
   + corporate-applications-senior-specialist_en | Corporate Applications Senior Specialist | f 25.01.2027 | pd 2026-12-18 | p 0  
   + information-specialist-economics-and-political-social-sciences_en | Information Specialist for Economics and Political & Social Sciences - | f 14.01.2027 | pd 2026-12-18 | p 0  
   + linguist-assistant-0_en | Linguist Assistant | f 11.01.2027 | pd 2026-12-18 | p 0  
   + operational-analyst-0_en | Operational Analyst | f 31.01.2027 | pd 2026-12-18 | p 2
eu: 1 aktualisiert
   secretary-37_en | Secretary | f 22.12.2026 → 06.01.2027
```
### ezb
```
ecb: 14 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### eib
```
eib: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eib: 24 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + eib-112019 | Head of Social Media and Audiovisual Division | f 12.01.2027 | pd 2026-12-18 | p 0
```
### eu-extra
```
ESMA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
Europol: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ESM: 4 Stellen live, bisher 3; neu 1, weggefallen 0, geändert 0
EPPO: 2 Stellen live, bisher 0; neu 2, weggefallen 0, geändert 0
FRA: 0 Stellen live, bisher 0; neu 0, weggefallen 0, geändert 0
AMLA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
EBA: 2 Stellen live, bisher 2; neu 0, weggefallen 0, geändert 0
EIOPA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
SRB: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
ACER: 6 Stellen live, bisher 6; neu 0, weggefallen 0, geändert 0
ENISA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
eu-LISA: 5 Stellen live, bisher 5; neu 0, weggefallen 0, geändert 0
eu-extra: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
eu-extra: 25 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 2
   + eppo-head-operations-department-en | Head of Operations Department | f – | pd – | p 0  
   + eppo-operational-analyst-en | Operational Analyst | f – | pd – | p 0
```
### fma
```
FMA: 4 Stellen live, bisher 5; neu 0, weggefallen 1, geändert 0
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
UN Wien: 18 Stellen live, bisher 16; neu 2, weggefallen 0, geändert 0
UNIDO: 8 Stellen live, bisher 7; neu 1, weggefallen 0, geändert 0
OPEC Fund: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
OSZE: 9 Stellen live, bisher 8; neu 3, weggefallen 2, geändert 0
IAEA: 14 Stellen live, bisher 9; neu 5, weggefallen 0, geändert 0
CTBTO: 10 Stellen live, bisher 10; neu 0, weggefallen 0, geändert 0
ICMPD: 4 Stellen live, bisher 4; neu 0, weggefallen 0, geändert 0
OPEC Sekretariat: nicht abgerufen (Cloudflare-WAF (HTTP 403 auf Cloud-IPs)); 0 Einträge unverändert
EPO: 4 Stellen live, bisher 0; neu 4, weggefallen 0, geändert 0
IIASA: 1 Stellen live, bisher 1; neu 0, weggefallen 0, geändert 0
manual:Internationale Org.: 9 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Internationale Org.: 62 ersetzt, davon neu 6 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + un-289852 | Consultant International Trade Law (CLOUT) | f 29.12.2026 | pd 2026-12-18 | p 0  
   + osce-local-trainer-on-media-5211 | Local Trainer on Media | f – | pd – | p 0  
   + osce-deputy-head-office-of-strategic-co-ordination-s3-5210 | Deputy Head, Office of Strategic Co-ordination (S3) | f – | pd – | p 0  
   + epo-22665 | Digital Content and Outreach Coordinator | f – | pd 2026-12-18 | p 0  
   + epo-22638 | Policy Advisor for EU Affairs | f – | pd 2026-12-18 | p 0  
   + epo-22639 | Business Analyst, Economics and Patent Intelligence | f – | pd 2026-12-18 | p 0
```
### wiener-stadtwerke
```
Wiener Stadtwerke: 69 Stellen live, bisher 69; neu 2, weggefallen 2, geändert 0
manual:Wiener Stadtwerke: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Wiener Stadtwerke: 68 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + wstw-28518 | Facharbeiterinnen (w/m/d) für die Telefonwerkstätte | f – | pd 2026-11-25 | p 0
```
### wien-holding
```
Wien Holding: 16 Stellen live, bisher 16; neu 1, weggefallen 1, geändert 0
manual:Wien Holding: 16 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + wh-3554 | Multimedia-Redakteur*in (m/w/d) | f – | pd – | p 0
```
### brz
```
BRZ: 47 Stellen live, bisher 46; neu 1, weggefallen 0, geändert 0
manual:BRZ: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:BRZ: 46 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### oebb
```
ÖBB: 332 Stellen live, bisher 325; neu 12, weggefallen 5, geändert 0
manual:ÖBB: 5 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ÖBB: 327 ersetzt, davon neu 7 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + oebb-2890c14c-68a4-490d-baaa-4ebf4f78495a | Baumanger für Elektrotechnik Anlagen (50Hz) - Junior Spezialist:in | f – | pd – | p 0  
   + oebb-315e88b5-f714-489d-91d3-61b51c53d427 | Gebäude-, Liegenschafts- und Bahnhofsbetreuer:in vor Ort | f – | pd – | p 0  
   + oebb-515aef3a-7070-44a7-8d97-0fb261f58475 | Senior Spezialist:in UX/UI für Kundeninformation | f – | pd – | p 0  
   + oebb-b3b0377b-05db-41e5-ace1-ab976532f161 | Junior Controller:in | f – | pd – | p 0  
   + oebb-6d98dc78-f6f0-4e4f-a24b-266059523dea | Schlosser:in/Metalltechniker:in im Metallbau für Bahnanlagen | f – | pd – | p 0  
   + oebb-c4f77a6b-d23a-4769-a811-0b116b733299 | Senior Mitarbeiter:in Sicherheitsmanagement – Risiko- & Resilienzmanag | f – | pd – | p 0  
   + oebb-4ed78249-5295-4631-8beb-e7e95266ca87 | Reiseberater:in Quereinstieg, Steiermark (Vollzeit) | f – | pd – | p 0
```
### asfinag
```
ASFINAG: 18 Stellen live, bisher 16; neu 2, weggefallen 0, geändert 0
manual:ASFINAG: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:ASFINAG: 16 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### post
```
Post & bank99: 430 Stellen live, bisher 82; neu 3, weggefallen 2, geändert 0, nicht im Filter 347
manual:Österreichische Post: 2 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Österreichische Post: 81 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + post-1467683133 | Jurist*in in Compliance (w/m/d) | f – | pd – | p 1
```
### verbund
```
VERBUND: 40 Stellen live, bisher 41; neu 0, weggefallen 1, geändert 0
manual:VERBUND: 40 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### flughafen-wien
```
Flughafen Wien (VIE): 24 Stellen live, bisher 25; neu 0, weggefallen 1, geändert 0
manual:Flughafen Wien: 24 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### omv
```
OMV: 15 Stellen live, bisher 14; neu 2, weggefallen 1, geändert 0
manual:OMV: 15 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + omv-1442187833 | 6-Month Internship in IT & IT Projects (gn) | f – | pd 2026-12-19 | p 0  
   + omv-1467780433 | Expert Compliance (parental leave replacement for ~15 months) (gn) | f – | pd 2026-12-18 | p 1
```
### a1
```
A1 Telekom Austria: 46 Stellen live, bisher 46; neu 0, weggefallen 0, geändert 0
manual:A1 Telekom Austria: 46 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### lotterien
```
Österr. Lotterien / Casinos Austria: 72 Stellen live, bisher 73; neu 2, weggefallen 3, geändert 0
manual:Lotterien & Casinos: 72 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + lot-875841 | Service Supervisor:in (all genders) | f – | pd 2026-12-18 | p 1  
   + lot-875696 | Chef de Partie (all genders) | f – | pd 2026-12-18 | p 0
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
Erste Group: 24 Stellen live, bisher 19; neu 1, weggefallen 0, geändert 0, nicht im Filter 4
RBI: 16 Stellen live, bisher 10; neu 1, weggefallen 0, geändert 0, nicht im Filter 5
manual:AT-Banken: 1 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:AT-Banken: 30 ersetzt, davon neu 1 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + erste-1467881833 | Department Head Leasing and Factoring Solutions (all humans) | f – | pd – | p 0
```
### big4
```
Deloitte: 112 Stellen live, bisher 107; neu 5, weggefallen 0, geändert 0
EY: 37 Stellen live, bisher 48; neu 1, weggefallen 15, geändert 0, nicht im Filter 3, vorgemerkt 15 (nur 37/48 (< 85%, 2-Tage-Prüfung))
KPMG: 68 Stellen live, bisher 63; neu 3, weggefallen 2, geändert 0, nicht im Filter 4
PwC: 52 Stellen live, bisher 50; neu 2, weggefallen 0, geändert 0
manual:Big 4: 9 ausgeschlossene Stellen ignoriert (→ /home/runner/work/Stellenausschreiben/Stellenausschreiben/pipeline/excluded.json)
manual:Big 4: 268 ersetzt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + deloitte-744000167849950 | AI Prozess Manager:in (all genders) | f – | pd 2026-12-18 | p 1  
   + kpmg-1181 | SAP (Junior) Consultant Enterprise Asset Management - PM / QM / CS / M | f – | pd 2026-12-18 | p 0
```
### ai
```
28 passende Stellen
# ai: aktuell 28, bekannt 23, ausgeschlossen 3, neu 2, weggefallen 0
ai: 0 entfernt (→ history.json), ls=2026-12-19 für 23
ai: 2 hinzugefügt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + https://jobs.ashbyhq.com/Perplexity/b36dddf5-83e6-465a-8009-01c32e284c44 | Member of Technical Staff (Software Engineer, Privacy) | f – | pd 2026-12-03 | p 0  
   + https://jobs.ashbyhq.com/mistral.ai/ecd7ff4c-3eb4-4671-8989-f8dc429520c9 | Product Manager, Fraud & Trust | f – | pd 2026-12-18 | p 1
```
### krypto
```
102 passende Stellen
# krypto: aktuell 102, bekannt 95, ausgeschlossen 9, neu 2, weggefallen 4
krypto: 4 entfernt (→ history.json), ls=2026-12-19 für 91
krypto: 2 hinzugefügt, davon neu 2 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
   + https://job-boards.eu.greenhouse.io/bitpanda/jobs/5047568101 | Product Manager | f – | pd 2026-11-24 | p 0  
   + https://job-boards.eu.greenhouse.io/bybit/jobs/5083457101 | Global Sanctions Expert | f – | pd 2026-12-18 | p 2
```
### fintech
```
146 passende Stellen
# fintech: aktuell 146, bekannt 129, ausgeschlossen 13, neu 8, weggefallen 4
fintech: 4 entfernt (→ history.json), ls=2026-12-19 für 125
fintech: 8 hinzugefügt, davon neu 8 (wieder aufgetaucht 0), Neu-Ausschreibungen 1, Daueraufrufe 0
   + https://job-boards.greenhouse.io/monzo/jobs/8498522 | Senior FinCrime & Fraud Analyst | f – | pd 2026-12-18 | p 1  
   + https://job-boards.greenhouse.io/monzo/jobs/8500417 | Lead Financial Crime Analyst, Transaction Monitoring (12-month Fixed T | f – | pd 2026-12-18 | p 2  
   + https://jobs.smartrecruiters.com/ScalableGmbH/744000167879379 | KYC Operations Expert (m/w/d) - deutschsprachig | f – | pd 2026-12-18 | p 2  
   + https://jobs.smartrecruiters.com/Wise/744000167878905 | Product Compliance Lead - Remediation | f – | pd 2026-12-18 | p 1 | rp 2026-11-27 
   + https://jobs.smartrecruiters.com/Wise/744000167895099 | Engineering Lead - Fincrime (AUP) | f – | pd 2026-12-18 | p 0  
   + https://jobs.smartrecruiters.com/Wise/744000167900114 | Product Compliance and Risk Manager - Account Integrity | f – | pd 2026-12-18 | p 1  
   + https://jobs.smartrecruiters.com/Wise/744000167900889 | Product Compliance and Risk Manager - Send Scam Prevention | f – | pd 2026-12-18 | p 1  
   + https://stripe.com/jobs/search?gh_jid=8178563 | Risk Partnerships Manager, Banking | f – | pd 2026-09-09 | p 1
```
### coinfinity
```
Coinfinity: 3 Stellen live, bisher 3; neu 0, weggefallen 0, geändert 0
krypto-manual: 3 ersetzt, davon neu 0 (wieder aufgetaucht 0), Neu-Ausschreibungen 0, Daueraufrufe 0
```
### gehaelter
```
Skalen: fx: ok, un_pd: ok, un_pa: ok, un_gs_vienna: ok, eu: ok, ecb: ok | Skalen-Gehälter: UN=36, UNIDO=7, EU=132, EZB=14, OSZE=6 | Details: 10 geprüft (Intl +2, AT +5) | Gesamt mit Gehalt: 1145/1962
```

## finalize
```
White-/Blue-Collar: White=1579 | Gemischt=68 | Blue=315
Veröffentlichungsdatum je Rubrik (pd / pv / ohne): {'A1 Telekom Austria': '0/0/46', 'AI-Unternehmen': '25/0/0', 'AK Wien': '0/0/6', 'ASFINAG': '0/0/16', 'AT-Banken': '0/0/30', 'BRZ': '46/0/0', 'Big 4': '220/0/48', 'Bund': '131/0/0', 'E-Control': '0/0/2', 'EU': '143/13/30', 'EVN': '29/0/0', 'FMA': '4/0/0', 'FinTech & RegTech': '133/0/0', 'Flughafen Wien': '0/0/24', 'Internationale Org.': '34/0/28', 'Krypto-Firmen': '93/0/3', 'Lotterien & Casinos': '72/0/0', 'OMV': '15/0/0', 'ORF': '0/0/9', 'OeNB': '7/0/0', 'RTR': '0/0/3', 'Schienen-Control': '0/0/1', 'Sozialversicherung': '47/0/46', 'Statistik Austria': '0/0/4', 'VERBUND': '0/0/40', 'Wien Holding': '0/0/16', 'Wien · Gesundheitsverbund': '23/0/0', 'Wien · Magistrat': '28/0/0', 'Wien · Wiener Wohnen': '2/0/0', 'Wiener Stadtwerke': '68/0/0', 'Wohnen & Immobilien': '49/0/20', 'ÖBB': '18/0/309', 'Österreichische Post': '0/0/81'}
Daueraufrufe 16 | Neu-Ausschreibungen (rp) 7 | ohne ls 0
Gesamt 1962 {'Wien · Gesundheitsverbund': 23, 'Wien · Magistrat': 28, 'Wien · Wiener Wohnen': 2, 'Bund': 131, 'EU': 186, 'AI-Unternehmen': 25, 'Krypto-Firmen': 96, 'FinTech & RegTech': 133, 'FMA': 4, 'OeNB': 7, 'E-Control': 2, 'RTR': 3, 'Statistik Austria': 4, 'Schienen-Control': 1, 'Internationale Org.': 62, 'Wohnen & Immobilien': 69, 'Wiener Stadtwerke': 68, 'Wien Holding': 16, 'BRZ': 46, 'ÖBB': 327, 'ASFINAG': 16, 'Österreichische Post': 81, 'VERBUND': 40, 'ORF': 9, 'Flughafen Wien': 24, 'OMV': 15, 'A1 Telekom Austria': 46, 'Lotterien & Casinos': 72, 'EVN': 29, 'Sozialversicherung': 93, 'AK Wien': 6, 'AT-Banken': 30, 'Big 4': 268}
Neu an diesem Tag (fs=2026-12-19): 43 neu {'Bund': 1, 'Wien · Gesundheitsverbund': 3, 'EU': 8, 'Internationale Org.': 6, 'Wien Holding': 1, 'ÖBB': 7, 'Österreichische Post': 1, 'OMV': 2, 'Lotterien & Casinos': 2, 'AT-Banken': 1, 'Big 4': 2, 'AI-Unternehmen': 1, 'Krypto-Firmen': 1, 'FinTech & RegTech': 7} | zusätzlich neu erfasst (ältere Veröffentlichung): 4
Profilbezug p≥1 gesamt 394, davon p=2 77
Duplikate [] | unvollständig [] | Frist abgelaufen aber noch online: 0
```
