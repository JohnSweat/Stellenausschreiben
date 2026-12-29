# Runbook: tägliche Aktualisierung „Offene Stellen: EU und öffentlicher Dienst“

Artifact-Slug: `5082cd07-ef79-4231-b807-ea112dafef20`
Dateien im Artifact: `index.html` (Seite), `jobs.json` (alle Stellen), `pipeline/tool.py`, `pipeline/RUNBOOK.md`, `pipeline/history.json` (weggefallene Stellen der letzten 180 Tage).
Sprache aller Meldungen an den Nutzer: Deutsch.

> **Seit 15.12.2026 läuft der Tageslauf automatisch und ohne KI** im privaten Repository `JohnSweat/Stellenausschreiben` (GitHub Actions).
> Die Abschnitte 0–11 beschreiben den bisherigen Ablauf von Hand im Browser. Sie gelten weiter als Referenz:
> Die Skripte in `pipeline/fetch/` setzen genau diese Schritte um. Abschnitt 12 beschreibt die Automatik.

## Grundsätze
- `jobs.json` ist die einzige Datenquelle. Jede Quelle wird per **Diff** aktualisiert: aktuelle Liste (Schlüssel + Frist) holen → `tool.py diff` → Details nur für neue Stellen holen → `tool.py prune` + `tool.py add` → `tool.py update` (übernimmt geänderte Fristen, z. B. Fristverlängerungen, in bestehende Datensätze).
- Listen-Dateien (`cur_*.tsv`): je Zeile `Schlüssel<TAB>Frist[<TAB>Titel[<TAB>Ort]]`; die erste Zeile `#total<TAB>N` ist die von der Quelle gemeldete Gesamtzahl (Bund, Wien, EU). `diff`, `prune` und `update` lesen dieselbe Datei (das alte Format „Schlüssel mit Komma getrennt“ geht für diff weiterhin).
- Die Portale sind nur über den **Browser im Claude-Desktop-App** (Tools `…Claude_Browser__…`) erreichbar; die Shell hat kein Netz, WebFetch ist für jobs.wien.gv.at gesperrt. Ist der Browser nicht erreichbar: **nichts veröffentlichen**, dem Nutzer per SendUserMessage melden („Computer/Desktop-App war nicht erreichbar“) und beenden.
- Scheitert eine einzelne Quelle (Fehler, leere oder auffällig kurze Liste): diese Quelle **überspringen** (kein prune), die anderen weiter aktualisieren, im Bericht nennen. `tool.py prune` bricht selbst ab, wenn die neue Liste < 85 % der bekannten ist oder – bei Bund, Wien, EU – nicht genau der gemeldeten Gesamtzahl (`#total`) entspricht; fehlt `#total` dort, bricht prune ebenfalls ab. Dann **nicht** mit `--force` drüberfahren, sondern die Liste neu holen; nur bei belegtem echtem Rückgang (Quelle zeigt selbst so wenige Stellen) `--force` verwenden und das im Bericht nennen.
- Nichts erfinden. Felder, die nicht ermittelt werden können, leer lassen. Das gilt besonders für das Veröffentlichungsdatum `pd`: nur übernehmen, was die Quelle selbst angibt (Abschnitt 10).
- Neue Stellen bringen ihr Veröffentlichungsdatum gleich mit: Die Snippets unten liefern es als zusätzliches Feld, `tool.py add/replace` übernimmt es. Ältere Snippet-Ausgaben ohne dieses Feld funktionieren weiter (dann bleibt `pd` leer).
- Snippets sind JavaScript für `javascript_tool` (Rückgabewert = letzter Ausdruck). Lange Aufgaben im Hintergrund starten und den Status abfragen (Timeouts vermeiden).
- Ausgaben der Snippets mit dem Write-Tool 1:1 in Dateien schreiben (z. B. `cur_bund.tsv`, `new_bund.jsonl`). Lange Listen gegen Abschreibfehler prüfen: Ausgabe im Tab in einer Variablen halten (z. B. `window.L=…+'\n'`), dort SHA-256 bilden (`[...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(L)))].map(b=>b.toString(16).padStart(2,'0')).join('')`) und mit `sha256sum datei` vergleichen.

## 0 Vorbereitung
1. `get_artifact` → `version` merken (base_version für das Veröffentlichen).
2. `read_file` mit `paths: ["jobs.json","index.html","pipeline/tool.py","pipeline/history.json"]` und die gelieferten Dateien in ein Arbeitsverzeichnis kopieren (`jobs.json`, `index.html`, `tool.py`, `history.json` – alle vier direkt ins Arbeitsverzeichnis). Alle Befehle dort ausführen: `python3 tool.py …`. Fehlt `history.json`, mit `[]` anlegen.
3. Browser: einen Tab öffnen (`preview_start` mit URL oder `navigate`).
4. Datum des Laufs für alle Befehle setzen: `export RUNDATE=<heute als YYYY-MM-DD>` (bzw. jedem Befehl `RUNDATE=… ` voranstellen). Neue Stellen erhalten dadurch `fs=<heute>` (wieder aufgetauchte Schlüssel aus `history.json` behalten ihr altes `fs`). Die Rubrik „Neu“ der Seite zeigt Stellen mit `fs` im Zeitraum, deren `pd` höchstens 7 Tage vor `fs` liegt (oder die kein `pd` haben); ältere Inserate, die erst jetzt erfasst wurden, tragen das Abzeichen „neu erfasst“. Nie `fs` bestehender Stellen ändern.

## 1 Bund (bund.jobboerse.gv.at)
Tab auf `https://bund.jobboerse.gv.at/sap/bc/jobs/#/` öffnen, 5 s warten.
LIST (GUID und Frist aus `EndDate` – `9999` = ohne Frist; erste Zeile Gesamtzahl):
```js
(async()=>{const r=await fetch('/sap/opu/odata/sap/ZGW_EREC_JOBSUCHE_SRV/Jobs?$format=json&$top=1000&$inlinecount=allpages',{headers:{Accept:'application/json'}});const j=await r.json();const R=j.d.results;const f=d=>{const m=/\d+/.exec(d||'');if(!m)return '';const t=new Date(+m[0]);if(t.getUTCFullYear()>=9999)return '9999';return String(t.getUTCDate()).padStart(2,'0')+'.'+String(t.getUTCMonth()+1).padStart(2,'0')+'.'+t.getUTCFullYear()};const M=new Map();R.forEach(x=>M.set(x.PinstGuid,x.PinstGuid+'\t'+f(x.EndDate)));return '#total\t'+j.d.__count+'\n'+[...M.values()].join('\n')})()
```
→ `cur_bund.tsv`; `python3 tool.py diff bund cur_bund.tsv` liefert die neuen GUIDs als JSON-Array.
DETAIL (NEW durch das Array ersetzen):
```js
(async()=>{const NEW=[/*GUIDs*/];const f=d=>{if(!d)return '';const m=/\d+/.exec(d);if(!m)return d;const t=new Date(+m[0]);return String(t.getUTCDate()).padStart(2,'0')+'.'+String(t.getUTCMonth()+1).padStart(2,'0')+'.'+t.getUTCFullYear()};const out=[];for(let i=0;i<NEW.length;i+=8){const part=await Promise.all(NEW.slice(i,i+8).map(async g=>{const r=await fetch(`/sap/opu/odata/sap/ZGW_EREC_JOBSUCHE_SRV/Jobs('${g}')?$format=json`,{headers:{Accept:'application/json'}});const x=(await r.json()).d;return [g,x.PostingHeader.replace(/\s+/g,' ').trim(),x.Department,f(x.EndDate),x.Zzdienstort,x.WorkingTime,x.FunctionalAreaTxt,x.EmplStartDate,x.ContractType,x.Limitation,x.RessortTxt,f(x.PublishedBegda)]}));out.push(...part)}return out.map(r=>JSON.stringify(r)).join('\n')})()
```
Das letzte Feld ist das Veröffentlichungsdatum (`PublishedBegda`, dd.mm.yyyy) → `pd`.
→ `new_bund.jsonl`; dann `python3 tool.py prune bund cur_bund.tsv`, `python3 tool.py add bund new_bund.jsonl` und `python3 tool.py update bund cur_bund.tsv` (Fristen bestehender Stellen; 9999 = „ohne Frist“; wer zusätzlich Titel und Ort nachführen will, hängt im Snippet `PostingHeader` und `Zzdienstort` als 3./4. Spalte an). Bund-Stellen ohne Frist, die seit mehr als 180 Tagen online sind (`pd`), wertet tool.py als Daueraufruf.

