"""Files of the authorities themselves, for /advanced/files/: tables from city open-data portals become r/<code>/o<n>.xlsx; spreadsheets on ordinary city sites stay as links.

python tools/authority_own.py <raw folder>      reads <raw>/host.pkl [(source record, title, table)] and <raw>/inventory.json, writes <raw>/own.json for authority_index.py
Names of people (contractors, surveyors, contacts, permit holders), phones and e-mails are left out.
"""
import json, os, re, sys, datetime
import pandas as pd
import authority_files as af

raw = sys.argv[1]; B = json.load(open(os.path.join(raw, 'built.json'), encoding='utf8'))['a']; code = {a['n']: a['c'] for a in B}
I = json.load(open(os.path.join(raw, 'inventory.json'), encoding='utf8')); HOST = pd.read_pickle(os.path.join(raw, 'host.pkl')); out = []
DROP = {'OBJECTID', 'מזהה ממג', 'תאריך טעינה', 'מזהה מערכת', 'מזהה רץ', 'Shape_Length', 'Shape_Area', 'זיהוי ממג איזור', 'זיהוי ממג שטח', 'RowId', 'x', 'y', 'SHAPE.STArea()', 'SHAPE.STLength()', 'תמונה', 'קישור לתמונה', 'מידע', 'קוד סטטוס', 'category', 'כתובות למפה',
        'שם סוקר/ים', 'איש קשר', 'טלפון', 'פרטי התקשרות', 'בעלי היתר', 'שם קבלן', 'קישור קובץ', 'מזהה ייחודי', 'לינק לארכיון לתיק בניין', 'קוד CRM', 'אתר המכר דיגיתל שלי', 'קישור לאפליקציית מנויים', 'קוד  סוג ראשי', 'קוד סוג מישני', 'מספר סידורי', 'מועצה אזורית'}
KEEP = {  # (authority, title): {source column: our column}, where the source names are technical or only some columns are of use
    ('חיפה', 'גינות ציבוריות'): {'ShemObject': 'שם הגינה', 'Ktovet': 'כתובת'},
    ('חיפה', 'מבנים לשימור'): {'SiteName': 'שם המבנה', 'street': 'רחוב', 'bldg_num': 'מספר בית', 'mitcham_shimur_bldg': 'מתחם', 'shimur_value': 'ערך לשימור', 'status': 'מצב', 'shimur_plan': 'תוכנית', 'gush': 'גוש', 'helka': 'חלקה', 'seker_date': 'שנת הסקר'},
    ('חיפה', 'אתרי בנייה פעילים'): {'site_name': 'שם האתר', 'build_types': 'סוג הבנייה', 'has_cranes': 'יש עגורן (1 = כן)', 'safety_warrents': 'צווי בטיחות', 'sanctions': 'עיצומים', 'sanctions_sum': 'סכום העיצומים (ש"ח)'},
    ('חיפה', 'נסועה בקווי אוטובוס 2026'): {'RouteName': 'מספר הקו', 'AgencyName': 'מפעיל', 'ClusterName': 'אשכול', 'OriginCityName': 'ממוצא', 'DestinationCityName': 'ליעד', 'RouteType': 'סוג הקו', 'RouteLength': 'אורך המסלול (ק"מ)', 'StationsInRoute': 'תחנות במסלול',
        'AverageSpeed': 'מהירות ממוצעת', 'AverageTripDuration': 'משך נסיעה ממוצע (דקות)', 'WeekyRides': 'נסיעות בשבוע', 'WeeklyPassengers': 'נוסעים בשבוע', 'Q': 'רבעון'},
    ('חיפה', 'מיגון בעיר'): {'Migun_Name': 'שם', 'Migun_Type': 'סוג', 'Shelter_type': 'עילי או תת-קרקעי', 'Migun_FullAddress': 'כתובת', 'Neighborhood': 'שכונה', 'Migun_Area': 'שטח (מ"ר)', 'QtyPeople': 'מספר אנשים', 'Ownership': 'בעלות'},
    ('ירושלים', 'פארקים וגינות'): {c: c for c in ('שם הגן', 'כתובת', 'שכונה', 'נגיש', 'ברזיות מים', 'הצללה', 'שולחנות פיקניק ומנגלים', 'חניה')},
    ('ירושלים', 'חניונים'): {c: c for c in ('שם חניון', 'כתובת', 'עלות שעתית', 'מקומות חניה', 'מקומות חניה לנכים')},
    ('תל אביב-יפו', 'גיל התושבים לפי אזור'): {'קוד איזור': 'אזור סטטיסטי', 'קוד רובע': 'רובע', 'קוד תת רובע': 'תת-רובע', 'בני 9-0': 'גיל 0-9', 'בני 19-10': 'גיל 10-19', 'בני 29-20': 'גיל 20-29', 'בני 39-30': 'גיל 30-39', 'בני 49-40': 'גיל 40-49', 'בני 59-50': 'גיל 50-59', 'בני 69-60': 'גיל 60-69', 'בני 79-70': 'גיל 70-79', 'בני 80+': 'גיל 80+', 'סכימת נפשות': 'סה"כ תושבים'},
    ('תל אביב-יפו', 'בקשות והיתרי בנייה'): {c: c for c in ('מספר בקשה', 'תאריך פתיחת בקשה', 'תאריך היתר', 'סוג בקשה', 'מסלול רישוי', 'פעילות רישוי אחרונה בבניין', 'יחידות דיור', 'כתובות', 'תאריך התחלת בניה', 'תאריך גמר')},
    ('תל אביב-יפו', 'אתרי בנייה'): {c: c for c in ('כתובת', 'סטטוס תיק', 'שלב בניה', 'מתאריך', 'ת. אישור עבודות', 'יעוד', 'מסלול רישוי', 'מהות')},
    ('תל אביב-יפו', 'עצים'): {c: c for c in ('שם אתר', 'כתובת אתר', 'סוג מרחב', 'שם העץ', 'לטיני מדעי', 'דחיפות', 'מקור נתונים')},
    ('תל אביב-יפו', 'מבנים לשימור'): {c: c for c in ('שם מבנה', 'תיאור התראה', 'שם תב"ע', 'כתובות', 'הגבלות מחמירות')},
    ('תל אביב-יפו', 'מוסדות קהילה'): {c: c for c in ('שם', 'תיאור סוג ראשי', 'תיאור סוג מישני', 'כתובת', 'משחקיה', 'אתר אינטרנט')},
    ('תל אביב-יפו', 'בתי מלון'): {c: c for c in ('שם', 'כתובת מלאה', 'מיקום', 'סוג', 'מספר חדרים', 'רשת', 'שנת פתיחה', 'סטטוס מלון')},
}
SKIP = {('תל אביב-יפו', 'מבנים מסוכנים'), ('תל אביב-יפו', 'חניונים ציבוריים'), ('חיפה', 'שנתון סטטיסטי 2022: דמוגרפיה'), ('נתניה', 'גיל התושבים לפי שכונה')}
PRIVATE = re.compile(r'\b0\d{1,2}[- ]?\d{3}[- ]?\d{4}\b|[\w.]+@[\w.]+\.\w+')
PORTAL = {'תל אביב-יפו': 'עיריית תל אביב-יפו, נתונים פתוחים: https://opendata.tel-aviv.gov.il'}

