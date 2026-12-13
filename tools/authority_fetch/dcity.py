import json,io,urllib.request,time,pandas as pd,collections
m=json.load(open('../ob_meta.json',encoding='utf8')); out=[]
for d in m['municipal_budget_datacity']:
    if not d['rows'] or not 2022<=d['fiscal_year']<=2026: continue
    try: t=pd.read_csv(io.BytesIO(urllib.request.urlopen(urllib.request.Request(d['csv_url'],headers={'User-Agent':'open-data-client'}),timeout=60).read()))
    except Exception as e: print('fail',d['name'],d['fiscal_year'],e); continue
    t['auth']=d['name']; t['fy']=d['fiscal_year']; out.append(t); time.sleep(.2)
x=pd.concat(out); x.to_pickle('raw/dcity.pkl'); print(len(x),x.auth.nunique(),collections.Counter(x.phase),x.groupby('fy').auth.nunique().to_dict())
c=x['card-code'].astype(str); print(c.str.len().value_counts().head().to_dict(), c.str[0].value_counts().to_dict())
g=x.assign(d2=c.str[:2],s=x.value.apply(lambda v:'-' if v<0 else '+' if v>0 else '0')); print(pd.crosstab(g.d2,g.s).head(20))
z=g[(g.s!='0')].groupby(['auth','fy','phase']).value.sum(); print((z.abs()/1e6).round(1).describe()); print(z[z.abs()>5e6].head(20))
