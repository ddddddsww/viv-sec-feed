"""CNINFO public title search, restricted watchlist. Python 3.9+."""
import datetime as dt,json,urllib.parse,urllib.request,re,html,time
from pathlib import Path
companies={'002531':'天顺风能','601872':'招商轮船','601975':'招商南油','600026':'中远海能','601866':'中远海发'}
terms=['船舶','油轮','油船','VLCC']
def query(term,start,end,page):
    url='https://www.cninfo.com.cn/new/hisAnnouncement/query'
    data=f'pageNum={page}&pageSize=30&column=szse&tabName=fulltext&searchkey={term}&seDate={start}~{end}'.encode()
    time.sleep(2)
    with urllib.request.urlopen(urllib.request.Request(url,data,headers={'User-Agent':'VIV Research/0.1.8','Content-Type':'application/x-www-form-urlencoded; charset=UTF-8'}),timeout=35) as f:
        return json.load(f)
def refresh(fetch,end):
    p=Path('china.json')
    old=json.loads(p.read_text(encoding='utf8')) if p.exists() else {'rows':[]}
    start=end-dt.timedelta(days=30)
    rows={r[0]:r for r in old['rows']}
    before=set(rows); hits=0
    for term in terms:
        for page in range(1,11):
            obj=fetch(term,start,end,page)
            count=int(obj['totalAnnouncement'])
            items=obj['announcements'] or []
            if not items and count>0:raise ValueError('Missing results')
            for a in items:
                c=a['secCode']
                if c not in companies:continue
                m=re.fullmatch(r'finalpage/(\d{4}-\d\d-\d\d)/(\d+)\.pdf',a['adjunctUrl'],re.I)
                if not m:continue
                date,key=m.groups()
                if not start<=dt.date.fromisoformat(date)<=end:continue
                title=html.unescape(re.sub('<[^>]*>','',a['announcementTitle'])).strip()
                hits+=1
                rows[key]=[key,date,c,title,a['adjunctUrl']]
            if page*30>=count:break
        else:raise ValueError('Search exceeds page cap')
    out=sorted(rows.values(),key=lambda r:(r[1],r[0]),reverse=True)[:300]
    print("range",start,end,"companies",len(companies),"previous",len(before),"new",len(set(rows)-before),"duplicates",hits-len(set(rows)-before),"removed by cap",len(rows)-len(out))
    print(len(out),'watchlist entries')
    if not out:raise ValueError('No data')
    if old['rows']!=out or old.get('checked')!=str(end):
        tmp=p.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(checked=str(end),rows=out),ensure_ascii=False),encoding='utf8')
        tmp.replace(p)
if __name__=='__main__':refresh(query,dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date())
