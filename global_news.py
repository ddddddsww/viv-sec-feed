import json,os,datetime as dt,email.utils,urllib.request as req,urllib.parse as url,re,html,time,xml.etree.ElementTree as ET
from pathlib import Path
owners={'KEX': ['0000056047', 'KIRBY CORP'], 'CMBT': ['0001604481', 'CMB.TECH NV'], 'GLNG': ['0001207179', 'GOLAR LNG LTD'], 'NMM': ['0001415921', 'Navios Maritime Partners L.P.'], 'LPG': ['0001596993', 'DORIAN LPG LTD.'], 'SFL': ['0001289877', 'SFL Corp Ltd.'], 'CCEC': ['0001392326', 'Capital Clean Energy Carriers Corp.'], 'TK': ['0000911971', 'TEEKAY CORP LTD'], 'NVGS': ['0002152859', 'Navigator Gas plc'], 'FLNG': ['0001772253', 'Flex LNG Ltd.'], 'GASS': ['0001328919', 'StealthGas Inc.'], 'IMPP': ['0001876581', 'Imperial Petroleum Inc./Marshall Islands'], 'TORO': ['0001941131', 'TORO CORP.'], 'PXS': ['0001640043', 'Pyxis Tankers Inc.'], 'TOPS': ['0001296484', 'TOP SHIPS INC.'], 'CISS': ['0001951067', 'C3is Inc.']}
urls={'bse': 'https://www.bseindia.com/data/xml/announcements.xml', 'fro': 'https://www.frontlineplc.cy/feed/', 'dht': 'https://www.dhtankers.com/feed/', 'haf': 'https://hafnia.com/feed/', 'nat': 'https://www.nat.bm/feed/', 'sc': 'https://www.scorpiotankers.com/feed/', 'teekay': 'https://www.teekay.com/feed/', 'eia': 'https://www.eia.gov/rss/todayinenergy.xml', 'nyk': 'https://www.nyk.com/english/news/2026/', 'bw': 'https://www.bwlpg.com/feed/', 'bwg': 'https://bw-group.com/feed/', 'flex': 'https://www.flexlng.com/feed/', 'gc': 'https://gcaptain.com/feed/', 'osl_FRO': 'https://live.euronext.com/en/listview/company-press-release/52192', 'osl_HAFN': 'https://live.euronext.com/en/listview/company-press-release/241895', 'osl_BWLPG': 'https://live.euronext.com/en/listview/company-press-release/203005', 'osl_WAWI': 'https://live.euronext.com/en/listview/company-press-release/170741', 'osl_STOLT': 'https://live.euronext.com/en/listview/company-press-release/175163', 'osl_ODF': 'https://live.euronext.com/en/listview/company-press-release/41194', 'osl_CMBT': 'https://live.euronext.com/en/listview/company-press-release/112417', 'osl_WEST': 'https://live.euronext.com/en/listview/company-press-release/223383', 'osl_ECO': 'https://live.euronext.com/en/listview/company-press-release/238771'}
brands=dict(fro='FRO',nat='NAT',sc='STNG',dht='DHT',haf='HAFN',teekay='TK',bw='BWLPG',bwg='BW Group',flex='FLNG',nyk='NYK',eia='EIA',gc='gCaptain')
def clean(x):
    return ' '.join(html.unescape(re.sub('<[^>]+>',' ',x or '')).split())
def fetch(key,addr):
    time.sleep(1)
    email=os.environ.get('SEC_EMAIL','').strip()
    if key.startswith('us_') and '@' not in email:raise ValueError('SEC_EMAIL missing')
    with req.urlopen(req.Request(addr,headers={'User-Agent':'VIV Research '+(email if key.startswith('us_') else 'news reader')}),timeout=16) as r:
        return r.read(9000000)
