"""Build one folder of Excel files per local authority for /advanced/files/: advanced/files/r/<code>/<topic>.xlsx

Sources are whole national files, downloaded once into a raw folder:  python tools/authority_files.py <raw folder> [code ...]
The raw folder holds <key>.csv / <key>.xlsx named as in RAW below (data.gov.il resource ids) and p24.xlsx, p23.xlsx, p22.xlsx (CBS, "הרשויות המקומיות בישראל").
No phones, e-mails or names of private people go into the files. Needs pandas, openpyxl, xlsxwriter.
"""
import collections, datetime, io, json, os, re, sys
import openpyxl, pandas as pd, xlsxwriter

# key: (data.gov.il resource id, dataset page)
DG = 'https://data.gov.il/he/datasets/'          # then <ministry>/<dataset>; the short form is a 404
CBS_PAGE = 'https://www.cbs.gov.il/he/subjects/Pages/%D7%94%D7%A8%D7%A9%D7%95%D7%99%D7%95%D7%AA-%D7%94%D7%9E%D7%A7%D7%95%D7%9E%D7%99%D7%95%D7%AA-%D7%A0%D7%AA%D7%95%D7%A0%D7%99%D7%9D-%D7%A4%D7%99%D7%96%D7%99%D7%99%D7%9D-%D7%95%D7%9B%D7%A1%D7%A4%D7%99%D7%99%D7%9D.aspx'
RAW = {
    'fin25': ('8cf35c58-1df5-44c6-82b4-1b171d29299a', 'local-authorities'), 'fin24': ('6e153ddd-d4d4-4450-a78c-20f594a7986a', 'local-authorities'), 'fin23': ('5825080f-905c-40f7-9f53-8ea1cf8ed394', 'local-authorities'),
    'crime26': ('e9e26ab0-f91b-412e-98e5-af2ed779d0b8', 'crime_records_data'), 'crime25': ('e311b6a1-be5a-4a82-8298-f3afbee07b6b', 'crime_records_data'), 'crime24': ('5fc13c50-b6f3-4712-b831-a75e0f91a17e', 'crime_records_data'),
    'crime23': ('32aacfc9-3524-4fba-a282-3af052380244', 'crime_records_data'), 'crime22': ('a59f3e9e-a7fe-4375-97d0-76cea68382c1', 'crime_records_data'),
    'age': ('64edd0ee-3d5d-43ce-8562-c336c24dbc1f', 'residents_in_israel_by_communities_and_age_groups'), 'sport': ('f8dbd3ed-2c62-4d0e-bbaa-b6a15a0e5f7d', '408'),
    'welfare': ('de069ddf-bcbc-4754-bda0-84873a353f7b', 'welfare-frames'), 'daycare': ('0f67a263-d9f4-44d4-9816-c96e9dfbc7e5', 'daycare-centers'),
    'antenna': ('8935c8e5-ec77-421f-af86-d970583195f8', 'antennaactive'), 'pay': ('702f9bd7-c97b-4cff-92c8-0383d95e5955', 'payment'),
    'munis': ('c4916937-f5d3-4295-a22e-88a1af5cde6a', 'municipal-authorities'), 'bus': ('e873e6a2-66c1-494f-a677-f5e77348edb0', 'bus_stops'), 'local': ('d47a54ff-87f0-44b3-b33a-f284c0c38e5a', 'localities-in-israel'),
    'edu': ('2055063b-93e8-4d6a-b2c5-c253d18c0cf6', 'mosdot_edu'), 'census': ('9a9e085f-3bc8-41df-b15f-be0daaf99e30', '2022'), 'renew': ('f65a0daf-f737-49c5-9424-d378d52104f5', 'urban_renewal'),
}   # and dcity.pkl (budget lines, csv_url of Open Budget's table municipal_budget_datacity), puf_data-<year>, puf_Dictionary-<year> for 2020..2024, dataset 2023-puf
DATE = '13.12.2026'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'advanced', 'files', 'r')


# ---------- helpers ----------
def rd(k, sep=','):
    b = open(os.path.join(RAWDIR, k + '.csv'), 'rb').read(); t = None
    for e in ('utf-8-sig', 'cp1255'):
        try: t = b.decode(e); break
        except UnicodeDecodeError: pass
    d = pd.read_csv(io.StringIO(t if t is not None else b.decode('utf-8-sig', errors='replace')), dtype=str, sep=sep, on_bad_lines='warn', keep_default_na=False)
    d.columns = [c.strip() for c in d.columns]
    return d


def num(v):
    if v is None: return None
    if not isinstance(v, (int, float)):
        try: v = float(str(v).strip().replace(',', ''))
        except ValueError: return None
    if v != v or v in (float('inf'), float('-inf')): return None
    return int(v) if float(v).is_integer() else float(v)


def txt(v):
    s = ' '.join(str('' if v is None else v).replace('\xa0', ' ').replace('‏', '').split())
    if s in ('', 'NULL', 'nan', 'None', '-', 'NaT'): return None
    if re.match(r'^[^()]*\)[^()]*\([^()]*$', s): s = s.translate(str.maketrans('()', ')('))      # old files keep brackets in visual order
    return s.replace("''", '"')


def day(v):
    s = str(v or '').strip()[:10]
    for p in (r'(?P<d>\d\d?)/(?P<m>\d\d?)/(?P<y>\d{4})', r'(?P<y>\d{4})-(?P<m>\d\d)-(?P<d>\d\d)'):
        m = re.fullmatch(p, s)
        if m:
            try: return datetime.datetime(int(m['y']), int(m['m']), int(m['d'])) if int(m['y']) > 1900 else None
            except ValueError: return None
    return None


