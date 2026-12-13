"""Build the practice files of /advanced/ (advanced/files/).

Open data comes live from data.gov.il; every workbook gets a sheet that says where it came from and what was changed.
The fictional files are written here in full: an invented city, no real people.
Run: python tools/advanced_files.py   (needs openpyxl, python-docx)
"""
import json, os, random, time, urllib.parse, urllib.request
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'advanced', 'files')
TODAY = date.today().strftime('%d.%m.%Y')


def rows(res, **filters):
    out = []
    while True:
        k = {'resource_id': res, 'limit': 5000, 'offset': len(out)}
        if filters: k['filters'] = json.dumps(filters, ensure_ascii=False)
        u = 'https://data.gov.il/api/3/action/datastore_search?' + urllib.parse.urlencode(k)
        r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'datagov-external-client'}), timeout=90))['result']
        out += r['records']; time.sleep(1.5)
        if not r['records'] or len(out) >= r['total']: return out


def num(v):
    if v is None or isinstance(v, (int, float)): return v
    s = str(v).strip().replace(',', '')
    try: return int(s)
    except ValueError:
        try: return float(s)
        except ValueError: return None


def txt(v):
    s = ' '.join(str(v if v is not None else '').replace('\xa0', ' ').split())
    return None if s in ('', 'NULL') else s.replace("''", '"')


def day(v):
    try: d, m, y = str(v).strip().split('/'); return date(int(y), int(m), int(d))
    except ValueError: return None


def sheet(ws, head, data, widths=None):
    ws.sheet_view.rightToLeft = True
    ws.append(head)
    for r in data: ws.append(r)
    for i, c in enumerate(ws[1], 1):
        c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1E3F78')
        c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='right')
        longest = max([len(str(r[i - 1])) for r in data if r[i - 1] is not None] + [8])
        ws.column_dimensions[get_column_letter(i)].width = (widths or {}).get(head[i - 1], min(max(longest + 3, 12), 46))
    ws.row_dimensions[1].height = 34
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if isinstance(c.value, date): c.number_format = 'DD/MM/YYYY'
            elif isinstance(c.value, int) and c.value >= 10000: c.number_format = '#,##0'
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions


def about(wb, lines):
    ws = wb.create_sheet('על הקובץ'); ws.sheet_view.rightToLeft = True; ws.column_dimensions['A'].width = 110
    for l in lines: ws.append([l]); ws.cell(ws.max_row, 1).alignment = Alignment(wrap_text=True, vertical='top', horizontal='right')
    ws['A1'].font = Font(bold=True, size=14)


def save(name, title, head, data, lines, **k):
    wb = Workbook(); ws = wb.active; ws.title = title
    sheet(ws, head, data, **k); about(wb, lines); wb.save(os.path.join(OUT, name)); print(name, len(data), len(head))


# ---------- open data ----------
def education():
    r = rows('2055063b-93e8-4d6a-b2c5-c253d18c0cf6', SHEM_RASHUT='רמת גן')
    head = ['סמל מוסד', 'שם מוסד', 'סוג מסגרת', 'שלב חינוך', 'פיקוח', 'מעמד', 'סוג חינוך', 'הרכב']
    keys = ['SEMEL_MOSAD', 'SHEM_MOSAD', 'TEUR_TAT_SUG_MISGERET', 'TEUR_SHLAV_HINUH', 'TEUR_PIKOH1', 'TEUR_MAMAD', 'TEUR_SUG_CHINUCH', 'TEUR_HERKEV_UCHLOSIYA']
    data = sorted(([x['SEMEL_MOSAD']] + [txt(x[k]) for k in keys[1:]] for x in r if txt(x['TEUR_STATUS']) == 'פעיל'), key=lambda x: (x[2] or '', x[1] or ''))
    save('ramat-gan-education.xlsx', 'מוסדות חינוך', head, data, [
        'מוסדות חינוך פעילים ברמת גן. קובץ תרגול מנתונים פתוחים.',
        'מקור: משרד החינוך, ״מוסדות חינוך״, data.gov.il: https://data.gov.il/he/datasets/ministry_of_education/mosdot_edu',
        f'הורד מהמאגר ב-{TODAY}. נשארו רק המוסדות של רמת גן, ושמות העמודות תורגמו לעברית.',
        'שימו לב: אין בקובץ מספר תלמידים ואין כתובות. אפשר לספור מוסדות, אבל לא לחשב צפיפות.'])


