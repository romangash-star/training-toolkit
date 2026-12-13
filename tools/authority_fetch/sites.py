import json,subprocess,re,concurrent.futures as cf,html,sys
from keys import nz
m=json.load(open('../ob_meta.json',encoding='utf8')); B=json.load(open('raw/built.json',encoding='utf8'))['a']
bc={str(x['authority_code']):x for x in m['municipal_websites']}; bn={nz(x['name']):x for x in m['municipal_websites']}
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36'
def t(a):
    x=bc.get(str(a['c'])) or bn.get(nz(a['n'])); u=x['website']; best=None
    for v in dict.fromkeys([u.replace('http://','https://'),u]):
        r=subprocess.run(['curl','-sL','--compressed','-m','25','-A',UA,'-w','\n@@%{http_code} %{url_effective}',v],capture_output=True).stdout.decode('utf8','ignore')
        b,_,e=r.rpartition('\n@@'); c,_,f=e.partition(' '); ti=re.search(r'<title[^>]*>(.*?)</title>',b,re.S|re.I); ti=html.unescape(ti[1]).strip()[:70] if ti else ''
        if best is None or c=='200': best=(c,f,ti,len(b))
        if c=='200': break
    return a['c'],a['n'],u,*best,x['needs_review'] and x['review_reasons']
with cf.ThreadPoolExecutor(16) as ex: R=list(ex.map(t,B))
json.dump(R,open('raw/sites.json','w',encoding='utf8'),ensure_ascii=False)
for r in R:
    n=nz(r[1]).split(' ')[0]
    if r[3]!='200' or n[:4] not in nz(r[5]): print(r)
