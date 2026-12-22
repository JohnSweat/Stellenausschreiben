import sys,re,json,urllib.parse as U,concurrent.futures as F,urllib.robotparser as RP
sys.path.insert(0,'pipeline')
import requests
from bs4 import BeautifulSoup
from fetch.common import UA
# name | genutzte Abruf-URL | Startseiten fuer Rechtliches (Leerzeichen getrennt)
S='''Bund|https://bund.jobboerse.gv.at/sap/bc/jobs/|https://bund.jobboerse.gv.at/ https://www.jobboerse.gv.at/
Wien|https://jobs.wien.gv.at/stellenangebote/|https://jobs.wien.gv.at/ https://www.wien.gv.at/
EU|https://eu-careers.europa.eu/jobs_en|https://eu-careers.europa.eu/en https://commission.europa.eu/index_en
EZB|https://talent.ecb.europa.eu/careers/SearchJobs|https://talent.ecb.europa.eu/careers https://www.ecb.europa.eu/home/html/index.en.html
EIB|https://erecruitment.eib.org/psc/hr/EIBJOBS/CAREERS/c/HRS_HRAM_FL.HRS_CG_SEARCH_FL.GBL|https://www.eib.org/en/index
ESMA|https://esmacareers.adequasys.com/|https://www.esma.europa.eu/
Europol|https://www.europol.europa.eu/work-with-us/careers/open-vacancies|https://www.europol.europa.eu/
ESM|https://www.esm.europa.eu/careers/vacancies|https://www.esm.europa.eu/
EPPO|https://www.eppo.europa.eu/careers/vacancies_en|https://www.eppo.europa.eu/en
FRA|https://fra.gestmax.eu/search|https://fra.europa.eu/en https://fra.gestmax.eu/
AMLA|https://amla.gestmax.eu/search|https://www.amla.europa.eu/index_en https://amla.gestmax.eu/
EBA|https://www.careers.eba.europa.eu/en|https://www.eba.europa.eu/
EIOPA|https://eiopa.gestmax.eu/search|https://www.eiopa.europa.eu/index_en
SRB|https://www.srb.europa.eu/en/vacancies|https://www.srb.europa.eu/en
ACER|https://careers.acer.europa.eu/|https://www.acer.europa.eu/
ENISA|https://opportunities.enisa.europa.eu/en|https://www.enisa.europa.eu/
eu-LISA|https://erecruitment.eulisa.europa.eu/en|https://www.eulisa.europa.eu/
FMA|https://karriere.fma.gv.at/de/|https://www.fma.gv.at/
OeNB|https://karriere.oenb.at/Jobs|https://www.oenb.at/
E-Control|https://www.e-control.at/stellenangebote|https://www.e-control.at/
RTR|https://www.rtr.at/rtr/was_wir_tun/Arbeiten_in_der_RTR/karriere_3/Karriere.de.html|https://www.rtr.at/
Statistik|https://www.statistik.at/ueber-uns/karriere/jobangebote|https://www.statistik.at/
OeBFA|https://www.oebfa.at/Karriere/Aktuelle-Stellenangebote.html|https://www.oebfa.at/
Schienen-Control|https://www.schienencontrol.gv.at/jobs|https://www.schienencontrol.gv.at/
UN|https://careers.un.org/api/public/opening/jo/list/filteredV2/en|https://careers.un.org/ https://www.un.org/en/
UNIDO|https://careers.unido.org/search/|https://careers.unido.org/ https://www.unido.org/
OPEC Fund|https://careers.opecfund.org/search/|https://opecfund.org/
OSZE|https://vacancies.osce.org/jobs/search/|https://vacancies.osce.org/ https://www.osce.org/
IAEA|https://iaea.taleo.net/careersection/ex/jobsearch.ftl|https://www.iaea.org/
CTBTO|https://career2.successfactors.eu/career|https://www.ctbto.org/
ICMPD|https://careers.icmpd.org/|https://www.icmpd.org/
EPO|https://jobs.epo.org/services/recruiting/v1/jobs|https://jobs.epo.org/ https://www.epo.org/en
IIASA|https://iiasa.onlyfy.jobs/|https://iiasa.ac.at/
GESIBA|https://gesiba.pi-asp.de/bewerber-web/|https://www.gesiba.at/
WWHB|https://jobs.hausbetreuung-wien.at/search/|https://www.hausbetreuung-wien.at/
WrWKS|https://www.wrwks.at/wp-json/wp/v2/job?per_page=100|https://www.wrwks.at/
SOZIALBAU|https://www.sozialbau.at/unternehmen/karriere-bei-uns|https://www.sozialbau.at/
OeSW|https://oesw-gruppe.onlyfy.jobs/|https://www.oesw.at/
IMV|https://imv.bewerberportal.at/Jobs|https://www.imv.at/
Rustler|https://rustler.eu/karriere/offene-stellen/|https://rustler.eu/
BWSG|https://www.bwsg.at/unternehmen/offene-stellen/|https://www.bwsg.at/
Heimat Oesterreich|https://www.heimat-oesterreich.at/de/Unternehmen/Jobs-Karriere|https://www.heimat-oesterreich.at/
CA Immo|https://caimmo.onlyfy.jobs/de|https://www.caimmo.com/
Stadtwerke|https://jobs.wienerstadtwerke.at/jobPublication/list.json|https://www.wienerstadtwerke.at/
Wien Holding|https://who-rexx.wienholding.at/de/|https://www.wienholding.at/
BRZ|https://www.brz-jobs.at/Jobs|https://www.brz.gv.at/
OeBB|https://jobfeed.oebb.at/?language=de|https://karriere.oebb.at/ https://www.oebb.at/
ASFINAG|https://karriere.asfinag.at/go/Alle-Stellenangebote/5055101/|https://www.asfinag.at/
Post|https://karriere.post.at/search/?q=|https://www.post.at/ https://karriere.post.at/
VERBUND|https://jobs.verbund.com/api/joblist/GetJobs|https://www.verbund.com/
ORF|https://jobs.orf.at/search/?q=|https://der.orf.at/ https://jobs.orf.at/
VIE|https://karriere.viennaairport.com/jobboerse|https://karriere.viennaairport.com/ https://www.viennaairport.com/
OMV|https://careers.omv.com/search/|https://www.omv.com/en
A1|https://jobs.a1.com/de/wp-json/a1-group/v1/filter-jobs|https://jobs.a1.com/de/ https://www.a1.net/
Lotterien|https://www.glueckimjob.cal-group.at/api/jobs|https://www.glueckimjob.cal-group.at/ https://www.casinos.at/ https://www.lotterien.at/
EVN|https://karriere.evn.at/api/v1/jobs|https://karriere.evn.at/ https://www.evn.at/
OeSD|https://www.staatsdruckerei.at/jm-ajax/get_listings/|https://www.staatsdruckerei.at/
Muenze|https://www.muenzeoesterreich.at/ueber-uns/offene-stellen|https://www.muenzeoesterreich.at/
BVAEB|https://karriere.bvaeb.at/search/|https://www.bvaeb.at/
SVS|https://karriere.svs.at/search/|https://www.svs.at/
ITSV|https://karriere.itsv.at/search/|https://www.itsv.at/
AK Wien|https://jobs.akwien.at/search/?q=|https://wien.arbeiterkammer.at/
Erste|https://erstegroup-careers.com/search/|https://www.erstegroup.com/de/home
RBI|https://jobs.rbinternational.com/search/|https://www.rbinternational.com/de.html
Deloitte|https://api.smartrecruiters.com/v1/companies/DeloitteAT/postings|https://www.deloitte.com/at/de.html
EY|https://careers.ey.com/search/|https://www.ey.com/de_at
KPMG|https://bewerbung.kpmg.at/go/Alle-Stellen/9402055/|https://kpmg.com/at/de.html
PwC|https://www.pwc.at/de/karriere/jobsuche/suchergebnisse.html|https://www.pwc.at/de.html
Greenhouse|https://boards-api.greenhouse.io/v1/boards/bitpanda/jobs|https://www.greenhouse.com/
Ashby|https://api.ashbyhq.com/posting-api/job-board/openai|https://www.ashbyhq.com/
Lever|https://api.lever.co/v0/postings/binance?mode=json|https://www.lever.co/
Workable|https://apply.workable.com/api/v1/widget/accounts/huggingface|https://www.workable.com/
Coinfinity|https://coinfinity.co/karriere|https://coinfinity.co/
NEU UNIQA|https://careers.uniqagroup.com/search/?q=&locationsearch=Wien|https://careers.uniqagroup.com/
NEU UniCredit|https://careers.unicredit.eu/de_DE/jobsuche|https://careers.unicredit.eu/de_DE/jobsuche https://www.bankaustria.at/ https://www.unicreditgroup.eu/en.html
NEU BAWAG|https://jobs.bawaggroup.at/search/?q=|https://jobs.bawaggroup.at/ https://www.bawaggroup.com/ https://www.bawag.at/
NEU AMS|https://www.ams.at/organisation/karriere-beim-ams/aktuelle-stellenausschreibungen|https://www.ams.at/ https://ams-wien.onlyfy.jobs/
NEU Volksbank|https://jobs.volksbankwien.at/jobs.feed.json|https://jobs.volksbankwien.at/ https://www.volksbank.at/
NEU RLB|https://stellenangebote.raiffeisenbank.jobs/Jobs|https://www.raiffeisenbank.jobs/ https://www.raiffeisen.at/noew/rlb/de/privatkunden.html
NEU aws|https://aws.onlyfy.jobs/de|https://www.aws.at/
NEU HYPO NOE|https://karriere.hyponoe.at/ihr-job|https://www.hyponoe.at/
NEU waff|https://www.waff.at/job-suche/|https://www.waff.at/
NEU Austro Control|https://karriere.austrocontrol.at/Jobs|https://www.austrocontrol.at/
NEU dm|https://www.dm-jobs.at/job-listing/|https://www.dm.at/impressum-218894 https://www.dm-jobs.at/
NEU SPAR|https://jobs.spar.at/de_DE/SparCareers/offene-stellen|https://www.spar.at/
NEU Lidl|https://karriere.lidl.at/jobsuche|https://karriere.lidl.at/nutzungsbedingungen https://karriere.lidl.at/
NEU Hofer|https://karriere.hofer.at/jobsuche|https://www.hofer.at/de/informationen/datenschutzhinweis-impressum.html
NEU Wiener Staedtische|https://www.wienerstaedtische.at/karriere/guterjob/jobs-bewerbung/offene-stellen.html|https://www.wienerstaedtische.at/
NEU BFI|https://www.bfi.wien/karriere|https://www.bfi.wien/
NEU WKW|https://karriere-wkw.wko.at/jobs|https://www.wko.at/
NEU BBG|https://www.bbg.gv.at/unternehmen/jobs-karriere|https://www.bbg.gv.at/
NEU AGES|https://jobs.ages.at/Jobs|https://www.ages.at/
NEU OeAD|https://oead.recruitee.com/api/offers/|https://oead.at/de/
NEU UniWien|https://jobs.univie.ac.at/search/|https://www.univie.ac.at/
NEU TU|https://jobs.tuwien.ac.at/Jobs|https://www.tuwien.at/
NEU MedUni|https://karriere.meduniwien.ac.at/bewerbung/offene-stellen/|https://www.meduniwien.ac.at/
NEU OEGB|https://www.oegb.at/der-oegb/Jobs|https://www.oegb.at/'''
LEG=re.compile(r'nutzungsbed|terms|legal|rechtlich|impressum|imprint|disclaimer|\bagb\b|copyright|urheber|offenlegung|haftung',re.I)
KEY=re.compile(r'automati|vervielf|reproduc|scrap|crawl|robot|kommerz|commerc|privat(?:en|e|er)? (?:gebrauch|nutzung|zweck)|personal use|personal, non|datenbank|database|text.{0,6}data.?mining|zustimmung de[rs]|prior (?:written )?(?:consent|permission|authori)|genehmigung|redistribut|systematic|weitergabe|weiterverwend|re-?use',re.I)
s=requests.Session();s.headers.update({'User-Agent':UA,'Accept-Language':'de-AT,de;q=0.9,en;q=0.8'})
def g(u):
    try:
        r=s.get(u,timeout=25);return r.status_code,r.url,r.text if 'pdf' not in r.headers.get('content-type','') else '',r.headers.get('content-type','')
    except Exception as e:return 0,u,'',repr(e)[:120]