def accidents():
    pop = {}
    for x in rows('38207cf8-afe2-48ed-a3b0-c8f70c796015'):
        if num(x['LocalityCode']): pop[num(x['LocalityCode'])] = num(x['Total_Population'])
    r = [x for x in rows('b17b1634-c001-4d37-96c6-a661b2ecd98c') if x['MUNITYPE'] in ('עירייה', 'מועצה מקומית')]
    head = ['רשות', 'סוג רשות', 'מחוז', 'תושבים (מפקד 2022)', 'שטח (קמ"ר)', 'תאונות', 'נפגעים', 'הרוגים', 'פצועים קשה', 'פצועים קל', 'הולכי רגל שנפגעו',
            'נפגעים בני 0-19', 'נפגעים בני 20-64', 'נפגעים בני 65+', 'רכב פרטי', 'אופנועים', 'אופניים', 'קורקינטים', 'משאיות']
    keys = ['SUMACCIDEN', 'INJTOTAL', 'DEAD', 'SEVER_INJ', 'SLIGH_INJ', 'PEDESTRINJ', 'INJ0_19', 'INJ20_64', 'INJ65_', 'PRIVATE', 'MOTORCYCLE', 'BICYCLE', 'SCOOTERS', 'TRUCK']
    data = sorted(([txt(x['MUNICIPAL']), x['MUNITYPE'], txt(x['DISTRICT']), pop.get(num(x['CITYCODE'])), round(num(x['AreaSQKM']), 1)] + [num(x[k]) for k in keys] for x in r), key=lambda x: x[0])
    assert len({x[0] for x in data}) == len(data), 'a municipality appears twice'
    ym = str(r[0]['YEARMONTH'])
    save('road-accidents-municipalities.xlsx', 'תאונות', head, data, [
        'תאונות דרכים לפי רשות, חמש השנים האחרונות. קובץ תרגול מנתונים פתוחים.',
        'מקור: משרד התחבורה, ״תאונות דרכים לפי רשות מוניציפלית״, data.gov.il: https://data.gov.il/he/datasets/ministry_of_transport/accidents_municipal',
        'מספר התושבים: הלשכה המרכזית לסטטיסטיקה, מפקד 2022: https://data.gov.il/he/datasets/lamas/2022',
        f'הנתונים מעודכנים ל-{ym[4:]}/{ym[:4]}. הורד ב-{TODAY}. נשארו עיריות ומועצות מקומיות, בלי מועצות אזוריות.',
        'שימו לב: אלה תאונות שנחקרו במשטרה, בתחום השיפוט של הרשות, כולל כבישים בין-עירוניים שעוברים בה. עמודות כלי הרכב סופרות כלי רכב מעורבים ולא תאונות.',
        'כדי להשוות בין רשויות, חשבו תאונות ל-1,000 תושבים. תא ריק בעמודת התושבים: לא נמצאה התאמה ליישוב.'])