## 2 Stadt Wien (jobs.wien.gv.at)
Tab auf `https://jobs.wien.gv.at/stellenangebote/` öffnen, 4 s warten.
LIST starten (klickt sich im Hintergrund durch alle Seiten, ~1–2 min):
```js
(()=>{window.SW={};window.SWdone=false;window.SWlog=[];const read=()=>{document.querySelectorAll('table tr').forEach(tr=>{const a=tr.querySelector('a[href*="jobId="]');if(!a)return;const id=/jobId=(\d+)/.exec(a.href)[1];const td=[...tr.querySelectorAll('td')].map(x=>x.innerText.trim());SW[id]={id,t:a.innerText.trim(),td}})};const sleep=ms=>new Promise(r=>setTimeout(r,ms));(async()=>{for(let k=0;k<40&&!document.querySelector('table a[href*="jobId="]');k++)await sleep(500);read();for(let p=2;p<=40;p++){const nxt=[...document.querySelectorAll('[class*=pagin] a, [class*=pagin] button')].find(a=>a.innerText.trim()===String(p));if(!nxt){SWlog.push('ende '+p);break}const before=Object.keys(SW).length;nxt.click();for(let k=0;k<20;k++){await sleep(500);read();if(Object.keys(SW).length>before)break}await sleep(400);read();SWlog.push(p+':'+Object.keys(SW).length)}window.SWtotal=(document.body.innerText.match(/entsprechen:\s*(\d+)/)||[])[1];SWdone=true})();return 'gestartet'})()
```
Status (alle 20–30 s): `({done:SWdone,n:Object.keys(SW).length,total:window.SWtotal,log:SWlog.slice(-2)})`. Fertig, wenn `done:true` und `n` = `total`. (Das Snippet wartet bis zu 20 s, bis die Tabelle geladen ist; ist `n` trotzdem 0 oder kleiner als `total`, Seite neu laden und das Snippet erneut starten.)
Liste ausgeben (jobId und Frist; erste Zeile Gesamtzahl „entsprechen: N“):
`'#total\t'+window.SWtotal+'\n'+Object.values(SW).map(r=>r.id+'\t'+(r.td[1]||'').trim()).join('\n')` → `cur_wien.tsv`; `python3 tool.py diff wien cur_wien.tsv`.
DETAIL (NEW ersetzen; läuft im Hintergrund, danach Status `({done:!!window.SWDdone,n:Object.keys(SWD).length})`). Liest zusätzlich `datePosted` aus dem JSON-LD (`<script type="application/ld+json">`, JobPosting) der gerenderten Detailseite im iframe → Feld `pd`:
```js
(()=>{const NEW=[/*IDs als Strings*/];window.SWD={};window.SWDdone=false;const sleep=ms=>new Promise(r=>setTimeout(r,ms));const g=(t,l)=>{const m=new RegExp(l+'\\n([^\\n]*)').exec(t);return m?m[1].trim():''};const ld=doc=>{try{const o=[...doc.querySelectorAll('script[type="application/ld+json"]')].map(s=>{try{return JSON.parse(s.textContent)}catch(e){return null}}).find(o=>o&&o['@type']==='JobPosting');return o?(o.datePosted||''):null}catch(e){return null}};(async()=>{for(const id of NEW){const f=document.createElement('iframe');f.style.cssText='position:absolute;left:-9999px;width:800px;height:600px';f.src='/stellenangebote/details.html?jobId='+id;document.body.appendChild(f);let t='',pd=null;for(let k=0;k<30;k++){await sleep(500);try{t=f.contentDocument.body.innerText;pd=ld(f.contentDocument)}catch(e){}if(/Beschäftigungsausmaß/.test(t)&&pd!==null)break}const L=t.split('\n').map(x=>x.trim()).filter(Boolean);const bi=L.findIndex(x=>/^Befristungsdauer/i.test(x));const bd=bi<0?'':(L[bi].replace(/^Befristungsdauer:?\s*/i,'')||L[bi+1]||'');const uL=bd||L.find(x=>/befrist|Karenz|Dauer des Praktikums/i.test(x)&&x.length<120&&!/unbefrist/i.test(x)&&!/^(Vollzeit|Teilzeit)/i.test(x))||(L.find(x=>/unbefrist/i.test(x)&&x.length<120&&!/^(Vollzeit|Teilzeit)/i.test(x))?'unbefristet':'');const sM=/(Voraussichtlicher Beginn|Arbeitsbeginn|Dienstbeginn|Eintritt)[:\s]+([^\n]{3,40})/.exec(t);const s=sM&&!/kein Problem|wechselnden/.test(sM[0])?sM[2].trim():'';const row=SW[id]||{};SWD[id]={id,t:row.t||'',d:(row.td||[])[0]||'',f:g(t,'Bewerbungsfrist')||(row.td||[])[1]||'',o:g(t,'Dienstort')||(row.td||[])[2]||'',a:g(t,'Beschäftigungsausmaß'),m:g(t,'Arbeitsmodus'),s,u:uL.replace(/^Befristungsdauer:\s*/i,''),pd:pd||''};f.remove()}SWDdone=true})();return 'gestartet'})()
```
Hinweis: In `SW[id].td` ist die Reihenfolge Dienststelle, Frist, Dienstort (Titel steht im Link). Falls `t` leer ist, den Titel aus dem `<title>` der Detailseite holen. `pd` kommt als ISO-Zeitstempel (z. B. `2026-12-11T00:00:00+01:00`); `tool.py` macht daraus den Wiener Kalendertag. Ist `pd` leer, bleibt das Feld leer (nicht schätzen).
`u` (Befristung) kommt bevorzugt aus der Zeile „Befristungsdauer“; Zeilen, die mit „Vollzeit“/„Teilzeit“ beginnen, sind die Ausmaß-Zeile („Vollzeit …, befristetes Dienstverhältnis“) und werden für `u` nie verwendet.
Ausgabe: `Object.values(SWD).map(r=>JSON.stringify(r)).join('\n')` → `new_wien.jsonl`; dann `prune wien cur_wien.tsv`, `add wien new_wien.jsonl` und `update wien cur_wien.tsv` (Frist aus der Tabelle).

## 3 EU (eu-careers.europa.eu, ohne EZB)
Tab auf `https://eu-careers.europa.eu/jobs_en` öffnen.
LIST:
```js
(async()=>{const fd=s=>{const x=new Date((s||'').replace(/,.*$/,''));return isNaN(x)?'':String(x.getDate()).padStart(2,'0')+'.'+String(x.getMonth()+1).padStart(2,'0')+'.'+x.getFullYear()};let tot=null;const per=[];const P=s=>{const d=new DOMParser().parseFromString(s,'text/html');tot=tot||(d.body.textContent.match(/Jobs\s*\((\d+)\)/)||[])[1];return [...d.querySelectorAll('.eujmp-vacancy-result')].map(c=>({inst:c.querySelector('.eujmp-vacancy-result__top-meta li')?.innerText.trim()||'',h:c.querySelector('a').getAttribute('href'),f:fd(c.querySelector('time[datetime]')?.getAttribute('datetime'))}))};const all=[];for(let p=0;p<20;p++){const L=P(await (await fetch('/jobs_en?page='+p)).text());per.push(L.length);if(!L.length)break;all.push(...L)}window.EU=all;if(all.length&&!all.some(x=>x.f))throw new Error('EU-Liste: keine einzige Frist gelesen – Selektor prüfen');const hid=(+tot>20&&per[0]<20)?20-per[0]:0;const ecb=all.filter(x=>/European Central Bank/.test(x.inst));const keep=all.filter(x=>!/European Central Bank/.test(x.inst));return '#total\t'+(+tot-hid)+'\n#excluded\t'+ecb.length+'\n# gemeldet '+tot+', davon abgelaufen/unsichtbar '+hid+', je Seite '+per.join('/')+'\n'+keep.map(x=>[x.h.replace(/^\/jobs\//,''),x.f].join('\t')).join('\n')})()
```
→ `cur_eu.tsv` (Slug, Frist aus dem `<time>` der Liste; `#excluded` = EZB-Stellen, die über Abschnitt 4 kommen). `#total`: Die Zahl „Jobs (N)“ des Portals zählt bereits abgelaufene, nicht mehr abrufbare Stellen (Detailseite 403) noch mit; sie stehen wegen der Sortierung nach Frist am Anfang von Seite 1, die dann weniger als 20 Karten zeigt. Das Snippet zieht diese Lücke ab (Kommentarzeile zeigt gemeldete Zahl, Lücke und Karten je Seite); fehlen Karten auf späteren Seiten, stimmt `#total` nicht und prune bricht ab. `python3 tool.py diff eu cur_eu.tsv`.
DETAIL (NEW = Slugs; Tab auf `https://eu-careers.europa.eu/jobs_en` **ohne** Filter). Holt zusätzlich das Veröffentlichungsdatum aus dem öffentlichen RSS-Feed des Portals (`/node/244/rss_en`, Feld `pubDate`; der Feed liefert je Abruf nur die 30 neuesten Stellen, darum bei Bedarf je Institution gefiltert) → 12. Feld (YYYY-MM-DD) → `pd`:
```js
(async()=>{const NEW=[/*Slugs*/];const g=(t,l)=>{const m=new RegExp(l+':\\s*([^\\n]+)').exec(t);return m?m[1].trim():''};const ab=s=>{const m=/\(([^)]+)\)\s*$/.exec(s);return m?m[1]:s};const rssPD={};const rss=async q=>{const x=new DOMParser().parseFromString(await (await fetch('/node/244/rss_en'+(q||''))).text(),'text/xml');[...x.querySelectorAll('item')].forEach(i=>{const s=i.querySelector('link').textContent.replace(/^.*\/jobs\//,'');rssPD[s]=new Date(i.querySelector('pubDate').textContent).toLocaleDateString('sv-SE',{timeZone:'Europe/Vienna'})})};await rss('');const insts=[...(document.querySelector('#oe-list-pages-facets-form select[name^="open_vocabularies_eujmp_institution_agency"]')?.options||[])].map(o=>o.value);for(const v of insts){if(NEW.every(s=>rssPD[s]))break;await rss('?f%5B0%5D='+encodeURIComponent('eujmp_institution_agency_eujmp_institution_agency:'+v))}const out=[];for(const slug of NEW){const r=await fetch('/jobs/'+slug);if(!r.ok){out.push(JSON.stringify({k:slug,fehler:'HTTP '+r.status+' bei '+r.url}));continue}const d=new DOMParser().parseFromString(await r.text(),'text/html');const m=d.querySelector('main')||d.body;const t=m.innerText.replace(/[ \t]+/g,' ');const title=((m.querySelector('h1')||d.querySelector('h1'))?.textContent||'').trim();if(!title){out.push(JSON.stringify({k:slug,fehler:'ohne Titel: '+r.url}));continue}const inst=g(t,'Institution');const ext=[...m.querySelectorAll('a')].find(a=>/Link to|vacancy|apply/i.test(a.textContent)&&/^https/.test(a.getAttribute('href')||'')&&!/testa\.eu/.test(a.getAttribute('href')));const dlRaw=g(t,'Application deadline');const dl=(()=>{const x=new Date(dlRaw.replace(/,.*$/,''));return isNaN(x)?dlRaw:String(x.getDate()).padStart(2,'0')+'.'+String(x.getMonth()+1).padStart(2,'0')+'.'+x.getFullYear()})();const kw=/money laundering|\bAML\b/i.test(t)?'money laundering':'';const grade=g(t,'Grade')||(t.match(/\b(AD|AST-SC|AST|FG|SC)\s?([IVX]+|\d+)\b( - (AD|AST-SC|AST|FG|SC)\s?([IVX]+|\d+))?/)||[''])[0];const docPD=(()=>{const v=[...m.querySelectorAll('.ecl-file__primary-meta-item')].map(e=>e.textContent.trim()).find(s=>/^\d{1,2} [A-Z][a-z]+ \d{4}$/.test(s));if(!v)return '';const x=new Date(v);return isNaN(x)?'':x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0')})();out.push(JSON.stringify([title,ab(inst),dl,g(t,'Location'),g(t,'Domain'),g(t,'Contract type'),grade,g(t,'Unit').slice(0,70),ext?ext.getAttribute('href'):'',slug,kw,rssPD[slug]||docPD||'']))}return out.join('\n')})()
```
Hinweis: Der Parameter `search_time=week|month|year` gehört zur allgemeinen Europa-Suche, **nicht** zur Stellenliste (die Liste bleibt ungefiltert) – nicht verwenden.
Veröffentlichungsdatum: Der RSS-Feed liefert je Abruf nur die 30 neuesten Einträge (auch je Institution). Fehlt eine Stelle im Feed, nimmt das Snippet ersatzweise das **Dokumentdatum** der Detailseite: der Block „Vacancy notice“ mit Datei (Klasse `ecl-file__primary-meta-item`, z. B. „25 November 2026“) – das ist das Datum der Stellenausschreibung, bei Kommissionsstellen gleich dem RSS-Datum. Fehlt beides, bleibt `pd` leer. Der Grad kommt aus der Zeile „Grade“ (auch römische FG-Grade wie „FG IV“).
Fehlerseite (HTTP-Fehler) oder Seite ohne Titel: Das Snippet liefert statt des Datensatzes `{"k": Slug, "fehler": …}`. Der Tageslauf lässt nur diese Stelle aus, nennt sie im Bericht mit Link und zählt die Quelle als Ausfall, damit ein späterer Start sie nachholt (bei HTTP 4xx außer 429 erst der nächste Tageslauf). Von Hand: solche Zeilen vor `add` entfernen. → `new_eu.jsonl`; `prune eu cur_eu.tsv`; `add eu new_eu.jsonl`; `update eu cur_eu.tsv` (nur Frist; laufende Aufrufe mit Frist ab 2028 bleiben unverändert).