def robots(u):
    p=U.urlsplit(u);c,fu,t,ct=g(f'{p.scheme}://{p.netloc}/robots.txt')
    ok=c==200 and '<html' not in t[:500].lower()
    d={'status':c}
    if ok:
        rp=RP.RobotFileParser();rp.parse(t.splitlines())
        d['star']=rp.can_fetch('*',u);d['python-requests']=rp.can_fetch('python-requests',u);d['txt']=re.sub(r'\n+','\n',t)[:700]
        d['tdm']=re.findall(r'(?im)^.*(?:tdm|content-signal|no[- ]?text).*$',t)[:3]
    else:d['note']=ct
    return d
def one(l):
    n,u,home=l.split('|');o={'name':n,'url':u,'robots':robots(u)}
    c,fu,t,ct=g(u) if o['robots'].get('star',True) else ('robots','','','')
    o['abruf']=[c,fu,len(t),ct]
    pages={}
    for h in home.split():
        c,fu,t,ct=g(h);pages[fu]=(c,t)
        b=BeautifulSoup(t,'lxml');L=[]
        for a in b.select('a[href]'):
            x=U.urljoin(fu,a['href']).split('#')[0]
            if x.startswith('http') and LEG.search(a.get_text(' ')+' '+x) and x not in L and x!=fu and not x.lower().endswith('.pdf'):L.append(x)
        for x in L[:7]:
            if x not in pages:
                c,f2,t,ct=g(x);pages[x]=(c,t)
    o['recht']=[]
    for x,(c,t) in pages.items():
        b=BeautifulSoup(t,'lxml');[e.decompose() for e in b(['script','style','nav','noscript'])]
        tx=re.sub(r'\s+',' ',b.get_text(' '));hits=[]
        for q in re.split(r'(?<=[.;!?]) ',tx):
            if KEY.search(q) and not re.search(r'cookie|personenbezog|personal data|verarbeitung ihrer daten|DSGVO|GDPR',q,re.I) and len(q)>30:
                q=q[:420]
                if q not in hits:hits.append(q)
        if hits or (LEG.search(x)):o['recht'].append({'u':x,'s':c,'len':len(tx),'h':hits[:7]})
    return o
with F.ThreadPoolExecutor(12) as ex:
    for r in ex.map(one,S.splitlines()):print('@@'+json.dumps(r,ensure_ascii=False),flush=True)