def census():
    r = [x for x in rows('9a9e085f-3bc8-41df-b15f-be0daaf99e30', LocalityCode='8600') if x['StatArea']]
    cols = [('תושבים', 'pop_approx'), ('משקי בית', 'hh_total_approx'), ('נפשות במשק בית', 'size_avg'), ('גיל חציוני', 'age_median'), ('% בני 0-19', 'age0_19_pcnt'),
            ('% בני 20-64', 'age20_64_pcnt'), ('% בני 65+', 'age65_pcnt'), ('% עם תואר אקדמי', 'AcadmCert_pcnt'), ('% משקי בית בדירה בבעלות', 'own_pcnt'),
            ('% משקי בית בשכירות', 'rent_pcnt'), ('% משקי בית בלי רכב', 'Vehicle0_pcnt'), ('% משקי בית עם 2 כלי רכב ויותר', 'Vehicle2up_pcnt')]
    data = sorted(([txt(x['StatAreaCmb'])] + [num(x[k]) for _, k in cols] for x in r), key=lambda x: x[0])
    save('ramat-gan-census-2022.xlsx', 'מפקד 2022', ['אזור סטטיסטי'] + [h for h, _ in cols], data, [
        'תושבי רמת גן לפי אזורים סטטיסטיים, מפקד 2022. קובץ תרגול מנתונים פתוחים.',
        'מקור: הלשכה המרכזית לסטטיסטיקה, מפקד האוכלוסין והדיור 2022, data.gov.il: https://data.gov.il/he/datasets/lamas/2022',
        f'הורד ב-{TODAY}. נבחרו 12 עמודות מתוך הקובץ המלא, ושמות העמודות תורגמו לעברית.',
        'אזור סטטיסטי הוא חלק קטן מהעיר. ״322+323״ פירושו שני אזורים שפורסמו יחד. כדי לדעת איפה כל אזור, מחפשים אותו ב-GovMap או באתר הלמ"ס.',
        'המספרים מעוגלים. אל תחברו אחוזים בין אזורים: קודם מכפילים כל אחוז במספר התושבים או משקי הבית.'])


def renewal():
    head = ['מספר מתחם', 'שם המתחם', 'יחידות דיור קיימות', 'תוספת יחידות', 'יחידות מתוכננות', 'תאריך הכרזה', 'מספר תוכנית', 'מסלול', 'שנת תוקף', 'מצב התוכנית', 'קישור לתוכנית']
    data = []
    for x in rows('f65a0daf-f737-49c5-9424-d378d52104f5', SemelYeshuv=8600):
        if x['MisparMitham'] == 5009236 and num(x['YachadKayam']) is None:   # the source splits this name at its commas, so its values sit two columns late
            x = dict(x, ShemMitcham=', '.join([txt(x['ShemMitcham']), txt(x['YachadKayam']), txt(x['YachadTosafti'])]), YachadKayam=x['YachadMutza'], YachadTosafti=x['TaarichHachraza'],
                     YachadMutza=x['MisparTochnit'], TaarichHachraza=x['KishurLatar'], MisparTochnit=x['SachHeterim'], KishurLatar=x['KishurLaMapa'],
                     Maslul='מיסוי', ShnatMatanTokef='2025', Status='תכנית מאושרת לפני מימוש')
        data.append([x['MisparMitham'], txt(x['ShemMitcham']), num(x['YachadKayam']), num(x['YachadTosafti']), num(x['YachadMutza']), day(x['TaarichHachraza']), txt(x['MisparTochnit']),
                     txt(x['Maslul']), num(x['ShnatMatanTokef']), txt(x['Status']), txt(x['KishurLatar'])])
    data.sort(key=lambda x: x[1])
    save('ramat-gan-urban-renewal.xlsx', 'התחדשות עירונית', head, data, [
        'מתחמי התחדשות עירונית ברמת גן. קובץ תרגול מנתונים פתוחים.',
        'מקור: משרד הבינוי והשיכון, ״התחדשות עירונית״, data.gov.il: https://data.gov.il/he/datasets/ministry_of_housing/urban_renewal',
        f'הורד ב-{TODAY}. נשארו רק המתחמים של רמת גן. במתחם אחד (5009236) הערכים זזו בקובץ המקור, והם הוחזרו לעמודות הנכונות.',
        'שימו לב: בחלק מהמתחמים ״קיימות״ ועוד ״תוספת״ לא שווה ל״מתוכננות״. כך זה במקור, ולא תיקנו. זה תרגיל טוב לבדיקת קובץ.',
        'תא ריק: הנתון לא מופיע במאגר.'], widths={'קישור לתוכנית': 30})


# ---------- fictional ----------
FAKE = 'מסמך פיקטיבי לתרגול. עיריית דוגמה אינה רשות אמיתית, וכל הפרטים בדויים.'


