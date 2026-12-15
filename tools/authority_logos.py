"""Logos and brand colors of the local authorities, for /advanced/files/: advanced/files/logos/<code>.png and advanced/files/brand.js

python tools/authority_logos.py [code ...]      (no codes: all authorities in advanced/files/authorities.js)

Where a logo comes from, in this order:
  1. The authority's article on he.wikipedia, through Wikidata: coat of arms (P94), logo (P154), seal (P158).
  2. The same article: the emblem in the infobox (a parameter named סמל / לוגו), or an image of the article whose file name says it is an emblem.
  The article must be about a place in Israel or the areas it administers (its coordinates, on Wikidata), so a word with another meaning is not taken.
  3. SITE below: logos checked by hand on the authority's own site (page + image).
Nothing is guessed: an authority with no logo found is left out, and the page falls back to the site's own colors.
Raw downloads and API answers are cached in %LOCALAPPDATA%/Temp/authority_logos_raw/ (re-runs make no new requests).
SVG files are rasterized by Wikimedia's own thumbnailer (PNG, 256px), or for SITE logos by headless Chrome (puppeteer-core).

brand.js:  window.BRAND={"<code>":{"l":"logos/<code>.png","c":["#main","#2nd","#3rd"],"s":"<source page>"}, ...};
  c: 2-3 colors from the logo by k-means, main color first; white, near-black and gray are ignored. When a logo has
  only one color, the others are darker / lighter shades of it.
"""
import hashlib, io, json, os, re, subprocess, sys, time, urllib.parse, urllib.request
import numpy as np, cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = os.path.join(ROOT, 'advanced', 'files'); OUT = os.path.join(FILES, 'logos')
CACHE = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Temp', 'authority_logos_raw')
UA = {'User-Agent': 'RomanAI-training-toolkit/1.0 (https://www.romanai.net/advanced/files/)'}
WIKI = 'https://he.wikipedia.org/w/api.php?format=json&formatversion=2&'
MAX = 256

# found by hand on the authority's own site: code: (page where the logo is shown, image url)
SITE = {
    '229': ('https://www.ganeytikva.org.il/', 'https://www.ganeytikva.org.il/content/images/logo2020.png'),
    '5553': ('https://www.eilot.org.il/', 'https://www.eilot.org.il/content/images/logo_eilot.png'),
    '240': ('https://www.yoqneam.org.il/', 'https://www.yoqneam.org.il/SiteCollectionImages/new/logo.png'),
    '1268': ('https://www.metar.muni.il/', 'https://www.metar.muni.il/wp-content/uploads/2023/05/Logo.png'),
    '4501': ('https://ghajarlc.org.il/', 'https://ghajarlc.org.il/content/images/logo.png'),
}   # not taken: מעלה עירון (its site shows the logo of another council), שפרעם (only a white header logo and a cropped icon)
# a Wikipedia article that is not under the authority's name (or is, but is about something else)
TITLE = {}
# a wrong file found automatically (a flag, a map, the emblem of something else): code: reason
NO = {}


def fetch(url, binary=False):
    """GET with a disk cache and a small delay between real requests."""
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest() + ('.bin' if binary else '.json'))
    if os.path.exists(f):
        b = open(f, 'rb').read()
    else:
        for n in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r: b = r.read()
                break
            except urllib.error.HTTPError as e:
                if e.code in (429, 503) and n < 3: time.sleep(10 * (n + 1)); continue
                raise
        open(f, 'wb').write(b); time.sleep(0.4)
    return b if binary else json.loads(b)


def wiki(**q): return fetch(WIKI + urllib.parse.urlencode(q))


def authorities():
    s = open(os.path.join(FILES, 'authorities.js'), encoding='utf8').read(); i = s.index(',a:[') + 3
    return json.loads(s[i:].rstrip().rstrip(';').rstrip('}').rstrip())


Z = lambda s: re.sub(r'[\s\-־–"\'׳״()]', '', s).replace('יי', 'י').replace('וו', 'ו')


