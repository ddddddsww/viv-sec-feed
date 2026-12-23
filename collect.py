import datetime,json,re,sys,time,urllib.request
from pathlib import Path
ISSUERS={"0000913290": "FRO", "0001679049": "INSW", "0001815779": "HAFN", "0001483934": "STNG", "0001331284": "DHT", "0001655891": "TRMD", "0001964954": "ECO", "0001419945": "TNK", "0001000177": "NAT", "0001166663": "TEN", "0001577437": "ASC", "0001481241": "PSHG"}
FORMS={'6-K','20-F','10-Q','10-K','8-K'}
def parse(cik,obj):
    if int(obj['cik'])!=int(cik):raise ValueError('CIK mismatch')
    name=obj['name']
    if not re.fullmatch(r"[\w .,'()/&-]+",name):raise ValueError('Review issuer name')
    r=obj['filings']['recent']
    rows={}
    for j,key in enumerate(r['accessionNumber']):
        form=r['form'][j]
        if form.removesuffix('/A') not in FORMS:continue
        doc=r['primaryDocument'][j]
        if not re.fullmatch(r'\d{10}-\d{2}-\d{6}',key) or not re.fullmatch(r'[\w.-]+\.html?',doc):continue
        date=r['filingDate'][j]
        accepted=r['acceptanceDateTime'][j]
        datetime.date.fromisoformat(date)
        datetime.datetime.fromisoformat(accepted.replace('Z','+00:00'))
        rows[key]=[key,cik,name,form,date,accepted,doc]
    if not rows:raise ValueError('No filings for '+cik)
    return sorted(rows.values(),key=lambda r:r[5],reverse=True)[:12]
import re,json,html,time,sys,urllib.request,datetime
asset=r'\b(?:tankers?|vessels?|ships?|VLCCs?|LR[12]s?|MR[12]?s?|aframax(?:es)?|suezmax(?:es)?|panamax(?:es)?|newbuildings?)\b'
rules={
'SLB':r'sale[- ](?:and[- ])?lease[- ]?back',
'NB':r'(?:shipbuilding (?:agreements?|contracts?)|newbuilding (?:agreements?|contracts?|orders?)|ordered .{0,45}newbuildings?)',
'MOA':r'\b(?:MOAs?|memorand(?:um|a) of agreement)\b',
'BUY':r'\b(?:purchas(?:e|ed|ing)|acquir(?:e|ed|ing)|acquisition of|exercise[d]? .{0,22}purchase option)\b',
'SELL':r'\b(?:sold|sell|selling|sale of|disposal of|divested)\b',
'TC':r'\btime[- ]charter(?:s|ed|ing)?\b'}
def scan(raw):
    hits={}; files=[]
    for doc in raw.decode('utf-8','replace').split('<DOCUMENT>')[1:]:
        name=re.search(r'<FILENAME>([\w.-]+\.html?)\s',doc,re.I)
        typ=re.search(r'<TYPE>([^\r\n<]+)',doc)
        if not name or not typ or not re.match(r'(6-K|8-K|10-K|10-Q|20-F|EX-)',typ[1]):continue
        text=doc.split('<TEXT>')[-1].split('</TEXT>')[0]
        text=re.sub(r'<(script|style|ix:header)\b[^>]*>.*?</\1>',' ',text,flags=re.I|re.S)
        text=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',text))).strip()
        if len(text)<80:continue
        files.append(name[1])
        for s in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9])',text):
            if not re.search(asset,s,re.I):continue
            for tag,rule in rules.items():
                for m in re.finditer(rule,s,re.I):
                    area=s[max(0,m.start()-95):m.end()+95]
                    if not re.search(asset,area,re.I):continue
                    if tag in ('BUY','SELL') and re.search(r'(?:share|securities|stock|repurchase|gain (?:from|on)|loss (?:from|on)|capital gain|capital loss|held for sale|net proceeds from|bunker|fuel)',area,re.I):continue
                    if tag in ('BUY','SELL') and re.search(r'lease[- ]?back',area,re.I):continue
                    if tag=='TC' and re.search(r'equivalent|TCE|revenue|average',area,re.I):continue
                    excerpt=s[max(0,m.start()-115):m.end()+195]
                    score=3*bool(re.search(r'\$|USD',excerpt))+2*bool(re.search(r'agreed|entered|announced|signed|delivered|contracted|completed',excerpt,re.I))+int(bool(re.search(r'2026',excerpt)))
                    if tag not in hits or hits[tag][0]<score:hits[tag]=[score,name[1],excerpt,m[0]]
                    break
    if not files: raise ValueError('No readable HTML')
    return {'files':files,'full':b'<SEC-DOCUMENT>' in raw[:500], 'hits':{k:v[1:] for k,v in hits.items()}}
import os
def get(url):
    time.sleep(1)
    req=urllib.request.Request(url,headers={'User-Agent':'VIV Research '+os.environ['SEC_EMAIL']})
    with urllib.request.urlopen(req,timeout=45) as f:
        data=f.read(40000001)
        if len(data)>40000000:raise ValueError('over 40 MB')
        return data
def refresh(fetch):
    p=Path('feed.json')
    old=json.loads(p.read_text(encoding='utf8'))
    rows=[];evidence={};pending=[]
    for c,ticker in ISSUERS.items():
        obj=json.loads(fetch('https://data.sec.gov/submissions/CIK'+c+'.json'))
        if ticker not in obj['tickers']:raise ValueError('issuer change '+ticker)
        fresh=parse(c,obj)
        if max(r[5] for r in fresh)<max(r[5] for r in old['rows'] if r[1]==c):raise ValueError('stale response '+ticker)
        rows+=fresh
    rows.sort(key=lambda r:r[5],reverse=True)
    for k,c,*_ in rows:
        if k in old['evidence']:
            evidence[k]=old['evidence'][k];continue
        try:
            body=fetch('https://www.sec.gov/Archives/edgar/data/'+str(int(c))+'/'+k.replace('-','')+'/'+k+'.txt')
            if b'</SEC-DOCUMENT>' not in body:raise ValueError('incomplete')
            evidence[k]=scan(body)
        except Exception as err:
            if getattr(err,'code',0) in (403,429):raise
            pending.append(k)
    print(len(rows),'filings;',len(evidence),'scanned; pending',pending)
    if rows==old['rows'] and evidence==old['evidence']:return
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(dict(rows=rows,evidence=evidence,asof=datetime.datetime.now(datetime.timezone.utc).date().isoformat()),ensure_ascii=True),encoding='utf8')
    tmp.replace(p)
if __name__=='__main__':
    if not re.fullmatch(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]+',os.getenv('SEC_EMAIL','')):sys.exit('Configure SEC_EMAIL in Actions secrets')
    refresh(get)