def cell(v):
    if v is None or v is pd.NaT or (isinstance(v, float) and v != v): return None
    if isinstance(v, (pd.Timestamp, datetime.datetime)): return datetime.datetime(v.year, v.month, v.day) if v.year > 1900 else None
    if isinstance(v, (bool, int, float)) or hasattr(v, 'item'): return af.num(v.item() if hasattr(v, 'item') else v)
    s = af.txt(str(v).replace('\u200b', ''))
    if s in (None, '<Null>'): return None
    n = af.num(s) if re.fullmatch(r'-?\d{1,9}(\.\d+)?', s) and not re.match(r'0\d', s) else None
    return n if n is not None else s

k = {}
for r, t, d in HOST:
    a = r['authority']
    if (a, t) in SKIP: continue
    d = d.loc[:, ~pd.Index([str(c) for c in d.columns]).duplicated()]; m = KEEP.get((a, t))
    if m: assert all(c in d.columns for c in m), (a, t, [c for c in m if c not in d.columns]); d = d[list(m)].rename(columns=m)
    else: d = d[[c for c in d.columns if str(c) and str(c) not in DROP]].rename(columns=lambda c: str(c).replace('_', ' ').strip())
    if (a, t) == ('חיפה', 'נסועה בקווי אוטובוס 2026'): d = d.rename(columns={'ממוצא': 'עיר מוצא', 'ליעד': 'עיר יעד'})
    rows = [[cell(v) for v in x] for x in d.itertuples(index=False)]; rows = [x for x in rows if any(v is not None for v in x)]
    if (a, t) == ('חיפה', 'אתרי בנייה פעילים'): rows = [x for x in rows if 'תוספת מרפסות- ' not in str(x[0])]      # this entry carries private names
    hit = [(d.columns[j], v) for x in rows for j, v in enumerate(x) if isinstance(v, str) and PRIVATE.search(v)]
    if hit: print('  private, removed:', a, t, len(hit), hit[:2])
    rows = [[PRIVATE.sub('', v) if isinstance(v, str) else v for v in x] for x in rows]
    use = [j for j in range(len(d.columns)) if any(x[j] is not None for x in rows)]; c = code[a]; k[c] = k.get(c, 0) + 1
    lic = re.search(r'licence: ([^;]+)', r.get('note') or ''); lic = lic[1].strip() if lic and 'not stated' not in lic[1] else None
    page = PORTAL.get(a) or f'עיריית {a}, ״{r["title"].split(" - ")[0].strip()}״: ' + (r['landing'] or r['url'].split('/resource')[0])
    notes = [f'{t}, {a}.', 'מקור: ' + page]
    if r.get('updated'): notes.append('עודכן במקור: ' + '.'.join(reversed(r['updated'][:10].split('-'))))
    if lic: notes.append('רישיון: ' + lic + ('. אפשר להשתמש ולשתף, עם ציון המקור ובאותו רישיון.' if 'ODbL' in lic else ''))
    notes.append('הקובץ הוסב ל-Excel. עמודות טכניות ושמות של אנשים הוסרו.')
    n = af.write(c, f'o{k[c]}', [('נתונים', [str(d.columns[j]) for j in use], [[x[j] for j in use] for x in rows])], notes); out.append({'c': c, 't': t, 'fmt': 'Excel', 'u': f'o{k[c]}.xlsx', 'p': (r['landing'] or r['url'].split('/resource')[0]), 's': 'עיריית ' + a}); print(a, t, n, [str(d.columns[j]) for j in use][:14])

