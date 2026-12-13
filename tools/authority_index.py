"""The index of /advanced/files/ (authorities.js) and the one table that compares all authorities (r/all/compare.xlsx).

python tools/authority_index.py <raw folder>      after tools/authority_files.py, which writes <raw>/built.json and r/<code>/*.xlsx
Optional in the raw folder: own.json (tools/authority_own.py: files of the authorities themselves) and links.json (checked links to the budget book on each authority's own site, from Open Budget's table municipal_budget_files).
"""
import collections, json, os, re, sys
import openpyxl
import authority_files as af

raw = sys.argv[1]; B = json.load(open(os.path.join(raw, 'built.json'), encoding='utf8'))
load = lambda f: json.load(open(os.path.join(raw, f), encoding='utf8')) if os.path.exists(os.path.join(raw, f)) else []

# ---------- compare.xlsx: one row per authority, taken from the "card" files ----------
COLS = [('סה"כ אוכלוסייה בסוף השנה', None, 'תושבים (סוף 2024)'), ('שטח (קמ"ר)', None, 'שטח (קמ"ר)'), ('אחוז גידול האוכלוסייה לעומת השנה הקודמת', None, '% גידול בשנה'),
        ('אחוז באוכלוסייה בסוף השנה', 'בני 17-0', '% בני 0-17'), ('אחוז באוכלוסייה בסוף השנה', 'בני 65 ומעלה', '% בני 65 ומעלה'), ('מאזן הגירה פנימית', None, 'מאזן הגירה פנימית'),
        ('כלל בעלי הכנסה', 'שכר ממוצע', 'שכר ממוצע (ש"ח)'), ('אחוז מקבלי דמי אבטלה מבני 67-20 (שנתי)', None, '% מקבלי דמי אבטלה'),
        ('תלמידים', 'סה"כ', 'תלמידים'), ('ממוצע תלמידים לכיתה', 'בבתי ספר יסודיים', 'תלמידים לכיתה ביסודי'), ('אחוז זכאים לתעודת בגרות מבין תלמידי כיתות יב', None, '% זכאים לבגרות'),
        ('פסולת מוצקה ביתית, מסחרית וגזם (ק"ג ליום לנפש)', None, 'פסולת: ק"ג ליום לנפש'), ('אחוז מחזור מתוך פסולת מוצקה ביתית, מסחרית וגזם', None, '% מחזור'),
        ('אחוז פחת המים מסך כל תקבולי המים', None, '% פחת מים'), ('כלי רכב פרטיים סה"כ', None, 'כלי רכב פרטיים'), ('תאונות דרכים עם נפגעים סה"כ', None, 'תאונות עם נפגעים'), ('התחלת בנייה', 'מספר דירות', 'דירות בהתחלת בנייה')]
rows = []; none = collections.Counter()
for a in B['a']:
    card = {}; eco = None
    for r in openpyxl.load_workbook(os.path.join(af.OUT, str(a['c']), 'card.xlsx'), read_only=True).worksheets[0].iter_rows(min_row=2, values_only=True):
        card.setdefault((r[1], r[2]), r[4])
        if eco is None and (r[1] or '').startswith('אשכול (מ-1 עד 10, 1 הנמוך'): eco = r[4]
    v = []
    for m, d, h in COLS:
        x = card.get((m, d)); x = x if isinstance(x, (int, float)) else af.num(str(x).strip('() ')) if x is not None else None
        none[h] += x is None; v.append(x)
    rows.append([a['n'], a['t'], a['d'], eco if isinstance(eco, (int, float)) else None] + v)
rows.sort(key=lambda r: r[0]); print('empty cells', dict(none))
af.write('all', 'compare', [('כל הרשויות', ['רשות', 'סוג', 'מחוז', 'אשכול חברתי-כלכלי (2021)'] + [c[2] for c in COLS], rows)],
         ['השוואה בין 257 רשויות, שורה לכל רשות.', 'מקור: הלמ״ס, הרשויות המקומיות בישראל 2024: https://www.cbs.gov.il',
          'תא ריק: הנתון לא פורסם, או לא רלוונטי לרשות. השכר הממוצע הוא לכל בעלי ההכנסה, שכירים ועצמאים.', 'פירוט מלא לכל רשות נמצא בקובץ ״כרטיס הרשות״ שלה.'])

# ---------- authorities.js ----------
own = collections.defaultdict(list)
for x in load('own.json'): own[x['c']].append([x['t'], x['fmt'], x['u']])
for x in load('links.json'):
    u = x['u'] if x['ok'] else x['s'] if x.get('sok') else None
    if u: own[x['c']].append([f"תקציב {x['y']}", {'xls': 'Excel', 'xlsx': 'Excel', 'csv': 'CSV'}.get(x['fmt'], 'PDF'), u])
ids = [t[0] for t in B['topics']]
A = [[a['c'], a['n'], a['t'], a['d'], a['p'], [a['f'].get(i, 0) for i in ids], own.get(a['c'], [])] for a in sorted(B['a'], key=lambda a: a['n'])]
js = '/* Built by tools/authority_index.py. t: [file, group, title]; a: [code, name, type, district, residents, rows per file in the order of t (0: no file), files of the authority itself: [title, kind, url, or a file name in r/<code>/]] */\n'
js += 'window.AUTH={t:' + json.dumps(B['topics'], ensure_ascii=False) + ',a:[\n' + ',\n'.join(json.dumps(a, ensure_ascii=False, separators=(',', ':')) for a in A) + '\n]};\n'
open(os.path.join(os.path.dirname(af.OUT), 'authorities.js'), 'w', encoding='utf8', newline='\n').write(js)
print(len(A), 'authorities,', sum(len(v) for v in own.values()), 'links to', len(own), 'sites,', len(js) // 1024, 'KB')