## 4 EZB (talent.ecb.europa.eu) – komplett ersetzen
Tab auf `https://talent.ecb.europa.eu/careers/SearchJobs`:
```js
(async()=>{const M={Jan:'01',Feb:'02',Mar:'03',Apr:'04',May:'05',Jun:'06',Jul:'07',Aug:'08',Sep:'09',Oct:'10',Nov:'11',Dec:'12'};const out=[];for(const off of [0,10,20,30,40,50]){const d=new DOMParser().parseFromString(await (await fetch('/careers/SearchJobs/?jobRecordsPerPage=10&jobOffset='+off)).text(),'text/html');const items=[...d.querySelectorAll('a[href*="JobDetail"]')].filter(a=>a.textContent.trim());if(!items.length)break;const seen=new Set();for(const a of items){const h=a.getAttribute('href');if(seen.has(h))continue;seen.add(h);let c=a;while(c.parentElement){const p=c.parentElement;if(new Set([...p.querySelectorAll('a[href*="JobDetail"]')].filter(x=>x.textContent.trim()).map(x=>x.getAttribute('href'))).size>1)break;c=p}const txt=c.textContent.replace(/\s+/g,' ').trim();const t=a.textContent.trim();const dm=/(\d\d)-([A-Z][a-z]{2})-(\d{4})/.exec(txt);const area=txt.replace(t,'').replace(/\d\d-[A-Z][a-z]{2}-\d{4}.*/,'').replace(/Share|Apply/g,'').trim().split(/(?<=[a-z]) (?=[A-Z])/).slice(-2).join(' ');out.push([t,area,dm?dm[1]+'.'+M[dm[2]]+'.'+dm[3]:'',h.split('/JobDetail/')[1]].join('\t'))}}return [...new Set(out)].join('\n')})()
```
→ `ecb.tsv`; `python3 tool.py replace ecb ecb.tsv` (bei bekannten IDs behält tool.py Titel/Bereich/Kategorie und übernimmt nur die Frist; bei neuen IDs ist der Bereich grob – bei Unsinn von Hand kürzen).

## 5 EIB-Gruppe – komplett ersetzen
Tab auf `https://erecruitment.eib.org/psc/hr/EIBJOBS/CAREERS/c/HRS_HRAM_FL.HRS_CG_SEARCH_FL.GBL?Page=HRS_APP_SCHJOB_FL&Action=U`, 6 s warten:
```js
(()=>{const t=document.body.innerText.replace(/\n{2,}/g,'\n');const s=t.slice(t.indexOf('jobs found.')+11);return s.split(/\n(?=[^\n]+\nJob ID\d+)/).map(b=>{const L=b.trim().split('\n');const g=k=>{const l=L.find(x=>x.startsWith(k));return l?l.slice(k.length).trim():''};const bu=/Fund/.test(g('Business Unit'))?'EIF':'EIB';return [L[0],g('Job ID'),bu,g('Job Category'),g('Function Level'),g('Close Date'),g('Posted Date')].join('\t')}).filter(x=>/\t\d{5,}\t/.test(x)).join('\n')})()
```
→ `eib.tsv` (7. Spalte = „Posted Date“ dd.mm.yyyy → `pd`); `python3 tool.py replace eib eib.tsv` (bekannte Job-IDs behalten ihre Kategorie und ihr `pd`, nur Frist/Laufzeit wird aktualisiert; weggefallene Job-IDs landen in `history.json`).

## 6 EU-Einzelquellen (eu-extra) – prüfen, nur bei Änderung ersetzen
`python3 tool.py export eu-extra` zeigt die aktuellen Datensätze (ESMA, Europol). Seiten mit `get_page_text` prüfen:
- ESMA: `https://esmacareers.adequasys.com/` (Tabelle „Vacancy announcements“)
- Europol: `https://www.europol.europa.eu/work-with-us/careers/open-vacancies`
- EPPO: `https://www.eppo.europa.eu/careers/vacancies_en` · FRA (Wien): `https://fra.gestmax.eu/search`
Bei Änderungen auch die Frist bestehender Zeilen anpassen (Fristverlängerung). Veröffentlichungsdatum: Europol-Detailseite (Link „…/open-vacancies/vacancy/<Nr>“) hat im JSON-LD `datePosted` → bei neuen Europol-Zeilen als `pd` (YYYY-MM-DD, Wiener Tag) eintragen; ESMA, EPPO, FRA: kein Datum (leer lassen). Ohne Änderung: `python3 tool.py seen eu-extra`.
Bei Änderungen die JSONL-Zeilen anpassen (Felder wie im Export; `id` z. B. `esma-<id>`, `europol-<ref>`, `eppo-…`, `fra-…`; `tr:"EU"`, `g` z. B. „ESMA – Wertpapieraufsicht (Paris)“, „Europol (Den Haag)“, „EPPO – Europäische Staatsanwaltschaft (Luxemburg)“, „FRA – Grundrechteagentur (Wien)“; `p` 2 bei AML/Finanzkriminalität, 1 bei Finanzaufsicht/Risiko) und `python3 tool.py replace eu-extra extra.jsonl`.
Dubletten zum EU-Portal (`pipeline/fetch/dubletten.py`, läuft in `replace eu-extra`): Steht dieselbe Stelle schon unter `eu-…` (gleiche Agentur, gleicher Titel, gleiche nicht leere Frist, passender Grad, beidseitig eindeutig), bleibt nur der Portal-Eintrag; er merkt sich die Agentur-id in `dub` und bekommt den Direktlink `l2`, falls er leer war. Der weggelassene Datensatz kommt weder in `history.json` noch gilt er täglich als neu. Fällt der Portal-Eintrag weg, erscheint die Agentur-Stelle beim nächsten eu-extra-Lauf wieder, mit dem `fs` des Portal-Eintrags. Im Zweifel bleiben beide stehen.

## 7 Österreichische Aufsicht & Agenturen – prüfen, nur bei Änderung ersetzen
Je Träger `python3 tool.py list manual:<Träger>` mit der Website vergleichen:
- FMA: `https://karriere.fma.gv.at/de/` (Links `?yid=N`). Im Tab auf karriere.fma.gv.at liefert dieses Snippet je Stelle yid, Titel, `datePosted` (→ `pd`) und `validThrough` (→ Frist `f`, dd.mm.yyyy; fehlt es, Frist leer lassen):
```js
(async()=>{const ids=[...new Set([...new DOMParser().parseFromString(await (await fetch('/de/')).text(),'text/html').querySelectorAll('a[href*="yid="]')].map(a=>/yid=(\d+)/.exec(a.href)[1]))];const out=[];for(const id of ids){const d=new DOMParser().parseFromString(await (await fetch('/de/?yid='+id)).text(),'text/html');const o=[...d.querySelectorAll('script[type="application/ld+json"]')].map(s=>{try{return JSON.parse(s.textContent)}catch(e){return null}}).find(o=>o&&o['@type']==='JobPosting')||{};out.push([id,o.title||'',o.datePosted||'',o.validThrough||''].join('\t'))}return out.join('\n')})()
```
- OeNB: `https://karriere.oenb.at/` (Links `/Job/N`, JS-Seite → Browser)
- E-Control: `https://www.e-control.at/stellenangebote` · RTR: `https://www.rtr.at/rtr/was_wir_tun/Arbeiten_in_der_RTR/karriere_3/Karriere.de.html`
- Statistik Austria: `https://www.statistik.at/ueber-uns/karriere/jobangebote` (PDF-Nummern `career/N.pdf`; Frist steht im PDF)
- OeBFA: `https://www.oebfa.at/Karriere/Aktuelle-Stellenangebote.html`
Bei Änderung (auch geänderte Frist): `python3 tool.py export manual:<Träger> > m.jsonl`, weggefallene Zeilen löschen, Fristen anpassen, neue nach gleichem Muster ergänzen (Titel, Link `l`, Frist `f` wenn genannt, Kategorie `c` aus: Finanz & Aufsicht, Recht, Verwaltung, Technik & IT, Handwerk & Service, Praktikum & Lehre, Bildung & Soziales, `pd` wenn belegt – siehe unten; `p` weglassen, dann berechnet tool.py den Profilbezug), dann `RUNDATE=… python3 tool.py replace manual:<Träger> m.jsonl` (weggefallene Zeilen landen in `history.json`). Ohne Änderung: `RUNDATE=… python3 tool.py seen manual:<Träger>` (setzt „zuletzt gesehen“).
Veröffentlichungsdatum `pd` neuer Zeilen:
- FMA: JSON-LD `datePosted` der Detailseite `https://karriere.fma.gv.at/de/?yid=N` (per `fetch` im Tab auf karriere.fma.gv.at, `JSON.parse` des `<script type="application/ld+json">`).
- OeNB: JSON-LD `datePosted` von `https://karriere.oenb.at/Job/N` (per `fetch` im Tab auf karriere.oenb.at).
- E-Control, RTR, Statistik Austria (nur PDF), OeBFA: kein Datum veröffentlicht → `pd` leer lassen.

### 7a Wohnen & Immobilien (`manual:Wohnen & Immobilien`)
Öffentlich getragene Wohnbau-/Hausverwaltungs-/Immobilienträger (Tab „Wohnen & Immobilien“). Vergleich: `python3 tool.py list "manual:Wohnen & Immobilien"`; Änderung: `export` → JSONL anpassen → `RUNDATE=… python3 tool.py replace "manual:Wohnen & Immobilien" wohnen.jsonl` (Quelle immer in Anführungszeichen); ohne Änderung `RUNDATE=… python3 tool.py seen "manual:Wohnen & Immobilien"`. Felder: `b:"Wohnen & Immobilien"`, `p:0` (1 nur bei Finanz-/Risiko-/Compliance-Bezug), Kategorie `c` wie oben (Reinigung, Hausbetreuung, Grünanlagen, Installateur, Schlosser/Metalltechnik, Elektrotechniker:in, Maler, Allrounder → „Handwerk & Service“; Bauleitung/Projektleitung/Techniker:innen → „Technik & IT“), `g` = „Kurzname – Langname (Ort)“ wie bestehende Zeilen. Wiener Wohnen selbst NICHT hier (kommt über Quelle `wien`).