def doc(name, title, blocks):
    d = Document(); st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(12)
    st.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:cs'), 'Arial')

    def par(text, kind=None):
        p = d.add_heading(level=kind) if kind in (1, 2) else d.add_paragraph(style='List Bullet' if kind == '-' else None)
        ppr = p._p.get_or_add_pPr(); ppr.append(OxmlElement('w:bidi')); p.alignment = WD_ALIGN_PARAGRAPH.LEFT   # in a bidi paragraph "left" is the start side, so it reads from the right
        run = p.add_run(text); run._r.get_or_add_rPr().append(OxmlElement('w:rtl'))
        if kind in (1, 2): run.font.name = 'Arial'; run._r.rPr.rFonts.set(qn('w:cs'), 'Arial')
    par(title, 1); par(FAKE)
    for b in blocks:
        if isinstance(b, tuple): par(b[1], b[0])
        else: par(b)
    d.save(os.path.join(OUT, name)); print(name)


def documents():
    doc('meeting-notes.docx', 'הערות מישיבת עבודה: פסטיבל החורף', [
        'עיריית דוגמה, 2.12.2026, 09:00. נכחו: מנהלת אגף תרבות, רכז אירועים, נציגת דוברות, מנהל פיקוח, קב״ט, נציגת תקציבים.',
        'פתחנו באיחור. מנהלת אגף תרבות אמרה שהפסטיבל יהיה בין 12 ל-14 בינואר, שלושה ערבים, בכיכר המרכזית. דיברו גם על גשם. אם יש גשם אולי עוברים לאולם הספורט, צריך לבדוק אם הוא פנוי.',
        'תקציב: אושרו 180,000 ש״ח. נציגת תקציבים אמרה שההצעה של חברת ההגברה לבדה היא 62,000, וזה הרבה. ביקשה עוד שתי הצעות מחיר עד סוף השבוע הבא. רכז האירועים אמר שיטפל.',
        'מנהל פיקוח שאל על חסימת רחוב הדקל. בשנה שעברה היו תלונות של בעלי עסקים. סוכם שהרחוב ייסגר רק מ-17:00, ושהעסקים יקבלו הודעה לפחות שבועיים מראש. לא נאמר מי כותב את ההודעה.',
        'דוברות: פוסט ראשון יעלה ב-20.12. נציגת הדוברות צריכה את רשימת האמנים עד 15.12. מנהלת אגף תרבות אמרה ״יהיה בסדר״.',
        'קב״ט: בלי אישור בטיחות לא פותחים. צריך להגיש בקשה 21 יום לפני. מישהו העיר שזה כבר ממש עכשיו.',
        'נגישות: דיברו על עמדת שמע ועל שירותים נגישים. כולם הסכימו שזה חשוב. לא הוחלט כלום.',
        'מישהי הציעה דוכני אוכל של עסקים מקומיים. הרעיון מצא חן, נחזור לזה בישיבה הבאה.',
        'ישיבה הבאה: 9.12, 09:00.'])
    doc('procedure-2023.docx', 'נוהל טיפול בפניות תושבים, גרסת 2023', [
        'מספר נוהל: 4.12. בתוקף מ-1.3.2023.', (2, '1. קליטת פנייה'), 'פניות מתקבלות בטלפון 106, בדואר ובקבלת קהל.', 'כל פנייה נרשמת במערכת עד סוף יום העבודה.',
        (2, '2. זמני טיפול'), ('-', 'מפגע בטיחותי: 24 שעות.'), ('-', 'ניקיון ותברואה: 3 ימי עבודה.'), ('-', 'תאורת רחוב: 7 ימי עבודה.'), ('-', 'גינון: 10 ימי עבודה.'),
        (2, '3. תשובה לתושב'), 'התושב מקבל תשובה בכתב בתוך 14 ימי עבודה.', 'הפנייה נסגרת כשהמחלקה מדווחת שהטיפול הסתיים.',
        (2, '4. פנייה חוזרת'), 'תושב שלא קיבל תשובה יכול לפנות למנהל המוקד.', (2, '5. דיווח'), 'המוקד מגיש דוח להנהלה פעם ברבעון.'])
    doc('procedure-2026.docx', 'נוהל טיפול בפניות תושבים, גרסת 2026', [
        'מספר נוהל: 4.12. בתוקף מ-1.1.2026. מחליף את גרסת 2023.', (2, '1. קליטת פנייה'), 'פניות מתקבלות בטלפון 106, בוואטסאפ, באתר העירייה ובקבלת קהל.', 'כל פנייה נרשמת במערכת בתוך שעתיים, והתושב מקבל מספר פנייה.',
        (2, '2. זמני טיפול'), ('-', 'מפגע בטיחותי: 12 שעות.'), ('-', 'ניקיון ותברואה: 2 ימי עבודה.'), ('-', 'תאורת רחוב: 7 ימי עבודה.'), ('-', 'גינון: 10 ימי עבודה. בעונת הגיזום: 15 ימי עבודה.'),
        (2, '3. תשובה לתושב'), 'התושב מקבל עדכון ראשון בתוך 2 ימי עבודה, ותשובה סופית בתוך 10 ימי עבודה.', 'הפנייה נסגרת רק אחרי שנשלח לתושב עדכון על סיום הטיפול.',
        (2, '4. פנייה חוזרת'), 'פנייה חוזרת באותו נושא בתוך 30 יום עוברת למנהל המחלקה.', (2, '5. דיווח'), 'המוקד מגיש דוח להנהלה פעם בחודש, כולל אחוז העמידה בזמני הטיפול.',
        (2, '6. פרטיות'), 'אין להעתיק לכלי בינה מלאכותית שם, טלפון, כתובת מלאה או מספר זהות של תושב.'])
    doc('resident-messages.docx', '12 פניות תושבים', [
        'שתי פניות מכילות פרטים מזהים בדויים. נסו לגלות אותן לפני שאתם מעלים את הקובץ לכלי.',
        '1. שלום, כבר שבועיים אין תאורה ברחוב הדקל ליד הגינה. הילדים חוזרים מחוג בחושך. מתי מתקנים?',
        '2. פח האשפה שלנו לא פונה מיום ראשון והריח בלתי נסבל. זו הפעם השלישית שאני כותבת!!',
        '3. רציתי להגיד תודה לפקחית שעזרה לאבא שלי למצוא את האוטו בחניון. ממש כל הכבוד.',
        '4. קיבלתי דוח חניה ברחוב הברוש, אבל השלט שם מוסתר על ידי עץ. איך מערערים?',
        '5. שמי ישראל ישראלי, ת״ז 000000000, טלפון 050-0000000. לא קיבלתי את ההנחה בארנונה שמגיעה לי.',
        '6. אני בעלת חנות במדרחוב. סגרתם את הרחוב בשבוע שעבר בלי להודיע, והפסדתי יום עבודה שלם. מי אחראי לזה?',
        '7. האם נשאר מקום בחוג קרמיקה לגיל 7 ביום שלישי? ויש הנחה לילד שני?',
        '8. יש בור גדול במדרכה מול בית הספר. אמא עם עגלה כמעט נפלה שם הבוקר.',
        '9. הנדנדה בגינה של רחוב הזית שבורה כבר חודש. שמו סרט אדום וזהו.',
        '10. אימא שלי, גרה ברחוב הזית 14 דירה 3, בת 82 וסובלת מסוכרת. היא צריכה עזרה עם קניות. למי פונים?',
        '11. למה האתר שלכם לא עובד בטלפון? ניסיתי להזמין תור שלוש פעמים ונתקע.',
        '12. העבודות ברחוב הארז מתחילות בשש וחצי בבוקר. זה בכלל חוקי?'])


