"""Documents (PDF, Word, Excel) on each authority's own site: financial reports, budget books, audit reports, work plans, annual reports.

python tools/authority_fetch/docs.py <raw folder>      reads <raw>/built.json, <raw>/web.json and own.json, links.json, extra.json (to skip links we already have), writes <raw>/docs.json for authority_index.py
How: the home page of the site -> pages whose link text is about transparency / budget / financial reports / the comptroller -> the documents linked there.
A document is kept only when its link text says what it is (or names a year on a page that does), and when the file itself answers 200 and starts as a real PDF / Office file.
Left out: protocols, tenders, forms, CVs, and reports of other bodies (the religious council, municipal companies, associations).
Polite: one request at a time per site, a pause between them, our own User-Agent; a site that refuses us is skipped (no browser disguise).
"""
import collections, concurrent.futures as cf, html, json, os, re, ssl, sys, time, urllib.parse, urllib.request

raw = sys.argv[1]
UA = {'User-Agent': 'RomanAI-training-toolkit/1.0 (https://www.romanai.net/advanced/files/)'}
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE   # some city sites have broken chains; we only read public pages
B = {str(a['c']): a for a in json.load(open(os.path.join(raw, 'built.json'), encoding='utf8'))['a']}
WEB = json.load(open(os.path.join(raw, 'web.json'), encoding='utf8'))
KEY = lambda u: re.sub(r'^https?://(www\.)?', '', u).lower()           # one address, with or without https / www
HAVE = collections.defaultdict(set)              # what authority_index.py already lists from the other raw files: addresses and titles
for f in ('own.json', 'links.json', 'extra.json'):
    for x in json.load(open(os.path.join(raw, f), encoding='utf8')) if os.path.exists(os.path.join(raw, f)) else []:
        u = x['u'] if f != 'links.json' or x['ok'] else x['s'] if x.get('sok') else None
        if u: HAVE[str(x['c'])] |= {KEY(u), x.get('t') or f"תקציב {x.get('y')}"}

PAGE = re.compile(r'שקיפות|תקציב|דו"?ח(?:ות)? כספי|דוחות כספיים|דו"חות כספיים|דוחות ביקורת|דו"חות ביקורת|מבקר(?:ת)? (?:ה)?(?:עירייה|מועצה|רשות)|דוח(?:ות)? שנתי|תוכני?ת עבודה|כספים')
NOPAGE = re.compile(r'חניה|ארנונה|תשלום|טפס|טופס|מכרז|דרושים|משרות|מועצה דתית|פרוטוקול|הנחה|הנחות|מגדרית|סביבתית|אנרגיה|מים')
CAT = [  # (our title, pattern in the link text)
    ('דוח כספי', re.compile(r'דו"?ח(?:ות)? כספי|דוחות כספיים|דו"חות כספיים|דוח רבעוני|דו"ח רבעוני|רבעון|מבוקר|financial', re.I)),
    ('דוח ביקורת', re.compile(r'ביקורת|מבקר')),
    ('תקציב', re.compile(r'תקציב|budget', re.I)),
    ('תוכנית עבודה', re.compile(r'תוכני?ת עבודה|תכנית עבודה|תכנית העבודה|תוכנית העבודה')),
    ('דוח שנתי', re.compile(r'דו"?ח שנתי|דוח שנתי|דו"ח פעילות|סקירת פעולות')),
]
NODOC = re.compile(r'ארנונה|תצהיר|פרוטוקול|מכרז|טופס|טפסים|בקשה|קורות חיים|החלטות|זימון|מועצה דתית|חברה|חברת|עמותה|עמותת|תאגיד|מתנ"?ס|קרן|הנחיות|נוהל|חוזר|מצגת|תלונות|ועד מקומי|ועד ה|אגודה|מים וביוב')
DOC = re.compile(r'\.(pdf|docx?|xlsx?)(?:$|\?)', re.I)
YEAR = re.compile(r'(?<!\d)(20[12]\d)(?!\d)')
HEB = {'pdf': 'PDF', 'doc': 'Word', 'docx': 'Word', 'xls': 'Excel', 'xlsx': 'Excel'}