**Was in den Immo-Rubriken steht, entscheidet die Seite** (`isImmoBeruf` in `index.html`, Vorgabe von Jake, 26.12.2026): Arbeitgeber aus der Immobilienbranche **und** Titel einer Immobilienstelle (Hausverwalter, Assistenz der Hausverwaltung und Gleichwertiges). Andere Berufe derselben Firmen zeigt die Seite bei „Stadt Wien“ (Wiener Wohnen, WW Hausbetreuung, WrWKS, immOH!) oder bei „Immobilienfirmen: andere Berufe“. Immobilienstellen der ÖBB-Immobilienmanagement GmbH zählen auch zu Immo, ihre anderen Berufe bleiben bei „ÖBB“. Die Abrufskripte filtern nicht nach Beruf. Die Regel gilt bei jedem Laden für alle Stellen, auch für bekannte. Fehlt ein neuer Titel in der Rubrik: `IMMO_BERUF` ergänzen.
**Nur Stellen mit Dienstort Wien** (auch wenn der Titel einen anderen Ort nennt, z. B. „Tulln“, weglassen); Träger ohne Wiener Standort werden nicht mehr abgefragt.
Regel: kleine reine Wohnbau-Träger → **alle** Stellen; große Träger (BIG/ARE, WrWKS) → **nur** Hausverwaltung, Objekt-/Facility-/Immobilienmanagement, Bau/Sanierung, Kundenbetreuung, Recht/Finanzen der Immobilien (keine reinen IT-/Software-/Digitalisierungs-, HR-, Strategie-Stellen, keine Initiativbewerbungen).
- **GESIBA** (id `gesiba-<erste 8 Zeichen der UUID>`, alle Stellen): `https://gesiba.pi-asp.de/bewerber-web/?companyEid=1&tenant=&lang=AT#positions` – Browser (GWT-App). **Achtung:** Beim ersten Laden steht oft kurz „Keine Stellen vorhanden“ – warten (bis 20 s, ggf. neu laden), bis die Tabelle mit dem Zähler „… Einträge“ sichtbar ist; erscheint „Einträge“ nicht oder steht dort 0, an GESIBA **nichts ändern** (nicht löschen) und im Bericht nennen. Liste per `get_page_text` (Spalte „VERÖFFENTLICHT SEIT“ dd.mm.yyyy → `pd`); Zeile anklicken → URL `#position,id=<UUID>` = Link. Inserat ist ein Bild (Kopfzeile „Standort | Ausmaß | Beginn“ per Screenshot lesen).
- **Wiener Wohnen Hausbetreuung** (`wwhb-<jobId>`, alle Stellen): `https://jobs.hausbetreuung-wien.at/search` – Browser; Links `a[href*="/job/"]`, Detailseiten per `fetch` (Felder „Beschäftigungsausmaß“, „Dienstort“; `pd` aus `<meta itemprop="datePosted" content="Mon Dec 07 02:00:00 UTC 2026">` → als Wiener Tag YYYY-MM-DD eintragen, z. B. `new Date(c.replace(' UTC',' GMT')).toLocaleDateString('sv-SE',{timeZone:'Europe/Vienna'})`).
- **Wiener Wohnen Kundenservice (WrWKS)** (`wrwks-<slug>`, gefiltert): `https://www.wrwks.at/karriere/` – Browser; Links `/job/<slug>/`. Liste mit Datum: `fetch('/wp-json/wp/v2/job?per_page=100')` im Tab auf wrwks.at → je Eintrag `slug` und `date` (die ersten 10 Zeichen → `pd`). Aufnehmen: Bau, Sanierung, ÖBA, HKLS/Dekarbonisierung, Brandschutz, Rechnungsprüfung Bau, Recht. Weglassen: Software/DevOps/Product Owner/Digitalisierung/Digital Office, Lehrlingsbetreuung.
- **BIG / ARE** (`big-<Ref.-Nr.>`, gefiltert, nur Standort Wien): `https://jobs.big.at/Jobs/1?lang=ger&Reset=G` – Browser (Umantis; Seiten 2–3 über Links `tc66856=p2/p3`), Detail `https://jobs.big.at/Vacancies/<Nr>/Description/1` (Standort, Kategorie, Beginn). Aufnehmen: Unternehmensbereich „Objekt & Facilitymanagement“ sowie FM-/Hausverwaltungs-/Immobilienstellen anderer Bereiche; weglassen: IT/Informationssicherheit, Konzernstrategie, „Initiativbewerbung …“. ARE-Stellen über Filter „Gesellschaft = ARE/ARE Development“ prüfen (13.12.2026: keine). BIG veröffentlicht kein Datum → `pd` leer.
- Ohne offene Stellen (nur prüfen, bei neuen Stellen aufnehmen, alle Stellen): **wohnfonds_wien** `https://wohnfonds.wien.at/karriere` (WebFetch; Text „Momentan haben wir keine Stellen ausgeschrieben“) · **Wohnservice Wien inkl. wohnpartner/MieterHilfe/Wohnberatung** `https://wohnservice-wien.at/karriere/offene-jobs-und-initiativbewerbungen` (Browser; WebFetch liefert alten Stand) · **WSE Wiener Standortentwicklung / Wien Holding** `https://who-rexx.wienholding.at/de/` (Browser; nur Immobilien-/Liegenschafts-/Hausverwaltungsstellen von WSE und Immobilientöchtern).

### 7b Kleine und mittlere Hausverwaltungen (Vorgabe von Jake, 25.12.2026; Skript `fetch/hausverwaltungen.py`)
Rubrik `manual:Wohnen & Immobilien`, auf der Seite Kategorie „Kleine & mittlere Hausverwaltungen“ (erkannt an `Kleine/mittlere Hausverwaltung` in `g`).
„Klein bis mittel“ heißt: unter 250 Beschäftigte (Grenze der EU-KMU-Definition), Zahl für die Firma selbst, nicht für ihren Konzern. Sitz Wien laut Impressum oder ÖVI-Mitgliederliste. robots.txt und Impressum geprüft am 25.12.2026; kein Kopier- oder Datenbankverbot gefunden, das ist keine Rechtsberatung. Gespeichert werden nur Fakten und der Link.
- **ViennaEstate** (`viennaestate-<slug>`, 27 Beschäftigte laut immomedien-Ranking 2026): `https://www.viennaestate.com/karriere`, Tabelle. Gegenprobe: Zahl der Stellenseiten in `sitemap.xml`; auch eine leere Liste gilt nur, wenn die Sitemap keine nennt.
- **Limberg** (`limberg-<Datei>`, „über 50“ laut Firmenseite): `https://www.limberg.at/karriere/`, PDF-Inserate. Gegenprobe: so viele PDFs wie Einträge mit „>“. Kein Ort in der Liste → „Ort unklar“.
- **STRAUSS** (`strauss-<Nr>`, 41 laut Ranking, gehört zum PORR-Konzern; die Seite ergänzt das im Namen, `mitKonzern` in `index.html`): `https://karriere.porr.at/strauss-property-managment`. Steht `data-vacancy-next` im HTML, gibt es weitere Seiten; robots.txt sperrt sie, die Quelle bricht dann ab.
- **Obermeier** (`obermeier-<Titel>`, „20+ Teammitglieder“ laut Firmenseite): `https://www.obermeier.at/erfahrene-hausverwaltung-wien`, Abschnitt nach `#karriere`. Kein Ort in der Liste → „Ort unklar“.
- **Krenauer** („Neun Köpfe“ laut Firmenseite) `https://krenauer.at/karriere/` und **Otto Friedrich & Partner** (keine Beschäftigtenzahl gefunden) `https://friedrich.at/uber-uns/karriere/`: am 25.12.2026 ohne offene Stelle. Wie die Seiten mit Stellen aussehen, ist nicht bekannt. Verschwindet die Leermeldung, meldet die Quelle einen Fehler mit dem neuen Text; dann den Parser ergänzen.
- **Alte Inserate** (Limberg, Obermeier): Beide Seiten nennen kein Veröffentlichungsdatum. Nennt der Dateiname des PDFs Jahr oder Jahr-Monat und liegt auch der späteste mögliche Tag über 12 Monate zurück, wird das Inserat nicht übernommen; der Laufbericht im Log nennt es. `pd` bleibt leer.
- **Nicht angebunden:** Brichard (Server trennt jede Verbindung aus GitHub Actions ohne Antwort, 12 von 12 Versuchen in zwei Probeläufen am 25.12.2026; am PC lesbar), ÖRAG (robots.txt sperrt Python-Werkzeuge namentlich), OTTO Immobilien, PRIME, SMT, Riessbacher, equilibria, Convival, Hübl & Partner, Realkanzlei König, RES (Bedingungen erlauben Kopien oder öffentliche Nutzung nur mit Zustimmung oder nur privat).

## 8 AI-Firmen und Krypto-Firmen (öffentliche Job-APIs)
Wichtig: Den Tab vorher auf `https://boards-api.greenhouse.io/v1/boards/anthropic/jobs` navigieren und das Snippet dort ausführen – auf manchen Seiten (z. B. statistik.at) blockiert deren Content-Security-Policy die Abrufe.
```js
(async()=>{const EUUK=/austria|vienna|wien|belgium|brussels|bulgaria|croatia|cyprus|czech|prague|denmark|copenhagen|estonia|tallinn|finland|helsinki|france|paris|germany|berlin|munich|frankfurt|hamburg|greece|athens|hungary|budapest|ireland|dublin|italy|milan|latvia|riga|lithuania|vilnius|luxembourg|malta|sliema|netherlands|amsterdam|poland|warsaw|krakow|portugal|lisbon|romania|bucharest|slovakia|slovenia|spain|madrid|barcelona|sweden|stockholm|europe|emea|\beu\b|london|\buk\b|united kingdom|england|edinburgh|zurich|zürich|zug|switzerland|geneva/i;const VIE=/vienna|wien|austria/i;const KW_AI=/trust|safety|safeguard|fraud|anti-money|\baml\b|compliance|sanction|\bkyc\b|investigat|threat|abuse|integrity|risk|privacy|governance|bot detection/i;const NO_AI=/Data Centre Safety|System(s)? Safety/i;const KW_CR=/compliance|\baml\b|anti-money|financial crime|fincrime|kyc|kyb|sanction|fraud|risk|investigat|intelligence|on-?chain|forensic|mlro|amlo|regulat|surveillance|due diligence|screening|audit|legal|counsel|privacy/i;const D=v=>{if(v===undefined||v===null||v==='')return '';if(/^\d{4}-\d\d-\d\d$/.test(v))return v;const t=new Date(v);return isNaN(t)?'':t.toLocaleDateString('sv-SE',{timeZone:'Europe/Vienna'})};const gh=async b=>(await (await fetch(`https://boards-api.greenhouse.io/v1/boards/${b}/jobs`)).json()).jobs.map(x=>({t:x.title.replace(/\s+/g,' ').trim(),l:x.location?.name||'',u:x.absolute_url,p:D(x.first_published)}));const ash=async b=>(await (await fetch(`https://api.ashbyhq.com/posting-api/job-board/${b}`)).json()).jobs.map(x=>({t:x.title.replace(/\s+/g,' ').trim(),l:[x.location,...(x.secondaryLocations||[]).map(s=>s.location)].filter(Boolean).join('; '),u:x.jobUrl,p:D(x.publishedAt)}));const lev=async b=>(await (await fetch(`https://api.lever.co/v0/postings/${b}?mode=json`)).json()).map(x=>({t:x.text.trim(),l:(x.categories?.allLocations||[x.categories?.location]).join('; '),u:x.hostedUrl,p:D(x.createdAt)}));const wk=async b=>(await (await fetch(`https://apply.workable.com/api/v1/widget/accounts/${b}`)).json()).jobs.map(x=>({t:x.title,l:[x.city,x.country].filter(Boolean).join(', ')+(x.telecommuting?' (remote)':''),u:x.url,p:D(x.published_on||x.created_at)}));const AI=[['Anthropic',gh,'anthropic'],['OpenAI',ash,'openai'],['Mistral AI',ash,'mistral.ai'],['Perplexity',ash,'perplexity'],['Cohere',ash,'cohere'],['Hugging Face',wk,'huggingface']];const CR=[['Bitpanda',gh,'bitpanda'],['Bybit EU',gh,'bybit'],['Coinbase',gh,'coinbase'],['OKX',gh,'okx'],['Blockchain.com',gh,'blockchain'],['Ripple',gh,'ripple'],['Consensys',gh,'consensys'],['Gemini',gh,'gemini'],['Fireblocks',gh,'fireblocks'],['Kraken',ash,'kraken.com'],['Bitvavo',ash,'bitvavo'],['Ledger',ash,'ledger'],['Paxos',ash,'paxos'],['Elliptic',ash,'elliptic'],['TRM Labs',ash,'trm-labs'],['Upvest',ash,'upvest'],['Circle',ash,'circle'],['Chainalysis',ash,'chainalysis-careers'],['MoonPay',lev,'moonpay'],['Anchorage',lev,'anchorage']];const err=[];const loc=l=>l.split(/;\s*/).filter(x=>EUUK.test(x)).slice(0,6).join('; ');window.AIR=[];for(const [co,f,b] of AI){try{for(const x of await f(b)){if(EUUK.test(x.l)&&KW_AI.test(x.t)&&!NO_AI.test(x.t))AIR.push([co,x.t,loc(x.l)||x.l,x.u,x.p])}}catch(e){err.push(co)}}window.CRR=[];for(const [co,f,b] of CR){try{for(const x of await f(b)){const v=VIE.test(x.l);if(v||(EUUK.test(x.l)&&KW_CR.test(x.t)))CRR.push([v&&/Bitpanda|Bybit/.test(co)?co+' (Wien)':co,x.t,loc(x.l)||x.l,x.u,x.p])}}catch(e){err.push(co)}}return {err,ai:AIR.length,krypto:CRR.length}})()
```
Das 5. Feld jeder Zeile ist das Veröffentlichungsdatum (Greenhouse `first_published`, Ashby `publishedAt`, Lever `createdAt`, Workable `published_on`; als Wiener Tag YYYY-MM-DD) → `pd`.
Wenn `err` eine Firma nennt: deren Stellen nicht löschen (prune für diese Quelle auslassen oder Firma melden).
Links ausgeben: `AIR.map(r=>r[3]).join('\n')` → `cur_ai.txt`; `CRR.map(r=>r[3]).join('\n')` → `cur_krypto.txt`.
`python3 tool.py diff ai cur_ai.txt` / `diff krypto cur_krypto.txt` → neue Links. Zeilen dazu:
`AIR.filter(r=>NEW.includes(r[3])).map(r=>JSON.stringify(r)).join('\n')` (NEW = Array der Links; analog CRR) → `new_ai.jsonl` / `new_krypto.jsonl`; dann `prune` und `add` je Quelle.
Coinfinity (Graz): `https://coinfinity.co/karriere/` (Browser) mit `python3 tool.py export krypto-manual` vergleichen; bei Änderung `replace krypto-manual`, sonst `seen krypto-manual`. Jede Zeile braucht die stabile id `coinfinity-<slug>` (slug = letzter Pfadteil des Stellen-Links auf der Karriereseite, sonst der Titel in Kleinbuchstaben mit Bindestrichen, ohne „(m/w/d)“); `renumber` lässt diese ids unverändert, `replace krypto-manual` lehnt andere ids ab. Coinfinity nennt kein Veröffentlichungsdatum → `pd` leer.