def quotes():
    head = ['ספק', 'מחיר לפני מע"מ (₪)', 'ימי עבודה עד סיום', 'אחריות (חודשים)', 'ותק (שנים)', 'ביטוח בתוקף', 'ממליצים מרשויות', 'מה לא כלול', 'הערה בהצעה']
    data = [['ספק א׳', 84000, 30, 12, 9, 'כן', 3, 'פינוי פסולת', None], ['ספק ב׳', 71500, 45, 6, 2, 'כן', 1, 'צביעה, פינוי פסולת', 'המחיר תקף ל-14 יום'],
            ['ספק ג׳', 92800, 21, 24, 15, 'כן', 6, None, 'כולל ליווי של יועץ בטיחות'], ['ספק ד׳', 68900, 28, 12, 7, 'לא', 2, None, 'הביטוח בתהליך חידוש'],
            ['ספק ה׳', 99100, 25, 24, 11, 'כן', 4, 'צביעה', 'המחיר שנכתב בהצעה כולל מע"מ']]
    wb = Workbook(); ws = wb.active; ws.title = 'הצעות'; sheet(ws, head, data)
    w2 = wb.create_sheet('תנאים ומשקלות')
    sheet(w2, ['קריטריון', 'סוג', 'ערך'], [['ביטוח בתוקף', 'תנאי סף', 'חובה'], ['ותק', 'תנאי סף', 'לפחות 3 שנים'], ['מחיר', 'משקל', '50%'], ['זמן ביצוע', 'משקל', '20%'], ['אחריות', 'משקל', '20%'], ['ממליצים', 'משקל', '10%']])
    about(wb, ['הצעות מחיר לשיפוץ שלוש גינות משחק. קובץ פיקטיבי לתרגול.', FAKE, 'שימו לב: לא כל ההצעות עומדות בתנאי הסף, ובאחת מהן המחיר לא נכתב כמו בשאר.'])
    wb.save(os.path.join(OUT, 'price-quotes.xlsx')); print('price-quotes.xlsx', len(data), len(head))