def get(u, n=None):
    q = urllib.parse.urlsplit(u)
    u = urllib.parse.urlunsplit(q._replace(path=urllib.parse.quote(urllib.parse.unquote(q.path)), query=urllib.parse.quote(urllib.parse.unquote(q.query), safe='=&+/:,')))
    h = dict(UA, **({'Range': f'bytes=0-{n - 1}'} if n else {}))
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=30, context=CTX) as r:
            return r.status, r.headers.get('Content-Type', ''), r.read(n or 3_000_000), r.url
    except urllib.error.HTTPError as e: return e.code, '', b'', u
    except Exception as e: return type(e).__name__, '', b'', u
    finally: time.sleep(0.6)


def links(body, base):
    t = body.decode('utf8', 'replace')
    bs = re.search(r'<base\b[^>]*href\s*=\s*["\']([^"\']+)', t, re.I)
    if bs: base = urllib.parse.urljoin(base, html.unescape(bs[1]).strip())
    for m in re.finditer(r'<iframe\b[^>]*?src\s*=\s*["\']([^"\']+)', t, re.I):
        yield urllib.parse.urljoin(base, html.unescape(m[1]).strip()), '<iframe>'
    for m in re.finditer(r'<a\b[^>]*?href\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>', t, re.S | re.I):
        h = html.unescape(m[1]).strip()
        if h.startswith(('mailto:', 'tel:', 'javascript:', '#')): continue
        txt = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m[2]))).strip()
        if not txt:
            ti = re.search(r'(?:title|aria-label)\s*=\s*["\']([^"\']+)', m[0]); txt = html.unescape(ti[1]).strip() if ti else ''
        yield urllib.parse.urljoin(base, h), txt


def same(u, host): return urllib.parse.urlsplit(u).netloc.replace('www.', '') == host


MORE = re.compile(r'דו"?חות כספיים|דוח כספי|דו"ח כספי|דוחות ביקורת|דו"חות ביקורת|דוח(?:ות)? (?:ה)?מבקר|ספר(?:י)? (?:ה)?תקציב|תקציב (?:העירייה|המועצה)|דוחות רבעוניים|תוכני?ות עבודה|כספים ותוכניות')


def site(code):
    home = WEB.get(code)
    if not home: return code, [], 'no site'
    st, ct, b, home = get(home)
    if st != 200 or 'html' not in ct: return code, [], f'home {st}'
    host = urllib.parse.urlsplit(home).netloc.replace('www.', '')
    pages, seen = [], {home}                        # (url, link text that led here, the page a person would open)
    for u, t in links(b, home):
        if same(u, host) and PAGE.search(t) and not NOPAGE.search(t) and not DOC.search(u) and u not in seen: seen.add(u); pages.append((u, t, u))
    pages.sort(key=lambda x: not MORE.search(x[1]))
    found = {}; i = 0
    while i < len(pages) and i < 28:
        u, pt, show = pages[i]; i += 1
        st, ct, b, u2 = get(u)
        if st != 200 or 'html' not in ct: continue
        if show == u: show = u2
        sub = []
        for d, t in links(b, u2):
            if t == '<iframe>':                     # a file browser inside the page (a common city-site system)
                if same(d, host) and d not in seen and 'filebrowser' in d.lower(): seen.add(d); pages.insert(i, (d, pt, show))
                continue
            if DOC.search(d):
                ext = DOC.search(d)[1].lower(); full = t + ' ' + urllib.parse.unquote(d.rsplit('/', 1)[-1])
                if NODOC.search(full) or NODOC.search(pt) and not re.search('כספ|תקציב', t): continue
                cat = next((c for c, p in CAT if p.search(t)), None)
                if not cat and YEAR.search(t) and len(re.sub(r'[\d\W_]|לשנת|שנת|שנה', '', t)) <= 8: cat = next((c for c, p in CAT if p.search(pt)), None)
                if not cat or d in found: continue
                y = YEAR.findall(t) or YEAR.findall(urllib.parse.unquote(d))
                found[d] = dict(c=int(code), cat=cat, t=t[:90] if len(t) > 8 else f"{pt} {t}"[:90], y=max(map(int, y)) if y else 0, ext=ext, u=d, p=show)
            elif same(d, host) and d not in seen and 'filebrowser' in u.lower() and 'folder=' in d and YEAR.search(t):
                sub.append((int(max(YEAR.findall(t))), d, t))       # a folder per year: the newest three
            elif same(d, host) and d not in seen and len(pages) < 40 and MORE.search(t) and not NOPAGE.search(t):
                seen.add(d); pages.append((d, t, d))
        for y, d, t in sorted(sub, reverse=True)[:3]:
            seen.add(d); pages.insert(i, (d, t, show))
    return code, list(found.values()), f'{i} pages'


