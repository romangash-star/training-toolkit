import json,re,io,sys,gzip,time,collections,urllib.request,urllib.parse,pandas as pd
I=json.load(open('../muni/inventory.json',encoding='utf8')); old=[r for r,_,_ in pd.read_pickle('own.pkl')]; OT={(r['authority'],t):r for r,t,_ in pd.read_pickle('own.pkl')}
# hosted copies: open-data portals
H=[(I[n],t) for n,t in ((300,'גינות ציבוריות'),(336,'מבנים לשימור'),(419,'אתרי בנייה פעילים'),(304,'שנתון סטטיסטי 2022: דמוגרפיה'),(376,'נסועה בקווי אוטובוס 2026'),(345,'מיגון בעיר'),(685,'מקלטים ציבוריים'),(727,'מתקני מחזור'),(748,'ספריות עירוניות'),(755,'פארקים וגינות'),(807,'שירותים ציבוריים'))]
H+=[(OT[k],k[1]) for k in (('חיפה','מוסדות חינוך'),('ירושלים','אתרי טבע עירוני'),('ירושלים','פינוי בינוי'),('ירושלים','חניונים'),('ירושלים','מתקני ספורט'),('ירושלים','שבילי אופניים'),('ירושלים','קווי אוטובוס'),('כפר סבא','גינות ציבוריות'),('כפר סבא','תוכנית עבודה עירונית'),('כפר סבא','מצלמות במרחב הציבורי'),('מעלה אדומים','מוסדות ציבור'),('מעלה אדומים','מתקני מחזור'),('נתניה','גיל התושבים לפי שכונה'))]
T={r['title']:r for r in I if 'gisn.tel-aviv' in r['url']}
H+=[(T[a],b) for a,b in (('אזורים סטטיסטיים','גיל התושבים לפי אזור'),('אתרי בניה','אתרי בנייה'),('בקשות והיתרי בניה','בקשות והיתרי בנייה'),('עבודות כבישים','עבודות בכבישים'),('עצים','עצים'),('שטחים ירוקים וגנים ציבוריים','שטחים ירוקים וגנים'),('גני משחקים','גני משחקים'),('גינות כלבים','גינות כלבים'),('מגרשי ספורט','מגרשי ספורט'),('מתקני מחזור','מתקני מחזור'),('מתקני שירותים ציבוריים','שירותים ציבוריים'),('חניונים ציבוריים','חניונים ציבוריים'),('שבילי אופניים','שבילי אופניים'),('בתי מלון','בתי מלון'),('מבנים מסוכנים','מבנים מסוכנים'),('מבנים ואתרים לשימור','מבנים לשימור'),('מוסדות קהילה','מוסדות קהילה'))]
def raw(u,n=4):
    q=urllib.parse.urlsplit(u); u=urllib.parse.urlunsplit(q._replace(path=urllib.parse.quote(urllib.parse.unquote(q.path)),query=q.query.replace(' ','%20')))
    for k in range(n):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; open-data-client)','Accept-Encoding':'gzip'}),timeout=90).read(); return gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
        except Exception as e:
            if k==n-1: raise
            time.sleep(3*(k+1))
def table(r):
    if 'ArcGIS' in r['format']:
        base=r['landing']; meta=json.loads(raw(base+'?f=json')); al={f['name']:f['alias'] for f in meta['fields']}; dates=[f['name'] for f in meta['fields'] if f['type']=='esriFieldTypeDate']; total=json.loads(raw(base+'/query?where=1%3D1&returnCountOnly=true&f=json'))['count']
        rows=[]
        while len(rows)<total:
            j=json.loads(raw(base+f'/query?where=1%3D1&outFields=*&returnGeometry=false&f=json&resultOffset={len(rows)}&resultRecordCount=500')); fs=j.get('features',[])
            if not fs: break
            rows+=[f['attributes'] for f in fs]; time.sleep(.25)
        assert len(rows)==total,(len(rows),total); d=pd.DataFrame(rows)
        for c in dates:
            if c in d: d[c]=pd.to_datetime(d[c],unit='ms',errors='coerce')
        return d.rename(columns=al)
    b=raw(r['url'])
    if r['format']=='CSV':
        for e in('utf-8-sig','cp1255'):
            try: return pd.read_csv(io.StringIO(b.decode(e)))
            except UnicodeDecodeError: pass
    if 'HTML' in r['format']: return max(pd.read_html(io.BytesIO(b),encoding='utf-8'),key=len)
    d=pd.read_excel(io.BytesIO(b),header=None); f=d.notna().sum(axis=1); k=next((x for x in range(min(15,len(d))) if f.iloc[x]>=max(2,.6*f.max())),0); d.columns=[str(x).strip() if x==x else '' for x in d.iloc[k]]; return d.iloc[k+1:]
out=[]
for r,t in H:
    try: d=table(r).dropna(how='all').dropna(axis=1,how='all')
    except Exception as e: print('FAIL',r['authority'],t,type(e).__name__,str(e)[:90]); continue
    out.append((r,t,d)); print('##',r['authority'],t,d.shape,r['rows']); print('   ',[(str(c)[:26],str(next((v for v in d.iloc[:,i] if v==v and v is not None),''))[:22]) for i,c in enumerate(d.columns)])
pd.to_pickle(out,'host.pkl')