def nz(s):
    s = str(s or '').replace('׳', "'").replace('״', '"').replace('–', '-').replace('־', '-').strip()
    s = re.sub(r'^(עירית|עיריית|עריית|מועצה מקומית|מועצה אזורית|מ\. ?מ\.|מ\. ?א\.?|מ\.מקומית|מועצה)\s+', '', s)
    s = re.sub(r'\(.*?\)|\).*?\(| - מועצה אזורית', '', s).replace('קריית', 'קרית').replace('יי', 'י').replace('וו', 'ו')
    return re.sub(r'[^א-ת0-9]', '', s)


PLAIN = {'שנה', 'קוד סעיף', 'סמל מוסד', 'סמל יישוב', 'אזור סטטיסטי', 'מספר תחנה', 'מספר אתר', 'מספר מתחם', 'שנת הקמה', 'שנת תוקף', 'קו רוחב', 'קו אורך'}


def write(code, topic, sheets, lines):
    """sheets: [(title, head, rows)]; returns the number of rows in the first sheet, or 0 and no file when everything is empty"""
    sheets = [s for s in sheets if s[2]]
    if not sheets: return 0
    d = os.path.join(OUT, str(code)); os.makedirs(d, exist_ok=True)
    wb = xlsxwriter.Workbook(os.path.join(d, topic + '.xlsx'), {'strings_to_urls': False, 'strings_to_formulas': False, 'strings_to_numbers': False})
    wb.set_properties({'created': datetime.datetime(2026, 12, 13)})
    H = wb.add_format({'bold': 1, 'font_color': '#FFFFFF', 'bg_color': '#1E3F78', 'text_wrap': 1, 'valign': 'vcenter', 'align': 'right'})
    D, B, F = (wb.add_format({'num_format': f}) for f in ('dd/mm/yyyy', '#,##0', '#,##0.0#')); D.set_align('right')
    T = wb.add_format({'bold': 1, 'font_size': 14, 'text_wrap': 1, 'align': 'right', 'reading_order': 2}); L = wb.add_format({'text_wrap': 1, 'valign': 'top', 'align': 'right', 'reading_order': 2})
    for title, head, rows in sheets:
        ws = wb.add_worksheet(title); ws.right_to_left(); ws.set_row(0, 34); ws.freeze_panes(1, 0); ws.autofilter(0, 0, len(rows), len(head) - 1)
        for j, h in enumerate(head):
            ws.write(0, j, h, H)
            w = max([10 if isinstance(r[j], datetime.datetime) else len(str(r[j])) for r in rows[:3000] if r[j] is not None] + [8]); ws.set_column(j, j, min(max(w + 3, 12), 48))
        for i, r in enumerate(rows, 1):
            for j, v in enumerate(r):
                if v is None: continue
                if isinstance(v, (int, float)): ws.write_number(i, j, v, None if head[j] in PLAIN else (B if isinstance(v, int) else F))
                elif isinstance(v, datetime.datetime): ws.write_datetime(i, j, v, D)
                else: ws.write_string(i, j, v)
    ws = wb.add_worksheet('על הקובץ'); ws.right_to_left(); ws.set_column(0, 0, 110)
    for i, l in enumerate(lines + [f'הקובץ הוכן לתרגול ב-romanai.net. הנתונים הורדו מהמקור ב-{DATE}. לפני שימוש רשמי, בודקים מול המקור.']): ws.write_string(i, 0, l, L if i else T)
    wb.close()
    return len(sheets[0][2])


# ---------- authorities ----------
def load_cbs(y):
    wb = openpyxl.load_workbook(os.path.join(RAWDIR, f'p{y}.xlsx'), data_only=True, read_only=True)
    ws = next(s for s in wb.worksheets if 'פיזיים' in s.title); R = [list(r) for r in ws.iter_rows(values_only=True)]
    top = next(i for i, r in enumerate(R) if (txt(r[0]) or '').startswith('שם') and 'רשות' in txt(r[0]))
    nat = next(r for r in R if any(txt(c) == 'כלל ארצי' for c in r[:2]))
    g = lambda i, c: txt(R[i][c]) if c < len(R[i]) else None
    cols, sec, ind = [], None, None
    for c in range(max(len(r) for r in R)):
        s, per, i, sub = g(top - 2, c), g(top - 1, c), g(top, c), g(top + 1, c)
        sec = s or sec
        if i: ind = i
        elif not sub: continue
        if c >= 3: cols.append((c, sec, ind, sub, per))
    return cols, {int(r[1]): r for r in R[top + 2:] if txt(r[0]) and num(r[1])}, nat


def authorities():
    m = rd('munis'); kind = {int(c): t for c, t in zip(m.LocalAuthorityCode, m.LocalAuthorityType)}
    cols, rows, _ = CBS[24]; popc = next(c for c, s, i, u, p in cols if i.startswith('סה"כ אוכלוסייה בסוף השנה'))
    return {c: dict(c=c, n=txt(r[0]).replace('תל אביב -יפו', 'תל אביב-יפו'), t=kind[c], d=txt(r[2]), p=num(r[popc])) for c, r in rows.items()}


