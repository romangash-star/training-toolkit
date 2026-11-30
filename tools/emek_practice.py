"""Builds data/practice-files/emek/ (Emek Yizrael version) from data/practice-files/files/ and refreshes the practice page.
The originals stay: /data-ai/ is built on them. Every number is invented; only the settlement names are real.
The welfare file uses unnamed clusters on purpose: no made-up welfare cases next to the name of a small real settlement."""
import os, re, json, zipfile, datetime as dt, io, collections
import openpyxl
from openpyxl.styles import Font
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PG = os.path.join(ROOT, 'data', 'practice-files')
SRC = os.path.join(PG, 'files')
OUT = os.path.join(PG, 'emek')
PAIRS = {
    'מוריה': ('נהלל', 'כפר יהושע'), 'אבני חן': ('בית לחם הגלילית', 'אלוני אבא'), 'הנביאים': ('תמרת', 'שמשית'),
    'הכרמים': ('יפעת', 'גבת'), 'השבטים': ('הושעיה', 'עדי'), 'משואות': ('גבעת אלה', 'אחוזת ברק'),
    'הציפורים': ('ציפורי', 'אלון הגליל'), 'בוכמן': ('אלונים', 'שדה יעקב'), 'מרכז העיר': ('מזרע', 'מרחביה'),
    'מכבים': ('שריד', 'גניגר'), 'רעות': ('רמת דוד', 'כפר ברוך'), 'קייזר': ('תל עדשים', 'בלפוריה')}
VAR = {'שבטים': 'השבטים', 'השבטים ': 'השבטים', 'מרכז': 'מרכז העיר', 'רעות.': 'רעות', 'אבנ"ח': 'אבני חן', 'אבני-חן': 'אבני חן',
       'בוכמאן': 'בוכמן', 'מוריה ': 'מוריה', 'מורייה': 'מוריה', 'מכבים-רעות': 'מכבים', 'נביאים': 'הנביאים', 'הצפורים': 'הציפורים'}
SPECIAL = {'כפר יהושע': 'כפר יהושוע', 'תמרת': 'תימרת', 'הושעיה': 'הושעייה', 'ציפורי': 'צפורי', 'מזרע': 'קיבוץ מזרע',
           'שריד': 'קיבוץ שריד', 'בית לחם הגלילית': 'בית לחם'}


def dirty(name, orig):
    if orig.endswith(' '): return name + ' '
    if orig.endswith('.'): return name + '.'
    return SPECIAL.get(name) or (name.replace(' ', '-') if ' ' in name else name + ' ')


OLD_ST = "אבני החושן|שבט נפתלי|דם המכבים|יחזקאל|נחל שורק|עין צורים|שבט לוי|מיכה|טופז|שבט יהודה|שבט דן|עמק דותן|עמק זבולון|נחל תבור|יגאל אלון|ישעיהו|חנה סנש|אהרון ירון|ירמיהו|רבדים|ענבל|עמק איילון|יהלום|נחל צין|עמוס|עמק בית שאן|עמק יזרעאל|כפר עציון|עמק החולה|משואת יצחק|ספיר|שד' אבא אבן|שד' רבין|שבט אשר|נחל קדרון|אודם"
NEW_ST = "האלון|החרוב|הברוש|השיטה|הערבה|הדקל|הצאלון|האשל|התבור|החיטה|השעורה|החרמון|הגורן|הקציר|השיבולת|הרקפת|הכרכום|הסביון|החצב|היסמין|הלבונה|הבציר|המסיק|הגדיש|הפלג|המעיין|הניר|התלם|הרפת|האסם|הכרם|הבוסתן|הפרדס|המייסדים|הברכה|השדה"
ST = dict(zip(OLD_ST.split('|'), NEW_ST.split('|')))
WORDS = {'אפליקציה עירונית': 'אפליקציית המועצה', 'אתר העירייה': 'אתר המועצה', 'תאגיד מי מודיעין': 'מחלקת מים וביוב',
         'מוקד 106': 'מוקד המועצה', 'מוקד עירוני': 'מוקד המועצה', 'תכנון עיר': 'תכנון', 'פיקוח עירוני': 'פיקוח',
         'שיטור עירוני': 'יחידת סיור', 'טקס עירוני': 'טקס אזורי', 'הספרייה העירונית': 'הספרייה האזורית',
         'כיכר העירייה': 'רחבת המועצה', 'מרכז העיר': 'מרכז היישוב', 'פארק ענבה': 'הפארק האזורי', 'מתנ"ס': 'מרכז קהילתי',
         'אורט מודיעין': 'נעמן', 'אמי"ת': 'אורות', 'עמק איילון': 'שיבולים',
         'התחדשות עירונית - תמ"א 38/פינוי בינוי': 'הרחבת יישוב', 'חניה ללא תשלום': 'חניה בשטח ציבורי פתוח'}