## 9 Abschluss
1. `python3 tool.py finalize <heutiges Datum YYYY-MM-DD>` entfernt zuerst alle Stellen mit abgelaufener Frist (Frist vor dem Lauftag; Frist = heute bleibt) nach history.json und gibt ihre IDs aus. Vorher müssen die Fristen aller Quellen per `update` aktualisiert sein, sonst fallen verlängerte Stellen fälschlich heraus. Danach `python3 tool.py finalize <heutiges Datum YYYY-MM-DD>` (setzt den „Stand“-Text in index.html – das Tagesdatum der Seite selbst rechnet die Seite aus der aktuellen Uhrzeit –, setzt `dauer`, fehlendes `p` und die EU-Stufe `pb` neu, prüft Duplikate/Pflichtfelder, gibt je Rubrik die Abdeckung mit `pd` aus und warnt bei fehlendem `fs`, `pd` in der Zukunft, `pd` nach `fs`, `pd` nach der Frist oder ungültigem Datumsformat). Bei Fehler nicht veröffentlichen; Warnungen im Bericht nennen.
2. Optional Darstellung prüfen (Playwright mit /usr/bin/google-chrome, `python3 -m http.server` im Arbeitsverzeichnis): keine JS-Fehler, Tabs laden.
3. `publish_files` mit `slug`, `base_version` (aus Schritt 0; vorher `list_files` aufrufen), Dateien `index.html`, `jobs.json` und `history.json` (als `as: "pipeline/history.json"`) (Modus patch – `pipeline/tool.py` und `pipeline/RUNBOOK.md` bleiben erhalten), `label` z. B. „Tagesupdate JJJJ-MM-TT“. Bei Versionskonflikt: get_artifact neu, erneut veröffentlichen.
4. Kurzbericht an den Nutzer (die Zahl „Neu an diesem Tag“ aus finalize nennen) per SendUserMessage (Deutsch, kurz): Gesamtzahl, pro Quelle neu/weggefallen/aktualisierte Fristen (Ausgabe von `update`), übersprungene Quellen mit Grund, die Zahl der erkannten Neu-Ausschreibungen (Ausgabe von `add`), und die **neuen Stellen mit AML-/Finanzbezug** (Feld `p` ≥ 1) mit Titel, Arbeitgeber, Ort, Frist, Link.

## 10 Veröffentlichungsdatum, Daueraufrufe, Neu-Ausschreibungen, history.json
Felder in `jobs.json` (alle optional; ältere Datensätze ohne diese Felder bleiben gültig):
- `pd` Veröffentlichungsdatum YYYY-MM-DD (Wiener Kalendertag), **nur wenn von der Quelle belegt**. Quellen: Bund `PublishedBegda`; Stadt Wien, FMA, OeNB, Europol JSON-LD `datePosted`; Wiener Wohnen Hausbetreuung `meta itemprop="datePosted"`; EU-Portal RSS-`pubDate`; EIB „Posted Date“; GESIBA „Veröffentlicht seit“; WrWKS `wp-json` `date`; Firmen-APIs (Abschnitt 8). **Kein Datum** bei EZB, ESMA, EPPO, FRA, E-Control, RTR, Statistik Austria, OeBFA, BIG, Coinfinity → leer lassen.
- `pv` nur EU-Portal: „spätestens veröffentlicht am“, wenn der RSS-Zeitpunkt nicht als genaues Datum taugt (Sammel-Zeitstempel der Portalumstellung 16.09.2026 08:30–08:37 UTC oder Widerspruch zur Portal-Sortierung „Publication Date“). Die Seite zeigt dann „mind. X Tage“. Neue Stellen bekommen normalerweise `pd`.
- `pb` nur EU-Portal: Altersstufe w/m/y/o (≤ 7 / ≤ 30 / ≤ 365 Tage / älter); **nicht von Hand setzen**, `finalize` berechnet sie täglich aus `pd` (bzw. als Mindeststufe aus `pv`).
- `dauer` true bei Daueraufrufen; zentrale Regel `is_dauer` in tool.py (u beginnt mit Initiativbewerbung/Open Application/Talentpool/Reserve/laufender Aufruf, Titel beginnt mit Initiativbewerbung/Open Application/Talent Pool, SNE-Aufruf mit Frist ab 2028, oder Bund-Stelle ohne Frist mit `pd` älter als 180 Tage); `add`, `replace`, `update` und `finalize` wenden sie an.
- `fs` erstmals erfasst (YYYY-MM-DD). Bestandsdaten ohne `fs` haben `fs=2026-12-11` (Beginn der Übersicht; Wohnen & Immobilien: 2026-12-13). Taucht ein Schlüssel aus `history.json` wieder auf, übernimmt `add`/`replace` dessen `fs` (fehlt es, dessen `pd` bzw. `ls`) – nicht den Lauftag. „Neu“ auf der Seite: `fs` im Zeitraum UND (kein `pd`/`pv` ODER `pd` ≥ `fs` − 7 Tage); ohne Datum zählen Stellen aus der Erst-Erfassung einer Quelle (fs = Beginn) nicht als neu. Sonst Abzeichen „neu erfasst“.
- `p` Profilbezug 0/1/2 (2 = AML-Kern, 1 = Finanzbezug). Regel `calc_p`: Stichwörter (P2/P1) in Titel, Dienststelle, Gruppe und Bereich; dazu FMA-Gruppe mit „Geldwäsche“ → 2, Bund-Gruppe „Amt für Betrugsbekämpfung“ → 2, FMA Krypto-Aufsicht → mind. 1. Bund und Wien setzen es beim `add`, manuelle Quellen beim `replace` (wenn die Zeile kein `p` hat), `finalize` ergänzt fehlende Werte. EU/EZB/EIB/Firmen-APIs: eigene Regel im Normalisierer (Titel + Bereich/Einheit).
- `c` Kategorie: Finanz & Aufsicht, Recht, Medizin, Pflege, Therapie & Labor, Verwaltung, Technik & IT, Handwerk & Service (Küche, Reinigung, Hausbetreuung, Garten, handwerkliche Gewerke, Fahrdienst), Bildung & Soziales, Sicherheit, Politik & Programme, Praktikum & Lehre. Bund: Titel mit Arzt/Ärzt → Medizin, Psycholog → Therapie & Labor; EU: Titel mit „Legal“/„Lawyer“ → Recht.
- `ls` zuletzt gesehen: `prune` setzt es für alle noch vorhandenen Stellen der Quelle, `add`/`replace` für neue bzw. ersetzte, `seen SRC` für geprüfte, unveränderte Quellen.
- `rp` Neu-Ausschreibung: Datum der früheren gleichartigen Stelle; `add`/`replace` setzen es für neue Stellen (Regel `find_rp`: Kandidaten **nur** aus `history.json` – also inzwischen weggefallene Stellen der letzten 180 Tage; gleichzeitig offene gleichartige Stellen sind Parallelstellen und zählen nie; gleiche Rubrik `tr`, gleiche Gruppe `g`, gleicher normalisierter Titel; bei EU zusätzlich gleiche Einheit `unit` und gleiche Vertragsart + Grad aus `d`; bei Massenausschreibungen – Muster wie DGKP, Lehrling, Maturaabschluss, Praktikum, Pädagog… oder ≥ 3 gleiche Titel in der Gruppe – zusätzlich gleicher Ort `o` und gleiche Dienststelle `d`; gleicher Schlüssel zählt nicht – taucht derselbe Schlüssel wieder auf, übernimmt `add` `fs`/`pd` aus der Historie).
- `os` Ortsstatus der Ortsregel (`pipeline/fetch/ortsregel.py`, einzige Stelle dieser Regel; Vorgabe von Jake, 22.12.2026: nur Wien oder Remote). `finalize` setzt es täglich für alle Quellen: `wien`, `remote`, `unklar` (Seite zeigt „Ort unklar“) oder `aus` (Seite blendet die Stelle aus). Stellen mit `aus` **bleiben in jobs.json**, damit die Vollständigkeitsprüfung je Quelle alle Stellen zählt und Merkliste und Notizen erhalten bleiben. Quellen filtern deshalb nicht selbst nach Wien. „aus“ braucht einen belegten anderen Ort: Ein unbekannter Ortsname ergibt „unklar“ und steht im Laufbericht; dann den Namen in `ortsregel.py` ergänzen.
- `ea` Einstiegsart (`Quereinstieg`, `Ausbildung`, `Lehre`, `Trainee`, `Praktikum`; leer = reguläre Stelle) und `erw: true` (Quelle nennt eine Lehre für Erwachsene oder den zweiten Bildungsweg). Einzige Stelle der Regel ist `pipeline/fetch/einstieg.py`; `finalize` setzt beide täglich neu, aus `eaq`/`erwq` (Angabe der Quelle) oder aus eindeutigen Wörtern im Titel. Ohne Beleg bleibt `ea` leer und `erw` fehlt.
- `orte` Einzelorte von der Detailseite, wenn die ÖBB-Liste nur „N Standorte verfügbar“ nennt. Wird nur gesetzt, wenn genau N Orte gefunden wurden.
`history.json`: Liste weggefallener Stellen `{key, tr, g, d, t, o, pd, fs, ls, gone, (unit)}`; `prune` und `replace` schreiben hinein (`gone` = RUNDATE), Einträge älter als 180 Tage fallen automatisch heraus. Datei immer mit veröffentlichen (`pipeline/history.json`).
Fristen nachführen: `python3 tool.py update SRC liste.tsv` (Zeilen `Schlüssel<TAB>Frist[<TAB>Titel[<TAB>Ort]]`, Frist als dd.mm.yyyy, YYYY-MM-DD, /Date(ms)/ oder 9999; leere Frist ändert nur beim Bund etwas). Gibt jede Änderung aus.
Nachtragen von Daten: `python3 tool.py setpd SRC datei.tsv` (Zeilen `Schlüssel<TAB>Datum`; Datum als YYYY-MM-DD, dd.mm.yyyy, ISO-Zeitstempel oder RSS-Datum; `<=YYYY-MM-DD` setzt `pv`; vorhandenes `pd` wird nur mit `--force` überschrieben).