ALIAS = {'רמתהנגב': 5548, 'בקעתהירדן': 5575, 'יהוד': 9400, 'יהודנוהאפרים': 9400, 'ביתאריה': 3652, 'גוליס': 485, 'בוסתאןאלמרג': 5566, 'בוקעתא': 4001, 'בוקעאתה': 4001, 'שיבליאוםאלגנם': 913, 'שבלי': 913,
         'מודיעין': 1200, 'מודיעיןרעות': 1200, 'מודיעיןמכביםרע': 1200, 'נצרתעילית': 1061, 'גלילעליון': 5501, 'עמקלוד': 5540, 'מגילות': 5574, 'בקעתביתשאן': 5507, 'תלאביב': 5000, 'חוףהכרמלעתלית': 5515, 'גבעתברנר': 5528,
         'שדותנגבעזתה': 5539, 'צורןקדימה': 195, 'שערהשומרון': 3826, 'ינוחגת': 1295, 'פקיעיןבוקיעה': 536, 'פקיעין': 536, 'כפרקמא': 508, 'כפרקמה': 508, 'גושחלב': 487, 'עיןקניה': 4502, 'עיןקיניה': 4502, 'דליתאלכרמל': 494,
         'כפריסיף': 507, 'עוספיא': 534, 'גיסראלזרקא': 541, 'איעבלין': 529, 'ביענה': 483, 'עימנואל': 3660, 'אלטירה': 2720, 'אלעגר': 4501, 'איכסאל': 478, 'שהם': 1304, 'אפרתה': 3650, 'כוכביאירצוריגאל': 1224,
         'מודיעיןעלית': 3797, 'באקה': 6000, 'קצירחריש': 1247, 'קדימה': 195, 'בנימינה': 9800, "מע'אר": 481, 'סכנין': 7500, 'כסרא סמיע': 1296, 'צורהדסה': 1113}


class Match:
    """from a name or a CBS locality code to the authority's code"""
    def __init__(s, A):
        s.by = {nz(a['n']): c for c, a in A.items()}; m = rd('munis')
        for c, n in zip(m.LocalAuthorityCode, m.LocalAuthorityName):
            if int(c) in A: s.by.setdefault(nz(n), int(c))
        for k, v in ALIAS.items(): s.by.setdefault(nz(k), v)
        l = pd.read_excel(os.path.join(RAWDIR, 'local.xlsx')); s.loc, s.locname, named = {}, {}, {}
        for n, c, st in zip(l['שם יישוב'], l['סמל יישוב'], l['סמל מעמד מונציפאלי']):
            c = int(c); s.locname[c] = txt(n)
            if st != st: continue
            a = c if st in (0, 99) else 5500 + int(st)
            if a in A: s.loc[c] = a; named.setdefault(nz(n), set()).add(a)
        s.city = {**{k: next(iter(v)) for k, v in named.items() if len(v) == 1}, **s.by}
    def name(s, v): return s.by.get(nz(v))
    def place(s, v): return s.city.get(nz(v))
    def code(s, v): return s.loc.get(num(v))


def grouped(d):
    """{authority: rows} by column a; says how much was matched"""
    ok = d.a.notna(); print(f'   matched {ok.sum():,}/{len(d):,}')
    return {int(c): g for c, g in d[ok].groupby(d.a[ok].astype(int))}


# ---------- topics: each returns {code: [(sheet, head, rows)]} and its notes ----------
def t_card():
    cols, rows, nat = CBS[24]
    key = lambda c: (c[1], re.sub(r'\W', '', c[2]), re.sub(r'\W', '', c[3] or ''))
    old = {}
    for y in (23, 22):
        cnt = collections.Counter(key(c) for c in CBS[y][0]); old[y] = {key(c): c[0] for c in CBS[y][0] if cnt[key(c)] == 1 and not c[4]}
    uniq = collections.Counter(key(c) for c in cols)
    def v(r, c):
        x = r[c] if r is not None and c < len(r) else None
        if isinstance(x, (int, float)): return num(round(x, 2))
        t = str(x).strip() if x is not None else ''
        return {'': None, '..': 'לא פורסם', '-': 'אין'}.get(t, num(t) if num(t) is not None else t)
    out = {}
    for code, r in rows.items():
        o = []
        for c in cols:
            x = v(r, c[0])
            if x is None: continue
            prev = [v(CBS[y][1].get(code), old[y][key(c)]) if not c[4] and uniq[key(c)] == 1 and key(c) in old[y] else None for y in (23, 22)]
            o.append([c[1], c[2], c[3], c[4] or '2024', x, v(nat, c[0])] + prev)
        out[code] = [('כרטיס הרשות', ['נושא', 'מדד', 'פירוט', 'תקופה', 'הערך ברשות', 'כלל ארצי', 'ברשות ב-2023', 'ברשות ב-2022'], o)]
    return out, ['כרטיס הרשות: {n}. אוכלוסייה, הגירה, רווחה, שכר, השכלה, בנייה ועוד.',
        'מקור: הלשכה המרכזית לסטטיסטיקה, ״הרשויות המקומיות בישראל 2024״, לוח נתונים פיזיים ונתוני אוכלוסייה: ' + CBS_PAGE,
        'שינינו את הסידור: בקובץ המקורי כל רשות היא שורה, וכאן כל מדד הוא שורה. העמודות של 2023 ו-2022 נלקחו מהקבצים של אותן שנים, רק כששם המדד זהה.',
        'בעמודה ״כלל ארצי״ יש לפעמים סכום ולפעמים ממוצע או שיעור, לפי המדד. ״לא פורסם״: הלמ"ס לא פרסמה. ״אין״: אין מקרים. מספר בסוגריים מבוסס על מעט מקרים.']


