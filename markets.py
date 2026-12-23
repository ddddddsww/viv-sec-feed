import json,datetime as dt,urllib.request as u,xml.etree.ElementTree as xml, pathlib,sys
today=dt.datetime.now(dt.timezone.utc).date()
def get(url):
    with u.urlopen(url,timeout=40) as f:return xml.parse(f)
def treasury(year):
    tree=get('https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value='+str(year))
    for p in sorted(tree.findall('.//{*}properties'),key=lambda p:p.findtext('{*}NEW_DATE'),reverse=True):
        date=p.findtext('{*}NEW_DATE')[:10]
        keys=['3MONTH','1YEAR','2YEAR','5YEAR','10YEAR','30YEAR']
        vals=[p.findtext('{*}BC_'+k) for k in keys]
        if all(vals):return dict(date=date,values=list(map(float,vals)))
def fx():
    p=get('https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml').find('.//{*}Cube[@time]')
    return dict(date=p.get('time'),values=[float(p.find("{*}Cube[@currency='%s']"%k).get('rate')) for k in ('USD','CNY')])
def refresh():
    path=pathlib.Path('markets.json')
    data=json.loads(path.read_text()) if path.exists() else {}
    failed=[]
    for k,fn in [('ust',lambda:treasury(today.year) or treasury(today.year-1)),('fx',fx)]:
        try:
            d=fn()
            if dt.date.fromisoformat(d['date'])>today or d['date']<data.get(k,{}).get('date','') or not all((-10 if k=='ust' else 0)<x<100 for x in d['values']):raise ValueError('invalid date or values')
            data[k]=d
            print(k,d)
        except Exception as e:failed.append(k);print(k,e)
    if not data:raise RuntimeError('No usable data')
    data['failed']=failed
    path.write_text(json.dumps(data))
    if failed:sys.exit(1)
if __name__=='__main__':refresh()
