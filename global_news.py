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
newurls={'ardweb': 'https://www.ardmoreshipping.com/news?format=rss', 'asahi': 'https://www.asahi-tanker.com/en/feed/', 'gaslog': 'https://www.gaslogltd.com/feed/', 'knutsen': 'https://knutsenoas.com/feed/', 'navig8': 'https://www.navig8group.com/feed/', 'tankers': 'https://www.tankersinternational.com/feed/', 'molIR': 'https://www.mol.co.jp/en/pr/2026.html', 'stenaIR': 'https://www.stenabulk.com/press-news/news-blog', 'oetIR': 'https://www.okeanisecotankers.com/press-releases/', 'thome': 'https://osmthome.com/feed/', 'anglo': 'https://www.angloeastern.com/feed/', 'intercargo': 'https://www.intercargo.org/feed/', 'maritime': 'https://maritime-executive.com/articles.rss', 'sea': 'https://www.seanews.com.tr/rss/', 'marinelink': 'https://www.marinelink.com/news/rss', 'news': 'https://www.maritimeprofessional.com/news/rss', 'marine': 'https://www.maritimegateway.com/feed/', 'hellenic': 'https://www.hellenicshippingnews.com/feed/', 'insight': 'https://www.marineinsight.com/feed/', 'seatrade': 'https://www.seatrade-maritime.com/rss.xml', 'lng': 'https://lngprime.com/feed/', 'oilprice': 'https://oilprice.com/rss/main', 'kpl': 'https://www.kpler.com/blog/rss.xml', 'canal': 'https://pancanal.com/en/feed/', 'gdacs': 'https://www.gdacs.org/xml/rss.xml', 'naval': 'https://www.navalnews.com/feed/', 'cna': 'https://www.channelnewsasia.com/api/v1/rss-outbound-feed?_format=xml&category=6936'}
groups=dict(IR=dict(ardweb='Ardmore Shipping',asahi='Asahi Tanker',gaslog='GasLog',knutsen='Knutsen',navig8='Navig8',tankers='Tankers International',molIR='MOL',stenaIR='Stena Bulk',oetIR='ECO'),Industry=dict(thome='OSM Thome',anglo='Anglo-Eastern',intercargo='INTERCARGO'),Media=dict(maritime='The Maritime Executive',sea='SeaNews',marinelink='MarineLink',news='Maritime Logistics Professional',marine='Maritime Gateway',hellenic='Hellenic Shipping News',insight='Marine Insight',seatrade='Seatrade Maritime',lng='LNG Prime',oilprice='Oilprice',kpl='Kpler'),Risk=dict(canal='Panama Canal',gdacs='GDACS',naval='Naval News',cna='CNA'))
newurls.update(odfjell='https://www.odfjell.com/about/our-stories/',nord='https://www.norden.com/news',helltank='https://www.hellenicshippingnews.com/category/shipping-news/international-shipping-news/feed/')
groups['IR'].update(odfjell='ODF',nord='NORDEN')
groups['Media']['helltank']='Hellenic Shipping News'
types={k:g for g,v in groups.items() for k in v}
brands.update({k:n for v in groups.values() for k,n in v.items()})
urls.update(newurls)
def custom(k,b):
    def row(d,t,u):
        return [d,types[k],brands[k],clean(t),url.urljoin(urls[k],u.strip()).replace('http://','https://',1),'']
    if k=='odfjell':
        for block in b.decode().split('<div class="news-card')[1:]:
            m=re.search(r'<a href="([^"]+)"[^>]*>\s*<span class="sr-only">(.*?)</span>.*?tabular-nums">(\d{2}\.\d{2}\.\d{4})',block,re.S)
            if m:yield row(dt.datetime.strptime(m[3],'%d.%m.%Y').date().isoformat(),m[2],m[1])
    elif k=='nord':
        for u,t,d in re.findall(r'href="([^"]+)"\s+data-release-item\s+data-release-title="([^"]+)".*?<time class="updated" datetime="([\d-]+)',b.decode(),re.S):
            yield row(d,t,u)
    elif k=='molIR':
        for u,d,t in re.findall(r'<a href="([^"]+)"><time datetime="([\d-]+)"[^>]*>.*?</time><span>(.*?)</span>',b.decode(),re.S):
            yield row(d,t,u)
    elif k=='stenaIR':
        for d,t,u in re.findall(r'([A-Za-z]+ \d+, 20\d\d)\s*</div>\s*</div>\s*<h3[^>]*>(.*?)</h3>.*?class="quart-card-date__button[^"]*" href="([^"]+)"',b.decode(),re.S):
            yield row(dt.datetime.strptime(d,'%B %d, %Y').date().isoformat(),t,u)
    elif k=='oetIR':
        for a in json.loads(html.unescape(re.search(':init-data="([^"]+)',b.decode())[1]))['data']:
            yield row(a['date'],a['title'],a['href'])
    elif k=='maritime':
        for a in ET.fromstring(b.strip()).findall('{*}entry'):
            yield row((a.findtext('{*}published') or a.findtext('{*}updated'))[:10],a.findtext('{*}title'),a.findtext('{*}id'))
    else:
        for a in ET.fromstring(b.strip()).findall('.//item'):
            try:
                d=a.findtext('pubDate')
                if k=='asahi':d=dt.datetime.strptime(d,'%a, %b %d, %Y %I:%M:%S %p %z')
                else:d=email.utils.parsedate_to_datetime(d)
                t=a.findtext('title');u=a.findtext('link')
                if not t or not u:continue
                if k=="navig8" and "/news/" not in u:continue
                if k in ('cna','naval') and not re.search(r'tanker|piracy|strait|hormuz|sanction|oil |red sea|merchant ship|suez|shipping|crude|refinery|malacca',t,re.I):continue
                if k=='gdacs' and not re.search('cyclone|typhoon|hurricane|tsunami',t,re.I):continue
                yield row(d.date().isoformat(),t,u)
            except (TypeError,ValueError):continue

