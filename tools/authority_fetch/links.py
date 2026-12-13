import json,collections,concurrent.futures as cf,time,urllib.request,urllib.parse,ssl
m=json.load(open('../ob_meta.json',encoding='utf8')); B=json.load(open('raw/built.json',encoding='utf8'))['a']; codes={a['c'] for a in B}; 
from keys import nz
by={nz(a['n']):a['c'] for a in B}
f=m['municipal_budget_files']; print(collections.Counter(x['doc_type'] for x in f),collections.Counter(x['fiscal_year'] for x in f).most_common(14))
def code(x): c=int(x['authority_code']) if str(x['authority_code']).isdigit() else None; return c if c in codes else by.get(nz(x['name']))
G={}
for x in f:
    c=code(x); y=x['fiscal_year']
    if not c or not y or not 2019<=y<=2027 or x['doc_type'] not in('budget','report','execution','financial-report','budget-execution'): continue
    G.setdefault(c,{}).setdefault(y,[]).append(x)
P=[]
for c,ys in G.items():
    for y in sorted(ys,reverse=True)[:4]:
        b=sorted(ys[y],key=lambda x:(x['format'] not in('xlsx','xls','csv'),x['doc_type']!='budget',-(x['n_rows'] or 0)))[0]; P.append(dict(c=c,y=y,t=b['doc_type'],fmt=b['format'],u=b['file_url'],s=b['stored_url'],p=b['page_url'],lt=b['link_text'],sz=b['file_size']))
print(len(G),len(P),collections.Counter(x['fmt'] for x in P))
ctx=ssl.create_default_context()
def get(u):
    q=urllib.parse.urlsplit(u); u2=urllib.parse.urlunsplit(q._replace(path=urllib.parse.quote(urllib.parse.unquote(q.path)),query=urllib.parse.quote(q.query,safe='=&%+/:,')))
    try:
        with urllib.request.urlopen(urllib.request.Request(u2,headers={'User-Agent':'Mozilla/5.0 (compatible; open-data-client)','Range':'bytes=0-2047'}),timeout=25,context=ctx) as r: h=r.read(2048); return r.status,h[:8]
    except urllib.error.HTTPError as e: return e.code,b''
    except Exception as e: return type(e).__name__,b''
H=collections.defaultdict(list)
for x in P: H[urllib.parse.urlsplit(x['u']).netloc].append(x)
def host(L):
    for x in L:
        s,h=get(x['u']); x['st']=str(s); x['ok']=s in(200,206) and (h[:4]==b'%PDF' or h[:2]==b'PK' or h[:4]==b'\xd0\xcf\x11\xe0'); time.sleep(1.2)
with cf.ThreadPoolExecutor(24) as ex: list(ex.map(host,H.values()))
print(collections.Counter((x['ok'],x['st']) for x in P).most_common(15))
bad=[x for x in P if not x['ok']]
for x in bad[:]: pass
def st(x): s,h=get(x['s']) if x['s'] else (0,b''); x['sok']=s in(200,206) and len(h)>0
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(st,bad))
print('stored ok',sum(x.get('sok',0) for x in bad),len(bad)); json.dump(P,open('links.json','w',encoding='utf8'),ensure_ascii=False)
print([ (x['c'],x['y'],x['t'],x['lt'],x['fmt']) for x in P[:200:9]])