<!-- >>> AGY [2026-12-14] Ausschluss-Filter & neu angebundene Quellen -->
## 11 Ausschluss-Filter & erweiterte Quellen (AGY-Erweiterung)

### 11a Ausgeschlossene Berufsfelder (`is_excluded` & `pipeline/excluded.json`)
- Unerwünschte Berufsfelder werden zentral in `tool.py` (`is_excluded`) automatisch bei `add`, `replace` und `finalize` ausgefiltert:
  - **Kategorien (`EXCL_CATS`)**: `Medizin`, `Pflege`, `Therapie & Labor`, `Bildung & Soziales`, `Recht`
  - **Titel-Muster (`EXCL_TITLE`)**: Pflegekräfte/DGKP/FBKP, Ärzt:innen/Chirurg:innen/Apotheker:innen, Psycholog:innen/Therapeut:innen/Labor, Lehrer:innen/Lehramt/Pädagogik/Professur, Anwält:innen/Staatsanwält:innen/Richter:innen/Jurist:innen/Legal Counsel (Ausnahmen `EXCL_KEEP`: `Baumpflege`, `Grünanlagenpflege`, `Sekretariatskraft`).
  - **Behalten werden**: `Technik & IT`, `Verwaltung`, `Finanz & Aufsicht`, `Politik & Programme`, `Sicherheit`, `Handwerk & Service`, `Praktikum & Lehre`.
- Ausgeschlossene Schlüssel werden je Quelle in `pipeline/excluded.json` (Umgebungsvariable `EXCLUDED`) gemerkt und von `tool.py diff` übersprungen, damit Bund/Wien/EU diese Stellen nicht täglich neu abrufen. `pipeline/excluded.json` mit veröffentlichen.

### 11b Neu angebundene Quellen (Erst-Erfassung 2026-12-14)
1. **ESM (`eu-extra`, ID `esm-<Nr>`)**: `https://www.esm.europa.eu/careers/vacancies` → Detail `/careers/vacancies/<Nr>` (Titel `<h1>`, Frist „Deadline for application“).
2. **Internationale Organisationen Wien (`manual:Internationale Org.`)**:
   - **UN Wien / UNODC** (`un-<jobId>`): POST JSON `https://careers.un.org/api/public/opening/jo/list/filteredV2/en` mit `{"filterConfig":{"ds":["VIENNA"]},"pagination":{"page":0,"itemPerPage":50,"sortBy":"startDate","sortDirection":-1}}` (liefert `startDate` → `pd` und `endDate` → `f`).
   - **UNIDO Wien** (`unido-<id>`): `https://careers.unido.org/search/?q=&locationsearch=Vienna` (SuccessFactors `a.jobTitle-link`).
   - **OPEC Fund / OFID Wien** (`ofid-<id>`): `https://careers.opecfund.org/go/VACANCIES/818602/` (SuccessFactors `a.jobTitle-link`).
   - **OSZE / OSCE** (`osce-<slug>`): `https://vacancies.osce.org/jobs/search/` → 10 Stellen je Seite, weitere Seiten `/jobs/search/<nr>/page2` …; Ort und Gesamtzahl aus der Liste.
3. **Österreich · weitere Aufsicht & Förderstellen**:
   - **Schienen-Control** (`manual:Schienen-Control`): `https://www.schienencontrol.gv.at/jobs`.
   - Geprüft ohne offene Stelle (Stand 14.12.2026): **APAB** (`https://www.apab.gv.at/ueberuns/karriere`), **aws** (`https://aws.jobbase.io/`).
4. **Wiener Stadtwerke, Wien Holding, BRZ, ÖBB, ASFINAG, Post, VERBUND, ORF, Sozialversicherung & AK Wien**:
   - **Wiener Stadtwerke-Gruppe** (`manual:Wiener Stadtwerke`, ID `wstw-<id>`): `https://jobs.wienerstadtwerke.at/jobPublication/list.json` (+ Zusatzkanal `https://jobs.wienerstadtwerke.at/de/p/WienerNetze/jobPublication/list.json`) – aufgesplittet nach `jobOpening.company.name` in `g`/`d`, inkl. `createdDate` → `pd`, `endDate` → `f`, Arbeitsmodus (`Hybrid`) und monatlichem KV-Gehalt (`sal`).
   - **Wien Holding** (`manual:Wien Holding`, ID `wh-<yid>`): `https://www.wienholding.at/karriere/aktuelle-stellenangebote` (Rexx-Iframe `https://who-rexx.wienholding.at/de/`), aufgesplittet nach Tochtergesellschaft (`g`/`d`).
   - **BRZ – Bundesrechenzentrum** (`manual:BRZ`, ID `brz-<id>`): `https://www.brz-jobs.at/Jobs` (eRecruiter, eingebettetes JSON-Array im HTML mit `Id`, `Title`, `UrlEncodedTitle`, `OnlineDateCorrected` → `pd`).
   - **ÖBB-Konzern** (`manual:ÖBB`, ID `oebb-<uuid>`): `https://jobfeed.oebb.at/?language=de` – alle offenen Stellen im HTML (`div[data-posting]` + `data-filter-values`; KV-Jahresgehalt `sal` auf den Detailseiten).
   - **ASFINAG** (`manual:ASFINAG`, ID `asfinag-<id>`): `https://karriere.asfinag.at/sitemap.xml` und Stellenseiten (SAP SuccessFactors CSB, `common.csb_jobs`, Initiativbewerbung weglassen).
   - **Österreichische Post AG & bank99** (`manual:Österreichische Post`, ID `post-<id>`): `https://karriere.post.at/search/?q=` (SuccessFactors; reine Zusteller-/Sortier-/Lager-/Filial-Hilfsjobs gefiltert, Zentrale/IT/Finanz/bank99/Verwaltung/Lehre behalten; nach `Österreichische Post AG`, `bank99`, `Post Business Solutions`, `Post Wertlogistik` aufgeteilt).
   - **VERBUND** (`manual:VERBUND`, ID `verbund-<slug>`): `https://jobs.verbund.com/api/joblist/GetJobs?culture=de-AT&currentPage=1..N` (JSON-API).
   - **ORF** (`manual:ORF`, ID `orf-<id>`): `https://jobs.orf.at/sitemap.xml` und Stellenseiten (SAP SuccessFactors CSB, `common.csb_jobs`, Initiativbewerbung weglassen).
   - **Sozialversicherung – ÖGK & weitere Kassen** (`manual:Sozialversicherung`, nach Träger in `g`/`d` aufgeteilt; medizinische/Pflege-/Therapie-Berufe automatisch via `is_excluded` entfernt):
     - **ÖGK** (`oegk-<StellenID>`): offizieller Umantis-XML-Export `https://recruitingapp-5692.de.umantis.com/XMLExport/180?Key=fbc5aef3-be5f-4726-9e0d-25f122eee1d9` (`OnlineSince` → `pd`, `PublicationURL` → `l`).
     - **PVA – Pensionsversicherung** (`pva-<id>`): `https://karriere.pv.at/Jobs/All` (Umantis).
     - **AUVA** (`auva-<id>`): `https://recruitingapp-5637.de.umantis.com/Jobs/All` (Umantis, verlinkt von `https://auvsteigen.at/`).
     - **BVAEB** (`bvaeb-<id>`): `https://karriere.bvaeb.at/search/?q=` (SuccessFactors).
     - **SVS** (`svs-<id>`): `https://karriere.svs.at/search/?q=` (SuccessFactors).
     - **ITSV – IT der Sozialversicherung** (`itsv-<id>`): `https://karriere.itsv.at/search/?q=` (SuccessFactors).
   - **AK Wien** (`manual:AK Wien`, ID `akwien-<id>`): `https://jobs.akwien.at/search/?q=` (SuccessFactors).
5. **Wohnen & Immobilien – Ausbau GBV Wien** (zusätzlich in `manual:Wohnen & Immobilien`):
   - **SOZIALBAU AG** (`sozialbau-<slug>`): `https://www.sozialbau.at/unternehmen/karriere-bei-uns`.
   - **ÖSW Konzern** (`oesw-<id>`): `https://oesw-gruppe.onlyfy.jobs/` (Onlyfy; Initiativbewerbungen weglassen).
6. **AT-Banken Wien – AML / Compliance / Risk / Audit / IT (`manual:AT-Banken`)**:
   - **Erste Group Wien** (`erste-<id>`): `https://erstegroup-careers.com/erste-group-austria/search/?q=&locationsearch=Wien` (SuccessFactors, gefiltert auf AML/KYC/Compliance/Risk/Audit/Finanz/IT).
   - **RBI – Raiffeisen Bank International Wien** (`rbi-<id>`): `https://jobs.rbinternational.com/search/?q=&locationsearch=Vienna` (SuccessFactors, gleicher Filter).
7. **FinTech & RegTech (`fintech`, öffentliche Job-APIs)** + **Erweiterung AI- & Krypto-Firmen**:
   - **FinTech & RegTech** (gleicher Filter wie Krypto: alle Stellen in Österreich/Wien sowie Compliance/AML/FinCrime/Risk/Audit/Governance/Fraud/Screening in EU/UK/CH):
     - Greenhouse: `ComplyAdvantage` (`complyadvantage`), `Veriff` (`veriff`), `N26` (`n26`), `Stripe` (`stripe`), `Adyen` (`adyen`), `Monzo` (`monzo`)
     - Ashby: `Hawk AI` (`hawk`), `Notabene` (`notabene`), `Sardine` (`sardine`), `Mollie` (`mollie`)
     - SmartRecruiters (`https://api.smartrecruiters.com/v1/companies/<slug>/postings?limit=100`, `releasedDate` → `pd`): `Wise` (`Wise`), `Scalable Capital` (`ScalableGmbH`)
   - **Krypto-Firmen (Ergänzung zu Abschnitt 8)**: `Crypto.com` (Lever `crypto`), `Binance` (Lever `binance`), `Copper` (Greenhouse `copperco`).
   - **AI-Unternehmen (Ergänzung zu Abschnitt 8)**: `DeepL` (Ashby `deepl`), `ElevenLabs` (Ashby `elevenlabs`), `Synthesia` (Ashby `synthesia`), `Scale AI` (Greenhouse `scaleai`), `Harvey AI` (Ashby `harvey`), `Black Forest Labs` (Ashby `black-forest-labs`), `Wayve` (Ashby `wayve`).