def summer():
    rnd = random.Random(14)
    kinds = [('סדנת קרמיקה', 'יצירה', 'מרכז קהילתי', (6, 12), 35), ('כדורסל', 'ספורט', 'אולם הספורט', (8, 14), 20), ('שעת סיפור', 'ספרייה', 'הספרייה העירונית', (3, 6), 0), ('סרט תחת כיפת השמיים', 'תרבות', 'הפארק', (6, 99), 0),
             ('רובוטיקה', 'מדע', 'מרכז קהילתי', (9, 14), 50), ('יוגה בבוקר', 'ספורט', 'הפארק', (16, 99), 10), ('הרכבת עציצים', 'קהילה', 'הגינה הקהילתית', (5, 99), 15), ('ערב שירה', 'תרבות', 'כיכר השכונה', (60, 99), 0), ('טורניר שחמט', 'קהילה', 'הספרייה העירונית', (7, 17), 10)]
    HOURS = {'יוגה בבוקר': '07:00', 'סרט תחת כיפת השמיים': '20:30', 'ערב שירה': '19:00', 'סדנת קרמיקה': '10:30', 'רובוטיקה': '09:00'}
    days = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי']; data = []
    for i in range(48):
        n, c, pl, (a, b), p = kinds[i % len(kinds)]
        d = date(2027, 7, 4 + 7 * rnd.randrange(4) + rnd.randrange(5)); cap = rnd.choice([15, 20, 25, 40, 80])
        data.append([None, n, c, rnd.choice(['צפון', 'מרכז', 'הפארק', 'נווה דקל', 'גני אלון']), pl, d, days[(d.weekday() + 1) % 7], HOURS.get(n) or rnd.choice(['16:30', '17:30']), a, b if b < 99 else None, p, cap, min(cap, rnd.randrange(3, cap + 6)), rnd.choice(['כן', 'כן', 'כן', 'חלקית'])])
    data.sort(key=lambda r: (r[5], r[7]))
    for i, r in enumerate(data, 1): r[0] = i
    save('summer-activities.xlsx', 'פעילויות קיץ', ['מספר', 'פעילות', 'תחום', 'שכונה', 'מקום', 'תאריך', 'יום', 'שעה', 'מגיל', 'עד גיל', 'מחיר (₪)', 'מקומות', 'נרשמו', 'נגיש'], data,
         ['פעילויות קיץ, יולי 2027. קובץ פיקטיבי לתרגול.', FAKE, 'תא ריק ב״עד גיל״: אין גבול עליון.'])


if __name__ == '__main__':
    documents(); quotes(); summer(); education(); accidents(); census(); renewal()