def load_fin(y):
    k = f'fin{y % 100}'; c = os.path.join(RAWDIR, k + '.pkl')
    f = pd.read_pickle(c) if os.path.exists(c) else (rd(k) if y == 2025 else pd.read_excel(os.path.join(RAWDIR, k + '.xlsx'), dtype=str))
    f = f.rename(columns={'גליון': 'sh', 'גיליון': 'sh', 'שורה': 'row', 'עמודה': 'col', 'ערך': 'v'}); f = f[f.sh.isin(['דוח לתושב', 'טופס 2']) & ~f.col.str.contains('קודמת')]
    return pd.DataFrame({'y': y, 'a': f['שם_רשות'].map(M.name), 'sh': f.sh, 'row': f.row.map(txt), 'col': f.col, 'v': f.v.map(num)})


def t_budget():
    Y = (2025, 2024, 2023); out = {}
    for code, g in grouped(pd.concat([load_fin(y) for y in Y])).items():
        r = g[g.sh == 'דוח לתושב']; val = {(y, a, b): v for y, a, b, v in zip(r.y, r.row, r.col, r.v)}; main, ind = [], []
        for n in dict.fromkeys(r.row):
            b = [val.get((y, n, k)) for y in Y for k in ('תקציב שנה נוכחית', 'ביצוע שנה נוכחית')]
            if any(b): main.append([n] + [num(b_) for b_ in b])
            c = [val.get((y, n, 'שנה נוכחית')) for y in Y]
            if any(c): ind.append([n] + [num(c_) for c_ in c])
        t = g[g.sh == 'טופס 2']; dom, tot = {}, {}
        for y, a, b, v in zip(t.y, t.row, t.col, t.v):
            m = re.fullmatch('פעולות רגילות - סהכ (תקבולים|תשלומים)', a or '')
            if m and isinstance(b, str) and num(v): tot[(y, 'הכנסות' if m[1] == 'תקבולים' else 'הוצאות', b.split(' - ')[1])] = num(v)
            if not isinstance(b, str) or not a or a.startswith(('סהכ', 'פעולות', 'עודף', 'הכנסות במקום', 'מיסים אחרים')): continue
            # 'מיסים אחרים' and 'הכנסות במקום ארנונה' are already inside 'מיסים'
            side, what = b.split(' - ')[:2]; dom.setdefault((y, 'הכנסות' if side == 'תקבולים' else 'הוצאות', a), {})[what] = num(v)
        for (y, s, w), v in tot.items():        # the 2023 file lost its 'events' lines: keep the sum equal to the report's own total
            gap = v - sum(d.get(w) or 0 for (y2, s2, _), d in dom.items() if (y2, s2) == (y, s))
            if abs(gap) > 5: dom.setdefault((y, s, 'לא מפורט במקור'), {})[w] = gap
        D = [[y, s, a, d.get('תקציב'), d.get('ביצוע')] for (y, s, a), d in dom.items() if any(d.values())]
        D.sort(key=lambda x: (-x[0], x[1] != 'הכנסות', -(x[4] or 0)))
        out[code] = [('לפי תחום', ['שנה', 'הכנסות או הוצאות', 'תחום', 'תקציב (אלפי ש"ח)', 'ביצוע (אלפי ש"ח)'], D),
                     ('סיכום', ['סעיף'] + [f'{k} {y}' for y in Y for k in ('תקציב', 'ביצוע')], main), ('מדדים', ['מדד'] + [str(y) for y in Y], ind)]
    return out, ['התקציב והביצוע של {n}, 2023 עד 2025, מתוך הדוח הכספי המבוקר.',
        'מקור: משרד הפנים, ״דוחות מבוקרים של הרשויות המקומיות לפי שנים״, data.gov.il: ' + DG + 'interior_affairs/local-authorities',
        'הסכומים באלפי ש"ח: 1,000 בקובץ הם מיליון ש"ח. בגיליון ״מדדים״ יש גם אחוזים (0.5 הוא 50%) ומספרי משרות.',
        'הגיליון ״לפי תחום״ הוא התקציב הרגיל, בלי פעולות חירום ובלי שורות סיכום, ולכן אפשר לחבר אותו. בגיליון ״סיכום״ יש שורות סיכום (״סהכ״), ולכן לא מחברים את כל השורות.',
        'השורה ״לא מפורט במקור״ (ב-2023): סכום שמופיע בסיכום של משרד הפנים, אבל לא ברשימת התחומים.',
        'אם חסרה שנה, הרשות לא מופיעה בקובץ של אותה שנה או שדיווחה אפס.']


def t_lines():
    """The authority's own budget book, line by line, as Open Budget read it (dcity.pkl). A phase whose income and spending differ by more than 5% was read badly and is left out."""
    x = pd.read_pickle(os.path.join(RAWDIR, 'dcity.pkl')); x['a'] = x['auth'].map(M.name); out = {}
    x['inc'] = x['card-code'].astype(str).str[1].astype(int) <= 5
    for code, g in grouped(x).items():
        rows = {}
        for (y, ph), q in g.groupby(['fy', 'phase']):
            i, e = -q[q.inc].value.sum(), q[~q.inc].value.sum()
            if not e or abs(i / e - 1) > .05: continue
            for c, n, v, inc in zip(q['card-code'], q['card-name'], q['value'], q['inc']):
                if v: r = rows.setdefault((-int(y), int(c)), [int(y), 'הכנסות' if inc else 'הוצאות', str(c)[1:], txt(n), {}]); r[4][ph] = num(-v if inc else v)
        o = [r[:4] + [r[4].get(k) for k in ('מקורי', 'מאושר', 'ביצוע')] for _, r in sorted(rows.items())]
        if o: out[code] = [('סעיפים', ['שנה', 'הכנסות או הוצאות', 'קוד סעיף', 'שם הסעיף', 'תקציב מקורי (ש"ח)', 'תקציב מאושר או מעודכן (ש"ח)', 'ביצוע (ש"ח)'], o)]
    return out, ['ספר התקציב של {n}, סעיף אחר סעיף, בשקלים.', 'מקור: קובצי התקציב שהרשות פרסמה, כפי שקרא אותם ״מפתח התקציב״ של הסדנא לידע ציבורי: https://next.obudget.org',
        'השנים והעמודות תלויות במה שהרשות פרסמה. תא ריק אומר שאין נתון.', 'שנה שבה ההכנסות וההוצאות לא התאימו זו לזו הוסרה, כי כנראה לא נקראה נכון מהקובץ המקורי. לפני שימוש רשמי בודקים מול הרשות.']