8. **Big 4 Österreich (`big4` / `manual:Big 4`, Erst-Erfassung 2026-12-16, Skript `fetch/big4.py`)**:
   - **Deloitte Österreich** (`deloitte-<id>`): SmartRecruiters-API `https://api.smartrecruiters.com/v1/companies/DeloitteAT/postings?limit=100&offset=…` (`check_robots=False` wie Wise/Scalable Capital; `releasedDate` → `pd`, `remote`/`hybrid` → `m`, Abteilung → `b`).
   - **EY Österreich** (`ey-<id>`): SAP SuccessFactors `https://careers.ey.com/ey/search/?q=&optionsFacetsDD_country=AT` (HTTP, Initiativbewerbungen ausgefiltert).
   - **KPMG Österreich** (`kpmg-<id>`): SAP SuccessFactors CSB `https://bewerbung.kpmg.at/sitemap.xml` und Stellenseiten (`common.csb_jobs`, Initiativbewerbungen ausgefiltert).
   - **PwC Österreich** (`pwc-<jobreqid>`): `https://www.pwc.at/de/karriere/jobsuche/suchergebnisse.html` (HTTP, eingebettetes `var jsondata = [...]`, `date` → `pd`, Link `stellenbeschreibung.html?wdjobreqid=…`).

9. **Quereinstieg, Ausbildung, Lehre (Vorgabe von Jake, 22.12.2026; Erst-Erfassung 2026-12-22, Skript `fetch/einstieg_quellen.py`)**. robots.txt erlaubt alle Abrufe (geprüft 22.12.2026). Auf den genannten Seiten stand am 22.12.2026 kein Kopier- oder Datenbankverbot; das ist keine Rechtsberatung. Gespeichert werden nur Fakten und der Link:
   - **waff** (`waff-<slug>`): `https://www.waff.at/ausbildungen/`, Prüfung gegen „N von N Kurse“, Frist und Geld von der Detailseite. Pflege, Pädagogik und abgelaufene Fristen werden nicht aufgenommen. Bedingungen: `https://www.waff.at/haftungsausschluss/`.
   - **AMS** (`ams-<shortHandle>`): `https://www.ams.at/organisation/karriere-beim-ams/aktuelle-stellenausschreibungen` nennt die JSON-Listen (`data-ws-url`), Prüfung: alle 9 Länder und die Bundesgeschäftsstelle vorhanden, Zahl gegen `totalResults`.
   - **Lidl** (`lidl-<postingId>`): JSON-Suche der Seite `https://karriere.lidl.at/jobsuche`. Alle Stellen werden gelesen und gegen `totalCount` geprüft. Aufgenommen werden nur Wiener PLZ und nur Lehrstellen oder Stellen, deren Text Quereinsteiger nennt. Bedingungen: `https://karriere.lidl.at/nutzungsbedingungen`.
   - **Volksbank** (`volksbank-<Nr>`, Rubrik AT-Banken): `https://jobs.volksbankwien.at/jobs.feed.json`, Prüfung gegen `numberOfItems`. `validThrough` ist immer Veröffentlichung + 2 Jahre und deshalb keine Frist.
   - **Wiener Städtische** (`wstaedt-<slug>`): Tabelle auf der Seite „Offene Stellen“. Die Seite nennt keine Gesamtzahl; geprüft wird, dass jeder Stellen-Link in einer vollständigen Zeile steht.
   - **Nicht angebunden** wegen der Bedingungen: SPAR, REWE, Hofer, dm, UNIQA, UniCredit Bank Austria, BAWAG, HYPO NOE, RLB NÖ-Wien, aws, Austro Control, WK Wien, BBG, AGES, OeAD, ÖGB, BFI Wien. VHS Wien sperrt den Abruf (HTTP 403).

### 11c Optionales Gehalts-/Einstufungsfeld `sal` & `jobs-data.js`
- **Lesen:** `fetch/gehaltsangabe.py` (`lies_gehalt`) liest den Betrag aus dem Text des Inserats, gemeinsam für alle Quellen mit Inseratstext (Ausnahmen: Bund, `immo.py`, `hausverwaltungen.py`, waff). Die Einheit steht nur dabei, wenn der Text sie nennt; ab 20.000 kann es nur ein Jahresgehalt sein. Bei Lehrstellen zählt das 1. Lehrjahr. Nennt das Inserat nichts, bleibt `sal` leer. Nie Beträge aus Kollektivverträgen ableiten.
- **Aktuell halten:** Lidl, waff, Stadtwerke, Flughafen, OMV, EVN und Coinfinity bringen `sal` bei jedem Lauf mit (`update_fields`). Alle anderen Seiten liest der Schritt `gehaelter` (`fetch/salary.py`) höchstens alle 7 Tage neu (`_salChecked`), je Lauf bis zu 120 Seiten direkt und bis zu 30 im Browser (Stadt Wien, PwC). Findet er keinen Betrag, bleibt der bisherige Wert.
- **Ohne Betrag im Inserat** (geprüft 29.12.2026): Bitpanda, Bybit, OKX, Scalable, OPEC Fund, E-Control. TRM Labs und Consensys nennen nur Spannen für die USA; sie bleiben leer. Die Inserate der GESIBA sind Bilder.
- `sal` (optional, z. B. `€ 6.004,70 · RIVIT 3`, `€ 4.672,30` oder `€ 56.854,00 /Jahr`): kann beim Bund direkt als 13./14. Feld (`x.Payment`, `x.Rating`) im Detail-Snippet übergeben oder per `python3 tool.py setsal SRC datei.tsv [--force]` nachgetragen werden. In `index.html` normalisiert `parseSalNum` Jahresgehälter (`/Jahr`) durch Division durch 14 für den direkten Sortiervergleich mit Monatsgehältern.
- `tool.py finalize` schreibt neben `jobs.json` automatisch `jobs-data.js` (`window.__JOBS__` + `window.__HIST__`) für lokalen `file://`-Doppelklick ohne CORS-Fehler.
<!-- <<< AGY -->

## 12 Automatischer Tageslauf (GitHub Actions, ohne KI)

### Ablauf
- Workflow `.github/workflows/tageslauf.yml`: täglich (Mo–So), Ergebnis soll am Vormittag da sein (Wunsch des Nutzers 15.12.2026: 8:00 Wiener Zeit). Vier Cron-Zeilen ab 00:17 UTC (Wien: 01:17 Winter / 02:17 Sommer), weil GitHub geplante Starte verspätet (18.–21.12.2026: 5:39 bis 9:49 Stunden) oder auslässt; nur auf dem Standard-Branch `main`.
  Der erste Start des Tages holt alle Quellen. Spätere Starte holen nur Quellen nach, die dabei ausfielen (`melden.py --offen`, Commit „Teillauf …“), sonst enden sie sofort.
  Lehnt eine Quelle den Abruf ab (HTTP 4xx außer 429, robots.txt), holen sie sie nicht nach. HTTP 429 („zu viele Anfragen“) gilt als vorübergehend. In `status.json` ersetzt das Nachholen das Ergebnis des Tages.
  Der erste Start des Tages macht den Lauf, spätere enden sofort, sobald der Commit „Tageslauf <heute>“ da ist. Läufe mit Exit-Code 1 speichern nichts, der nächste Start versucht es also erneut.
  Von Hand: Actions → „Tageslauf“ → „Run workflow“ (Eingaben: nur bestimmte Quellen, Probelauf). Läufe mit ausgewählten Quellen heißen im Commit „Teillauf …“ und ersetzen den Tageslauf nicht.
- `pipeline/run.py` arbeitet die Quellen aus `pipeline/fetch/registry.py` nacheinander ab, mit denselben `tool.py`-Befehlen wie oben
  (diff → Details nur für neue Stellen → prune → add → update, bzw. replace), danach `finalize`.
- Der Workflow schreibt `jobs.json`, `jobs-data.js`, `index.html`, `pipeline/history.json`, `pipeline/excluded.json` und den Bericht `pipeline/last_run.md` als Commit zurück. Ändert sich main während des Laufs, setzt er den Commit auf den neuen Stand und wiederholt das Hochladen einmal.
- Ansehen: Repository holen (`git pull` oder ZIP herunterladen) und `index.html` per Doppelklick öffnen. `jobs-data.js` liefert die Daten für `file://`. Nichts davon ist öffentlich.
- `.github/workflows/test.yml`: Probelauf bei jeder Änderung an `pipeline/` (Abgleich und finalize auf Kopien, kein Commit; Bericht `pipeline/probelauf.md`, nicht im Repository).

### Sicherungen
- Wie bisher: `prune` bricht bei < 85 % oder bei falscher Gesamtzahl (Bund, Wien, EU) ab; der EU-Abruf bricht ohne gelesene Frist ab.
- Quellen mit fertigen Datensätzen (`RecordGroup` in `pipeline/fetch/base.py`): weniger als 85 % der bekannten Stellen → Teil-Quelle wird übersprungen.
  Eine leere Liste gilt nur, wenn die Seite selbst „keine Stellen“ belegt. Portale mit Gesamtzahl (SuccessFactors, eRecruiter, VERBUND, UN, Wien) werden gegen diese Zahl geprüft.
- Scheitert eine Quelle oder Teil-Quelle, bleiben ihre Datensätze **unverändert** (auch `ls`), die anderen Quellen laufen weiter.
  Der Lauf speichert den Rest (Exit-Code 2) und bleibt grün, mit einer Warnung. `pipeline/status.json` zählt je Teil-Quelle und je Firma
  die letzten 5 Läufe und das Datum des letzten Erfolgs. Ab 2 Ausfällen meldet `pipeline/melden.py` das einmal im Issue „Tageslauf: Quellen übersprungen oder Fehler“. Ein voller Lauf ohne Ausfall schließt das Issue.
- Schlägt `finalize` fehl (Exit-Code 1), wird **nichts** gespeichert.

### Vollständigkeit (seit 22.12.2026)
Anlass: ASFINAG lieferte 11 von 25 Stellen. Ursache: Das Skript wartete nach dem Blättern fest 2,5 s. Während die Seite lud, war der
Weiter-Knopf nicht da; das Skript hielt das für das Ende der Liste. Der 11. Eintrag war der Menü-Link „Initiativbewerbung“.
- **Eine Prüfung für alle:** `common.vollstaendig(name, gelesen, gemeldet)`. Abweichung oder fehlende Gesamtzahl → Abbruch, Daten bleiben unverändert.
- **Nie fest warten.** `common.warte_auf` wartet auf eine Bedingung, höchstens `SEITE_MAX_S` = 90 s
  (gemessen: ASFINAG bis 30,0 s). Eine fehlende Seite ist ein Fehler, nie das Ende der Liste.
- **Liste ändert sich beim Blättern** (Post: 431 → 432, eine Stelle doppelt, zwei fehlen): `common.successfactors` beginnt von vorn, höchstens 3-mal.
- **Quellen ohne Gesamtzahl:** Eine fehlende Stelle ist dort nicht von einer nicht gelesenen zu unterscheiden. Sie verschwindet erst, wenn sie an
  zwei Tagen fehlt. Eine *neue* Stelle, die eine solche Quelle nicht liefert, kann das Skript **nicht** erkennen.
  Der Bericht nennt je Teil-Quelle „Gesamtzahl geprüft“ oder „Quelle nennt keine Gesamtzahl“.
- **ASFINAG, KPMG, ORF (seit 25.12.2026):** Die Liste kommt aus der Sitemap, weil robots.txt die Schnittstelle der Seite (`/services/`) sperrt.
  Die Sitemap nennt keine Gesamtzahl, kein Datum der Veröffentlichung und keinen Bereich. Jede Stellenseite muss lesbar sein; nur HTTP 404/410 gilt als „offline“.