def claims(q): return fetch(f'https://www.wikidata.org/wiki/Special:EntityData/{q}.json')['entities'][q]['claims']


def here(q):
    """The item is a place in Israel or the areas it administers: its coordinates fall in that box (a bird, a tower in Paris or a city in Iran do not)."""
    for x in claims(q).get('P625', []):
        v = x['mainsnak'].get('datavalue', {}).get('value')
        if v and 29.4 <= v['latitude'] <= 33.4 and 34.2 <= v['longitude'] <= 35.95: return True
    return False


def article(a):
    """(title, wikidata id, page image) of the authority's article on he.wikipedia, or None."""
    code, name, kind = str(a[0]), a[1], a[2]
    if code in TITLE: cands = [TITLE[code]]
    elif kind == 'מועצה אזורית': cands = ['מועצה אזורית ' + name]
    else: cands = [name, name + ' (עיר)', name + ' (מועצה מקומית)', name + ' (יישוב)', name.replace(' - ', ' – ')]
    for t in cands:
        p = wiki(action='query', prop='pageprops', redirects=1, titles=t)['query']['pages'][0]
        pp = p.get('pageprops', {})
        if p.get('missing') or 'disambiguation' in pp or 'wikibase_item' not in pp or not here(pp['wikibase_item']): continue
        return p['title'], pp['wikibase_item'], pp.get('page_image_free') or pp.get('page_image')
    # a looser search: the first article whose title holds the name
    for r in wiki(action='query', list='search', srlimit=5, srsearch=('מועצה אזורית ' if kind == 'מועצה אזורית' else '') + name)['query']['search']:
        if Z(name) in Z(r['title']) and (kind != 'מועצה אזורית' or r['title'].startswith('מועצה אזורית')):
            p = wiki(action='query', prop='pageprops', titles=r['title'])['query']['pages'][0]; pp = p.get('pageprops', {})
            if 'disambiguation' not in pp and 'wikibase_item' in pp and here(pp['wikibase_item']): return p['title'], pp['wikibase_item'], pp.get('page_image_free') or pp.get('page_image')
    return None


EMBLEM = re.compile(r'coa|coat|emblem|logo|seal|symbol|סמל|לוגו|semel', re.I)
GENERIC = re.compile(r'commons-logo|national library|closed access|wiki(data|quote|source|pedia)|סמל וידיאו|סמליל|ebird|inaturalist|itis logo|ipni|eol logo|flag|דגל', re.I)


def logo_file(title, q, pageimage):
    """The file name of the emblem, and where it was found."""
    c = claims(q)
    for p in ('P94', 'P154', 'P158'):
        for x in c.get(p, []):
            v = x['mainsnak'].get('datavalue', {}).get('value')
            if v and x.get('rank') != 'deprecated': return v, 'wikidata ' + p
    txt = wiki(action='parse', page=title, prop='wikitext', section=0)['parse']['wikitext']
    for m in re.finditer(r'\|\s*(סמל[^=|\n]*|לוגו[^=|\n]*|תמונת סמל)\s*=\s*([^|\n}]+)', txt):
        v = re.sub(r'^\s*\[\[\s*(?:קובץ|File|תמונה|Image)\s*:', '', m[2]).split('|')[0].strip().strip(']')
        v = re.sub(r'^(?:קובץ|File|תמונה|Image)\s*:', '', v).strip()
        if re.search(r'\.(svg|png|jpe?g|gif)$', v, re.I): return v, 'infobox ' + m[1].strip()
    if pageimage and EMBLEM.search(pageimage) and not GENERIC.search(pageimage): return pageimage, 'page image'
    # an emblem shown elsewhere in the article (not the icons of Wikipedia's own templates)
    im = [i['title'].split(':', 1)[1] for i in wiki(action='query', prop='images', titles=title, imlimit=100)['query']['pages'][0].get('images', [])]
    im = [f for f in im if EMBLEM.search(f) and not GENERIC.search(f) and re.search(r'\.(svg|png|jpe?g|gif)$', f, re.I)]
    im.sort(key=lambda f: (not re.search(r'coa|coat|סמל', f, re.I), 'old' in f.lower()))
    return (im[0], 'article image') if im else (None, None)