def sources(key,raw):
    if key in types:yield from custom(key,raw);return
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

from urllib.error import HTTPError,URLError
def reliable(k,u):
    for i in range(3 if k=='eia' else 1):
        try:return fetch(k,u)
        except (URLError,TimeoutError) as e:
            if i==2 or k!='eia' or isinstance(e,HTTPError) and e.code not in (408,429,500,502,503,504):raise
            delay=max(5*2**i,int(e.headers.get('Retry-After','0')) if isinstance(e,HTTPError) and e.headers.get('Retry-After','').isdigit() else 0)
            if delay>90:raise
            print('EIA retry',i+1,getattr(e,'code',type(e).__name__))
            time.sleep(delay)
def signal(r):
    d,src,k,t,u,n=r
    t=t.lower()
    has=lambda pat:re.search(pat,t)
    if has(r'board meeting|quality meeting|fleet week|presentation to be held|to host|to present the results|to announce|plans to issue|changed publication date|results on [0-9]|executive speaker|of the year at|packaging vessel|cruise season|video conference|ex.dividend|dividend|buy.?back|shares? (?:repurchase|capital)|mandatory notification|notification of trade|general meeting|invitation|webcast|annual meeting|shareholder meeting|insider|voting rights|manager.{0,10}transaction|award|sponsor|career|holiday|christmas|anniversary|celebrates|internship|air tanker|tanker truck|road tanker|water tanker|truck tanker|aerial refuel'):return
    if has(r'\b(vlcc|ulcc|suezmax|aframax|lr[12]|mr[12]|supertanker|oil tanker|product tanker|chemical tanker|crude carrier|product carrier|shuttle tanker|shadow fleet|dark fleet)s?\b|油轮|油船|化学品船|成品油船|\b(td3c|td20|tc2|tc14)\b'):return 'fleet'
    if has(r'\b(lng|lpg|gas|ethane|ammonia|cement|asphalt truck|fuel truck|air force|aerial|aircraft|rail)\b.{0,16}tanker|dry bulk|container ship|containership|bulk carrier|cruise ship|car carrier|ferry|lng carrier|lpg carrier|gas carrier|passenger ship|offshore wind'):return
    if has(r'\btankers?\b') and not has(r'^(scorpio tankers|nordic american tankers|okeanis eco tankers|ardmore shipping|tankers international)') and not has(r'\b(stock|shares|bond|board of directors)\b'):return 'fleet'
    if k in ('ODF','STOLT','FRO','NAT','DHT','STNG','ECO','HAFN','Navig8','Ardmore Shipping','Stena Bulk','Tankers International','Asahi Tanker','CMBT','NORDEN','TK'):
        if has(r'\bfleet\b|newbuild|charter|vessel|tce\b|freight rate|pool\b|bow \w+ (?:named|delivered)|sale of (?:a |an |two |three )?\d|shipbuilding|oil terminal|odfjell terminals'):return 'fleet'
        if has(r'results|earnings|refinanc|financial report|loan facility|credit facility|merger|acquisition|quarterly report|solid performance|financial result|guidance'):return 'owner'
    if has(r'hormuz|bab.el.mand|malacca|suez canal|red sea|strait of singapore|singapore strait|gulf of oman|black sea|gulf of aden|persian gulf|fujairah|novorossiysk|ras tanura|yanbu|panama canal|bosphorus|dardanelles') and has(r'attac|strike|transit|passage|block|close|reopen|disrupt|traffic|threat|insuran|risk|draft|shipping|ship\b|vessel|mine\b|drone|piracy|security|sanction|halt|delay|toll|restriction|war|seize|divert|route|capacity|queue|storm|hurricane'):return 'route'
    if has(r'\b(crude|oil|diesel|gasoline|naphtha|gasoil|jet fuel|fuel oil|refiner\w*|petroleum|opec|brent|bunker fuel)\b') and has(r'export|import|flow|shipment|cargo|supply|demand|sanction|embargo|output|production|output cuts|stockpile|inventor|loadings?|pipeline|outage|refinery runs|price cap|seaborne|terminal|spread|arbitrage|shipping|barrel|shut|disrupt|trade|surplus|shortage|strait|port\b|attack\b'):return 'flow'