- **IAEA:** Der Server meldet eine Stelle mehr, als er liefert (22.12.2026: 19 gemeldet, 18 geliefert, in jeder Sortierung). Welche fehlt, sagt er nicht.
  Das Skript übernimmt die Liste nur, wenn zwei Sortierungen dieselben Stellen liefern, und zählt sie als „ohne Gesamtzahl“.
- **Server nicht erreichbar (Verbindungsaufbau scheitert):** GitHub vergibt die Rechner für den Lauf zufällig, in Azure oder in AWS (Log, Schritt
  „Set up job“, Zeile `Cloud`/`Region`). Ausgewertet am 22.12.2026: In allen 5 Läufen auf AWS antworteten einzelne Server nicht (BWSG, Wien Holding,
  ASFINAG, EPO, EY, OMV, Erste Group), in den 19 ausgewerteten Läufen auf Azure trat das nie auf. Die Daten bleiben dann unverändert.
- Neue Quelle: Gesamtzahl der Seite suchen und `vollstaendig` aufrufen. Schutz nie lockern, damit ein Lauf grün wird.
- Tests: `pipeline/test_vollstaendig.py`.

### Abgleich bei Quellen mit fertigen Datensätzen
- Bekannte Stellen behalten ihre gepflegten Felder (`t`, `g`, `d`, `b`, `c`, `a`, `m`, `s`, `u`, `o`, `bef`, `p`, `l`, `l2`) und ihre `id`.
  Übernommen werden die Frist `f` (wenn die Quelle eine nennt) und Felder, die bisher leer waren (z. B. `sal`, `o`). `pd` wird nur bei neuen Stellen gesetzt
  (SuccessFactors-Portale zeigen ein Datum, das bei Neu-Veröffentlichung springt; Test 15.12.2026: BVAEB).
- Zuordnung neu ↔ bekannt: gleiche `id`, sonst gleicher Link mit gleichem Titel, sonst gleiches Aktenzeichen (z. B. `Europol/2026/TA/AD7/786`), jeweils nur bei eindeutigem Treffer: dieselbe Stelle. Nur gleicher normalisierter Titel: neue Stelle mit `id`, Link, Ort und Frist der Quelle; die alte gilt als weggefallen. `g`, `b` und `c` gehen über, wenn genau eine alte und eine neue Stelle den Titel haben. Der Filter der Quelle gilt auch hier.
- SuccessFactors: Fehlt der Ort in der Liste, gilt der Ort im Link der Quelle (`/job/Wien-<Titel>-1030/…`, `common.ort_im_link`).
- Nennt die Quelle keinen Ort, bleibt `o` leer (Seite: „Ort unklar“). Kein Skript setzt „Wien“ ein. Steht bei einer bekannten Stelle nur „Wien“ und nennt die Quelle keinen Ort, wird `o` geleert (alter Ersatzwert); genauere Orte bleiben.
- Datensätze ohne `id`, `t` oder `c`: Nur diese Teil-Quelle wird übersprungen. `tool.py add`/`replace` speichert keine unvollständigen oder doppelten Datensätze.
- Filter (Post-Hilfsjobs, AT-Banken-Fachbereiche, BIG/WrWKS-Bereiche, Initiativbewerbungen) gelten nur für **neue** Stellen. Bekannte Stellen bleiben, solange sie online sind.
- Neue Stellen: Gruppe `g` = Bereich laut Quelle, sonst Name des Trägers. Kategorie `c` aus dem Titel (`pipeline/fetch/cat.py`). `pd` nur, wenn die Quelle ein Datum zeigt.

### robots.txt
Alle Abrufe beachten robots.txt: Listen und Schnittstellen (`common.GepruefteSitzung`), Seiten und Datenabrufe im Browser (`common.Browser`), Detailseiten für Gehälter (`salary._nach_robots`).
Regeln nach RFC 9309 (`pipeline/fetch/robots.py`): Platzhalter `*` und `$`, die längste passende Regel gilt. Keine Datei (HTTP 4xx): erlaubt. Nicht lesbar (Netzfehler, 429, 5xx): Die Quelle wird übersprungen und später nachgeholt.
Meldet eine Quelle „robots.txt sperrt“, darf die Sperre nicht umgangen werden: Der Nutzer entscheidet über Ausnahme oder Entfernen. Der Lauf nennt im Protokoll auch Datenabrufe, die der Browser deshalb nicht geladen hat.
Ausnahmen (geprüft am 15.12.2026 aus GitHub Actions):
| Quelle | Host | robots.txt |
|---|---|---|
| ESMA | esmacareers.adequasys.com | `Disallow: /` |
| GESIBA | gesiba.pi-asp.de | `Disallow: /` |
| ÖGK (XML-Export) | recruitingapp-5692.de.umantis.com | `Disallow: /` |
<!-- >>> AGY [2026-12-16] Big 4: Deloitte nutzt ebenfalls api.smartrecruiters.com -->
| Wise, Scalable Capital, Deloitte | api.smartrecruiters.com | `Disallow: /` (nur LinkedInBot erlaubt) |
<!-- <<< AGY -->
| ENISA | opportunities.enisa.europa.eu | nicht lesbar (HTTP 500, 25.12.2026), keine Sperre bekannt; Entscheidung des Nutzers am 25.12.2026 |

**Entscheidung des Nutzers am 15.12.2026: diese Quellen trotzdem abrufen (private Nutzung).** Im Code: `robots.AUSNAHMEN`.
**Entscheidung des Nutzers am 22.12.2026: CTBTO (career2.successfactors.eu) und EPO (jobs.epo.org) entfernen**, weil robots.txt den Abruf sperrt. Beide werden nicht mehr abgerufen, ihre bisherigen Stellen entfernt der nächste Lauf.
**Entscheidung des Nutzers am 25.12.2026: ASFINAG, KPMG und ORF über die Sitemap lesen**, weil robots.txt `/services/` sperrt. `/sitemap.xml` und `/job/` sind nicht gesperrt.
Die robots.txt von erecruitment.eib.org war nicht lesbar (HTTP 403); der Seitenabruf selbst funktioniert.

### Wenn ein Lauf fehlschlägt (hier kommt KI ins Spiel, nur dann)
1. Issue „Tageslauf: Quellen übersprungen oder Fehler“ bzw. `pipeline/last_run.md` lesen: welche Quelle, welche Meldung.
2. Lokal testen: `pip install -r pipeline/requirements.txt && python -m playwright install chromium`, dann `python pipeline/run.py --dry-run <quelle>`.
3. Skript in `pipeline/fetch/` anpassen, als Pull-Request einreichen. Der Workflow „Probelauf“ prüft die Änderung gegen die echten Seiten.
4. Nach dem Merge: „Tageslauf“ von Hand starten.

### Quellen und Skripte
| Name in run.py | tool.py-Quelle | Skript | Art |
|---|---|---|---|
| bund, wien, eu | bund, wien, eu | `fetch/portals.py` + `fetch/js/*.js` (Snippets aus Abschnitt 1–5, seit 22.12.2026 mit strengerer Vollständigkeitsprüfung, maßgeblich ist `fetch/js`; Bund-Detail zusätzlich `Payment`/`Rating` für `sal`) | Headless-Chromium |
| ezb, eib | ecb, eib | `fetch/portals.py` + Snippets Abschnitt 4–5 | Headless-Chromium |
| eu-extra | eu-extra | `fetch/traeger.py`: esma, europol, esm, eppo, fra | HTTP / Chromium (Europol, EPPO, FRA) |
| fma, oenb, e-control, rtr, statistik, oebfa, schienen-control | manual:… | `fetch/aufsicht.py` | HTTP |
| int-org, wohnen, wiener-stadtwerke, wien-holding, brz, oebb, asfinag, post, verbund, orf, sozialversicherung, ak-wien, at-banken, coinfinity | manual:… / krypto-manual | `fetch/traeger.py` | HTTP / Chromium (GESIBA) |
<!-- >>> AGY [2026-12-16] Big 4 Österreich -->
| big4 | manual:Big 4 | `fetch/big4.py`: deloitte, ey, kpmg, pwc | HTTP |
<!-- <<< AGY -->
| waff, ams, lidl, wiener-staedtische, Volksbank in at-banken | manual:… | `fetch/einstieg_quellen.py` | HTTP |
| ai, krypto, fintech | ai, krypto, fintech | `fetch/firms.py` (Python-Fassung von Abschnitt 8 + 11b.7, dazu SmartRecruiters) | HTTP (Job-APIs) |

## Tests der Seite
- `tests/test_seite.py` prüft `index.html` und `features/` in Chromium, ohne Netz. Der Workflow „Seitentest“ startet die Tests in jedem Pull-Request, der die Seite ändert.
- Lokal: `python -m unittest discover -s tests`. Ein anderes Chromium wählt `CHROMIUM_PATH`.
- Öffi-Hinweis (Vorgabe von Jake, 25.12.2026): wenn `o` eine Wiener Postleitzahl oder Wien nennt. Das Ziel ist der Ort aus dem Inserat, nie die Zentrale des Arbeitgebers.

## Hintergrundbild (Colour Cycling)
- `features/hintergrund.js` zeichnet das Bild und steuert das Menü „Bild“. `features/fraktalflug.js` rechnet die endlosen Fraktalflüge, `features/fraktalformen.js` liefert dazu die Formen außer Mandelbrot. `hintergrund/seifenhaut.js` (hell und dunkel), `hintergrund/goldspirale.js`, `hintergrund/nordlicht.js`, `hintergrund/glut.js` und `hintergrund/amethyst.js` (endlose Flüge in die Mandelbrot-Menge), `hintergrund/kugeln.js`, `hintergrund/faecher.js`, `hintergrund/perlen.js`, `hintergrund/ketten.js` und `hintergrund/kristalle.js` (endlose Flüge durch andere Formen; alle Flüge werden live gerechnet und folgen dem Farbschema), `hintergrund/rifftag.js` und `hintergrund/riffnacht.js` (Riff bei Tag und Nacht), `hintergrund/qualle.js` (Rippenqualle, hell und dunkel) und `hintergrund/strand.js` (Pixelart) enthalten die Bilddaten. Die Seite lädt nur das gewählte Bild. Ohne Auswahl zeigt sie `ketten` (Konstante `STANDARD` in `features/hintergrund.js`).
- Bild ändern: Skript in `hintergrund/quelle/` anpassen und den Befehl oben im Skript ausführen (`seifenhaut.py`, `flug.py` (Mandelbrot, braucht zusätzlich `mpmath`), `formen.py` (andere Formen, braucht `mpmath` und `playwright`), `riff.py`, `qualle.py` oder `strand.py`; braucht `numpy` und `pillow`, Seifenhaut, Riff und Rippenqualle auch `g++`). Die `.js`-Dateien nicht von Hand ändern.
- Tests der Fraktalflüge: `python3 -m unittest test_flug test_formen` in `hintergrund/quelle/` und `node --test hintergrund/quelle/test_fraktalflug.mjs`.
- Beim Veröffentlichen des Artifacts gehören `features/hintergrund.js`, `features/fraktalflug.js`, `features/fraktalformen.js`, `hintergrund/seifenhaut.js`, die neun Fraktalflüge, `hintergrund/rifftag.js`, `hintergrund/riffnacht.js`, `hintergrund/qualle.js` und `hintergrund/strand.js` dazu.
