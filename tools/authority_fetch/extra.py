import json,re,subprocess,urllib.parse,collections,concurrent.futures as cf
from keys import nz
B=json.load(open('raw/built.json',encoding='utf8'))['a']; m=json.load(open('../ob_meta.json',encoding='utf8'))
s=open('C:/Users/roman/AppData/Local/Temp/tsadv/advanced/files/authorities.js',encoding='utf8').read(); i=s.index(',a:[')+3; A=json.loads(s[i:].rstrip().rstrip(';').rstrip('}').rstrip())
no={nz(a[1]):a for a in A if not a[6]}
P=[]
def add(c,t,u,p): P.append(dict(c=c,t=t,u=u,p=p))
RG='https://www.ramat-gan.muni.il/city-dashboard/'; M='https://cms-media.ramat-gan.muni.il/media/'
for t,u in [('תקציב 2026','gf3pbqq0/budget_2026_a2z_mun.pdf'),('תקציב פיתוח 2026','sdrpmsr0/budget_unusual_2026_a2z_mun.pdf'),('תקציב 2025','gtulijvv/budget_2025_a2z_mun.pdf'),('דוח כספי, רבעון 2 2026','4fufdhgm/report_financial_2quarter_2026_a2z_mun.pdf'),('תמצית הדוחות הכספיים 2025','luob02kk/report_financial_summary_2025_a2z_mun.pdf'),('תמיכות במוסדות ציבור 2025','penfi1g2/tmichot_vaada_2025_a2z_mun.pdf'),('קריטריונים לתמיכות 2025','opcoyxg0/tmichot_criteria_2025_a2z_mun.pdf'),('תקציב שכונות וחינוך 2023','b1lksa0t/1753793830_תקציב_שכונות_וחינוך_שקיפות_עירונית_a2zmun.pdf')]: add(8600,t,M+urllib.parse.quote(u),RG)
MO='https://www.modiin.muni.il/modiinwebsite/'; mp=MO+'ChannelArticle.aspx?PageID=807_1172'
for t,u in [('תקציב 2026','GlobalFiles/010020260610165146.xlsx'),('ספר התקציב 2026','GetPdfFile.ashx?FileID=021020260610090822.pdf'),('תוכנית עבודה 2026: חינוך','GetPdfFile.ashx?FileID=021020251112145532.pdf'),('תוכנית עבודה 2026: שירותים חברתיים','GetPdfFile.ashx?FileID=021020251113091921.pdf'),('תקציב 2025','GlobalFiles/021020250710094843.xlsx'),('תקציב 2024','GlobalFiles/021020240811142317.xlsx')]: add(1200,t,MO+u,mp)
AS='https://www.ashdod.muni.il/media/'
for t,u in [('תקציב רגיל ופיתוח 2025','16515667/ספר-תקציב-פיתוח-2025-מונגש.pdf'),('דוח כספי, רבעון 2 2024','16514476/דוח-כספי-רבעוני-עיריית-אשדוד-2024-2-pdfua.pdf'),('דוחות כספיים מבוקרים 2022','16512359/דוח-כספי-שנתי-2022.pdf')]: add(70,t,AS+urllib.parse.quote(u),AS+urllib.parse.quote(u))
pt='https://www.petah-tikva.muni.il/city-and-municipality/budget'
add(7900,'ועדת הכספים: דיוני התקציב','https://api.petah-tikva.muni.il/media/eklixfqa/'+urllib.parse.quote('פתח-תקווה-כספים-מועצות-13plus14-221224-עותק-pdfua.pdf'),pt)
K={'budget':'תקציב','budget_proposal':'הצעת תקציב','budget_vs_execution':'תקציב וביצוע','budget_update':'עדכון תקציב'}
G=collections.defaultdict(dict)
for x in m['municipal_budget_files']:
    a=no.get(nz(x['name'] or ''))
    if not a or x['doc_type'] not in K: continue
    txt=urllib.parse.unquote((x['link_text'] or '')+' '+x['file_url'].rsplit('/',1)[1]).replace('202020','2020 20')
    if re.search('וועדים|הנגשה|מענה|טיוט',txt): continue
    y=x['fiscal_year']
    if not y:
        t2=re.sub(r'20(20[12]\d)',r' \1',re.sub('תקציב20','תקציב ',txt)); q=re.findall(r'(?<!\d)(20[12]\d)(?!\d)',t2); y=int(q[0]) if q else None
    if a[0]==2620: y=2026
    if not y or not 2016<=y<=2027: continue
    k=(y,K[x['doc_type']]); o=G[a[0]].get(k)
    if not o or x['format'] in('xls','xlsx') and o['format']=='pdf': G[a[0]][k]=x
for c,d in G.items():
    for (y,t),x in sorted(d.items(),key=lambda z:-z[0][0])[:4]:
        add(c,f'{t} {y}',x['file_url'],x['page_url'])
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36'
def get(x):
    u=urllib.parse.quote(x['u'],safe=":/?=&%+()'")
    r=subprocess.run(['curl','-sL','-m','45','-r','0-1023','-A',UA,u],capture_output=True).stdout[:4]
    x['u']=u; x['p']=urllib.parse.quote(x['p'],safe=":/?=&%+"); x['ok']=r==b'%PDF' or r[:2]==b'PK' or r==b'\xd0\xcf\x11\xe0'; x['fmt']='PDF' if r==b'%PDF' else 'Excel'
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(get,P))
for x in P: print(x['ok'],x['fmt'],x['c'],x['t'],urllib.parse.unquote(x['u'])[:110])
json.dump([{k:x[k] for k in('c','t','fmt','u','p')} for x in P if x['ok']],open('raw/extra.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
bad={5507,962}   # the old address of this council now belongs to someone else; empty page
L={r[0]:r[4] for r in json.load(open('raw/sites.json',encoding='utf8')) if r[0] not in bad and r[3] in('200','403')}
L={c:urllib.parse.urlsplit(u).scheme+'://'+urllib.parse.urlsplit(u).netloc+'/' for c,u in L.items()}
json.dump(L,open('raw/web.json','w',encoding='utf8')); print('sites',len(L),'of',len(B),'no file now',len(no)-len({x['c'] for x in P if x['ok']}&{a[0] for a in no.values()}))