def wiki_image(fname):
    """PNG bytes (256px) and the file's description page."""
    p = wiki(action='query', prop='imageinfo', iiprop='url|mime|size', iiurlwidth=MAX, iiurlheight=MAX, titles='File:' + fname)['query']['pages'][0]
    ii = (p.get('imageinfo') or [None])[0]
    if not ii: return None, None
    big = max(ii.get('width', 0), ii.get('height', 0))
    url = ii['url'] if ii['mime'] != 'image/svg+xml' and big and big <= MAX else ii.get('thumburl') or ii['url']
    return fetch(url, binary=True), ii['descriptionurl']


def chrome_svg(b):
    """Rasterize an SVG with headless Chrome (only for SITE logos; Wikimedia makes its own PNGs)."""
    tmp = os.path.join(CACHE, 'svg'); os.makedirs(tmp, exist_ok=True)
    src = os.path.join(tmp, 'in.svg'); dst = os.path.join(tmp, 'out.png'); open(src, 'wb').write(b)
    pup = os.path.join(os.environ['LOCALAPPDATA'], 'Temp', 'lhaudit', 'node_modules', 'puppeteer-core').replace('\\', '/')
    js = f"""const p=require({json.dumps(pup)});(async()=>{{const b=await p.launch({{executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--no-sandbox']}});
const g=await b.newPage();await g.setViewport({{width:{MAX*2},height:{MAX*2}}});await g.goto('file:///'+{json.dumps(src.replace(os.sep, '/'))});
const e=await g.$('svg');await g.evaluate(()=>{{const s=document.querySelector('svg');const r=s.getBBox?s.getBoundingClientRect():null;document.body.style.margin=0;document.documentElement.style.background='transparent';s.setAttribute('width',{MAX*2});s.removeAttribute('height');}});
const s=await g.$('svg');await s.screenshot({{path:{json.dumps(dst.replace(os.sep, '/'))},omitBackground:true}});await b.close();}})();"""
    subprocess.run(['node', '-e', js], check=True, timeout=90)
    return open(dst, 'rb').read()


def clean(b):
    """RGBA, white background made transparent when the image has none, trimmed, at most MAX px, small PNG."""
    im = Image.open(io.BytesIO(b)); im.load()
    im = im.convert('RGBA'); a = np.array(im)
    if a[..., 3].min() == 255:                       # no transparency: flood the white border away
        bgr = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2BGR); h, w = bgr.shape[:2]; mask = np.zeros((h + 2, w + 2), np.uint8)
        for x, y in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
            if bgr[y, x].min() >= 235: cv2.floodFill(bgr, mask, (x, y), (0, 0, 0), (12, 12, 12), (12, 12, 12), cv2.FLOODFILL_MASK_ONLY | 4 | (255 << 8))
        bg = mask[1:-1, 1:-1] > 0
        if bg.any(): a[bg, 3] = 0
    ys, xs = np.where(a[..., 3] > 8)
    if len(xs): a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    im = Image.fromarray(a, 'RGBA'); im.thumbnail((MAX, MAX), Image.LANCZOS)
    out = io.BytesIO(); im.quantize(256, method=Image.Quantize.FASTOCTREE).save(out, 'PNG', optimize=True)
    q = out.getvalue(); full = io.BytesIO(); im.save(full, 'PNG', optimize=True)
    return (q if len(q) < len(full.getvalue()) else full.getvalue()), im


def hexc(c): return '#%02x%02x%02x' % tuple(int(round(v)) for v in c)