GUSH = {g: g + 12000 for g in (5880, 5881, 5884, 5887, 5890, 5893)}
LABEL = {'01': ('מוקד המועצה', 'קריאות מוקד'), '02': ('אגף חינוך', 'מוסדות חינוך'), '03': ('תברואה', 'פינוי פסולת'),
         '04': ('אגף רווחה', 'תיקי טיפול'), '05': ('אגף הנדסה', 'בקשות להיתר'), '06': ('גזברות', 'ארנונה 2026'),
         '07': ('תרבות וספורט', 'אירועים'), '08': ('פיקוח', 'דוחות'), '09': ('משאבי אנוש', 'עובדי המועצה'), '10': ('גינון', 'גנים ציבוריים')}
CL = {k: "אשכול " + l + "'" for k, l in zip(PAIRS, 'אבגדהוזחטיכל')}


def build(n):
    wb = openpyxl.load_workbook(os.path.join(SRC, n + '.xlsx'))
    w = wb.worksheets[0]
    head = [c.value for c in w[1]]
    col = {h: i for i, h in enumerate(head)}
    data = list(w.iter_rows(min_row=2))
    nb, st, pk = col.get('שכונה'), col.get('רחוב'), col.get('שם הגינה')
    side = {}
    if nb is not None and st is not None:
        by = collections.defaultdict(set)
        for r in data:
            if r[nb].value and r[st].value: by[VAR.get(r[nb].value, r[nb].value)].add(r[st].value)
        for a, ss in by.items():
            for i, s in enumerate(sorted(ss)): side[(a, s)] = i % 2
    for r in data:
        if nb is not None and r[nb].value:
            o = r[nb].value
            base = VAR.get(o, o)
            if n == '04':
                name = CL[base]
                r[nb].value = name if o == base else name + ' ' if o.endswith(' ') else name.replace("'", '')
            else:
                k = side.get((base, r[st].value), 0) if st is not None else 0
                if pk is not None and r[pk].value: k = 0 if str(r[pk].value).startswith('פארק') else 1
                name = PAIRS[base][k]
                r[nb].value = name if o == base else dirty(name, o)
        for j, c in enumerate(r):
            v = c.value
            if j == nb or v is None: continue
            if j == st: c.value = ST.get(v, v)
            elif j == pk:
                a, b = v.split(' ', 1)
                c.value = 'פארק ' + PAIRS[b][0] if a == 'פארק' else 'גינת ' + ST.get(b, b)
            elif isinstance(v, str): c.value = WORDS.get(v, v)
            elif n == '05' and head[j] == 'גוש': c.value = GUSH.get(v, v)
            elif n == '03' and isinstance(v, (int, float)):   # a settlement is smaller than a town neighbourhood
                h = head[j]
                if '(טון)' in h: c.value = round(v / 8, 1)
                elif 'עלות' in h: c.value = round(v / 8)
                elif 'סבבי' in h: c.value = max(1, round(v / 8)) if v > 0 else v
                elif 'קריאות' in h: c.value = round(v / 4)
    if nb is not None:
        w.cell(1, nb + 1).value = 'אשכול יישובים' if n == '04' else 'יישוב'
        L = openpyxl.utils.get_column_letter(nb + 1)
        w.column_dimensions[L].width = max(17, w.column_dimensions[L].width or 0)
    a = wb.create_sheet('אודות')
    a.sheet_view.rightToLeft = True
    a.column_dimensions['A'].width = 95
    third = ('במקום שמות יישובים מופיעים אשכולות, כדי שלא ייקשרו נתוני רווחה מומצאים ליישוב אמיתי.' if n == '04'
             else 'שמות היישובים אמיתיים. הרשומות, התאריכים והמספרים אינם אמיתיים.' if nb is not None
             else 'הרשומות, התאריכים והמספרים אינם אמיתיים.')
    for i, t in enumerate(['קובץ תרגול להכשרת "קבלת החלטות מבוססת נתונים", מועצה אזורית עמק יזרעאל.',
                           'כל הנתונים בקובץ מומצאים, לצורך תרגול בלבד.', third,
                           'בקובץ יש תקלות מכוונות, כדי לתרגל בדיקת איכות לפני ניתוח.'], 1):
        a.cell(i, 1, t).font = Font(bold=i == 1)
    wb.active = 0
    p = os.path.join(OUT, n + '.xlsx')
    wb.save(p)
    return p


