import datetime as dt,json,urllib.request,pathlib,math
url='https://markets.newyorkfed.org/api/rates/secured/sofr/last/1.json'
def parse(data):
    row=data['refRates'][0]
    day=dt.date.fromisoformat(row['effectiveDate'])
    rate=float(row['percentRate'])
    if row['type']!='SOFR' or not math.isfinite(rate) or abs(rate)>50 or day>dt.datetime.now(dt.timezone.utc).date():
        raise ValueError('Invalid SOFR')
    return dict(type='SOFR',date=str(day),rate=rate,source=url)
if __name__=='__main__':
    with urllib.request.urlopen(url,timeout=30) as response:
        q=parse(json.load(response))
    p=pathlib.Path('sofr.json')
    if p.exists() and json.loads(p.read_text())['date']>q['date']:raise ValueError('Older rate')
    print(q)
    p.write_text(json.dumps(q))