def t_grants():
    p = pd.read_excel(os.path.join(RAWDIR, 'pay.xlsx')); p.columns = [' '.join(str(c).split()) for c in p.columns]; p['a'] = p['מגיש הבקשה'].map(M.name); out = {}
    for code, g in grouped(p).items():
        o = []
        for x in g.to_dict('records'):
            d = day(x['ת. פירעון']); d = d if d and d.year < 2028 else None
            o.append([d, num(x['שנת WBS']), txt(x['תאור התקנה']), txt(x['תיאור בקשה']), txt(x['שם מחלקה']), num(x['נרשם לתש']), num(x['שולם בפועל'])])
        o.sort(key=lambda x: x[0] or datetime.datetime(1990, 1, 1), reverse=True)
        out[code] = [('תשלומים', ['תאריך', 'שנה', 'תקנה תקציבית', 'תיאור הבקשה', 'היחידה במשרד הפנים', 'נרשם לתשלום (ש"ח)', 'שולם בפועל (ש"ח)'], o)]
    return out, ['מענקים ותשלומים ממשרד הפנים אל {n}, 2022 עד 2026.', 'מקור: משרד הפנים, ״תשלומי משרד הפנים שהועברו״, data.gov.il: ' + DG + 'interior_affairs/payment',
        'התאריך הוא תאריך הפירעון, ו״שנה״ היא השנה שהבקשה שייכת אליה. ברשומות חדשות ״שולם בפועל״ עדיין 0.',
        'זה לא כל הכסף מהמדינה: משרד החינוך, משרד הרווחה ואחרים משלמים בנפרד. שמות עובדים הוסרו.']


def t_people():
    a = rd('age'); a['a'] = a['סמל_ישוב'].map(M.code); ages = [c for c in a.columns if c.startswith('גיל_')]
    hd = ['יישוב', 'סמל יישוב', 'סה"כ'] + [c.replace('גיל_', 'גיל ').replace('_פלוס', '+').replace('_', '-') for c in ages]
    R1 = {c: [[txt(x['שם_ישוב']), num(x['סמל_ישוב']), num(x['סהכ'])] + [num(x[k]) for k in ages] for x in g.to_dict('records')] for c, g in grouped(a).items()}
    c = rd('census'); c['a'] = c.LocalityCode.map(M.code)
    cols = [('תושבים', 'pop_approx'), ('משקי בית', 'hh_total_approx'), ('נפשות במשק בית', 'size_avg'), ('גיל חציוני', 'age_median'), ('% בני 0-19', 'age0_19_pcnt'), ('% בני 20-64', 'age20_64_pcnt'), ('% בני 65+', 'age65_pcnt'),
            ('% עם תואר אקדמי', 'AcadmCert_pcnt'), ('% משקי בית בדירה בבעלות', 'own_pcnt'), ('% משקי בית בשכירות', 'rent_pcnt'), ('% משקי בית בלי רכב', 'Vehicle0_pcnt'), ('% משקי בית עם 2 כלי רכב ויותר', 'Vehicle2up_pcnt')]
    R2 = {}
    for code, g in grouped(c).items():
        o = []
        for _, h in g.groupby('LocalityCode'):
            area = h[h.StatArea != '']
            for x in (area if len(area) else h).to_dict('records'): o.append([txt(x['LocNameHeb']), txt(x['StatAreaCmb']) or 'כל היישוב'] + [num(x[k]) for _, k in cols])
        R2[code] = sorted(o, key=lambda x: (x[0], len(x[1]), x[1]))
    return {k: [('גיל לפי יישוב', hd, R1.get(k, [])), ('מפקד 2022 לפי אזור', ['יישוב', 'אזור סטטיסטי'] + [h for h, _ in cols], R2.get(k, []))] for k in set(R1) | set(R2)}, [
        'תושבי {n}: קבוצות גיל לפי יישוב, ונתוני מפקד 2022 לפי אזורים סטטיסטיים.',
        'מקור הגיליון ״גיל לפי יישוב״: רשות האוכלוסין, מרשם האוכלוסין, data.gov.il: ' + DG + 'population_authority/residents_in_israel_by_communities_and_age_groups',
        'מקור הגיליון ״מפקד 2022״: הלשכה המרכזית לסטטיסטיקה, data.gov.il: ' + DG + 'lamas/2022',
        'שני הגיליונות לא אמורים להיות זהים: מרשם האוכלוסין כולל גם מי שרשום ביישוב וגר בחו"ל. המספרים במפקד מעוגלים.',
        'אזור סטטיסטי הוא חלק קטן מהיישוב. ״322+323״ פירושו שני אזורים שפורסמו יחד. לא מחברים אחוזים בין אזורים.']