def show(v):
    if v is None: return ''
    if isinstance(v, dt.datetime): return v.strftime('%d/%m/%Y') if (v.hour, v.minute) == (0, 0) else v.strftime('%d/%m/%Y %H:%M')
    if isinstance(v, float) and v == int(v): v = int(v)
    return str(v)


os.makedirs(OUT, exist_ok=True)
files = []
for n, (d, t) in LABEL.items():
    p = build(n)
    rows = list(openpyxl.load_workbook(p).worksheets[0].iter_rows(values_only=True))
    files.append(dict(n=n, dept=d, topic=t, file='emek/%s.xlsx' % n, name='%s %s - %s - עמק יזרעאל - נתונים פיקטיביים.xlsx' % (n, d, t),
                      rows=len(rows) - 1, cols=len(rows[0]), kb=round(os.path.getsize(p) / 1024), head=list(rows[0]),
                      sample=[[show(v) for v in r] for r in rows[1:9]]))
with zipfile.ZipFile(os.path.join(OUT, 'all.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(os.path.join(OUT, f['n'] + '.xlsx'), f['name'])

pg = os.path.join(PG, 'index.html')
s = io.open(pg, encoding='utf-8').read()
li = ''.join('''        <li class="frow" data-i="%d" tabindex="0">
          <span class="num">%s</span>
          <span class="txt"><b>%s</b><span>%s</span><small>%s שורות · %d עמודות</small></span>
          <button type="button" class="peek" aria-label="תצוגה מקדימה של %s">תצוגה</button>
          <a class="dl" href="%s" download="%s" aria-label="הורדת %s">הורדה</a>
        </li>
''' % (i, f['n'], f['dept'], f['topic'], format(f['rows'], ','), f['cols'], f['dept'], f['file'], f['name'], f['name']) for i, f in enumerate(files))
s, a = re.subn(r'(<ul class="files" id="files">\n).*?(      </ul>)', lambda m: m[1] + li + m[2], s, flags=re.S)
s, b = re.subn(r'const FILES=\[.*\];\n', lambda m: 'const FILES=' + json.dumps(files, ensure_ascii=False) + ';\n', s, count=1)
s, c = re.subn(r'<a class="btn btn-teal" href="[^"]*" download="[^"]*">', '<a class="btn btn-teal" href="emek/all.zip" download="קבצים לתרגול - עמק יזרעאל - נתונים פיקטיביים.zip">', s)
s = s.replace('כל המספרים, השמות והרשומות בקבצים בדויים, ואינם נתונים אמיתיים של רשות כלשהי.', 'שמות היישובים הם של המועצה האזורית עמק יזרעאל. כל הרשומות והמספרים בדויים.')
assert (a, b, c) == (1, 1, 1), (a, b, c)
io.open(pg, 'w', encoding='utf-8', newline='\n').write(s)
print('built', len(files))
