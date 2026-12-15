/* Files of "העמקה בבינה מלאכותית". Built by tools/advanced_files.py (files/); the ten city files are shared with /data/practice-files/.
   {id, t, rows, kind, f: file name, name: download name, d, src:[label,url], use:[prompt ids to try first]}. GROUP: what a prompt page offers when no file names that prompt. */
window.ADV_FILES = {
open: [
 { id:'budget', t:'תקציב עיריית רמת גן, 2020 עד 2022', rows:1194, kind:'Excel', f:'ramat-gan-budget.xlsx', name:'תקציב עיריית רמת גן 2020-2022.xlsx',
   d:'סעיפי הכנסות והוצאות לפי פרקים. הקובץ חלקי, וחסרים בו פרקים כמו רווחה.', src:['מפתח התקציב','https://next.obudget.org/i/org/municipality/500286000'], use:['dashboard-2','analyze-3','sheetdash-1'] },
 { id:'education', t:'מוסדות חינוך ברמת גן', rows:451, kind:'Excel', f:'ramat-gan-education.xlsx', name:'מוסדות חינוך ברמת גן.xlsx',
   d:'גנים, מעונות ובתי ספר: שלב, פיקוח וסוג חינוך. בלי מספר תלמידים.', src:['משרד החינוך, data.gov.il','https://data.gov.il/he/datasets/ministry_of_education/mosdot_edu'], use:['dashboard-1','analyze-8'] },
 { id:'census', t:'תושבי רמת גן לפי אזורים, מפקד 2022', rows:49, kind:'Excel', f:'ramat-gan-census-2022.xlsx', name:'תושבי רמת גן לפי אזורים - מפקד 2022.xlsx',
   d:'גיל, משקי בית, השכלה, דיור ורכב בכל אזור סטטיסטי בעיר.', src:['הלמ״ס, data.gov.il','https://data.gov.il/he/datasets/lamas/2022'], use:['analyze-1','deck-2'] },
 { id:'renewal', t:'התחדשות עירונית ברמת גן', rows:80, kind:'Excel', f:'ramat-gan-urban-renewal.xlsx', name:'התחדשות עירונית ברמת גן.xlsx',
   d:'מתחמים, יחידות דיור ומצב התוכנית. יש בו פערים מהמקור, וזה טוב לתרגול בדיקה.', src:['משרד הבינוי והשיכון, data.gov.il','https://data.gov.il/he/datasets/ministry_of_housing/urban_renewal'], use:['check-2','dashboard-1'] },
 { id:'accidents', t:'תאונות דרכים ב-184 רשויות', rows:184, kind:'Excel', f:'road-accidents-municipalities.xlsx', name:'תאונות דרכים לפי רשות.xlsx',
   d:'עיריות ומועצות מקומיות בחמש השנים האחרונות, עם מספר תושבים. מתאים להשוואה בין רשויות.', src:['משרד התחבורה והלמ״ס, data.gov.il','https://data.gov.il/he/datasets/ministry_of_transport/accidents_municipal'], use:['dashboard-3','analyze-7'] }
],
fake: [
 { id:'messages', t:'12 פניות תושבים', kind:'Word', f:'resident-messages.docx', name:'12 פניות תושבים - פיקטיבי.docx',
   d:'תלונות, שאלות ותודה אחת. בשתי פניות יש פרטים מזהים בדויים, ומחפשים אותם.', use:['check-privacy','toshav-clear','wordread-4'] },
 { id:'meeting', t:'הערות מישיבת עבודה', kind:'Word', f:'meeting-notes.docx', name:'הערות מישיבת עבודה - פיקטיבי.docx',
   d:'הערות מבולגנות על פסטיבל חורף. חלק מהדברים הוחלטו וחלק לא.', use:['summarize-meeting','build-faq','wordread-1'] },
 { id:'proc23', t:'נוהל פניות תושבים, גרסת 2023', kind:'Word', f:'procedure-2023.docx', name:'נוהל פניות תושבים 2023 - פיקטיבי.docx',
   d:'הנוהל הישן. מורידים אותו יחד עם גרסת 2026.', use:['notebook-3','wordread-2'] },
 { id:'proc26', t:'נוהל פניות תושבים, גרסת 2026', kind:'Word', f:'procedure-2026.docx', name:'נוהל פניות תושבים 2026 - פיקטיבי.docx',
   d:'הנוהל החדש. טוב להשוואה, ולהפיכת נוהל לסקיל.', use:['notebook-3','improve-skill-2','wordread-2'] },
 { id:'quotes', t:'חמש הצעות מחיר לשיפוץ גינות', rows:5, kind:'Excel', f:'price-quotes.xlsx', name:'הצעות מחיר לשיפוץ גינות - פיקטיבי.xlsx',
   d:'עם תנאי סף ומשקלות. לא כל ההצעות עומדות בתנאים.', use:['compare-quotes'] },
 { id:'summer', t:'פעילויות קיץ', rows:48, kind:'Excel', f:'summer-activities.xlsx', name:'פעילויות קיץ - פיקטיבי.xlsx',
   d:'שכונה, יום, גיל, מחיר ומקומות פנויים. מתאים לבניית דף לתושבים.', use:['dashboard-7','text-1'] }
],
city: [
 {
  "n": "01",
  "dept": "מוקד 106",
  "topic": "קריאות מוקד",
  "rows": 1825,
  "href": "../data/practice-files/files/01.xlsx",
  "name": "01 מוקד 106 - קריאות מוקד - נתונים פיקטיביים.xlsx"
 },
 {
  "n": "02",
  "dept": "אגף חינוך",
  "topic": "מוסדות חינוך",
  "rows": 58,
  "href": "../data/practice-files/files/02.xlsx",
  "name": "02 אגף חינוך - מוסדות חינוך - נתונים פיקטיביים.xlsx"
 },
 {
  "n": "03",
  "dept": "תברואה",
  "topic": "פינוי פסולת",
  "rows": 267,
  "href": "../data/practice-files/files/03.xlsx",
  "name": "03 תברואה - פינוי פסולת - נתונים פיקטיביים.xlsx"
 },
 {
  "n": "04",
  "dept": "אגף רווחה",
  "topic": "תיקי טיפול",
  "rows": 963,
  "href": "../data/practice-files/files/04.xlsx",
  "name": "04 אגף רווחה - תיקי טיפול - נתונים פיקטיביים.xlsx"
 },
 {
  "n": "05",
  "dept": "אגף הנדסה",
  "topic": "בקשות להיתר",
  "rows": 628,
  "href": "../data/practice-files/files/05.xlsx",
  "name": "05 אגף הנדסה - בקשות להיתר - נתונים פיקטיביים.xlsx"
 },
 {
  "n": "06",
  "dept": "גזברות",
  "topic": "ארנונה 2026",
  "rows": 2231,
  "href": "../data/practice-files/files/06.xlsx",
  "name": "06 גזברות - ארנונה 2026 - נתונים פיקטיביים.xlsx"
 },
 {
  "n": "07",
  "dept": "תרבות וספורט",
  "topic": "אירועים",
  "rows": 324,
  "href": "../data/practice-files/files/07.xlsx",
  "name": "07 תרבות וספורט - אירועים - נתונים פיקטיביים.xlsx"
 },
 {
  "n": "08",
  "dept": "פיקוח עירוני",
  "topic": "דוחות",
  "rows": 1420,
  "href": "../data/practice-files/files/08.xlsx",
  "name": "08 פיקוח עירוני - דוחות - נתונים פיקטיביים.xlsx"
 },
 {
  "n": "09",
  "dept": "משאבי אנוש",
  "topic": "עובדי העירייה",
  "rows": 426,
  "href": "../data/practice-files/files/09.xlsx",
  "name": "09 משאבי אנוש - עובדי העירייה - נתונים פיקטיביים.xlsx"
 },
 {
  "n": "10",
  "dept": "גינון",
  "topic": "גנים ציבוריים",
  "rows": 535,
  "href": "../data/practice-files/files/10.xlsx",
  "name": "10 גינון - גנים ציבוריים - נתונים פיקטיביים.xlsx"
 }
],
cityZip: { href:'../data/practice-files/files/all.zip', name:'קבצים לתרגול - נתונים פיקטיביים.zip' },
group: { dashboard:['budget','education','summer'], deck:['budget','census','education'], text:['summer','proc26','messages'], fix:['summer','budget'],
  formulas:['budget','renewal'], check:['renewal','budget','accidents'], analyze:['budget','accidents','census'], sheetdash:['budget','summer','accidents'], notebook:['proc23','proc26'],
  slides:['budget','census','education'], slidecraft:['proc26','budget'], pptcopilot:['proc26','meeting'], pptfree:['budget','census'],
  wordread:['proc26','meeting','messages'], wordcheck:['proc26','proc23'] },
skill: { 'simplify-hebrew':['proc26'], 'verify-numbers':['budget','accidents'], 'explain-budget':['budget'], 'explain-service':['proc26'], 'check-accessibility':['proc26'], 'build-faq':['proc26'] }
};