def t_edu():
    e = rd('edu'); e = e[e.TEUR_STATUS.map(txt) == 'פעיל'].copy(); e['a'] = e.SHEM_RASHUT.map(M.name)
    keys = ['SHEM_MOSAD', 'ISV_SHEM_ISHUV', 'TEUR_TAT_SUG_MISGERET', 'TEUR_SHLAV_HINUH', 'TEUR_PIKOH1', 'TEUR_MIGZAR', 'TEUR_MAMAD', 'TEUR_SUG_CHINUCH', 'TEUR_HERKEV_UCHLOSIYA']
    head = ['סמל מוסד', 'שם מוסד', 'יישוב', 'סוג מסגרת', 'שלב חינוך', 'פיקוח', 'מגזר', 'מעמד', 'סוג חינוך', 'הרכב']
    return {c: [('מוסדות חינוך', head, sorted(([num(x['SEMEL_MOSAD'])] + [txt(x[k]) for k in keys] for x in g.to_dict('records')), key=lambda x: (x[3] or '', x[1] or '')))] for c, g in grouped(e).items()}, [
        'מוסדות חינוך פעילים ב{n}: גנים, מעונות ובתי ספר.', 'מקור: משרד החינוך, ״מוסדות חינוך״, data.gov.il: ' + DG + 'ministry_of_education/mosdot_edu',
        'אין בקובץ מספר תלמידים ואין כתובות. אפשר לספור מוסדות, אבל לא לחשב צפיפות.']


def t_daycare():
    d = rd('daycare'); d['a'] = [M.code(c) or M.place(txt(n)) for c, n in zip(d['קוד עיר'], d['שם עיר'])]; out = {}
    for c, g in grouped(d).items():
        o = []
        for x in g.to_dict('records'):
            k = txt(x['תיאור סוג מעון']); home = 'משפחתון' in (k or '') or 'משפחתון' in x['שם מעון']
            o.append([k, 'משפחתון (השם הוסר)' if home else txt(x['שם מעון']), txt(x['שם עיר']), None if home else txt(x['שם רחוב']), txt(x['שם ארגון']), day(x['תאריך פתיחה']),
                      num(x['תפוסת תינוקות']), num(x['תפוסת פעוטות']), num(x['תפוסת בוגרים'])])
        out[c] = [('מעונות יום', ['סוג', 'שם המעון', 'יישוב', 'רחוב', 'ארגון מפעיל', 'תאריך פתיחה', 'תפוסה: תינוקות', 'תפוסה: פעוטות', 'תפוסה: בוגרים'], sorted(o, key=lambda x: (x[0] or '', x[2] or '', x[1] or '')))]
    return out, ['מעונות יום ומשפחתונים מפוקחים ב{n}, שנת הלימודים תשפ"ה.', 'מקור: ״מאגר מעונות יום״, data.gov.il: ' + DG + 'labor/daycare-centers',
        'שמות ורחובות של משפחתונים, שמות מנהלים וטלפונים הוסרו, כי אלה בתים פרטיים. המאגר עודכן לאחרונה באוגוסט 2025.']


def t_welfare():
    w = rd('welfare'); w = w[~w.Type_Descr.str.contains('אלימות|קורת גג')].copy(); w['a'] = w.Authoritys.map(M.name); out = {}
    for c, g in grouped(w).items():
        o = [[txt(x['Type_Descr']), txt(x['Name']), txt(x['Head_Department']), None if 'לא משויך' in x['Second_Classific'] else txt(x['Second_Classific']), txt(x['Owner_Code_Descr']), txt(x['City_Name']),
              num(x['Actual_Capacity']), num(x['From_Age']), num(x['To_Age']), day(x['STARTD'])] for x in g.to_dict('records')]
        out[c] = [('מסגרות רווחה', ['סוג מסגרת', 'שם המסגרת', 'מינהל במשרד', 'סיווג', 'בעלות', 'יישוב', 'תפוסה בפועל', 'מגיל', 'עד גיל', 'תאריך התחלה'], sorted(o, key=lambda x: (x[0] or '', x[1] or '')))]
    return out, ['מסגרות רווחה פעילות ב{n}.', 'מקור: משרד הרווחה והביטחון החברתי, ״מסגרות הרווחה שבפיקוח״, data.gov.il: ' + DG + 'ministry_of_social_affairs/welfare-frames',
        'הסרנו כתובות, טלפונים ושמות מנהלים, ואת המרכזים למניעת אלימות. אין בקובץ מידע על מטופלים.']


QUARTER = {'Q1': 'ינואר-מרץ', 'Q2': 'אפריל-יוני', 'Q3': 'יולי-ספטמבר', 'Q4': 'אוקטובר-דצמבר'}