def collect(get=reliable):

    p=Path('world.json')
    old=json.loads(p.read_text('utf8')) if p.exists() else {}
    items={};us=old.get('extra',{});stats={}
    today=dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()
    for k,r in urls.items():
        try:
            if k in ('nyk','molIR'):r=r.replace('/2026/','/'+str(today.year)+'/')
            if k=='molIR':r=r.replace('2026.html',str(today.year)+'.html')
            count=0
            for row in sources(k,get(k,r)):
                d,src,firm,t,u,n=row
                if not u or not t or (url.urlparse(u).hostname or '').removeprefix('www.')!=url.urlparse(r).hostname.removeprefix('www.') or not u.startswith('https://'):continue
                if not 0<=(today-dt.date.fromisoformat(d)).days<=365:continue
                items[(src,n or u)]=row;count+=1
            if not count and k not in ('bse','gdacs','naval','cna'):raise ValueError('No recent items')
            stats[k]=count
        except Exception as e:print('::warning::',k,type(e).__name__,getattr(e,'code',''), 'history retained');stats[k]=-1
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
    eligible={key:r for key,r in items.items() if signal(r)}
    print('Candidates',len(items),'excluded',len(items)-len(eligible))
    rows=sorted(eligible.values(),key=lambda x:x[0],reverse=True)[:6000]
    print(len(rows),'news;',len(us),'SEC issuers;',stats)
    if not rows or not any(n>0 for n in stats.values()):raise SystemExit('All sources failed')
    p.write_text(json.dumps(dict(version=16,reasons=[signal(r) for r in rows],rows=rows,extra=us,stats=stats),ensure_ascii=False),'utf8')
if __name__=='__main__':collect()