def sources(key,raw):
    addr=urls[key]
    if key.startswith('osl_'):
        for tr in re.findall(r'<tr\b[^>]*>(.*?)</tr>',raw.decode(),re.S):
            date=re.search(r'(\d{1,2} [A-Za-z]{3} 20\d\d)',tr)
            match=re.search(r'data-node-nid="(\d+)"[^>]*>(.*?)</a>',tr,re.S)
            if date and match:
                title=clean(match[2])
                yield [dt.datetime.strptime(date[1],'%d %b %Y').date().isoformat(),'Oslo',key[4:],title,addr+'#:~:text='+url.quote(title[:64],safe=''),match[1]]
    elif key=='nyk':
        for card in re.findall('<article .*?</article>',raw.decode(),re.S):
            a=re.search('href="([^"]+)"',card);d=re.search('datetime="([0-9-]+)"',card);h=re.search('<h2[^>]*>(.*?)</h2>',card,re.S)
            if a and d and h:yield [d[1],'IR','NYK',clean(h[1]),url.urljoin(addr,a[1]),'']
    else:
        for i in ET.fromstring(raw.strip()).findall('.//item'):
            try:
                t=clean(i.findtext('title'));u=i.findtext('link');d=i.findtext('pubDate')
                if key=='bse':
                    if not re.search(r'great eastern ship|shipping corp|shipyard|shipbuilders|mazagon dock|knowledge marine|velox shipping|dredging corp|essar shipping|mercator ltd|adani ports|ongc|oil and natural gas corp|indian oil corp|bharat petroleum|hindustan petroleum|reliance industries|mangalore refinery|cochin ship|seamec|shreyas shipping',t,re.I):continue
                    yield [dt.datetime.strptime(d,'%d-%b-%Y %H:%M:%S').date().isoformat(),'BSE',t[:100],clean(i.findtext('description'))[:180] or t,u,'']
                else:
                    yield [email.utils.parsedate_to_datetime(d).date().isoformat(),{'gc':'Media','eia':'EIA'}.get(key,'IR'),brands[key],t,u,'']
            except (ValueError,TypeError):continue
def collect(get=fetch):
    p=Path('world.json')
    old=json.loads(p.read_text('utf8')) if p.exists() else {}
    items={};us=old.get('extra',{});stats={}
    today=dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()
    for k,r in urls.items():
        try:
            if k=='nyk':r=r.replace('/2026/','/'+str(today.year)+'/')
            count=0
            for row in sources(k,get(k,r)):
                d,src,firm,t,u,n=row
                if not u or not t or url.urlparse(u).hostname!=url.urlparse(r).hostname or not u.startswith('https://'):continue
                if not 0<=(today-dt.date.fromisoformat(d)).days<=365:continue
                items[(src,n or u)]=row;count+=1
            if not count and k!='bse':raise ValueError('No recent items')
            stats[k]=count
        except Exception as e:print('::warning::',k,type(e).__name__);stats[k]=-1
    for row in old.get('rows',[]):
        d,src,firm,t,u,n=row
        if (today-dt.date.fromisoformat(d)).days<=365:items.setdefault((src,n or u),row)
    for ticker,(c,name) in owners.items():
        try:
            obj=json.loads(get('us_'+ticker,'https://data.sec.gov/submissions/CIK'+c+'.json'))
            if int(obj['cik'])!=int(c) or ticker not in obj['tickers']:raise ValueError('CIK')
            f=obj['filings']['recent'];rows=[]
            for i,form in enumerate(f['form']):
                if form.split('/')[0] not in ['6-K','20-F','10-K','8-K','10-Q']:continue
                doc=f['primaryDocument'][i]
                if re.fullmatch(r'[\w.-]+\.html?',doc,re.I):rows.append([f['accessionNumber'][i],c,name,form,f['filingDate'][i],f['acceptanceDateTime'][i],doc])
                if len(rows)==12:break
            if not rows or c in us and rows[0][5]<us[c][0][5]:raise ValueError('Stale')
            us[c]=rows;stats[ticker]=len(rows)
        except Exception as e:print('::warning::',ticker,type(e).__name__);stats[ticker]=-1
    rows=sorted(items.values(),key=lambda x:x[0],reverse=True)[:3000]
    print(len(rows),'news;',len(us),'SEC issuers;',stats)
    if not rows or not any(n>0 for n in stats.values()):raise SystemExit('All sources failed')
    p.write_text(json.dumps(dict(rows=rows,extra=us,stats=stats),ensure_ascii=False),'utf8')
if __name__=='__main__':collect()