def t_crime():
    d = pd.concat([rd(f'crime{y}')[['Year', 'Quarter', 'YeshuvKod', 'municipalName', 'StatisticArea', 'StatisticGroup', 'StatisticType']] for y in (26, 25, 24, 23, 22)], ignore_index=True)
    a = {v: M.code(v) for v in d.YeshuvKod.unique()}; b = {v: M.name(v) if v.startswith('מועצה אזורית') else None for v in d.municipalName.unique()}
    d['a'] = d.YeshuvKod.map(a).fillna(d.municipalName.map(b)); out = {}
    for c, g in grouped(d).items():
        n = g.groupby(['Year', 'Quarter', 'StatisticGroup', 'StatisticType']).size().reset_index(name='n').sort_values(['Year', 'Quarter', 'StatisticGroup', 'n'], ascending=[False, True, True, False])
        o = [[num(y), QUARTER.get(q, q), txt(s), txt(t), int(k)] for y, q, s, t, k in n.itertuples(index=False)]
        s = g[(g.StatisticArea.str.strip() != '') & ~g.StatisticGroup.str.contains('מין|המוסר')]
        m = s.groupby(['Year', 'YeshuvKod', 'StatisticArea', 'StatisticGroup']).size().reset_index(name='n').sort_values(['Year', 'YeshuvKod', 'StatisticArea', 'n'], ascending=[False, True, True, False])
        z = [[num(y), M.locname.get(num(l)), txt(ar), txt(gr), int(k)] for y, l, ar, gr, k in m.itertuples(index=False)]
        out[c] = [('עבירות', ['שנה', 'רבעון', 'קבוצת עבירה', 'סוג עבירה', 'מספר עבירות'], o), ('לפי אזור', ['שנה', 'יישוב', 'אזור סטטיסטי', 'קבוצת עבירה', 'מספר עבירות'], z)]
    return out, ['עבירות שנרשמו במשטרה ב{n}, 2022 עד 2026, בספירה לפי סוג, רבעון ואזור.', 'מקור: משטרת ישראל, ״נתוני פשיעה״, data.gov.il: ' + DG + 'israel-police/crime_records_data',
        'המקור הוא רשימה של עבירות בתיקי חקירה. כאן יש רק ספירות. שנת 2026 חלקית: לא משווים אותה לשנה מלאה.',
        'בגיליון ״לפי אזור״ אין עבירות מין ועבירות כלפי המוסר, כדי לא לחשוף מקרים במקום קטן.',
        'זה מספר העבירות בתיקים שנפתחו, ולא מספר העבירות שקרו. אם המספר עולה, ייתכן שיותר אנשים התלוננו או שהאכיפה גברה.']


def t_accidents():
    P = []
    for y in range(2024, 2019, -1):
        d = rd(f'puf_data-{y}'); k = rd(f'puf_Dictionary-{y}'); T = {}
        for t, a, b in zip(k.MS_TAVLA, k.KOD, k.TEUR): T.setdefault(t.strip(), {})[a.strip()] = txt(b)
        f = lambda col, t: [T[t].get(v.strip()) for v in d[col]]
        P += [dict(zip(('a', 'y', 'mn', 'row'), (M.code(l), y, num(mn), [y, m, wd, f'{h[:2]}:00-{h[:2]}:59' if h else None, *rest, M.locname.get(num(l))])))
              for l, mn, m, wd, h, *rest in zip(d.SEMEL_YISHUV, d.HODESH_TEUNA, f('HODESH_TEUNA', '60'), f('YOM_BASHAVUA', '39'), f('SHAA', '93'), f('YOM_LAYLA', '38'), f('HUMRAT_TEUNA', '4'), f('SUG_TEUNA', '5'),
                                               f('SUG_DEREH', '2'), f('MEHIRUT_MUTERET', '12'), f('MEZEG_AVIR', '18'), f('PNE_KVISH', '19'))]
    head = ['שנה', 'חודש', 'יום בשבוע', 'שעה', 'יום או לילה', 'חומרה', 'סוג תאונה', 'סוג דרך', 'מהירות מותרת', 'מזג אוויר', 'פני הכביש', 'יישוב']
    return {c: [('תאונות', head, list(g.sort_values(['y', 'mn'], ascending=[False, True]).row))] for c, g in grouped(pd.DataFrame(P)).items()}, [
        'תאונות דרכים עם נפגעים ב{n}, 2020 עד 2024. כל שורה היא תאונה אחת.', 'מקור: הלשכה המרכזית לסטטיסטיקה, ״תאונות דרכים עם נפגעים, קובץ PUF״, data.gov.il: ' + DG + 'lamas/2023-puf',
        'הקודים תורגמו למילים לפי המילון של הלמ"ס. הקובץ כולל רק תאונות בתוך יישובים. תאונות בכבישים בין-עירוניים לא משויכות לרשות במקור, ולכן אינן כאן.',
        'אלה תאונות שהמשטרה חקרה. תאונות קלות רבות לא מגיעות לרשימה.']


def t_bus():
    b = rd('bus', '|'); b['a'] = b.CityCode.map(M.code)
    return {c: [('תחנות', ['מספר תחנה', 'יישוב', 'סוג תחנה', 'מפעיל', 'קו רוחב', 'קו אורך'], [[num(x['StationId']), txt(x['CityName']), txt(x['StationTypeName']), txt(x['StationOperatorTypeName']), num(x['Lat']), num(x['Long'])] for x in g.to_dict('records')])] for c, g in grouped(b).items()}, [
        'תחנות תחבורה ציבורית ב{n}.', 'מקור: משרד התחבורה, ״תחנות תחבורה ציבורית״, data.gov.il: ' + DG + 'ministry_of_transport/bus_stops', 'קו רוחב וקו אורך הם המיקום. אפשר להעלות את הקובץ ל-Google My Maps ולקבל מפה. אין בקובץ קווים ואין לוחות זמנים.']


def t_sport():
    d = rd('sport'); d['a'] = d['רשות מקומית'].map(M.name)
    k = ['סוג מתקן', 'שם המתקן', 'ישוב', 'שכונה-רובע', 'רחוב', 'גוף מפעיל המתקן', 'פנוי לפעילות', 'גידור קיים', 'תאורה קיימת', 'נגישות לנכים', 'חניה לרכבים', 'מצב המתקן', 'משרת בית ספר']
    head = ['סוג מתקן', 'שם המתקן', 'יישוב', 'שכונה', 'רחוב', 'מפעיל', 'פנוי לפעילות', 'גידור', 'תאורה', 'נגישות', 'חניה', 'מצב המתקן', 'משרת בית ספר', 'שנת הקמה', 'מושבים']
    return {c: [('מתקני ספורט', head, sorted(([txt(x[i]) for i in k] + [num(x['שנת הקמה']), num(x['מספר מושבים'])] for x in g.to_dict('records')), key=lambda x: (x[0] or '', x[1] or '')))] for c, g in grouped(d).items()}, [
        'מתקני ספורט ב{n}: אולמות, מגרשים ובריכות.', 'מקור: משרד התרבות והספורט, ״מתקני ספורט בישראל״, data.gov.il: ' + DG + 'culture_and_sports/408', 'המאגר עודכן לאחרונה ב-2021, ולכן ייתכן שמצב המתקנים השתנה. טלפונים ומיילים הוסרו.']