LINKS = [('באר שבע', 'מחזור פסולת 2023', 'מחזור פסולת 2023'), ('באר שבע', 'רשימת מקלטים', 'מקלטים ציבוריים וצופרים'), ('באר שבע', 'דוח איכויות המים לשנת 2026', 'איכות המים 2026'), ('גבעתיים', 'ספר הקצאות', 'הקצאות קרקע'),
         ('חדרה', 'גנים ציבוריים', 'גנים ציבוריים'), ('חדרה', 'עסקים בעלי רשיון', 'עסקים עם רישיון בתוקף'), ('חדרה', 'מתקני מיחזור ברחבי', 'מתקני מחזור'), ('חדרה', 'פינוי אשפה', 'פינוי אשפה לפי רחוב'), ('חדרה', 'פינוי גזם', 'פינוי גזם לפי רחוב'),
         ('נתיבות', 'לרשימת גינות המשחק', 'גני משחקים: אישורי בטיחות'), ('נתיבות', 'רשימת מוסדות חינוך מונגשים', 'מוסדות חינוך מונגשים'), ('נתניה', 'מקלטים ציבוריים', 'מקלטים ציבוריים'), ('ערד', 'ספר הקצאות', 'הקצאות קרקע'),
         ('נוף הגליל', 'ספר הקצאות מעודכן', 'הקצאות קרקע'), ('ראש העין', 'פרסום הסדרי', 'הסדרי נגישות במגרשים ובפארקים'), ('ראשון לציון', 'לקובץ תאריכי ביקורות', 'ביקורות שנתיות בגינות'), ('רעננה', 'שיוך רחובות', 'רחובות ובתי ספר יסודיים'),
         ("ג'לג'וליה", 'פערי מיגון', 'פערי מיגון במוסדות חינוך'), ('מועצה אזורית הערבה התיכונה', 'ירקות', 'ירקות: שטחי גידול'), ('יקנעם עילית', 'דוח שכר שווה', 'שכר שווה 2024'), ('כפר סבא', 'רשימת מרחבים מוגנים', 'מרחבים מוגנים ליד גנים ציבוריים'),
         ('כפר סבא', 'הסדרי נגישות', 'הסדרי נגישות בגינות'), ('מועצה אזורית דרום השרון', 'תמיכות שאושרו לשנים 2022', 'תמיכות שאושרו, 2022 עד 2026'), ('חולון', 'טבלת חלוקת הקצבות לאגודות הספורט 2021', 'הקצבות לאגודות ספורט 2021'), ('רמת השרון', 'רמת השרון מיקום אנטנות', 'מיקום אנטנות')]
for a, s, t in LINKS:
    c = [r for r in I if r['authority'] == a and r['title'].startswith(s) and r['personal'] == 'no' and 'ArcGIS' not in r['format']]
    if not c: print('NO LINK', a, s); continue
    r = max(c, key=lambda r: r['updated'] or ''); cc = code.get(a) or code.get(a.replace('מועצה אזורית ', ''))
    if not cc: print('NO CODE', a); continue
    out.append({'c': cc, 't': t, 'fmt': 'Excel', 'u': r['url'], 'p': r['landing'] or r['url'], 's': None})
json.dump(out, open(os.path.join(raw, 'own.json'), 'w', encoding='utf8'), ensure_ascii=False); print(len(out), 'files,', len({x['c'] for x in out}), 'authorities')