def check(x):
    st, ct, b, _ = get(x['u'], 2048)
    magic = b[:4] == b'%PDF' if x['ext'] == 'pdf' else b[:2] == b'PK' if x['ext'] in ('docx', 'xlsx') else b[:4] == b'\xd0\xcf\x11\xe0'
    x['ok'] = st in (200, 206) and magic; x['st'] = f'{st} {ct.split(";")[0]}'
    return x


def title(x):
    """A short title: the authority's own words, cleaned; when they do not say what the file is, the kind of document and its year."""
    t = re.sub(r'_+', ' ', x['t']); t = re.sub(r'\.(pdf|docx?|xlsx?)$|\.$', '', t, flags=re.I)
    t = re.sub(r'\b\d{9,}(?:\.\d+)?\b|\(?\b(?:מונגש|נגיש)\b\)?', ' ', t)
    t = re.sub(r'^\s*(?:סוג מסמך|כותרת הדוח/צו|דוח / צו)\s*:\s*', '', t)
    t = re.sub(r'\s*[\(\[]?(pdf|docx?|xlsx?|קובץ|להורדה|הורדה|לצפייה|לחצו כאן|לחץ כאן|לאתר|אקסל|excel|word|וורד|\d+(?:\.\d+)?\s*(?:KB|MB|ק"ב|מ"ב))(?![\w])[\)\]]?\s*', ' ', t, flags=re.I)
    if t.count('(') != t.count(')'): t = t.replace('(', ' ').replace(')', ' ')
    t = re.sub(r'\s+', ' ', t).strip(' -–:|>')
    if not (4 <= len(t) <= 70) or not any(p.search(t) for c, p in CAT): t = f"{x['cat']} {x['y']}" if x['y'] else x['cat']
    return t


def finish(found):
    """docs.json from the checked documents: real files only, 2018 on, the newest three of each kind per authority."""
    by = collections.defaultdict(list)
    for x in found:
        h = HAVE.get(str(x['c']), set()); budget = {int(y) for t in h for y in YEAR.findall(t) if 'תקציב' in t}
        if x['ok'] and x['y'] >= 2018 and not NODOC.search(x['t']) and KEY(x['u']) not in h and not (x['cat'] == 'תקציב' and x['y'] in budget): by[x['c']].append(x)
    out = []
    for c, f in by.items():
        g = collections.defaultdict(list)
        for x in sorted(f, key=lambda x: -x['y']): g[x['cat']].append(x)
        out += [dict(c=x['c'], t=title(x), fmt=HEB[x['ext']], u=x['u'], p=x['p'], cat=x['cat'], y=x['y']) for v in g.values() for x in v[:3]]
    json.dump(out, open(os.path.join(raw, 'docs.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    print(len(out), 'documents for', len({x['c'] for x in out}), 'authorities', collections.Counter(x['fmt'] for x in out), collections.Counter(x['cat'] for x in out))


if __name__ == '__main__':
    if '--again' in sys.argv:                        # only the last step, from the documents already checked
        finish(json.load(open(os.path.join(raw, 'docs_found.json'), encoding='utf8'))); sys.exit()
    codes = [c for c in B if c in WEB and (len(sys.argv) < 3 or c in sys.argv[2:])]
    by = {}
    with cf.ThreadPoolExecutor(6) as ex:             # different sites in parallel (each site is one authority), one request at a time per site
        for code, f, note in ex.map(site, codes):
            print(code, B[code]['n'], note, len(f), flush=True); by[code] = f
    cand = []
    for c in codes:
        h = HAVE.get(c, set()); budget = {int(y) for t in h for y in YEAR.findall(t) if 'תקציב' in t}
        f = [x for x in by[c] if KEY(x['u']) not in h and x['y'] >= 2018 and not (x['cat'] == 'תקציב' and x['y'] in budget)]
        g = collections.defaultdict(list)
        for x in sorted(f, key=lambda x: -x['y']): g[x['cat']].append(x)
        cand += [x for v in g.values() for x in v[:4]]          # the newest few of each kind (three are kept after the check)
    H = collections.defaultdict(list)
    for x in cand: H[urllib.parse.urlsplit(x['u']).netloc].append(x)
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(lambda L: [check(x) for x in L], H.values()))
    print(collections.Counter(x['st'] for x in cand).most_common(10))
    json.dump(cand, open(os.path.join(raw, 'docs_found.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    finish(cand)