def t_renewal():
    r = rd('renew', ';'); r['a'] = r.SemelYeshuv.map(M.code)
    head = ['מספר מתחם', 'שם המתחם', 'יישוב', 'יחידות דיור קיימות', 'תוספת יחידות', 'יחידות מתוכננות', 'תאריך הכרזה', 'מספר תוכנית', 'מסלול', 'שנת תוקף', 'בביצוע', 'מצב התוכנית', 'קישור לתוכנית']
    return {c: [('התחדשות עירונית', head, [[num(x['MisparMitham']), txt(x['ShemMitcham']), txt(x['Yeshuv']), num(x['YachadKayam']), num(x['YachadTosafti']), num(x['YachadMutza']), day(x['TaarichHachraza']), txt(x['MisparTochnit']), txt(x['Maslul']),
        num(x['ShnatMatanTokef']), txt(x['Bebitzua']), txt(x['Status']), txt(x['KishurLatar'])] for x in g.to_dict('records')])] for c, g in grouped(r).items()}, [
        'מתחמי התחדשות עירונית ב{n}.', 'מקור: משרד הבינוי והשיכון, ״התחדשות עירונית״, data.gov.il: ' + DG + 'ministry_of_housing/urban_renewal', 'בקובץ מתחמים, ולא כל תוכנית לבניין אחד. תא ריק: המשרד לא פרסם.']


def t_antenna():
    d = rd('antenna'); d['a'] = [M.name(r) or M.place(c) for r, c in zip(d['רשות מקומית'], d['עיר'])]; lim = next(c for c in d.columns if c.startswith('תוצאה מירבית'))
    head = ['חברה', 'סוג אתר', 'יישוב', 'כתובת', 'מספר אתר', 'היתר הפעלה', 'בדיקה אחרונה', 'היתר קרינה', 'קרינה: % מסף הבריאות', 'טכנולוגיה']
    return {c: [('אנטנות', head, [[txt(x['חברה']), txt(x['סוג אתר']), txt(x['עיר']), txt(x['כתובת האתר']), num(x["מס' אתר"]), day(x['תאריך היתר הפעלה']), day(x['בדיקה תקופתית אחרונה']), txt(x['היתר קרינה']), num(x[lim]), txt(x['טכנולוגיית שידור'])]
        for x in g.to_dict('records')])] for c, g in grouped(d).items()}, [
        'אנטנות סלולריות פעילות ב{n}.', 'מקור: המשרד להגנת הסביבה, ״אנטנות סלולריות פעילות״, data.gov.il: ' + DG + 'ministry_of_the_environment/antennaactive', 'העמודה ״% מסף הבריאות״: התוצאה הגבוהה ביותר שדווחה ליד האנטנה, ביחס לסף הבריאות. 1 פירושו אחוז אחד מהסף.']


# id, group, title, builder
TOPICS = [('budget', 'כסף', 'תקציב וביצוע', t_budget), ('lines', 'כסף', 'תקציב מפורט לפי סעיפים', t_lines), ('grants', 'כסף', 'מענקים ממשרד הפנים', t_grants), ('card', 'תושבים', 'כרטיס הרשות', t_card), ('people', 'תושבים', 'תושבים לפי גיל ואזור', t_people),
          ('education', 'חינוך ורווחה', 'מוסדות חינוך', t_edu), ('daycare', 'חינוך ורווחה', 'מעונות יום', t_daycare), ('welfare', 'חינוך ורווחה', 'מסגרות רווחה', t_welfare),
          ('accidents', 'בטיחות', 'תאונות דרכים', t_accidents), ('crime', 'בטיחות', 'עבירות ופשיעה', t_crime),
          ('bus', 'עיר ותכנון', 'תחנות אוטובוס', t_bus), ('sport', 'עיר ותכנון', 'מתקני ספורט', t_sport), ('renewal', 'עיר ותכנון', 'התחדשות עירונית', t_renewal), ('antennas', 'עיר ותכנון', 'אנטנות סלולריות', t_antenna)]

if __name__ == '__main__':
    RAWDIR = sys.argv[1]; only = {int(x) for x in sys.argv[2:]}
    CBS = {y: load_cbs(y) for y in (24, 23, 22)}
    A = authorities(); M = Match(A); R = {c: {} for c in A}
    for tid, _, title, fn in TOPICS:
        if os.environ.get('TOPIC', tid) != tid: continue
        print(tid, flush=True); data, notes = fn(); miss = [A[c]['n'] for c in A if c not in data]; print(f'   authorities {len(data)}; none for {len(miss)}:', ', '.join(miss[:14]))
        for c, sheets in data.items():
            if c not in A or (only and c not in only): continue
            n = write(c, tid, sheets, [l.replace('{n}', A[c]['n']) for l in notes])
            if n: R[c][tid] = n
    if not only and 'TOPIC' not in os.environ:
        json.dump({'topics': [t[:3] for t in TOPICS], 'a': [dict(a, f=R[c]) for c, a in A.items()]}, open(os.path.join(RAWDIR, 'built.json'), 'w', encoding='utf8'), ensure_ascii=False)
    print('files', sum(len(v) for v in R.values()), 'MB', round(sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(OUT) for f in fs) / 1e6, 1))