def palette(im):
    """2-3 brand colors, main first: k-means in Lab over opaque, colored pixels."""
    a = np.array(im.convert('RGBA')).reshape(-1, 4); a = a[a[:, 3] > 160][:, :3]
    if not len(a): return None
    hsv = cv2.cvtColor(a.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2HSV).reshape(-1, 3).astype(int)
    keep = (hsv[:, 1] > 50) & (hsv[:, 2] > 45) & ~((hsv[:, 1] < 40) & (hsv[:, 2] > 225))   # no gray, white or near-black
    px = a[keep]
    if len(px) < 30 or len(px) < 0.02 * len(a): return None
    lab = cv2.cvtColor(px.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
    k = min(6, len(lab)); cv2.setRNGSeed(7)
    _, lbl, cen = cv2.kmeans(lab, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.5), 4, cv2.KMEANS_PP_CENTERS)
    n = np.bincount(lbl.ravel(), minlength=k); order = np.argsort(-n); pick = []
    for i in order:
        if n[i] < 0.04 * n.sum(): break
        if all(np.linalg.norm(cen[i] - cen[j]) > 28 for j in pick): pick.append(i)
        if len(pick) == 3: break
    rgb = [cv2.cvtColor(np.uint8([[cen[i]]]), cv2.COLOR_LAB2RGB)[0, 0].astype(float) for i in pick]
    if len(rgb) == 1:                                 # one color: a darker and a lighter shade of it
        rgb += [rgb[0] * 0.62, rgb[0] + (255 - rgb[0]) * 0.45]
    return [hexc(c) for c in rgb[:3]]


def main():
    A = authorities(); want = set(sys.argv[1:]); os.makedirs(OUT, exist_ok=True)
    old = os.path.join(FILES, 'brand.js'); brand = {}
    log = []
    for a in A:
        code = str(a[0])
        if want and code not in want: continue
        if code in NO: log.append((code, a[1], 'skipped: ' + NO[code])); print(*log[-1]); continue
        try:
            png, page, how = None, None, None
            if code in SITE:
                page, url = SITE[code]; b = fetch(url, binary=True)
                png = chrome_svg(b) if b.lstrip()[:5] in (b'<?xml', b'<svg ') or url.lower().endswith('.svg') else b; how = 'site'
            else:
                r = article(a)
                if r:
                    f, how = logo_file(*r)
                    if f: png, page = wiki_image(f)
            if not png: log.append((code, a[1], 'no logo')); print(*log[-1]); continue
            data, im = clean(png); c = palette(im)
            open(os.path.join(OUT, code + '.png'), 'wb').write(data)
            brand[code] = {'l': f'logos/{code}.png', 'c': c or ['#1e3f78', '#2f5da8', '#b4502f'], 's': page}
            log.append((code, a[1], f'{how} {len(data)//1024}KB {c}'))
        except Exception as e:
            log.append((code, a[1], f'error {type(e).__name__}: {e}'))
        print(*log[-1], flush=True)
    if want and os.path.exists(old):                  # a partial run keeps the others
        s = open(old, encoding='utf8').read(); prev = json.loads(s[s.index('window.BRAND=') + 13:s.rindex('}') + 1]); prev.update(brand); brand = prev
    order = {str(a[0]): i for i, a in enumerate(A)}
    brand = dict(sorted(brand.items(), key=lambda kv: order.get(kv[0], 1e9)))
    js = ('/* Built by tools/authority_logos.py. code: {l: logo (relative to advanced/files/), c: 2-3 brand colors from the logo, main first, s: source page of the logo} */\n'
          'window.BRAND={' + ',\n'.join(json.dumps(k) + ':' + json.dumps(v, ensure_ascii=False, separators=(',', ':')) for k, v in brand.items()) + '};\n')
    open(old, 'w', encoding='utf8', newline='\n').write(js)
    json.dump(log, open(os.path.join(CACHE, 'log.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    print(len(brand), 'logos of', len(A), 'authorities;', sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)) // 1024, 'KB')


if __name__ == '__main__':
    main()
