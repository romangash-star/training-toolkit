import sys,json,urllib.parse,urllib.request
def sql(q,page=0,size=1000):
    u='https://next.obudget.org/api/query?'+urllib.parse.urlencode({'query':q,'page':page,'page_size':size})
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'open-data-client'}),timeout=120))
def allsql(q,size=1000):
    out=[];p=0
    while True:
        r=sql(q,p,size); out+=r['rows']; p+=1
        if p>=r['pages'] or not r['rows']: return out
