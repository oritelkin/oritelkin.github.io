/**
 * אוריתא · צד השרת של האתר (Google Apps Script)
 * רץ בחשבון Google של אורית. מקבל את הטפסים מהאתר, שומר אותם בגיליון,
 * שולח הודעה לאורית, ומפעיל את המסע היומי (מייל בכל ערב ב-19:00 במשך 21 יום).
 *
 * הקמה חד־פעמית:
 * 1. ליצור Google Sheet חדש > הרחבות > Apps Script, ולהדביק את הקובץ הזה.
 * 2. להריץ את הפונקציה setup ולאשר את ההרשאות.
 * 3. פריסה > פריסה חדשה > Web app: Execute as "Me", Who has access "Anyone".
 * 4. להעתיק את כתובת ה-Web App לקובץ site.js באתר (SITE_CONFIG.endpoint).
 */

const CONFIG = {
  OWNER_EMAIL: 'oritelkin@gmail.com',
  OWNER_NAME: 'אורית אלקין · אוריתא',
  SITE_URL: 'https://oritelkin.github.io',   // לעדכן לכתובת הסופית של האתר
  SEND_HOUR: 19,
  TZ: 'Asia/Jerusalem',
  JOURNEY_DAYS: 21,
  SHEET_LEADS: 'פניות',
  SHEET_SUBS: 'משתתפי המסע',
  SHEET_CONTENT: 'תוכן המסע'
};

const TYPE_LABEL = { registration: 'הרשמה לסדנה', group: 'סדנה לקבוצה או לארגון', question: 'שאלה כללית' };

/* ---------- הקמה ---------- */
function setup() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  ss.setSpreadsheetTimeZone(CONFIG.TZ);
  ensureSheet_(ss, CONFIG.SHEET_LEADS, ['תאריך', 'סוג', 'שם', 'טלפון', 'מייל', 'הודעה', 'טופל']);
  ensureSheet_(ss, CONFIG.SHEET_SUBS, ['תאריך הצטרפות', 'שם', 'מייל', 'יום אחרון שנשלח', 'תאריך שליחה אחרון', 'פעיל', 'מזהה']);
  const content = ensureSheet_(ss, CONFIG.SHEET_CONTENT, ['יום', 'כותרת', 'מחשבה', 'משימה', 'שאלה']);
  if (content.getLastRow() < 2) {
    content.getRange(2, 1, JOURNEY.length, 5).setValues(JOURNEY.map((d, i) => [i + 1, d[0], d[1], d[2], d[3]]));
    content.setColumnWidths(2, 4, 320);
    content.getRange('A:E').setWrap(true).setVerticalAlignment('top');
  }
  ScriptApp.getProjectTriggers().forEach(t => { if (t.getHandlerFunction() === 'sendDaily') ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('sendDaily').timeBased().atHour(CONFIG.SEND_HOUR).everyDays(1).inTimezone(CONFIG.TZ).create();
}

function ensureSheet_(ss, name, headers) {
  let sh = ss.getSheetByName(name);
  if (!sh) sh = ss.insertSheet(name);
  if (sh.getLastRow() === 0) {
    sh.appendRow(headers);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, headers.length).setFontWeight('bold');
    sh.setRightToLeft(true);
  }
  return sh;
}

/* ---------- קבלת טפסים מהאתר ---------- */
function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website) return ok_();               // מלכודת לרובוטים
  const clean = s => String(s || '').trim().slice(0, 3000);
  const name = clean(p.name), email = clean(p.email).toLowerCase();
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    if (p.form === 'journey') {
      if (!email || p.consent !== 'yes') return ok_();
      joinJourney_(name, email);
    } else {
      const type = TYPE_LABEL[p.type] || 'פנייה';
      SpreadsheetApp.getActiveSpreadsheet().getSheetByName(CONFIG.SHEET_LEADS)
        .appendRow([new Date(), type, name, clean(p.phone), email, clean(p.message), '']);
      MailApp.sendEmail({
        to: CONFIG.OWNER_EMAIL,
        replyTo: email || CONFIG.OWNER_EMAIL,
        subject: `${type} מהאתר: ${name}`,
        htmlBody: `<div dir="rtl" style="font-family:Arial,sans-serif;font-size:15px;line-height:1.6">
          <p><b>${esc_(type)}</b></p>
          <p>שם: ${esc_(name)}<br>טלפון: ${esc_(clean(p.phone))}<br>מייל: ${esc_(email)}</p>
          <p style="white-space:pre-wrap">${esc_(clean(p.message))}</p>
          <p style="color:#888">אפשר להשיב ישירות למייל הזה. כל הפניות שמורות בגיליון "${CONFIG.SHEET_LEADS}".</p></div>`
      });
    }
  } finally {
    lock.releaseLock();
  }
  return ok_();
}

function ok_() { return ContentService.createTextOutput('ok'); }

/* ---------- המסע היומי ---------- */
function joinJourney_(name, email) {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(CONFIG.SHEET_SUBS);
  const rows = sh.getDataRange().getValues();
  for (let i = 1; i < rows.length; i++) {
    if (rows[i][2] === email && rows[i][5] === true) return;   // כבר במסע
  }
  const token = Utilities.getUuid();
  sh.appendRow([new Date(), name, email, 0, '', true, token]);
  sendMail_(email, 'ברוכים הבאים למסע היומי של אוריתא', welcomeHtml_(name, token));
  MailApp.sendEmail(CONFIG.OWNER_EMAIL, `הצטרפות חדשה למסע היומי: ${name}`, `${name} (${email}) הצטרפ/ה למסע היומי.`);
}

function sendDaily() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const subs = ss.getSheetByName(CONFIG.SHEET_SUBS);
  const content = ss.getSheetByName(CONFIG.SHEET_CONTENT).getDataRange().getValues().slice(1);
  const today = Utilities.formatDate(new Date(), CONFIG.TZ, 'yyyy-MM-dd');
  const rows = subs.getDataRange().getValues();
  for (let i = 1; i < rows.length; i++) {
    const [, name, email, lastDay, lastDate, active, token] = rows[i];
    if (active !== true || lastDate === today) continue;
    if (MailApp.getRemainingDailyQuota() < 3) {
      MailApp.sendEmail(CONFIG.OWNER_EMAIL, 'המסע היומי: הגעתי למכסת המיילים היומית', 'חלק מהמשתתפים לא קיבלו את המייל היום. הם יקבלו אותו מחר. כדאי לבדוק מעבר לשירות דיוור.');
      break;
    }
    const day = Number(lastDay) + 1;
    const d = content[day - 1];
    if (!d) { subs.getRange(i + 1, 6).setValue(false); continue; }
    sendMail_(email, `המסע היומי · ערב ${day}: ${d[1]}`, dayHtml_(name, day, d, token));
    subs.getRange(i + 1, 4, 1, 2).setValues([[day, today]]);
    if (day >= CONFIG.JOURNEY_DAYS) subs.getRange(i + 1, 6).setValue('הסתיים');
  }
}

/* קישור הסרה מהמייל */
function doGet(e) {
  const p = (e && e.parameter) || {};
  let msg = 'שלום :)';
  if (p.action === 'unsubscribe' && p.t) {
    const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(CONFIG.SHEET_SUBS);
    const rows = sh.getDataRange().getValues();
    for (let i = 1; i < rows.length; i++) {
      if (rows[i][6] === p.t) sh.getRange(i + 1, 6).setValue(false);
    }
    msg = 'ההסרה מהמסע היומי בוצעה, ולא יישלחו עוד מיילים. תודה על ההשתתפות בדרך.';
  }
  return HtmlService.createHtmlOutput(
    `<div dir="rtl" style="font-family:Arial,sans-serif;text-align:center;padding:60px 20px;color:#3e4751">
      <img src="${CONFIG.SITE_URL}/assets/mark.png" width="140" alt=""><p style="font-size:18px">${msg}</p>
      <p><a href="${CONFIG.SITE_URL}">לאתר אוריתא</a></p></div>`).setTitle('אוריתא');
}

/* ---------- תבניות מייל ---------- */
function sendMail_(to, subject, html) {
  MailApp.sendEmail({ to, subject, htmlBody: html, name: CONFIG.OWNER_NAME, replyTo: CONFIG.OWNER_EMAIL });
}

function frame_(inner, token) {
  const unsub = ScriptApp.getService().getUrl() + '?action=unsubscribe&t=' + token;
  return `<div dir="rtl" style="background:#f4f6f8;padding:24px 12px;font-family:Assistant,Arial,sans-serif">
    <div style="max-width:560px;margin:0 auto;background:#ffffff;border:1px solid #e3e7eb;border-radius:12px;padding:36px 28px;color:#3e4751;font-size:16px;line-height:1.7;text-align:right">
      <div style="text-align:center"><img src="${CONFIG.SITE_URL}/assets/mark.png" width="120" alt="אוריתא"></div>
      ${inner}
      <p style="margin-top:32px;color:#5e6a76">באהבה,<br>אורית</p>
    </div>
    <p style="text-align:center;font-size:12px;color:#5e6a76;margin-top:16px">
      המייל נשלח בעקבות הצטרפות למסע היומי באתר אוריתא · אורית אלקין · ${CONFIG.OWNER_EMAIL}<br>
      <a href="${unsub}" style="color:#5e6a76">להפסקת קבלת המיילים</a></p></div>`;
}

function welcomeHtml_(name, token) {
  return frame_(`<h1 style="font-size:26px;color:#5e6a76;text-align:center;margin:16px 0">ברוכים הבאים למסע, ${esc_(name)}</h1>
    <p>איזה כיף שהצטרפת. במשך 21 ערבים, בכל ערב בשעה 19:00, יגיע מייל קצר: מחשבה, משימה קטנה ושאלה אחת לכתיבה.</p>
    <p>הצעה קטנה לפני שמתחילים: כדאי להכין מחברת או קובץ, שבו יהיה אפשר לכתוב את התשובות לאורך הדרך. בסוף המסע יהיה מעניין לקרוא את כולן ברצף.</p>
    <p>המייל הראשון יגיע בשעה 19:00 הקרובה.</p>`, token);
}

function dayHtml_(name, day, d, token) {
  const [, title, thought, task, question] = d;
  const last = day >= CONFIG.JOURNEY_DAYS
    ? `<p style="background:#f4f6f8;border-radius:12px;padding:16px">זה היה הערב האחרון במסע. אם מתחשק להמשיך את הדרך הזו יחד, בקבוצה קטנה ובאווירה ביתית, מוזמנים להציץ בסדנה <a href="${CONFIG.SITE_URL}/workshop.html">"הסיפור שלי באור חדש"</a>.</p>` : '';
  return frame_(`<p style="text-align:center;color:#5e6a76;margin:12px 0 0">ערב ${day} מתוך ${CONFIG.JOURNEY_DAYS}</p>
    <h1 style="font-size:28px;color:#5e6a76;text-align:center;margin:4px 0 20px">${esc_(title)}</h1>
    <p>${esc_(name)}, ${esc_(thought)}</p>
    <p style="border-right:3px solid #e3e7eb;padding-right:12px"><b>המשימה להערב:</b> ${esc_(task)}</p>
    <p style="text-align:center;font-size:20px;color:#5e6a76;margin:28px 0">״${esc_(question)}״</p>${last}`, token);
}

function esc_(s) { return String(s || '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

/* בדיקה: שולח לאורית את המייל של ערב מסוים */
function testDay() {
  const d = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(CONFIG.SHEET_CONTENT).getDataRange().getValues()[1];
  sendMail_(CONFIG.OWNER_EMAIL, 'בדיקה · ערב 1', dayHtml_('אורית', 1, d, 'test'));
}

/* ---------- תוכן 21 הערבים (טיוטה, נטען לגיליון "תוכן המסע" בהרצת setup) ---------- */
// [כותרת, מחשבה, משימה, שאלה]
const JOURNEY = [
  // שבוע 1: לשים לב
  ['נקודת התחלה', 'כל מסע מתחיל במקום שבו אנחנו עומדים עכשיו. לא במקום שהיינו רוצים להיות בו.', 'לכתוב שלוש שורות על המקום שבו אני נמצא/ת היום בחיים. בלי לשפוט ובלי לתקן, רק לתאר.', 'מה הייתי רוצה שיהיה אחרת בעוד 21 יום?'],
  ['רגע אחד של סיפוק', 'סיפוק לא מגיע רק מהישגים גדולים. לפעמים הוא מסתתר ברגעים קטנים שעוברים בלי שנשים לב.', 'להיזכר ברגע אחד מהיום שהרגיש נכון, גם אם היה קטן מאוד, ולכתוב עליו כמה מילים.', 'מה היה ברגע הזה שגרם לו להרגיש כך?'],
  ['המטאפורה שלי', 'דימוי אחד יכול לספר עלינו יותר מעמוד שלם של הסברים.', 'לבחור דימוי לחיים שלי עכשיו: דרך, נהר, בית בבנייה, עונה בשנה, או כל דבר אחר שעולה.', 'מה הדימוי הזה מספר עליי שלא ידעתי?'],
  ['מה שאני נותן/ת', 'ויקטור פרנקל כתב שאחד הנתיבים למשמעות עובר דרך מה שאנחנו נותנים לעולם: יצירה, עשייה, מעשה טוב.', 'לרשום שלושה דברים שעשיתי בשבוע האחרון שמישהו אחר נהנה מהם או נעזר בהם.', 'איזה מהם הכי חשוב לי, ולמה?'],
  ['מה שאני מקבל/ת', 'הנתיב השני למשמעות עובר דרך מה שאנחנו מקבלים: יופי, מפגש, אהבה, חוויה.', 'לעצור היום לחוויה אחת של יופי או של קרבה, ולהישאר איתה דקה אחת יותר מהרגיל.', 'מי או מה מעשיר את החיים שלי בלי שאני שם/ה לב?'],
  ['העמדה שאני בוחר/ת', 'הנתיב השלישי הוא העמדה שאנחנו בוחרים מול מה שאינו בשליטתנו. גם כשאי אפשר לשנות מצב, אפשר לבחור איך לעמוד מולו.', 'לבחור דבר אחד בחיים שלי שאינו בשליטתי, ולכתוב איך הייתי רוצה לעמוד מולו.', 'מה עוד אפשר לראות במצב הזה?'],
  ['מבט על השבוע הראשון', 'שבוע שלם של התבוננות. זה זמן טוב לעצור ולראות מה התגלה.', 'לקרוא את כל מה שכתבתי השבוע, ולסמן משפט אחד שמדבר אליי במיוחד.', 'מה חוזר על עצמו במה שכתבתי?'],
  // שבוע 2: לקרוא מחדש
  ['פרק מהסיפור', 'כולנו מספרים לעצמנו סיפור על החיים שלנו. השבוע נקרא אותו מחדש, פרק אחרי פרק.', 'לבחור תקופה אחת בחיים ולתת לה כותרת, כמו לפרק בספר.', 'איזו כותרת אחרת יכלה להתאים לאותו פרק?'],
  ['הדמויות בסיפור', 'בכל סיפור יש דמויות שהשאירו בנו חותם, לפעמים בלי לדעת.', 'לבחור אדם אחד שהשפיע עליי, ולכתוב לו משפט אחד. לא חייבים לשלוח.', 'מה ממנו אני נושא/ת איתי היום?'],
  ['נקודת מפנה', 'לפעמים רגע אחד משנה את כל הכיוון, ורק במבט לאחור מבינים כמה הוא היה חשוב.', 'להיזכר ברגע שבו משהו בחיים השתנה, ולתאר אותו בכמה שורות.', 'מה בחרתי אז, גם בלי לדעת שאני בוחר/ת?'],
  ['הכוחות שלי', 'כל קושי שעברנו השאיר אחריו גם משהו: כוח, ידיעה, יכולת.', 'לכתוב על קושי אחד שעברתי, ועל הכוח שעזר לי לעבור אותו.', 'איפה הכוח הזה יכול לשמש אותי השבוע?'],
  ['מה שלמדתי', 'אי אפשר לשנות את העבר, אבל אפשר לשנות את מה שאנחנו לוקחים ממנו.', 'לבחור החלטה אחת שהייתי עושה היום אחרת, ולכתוב מה היא לימדה אותי.', 'מה הייתי אומר/ת היום לעצמי של אז?'],
  ['הקול הפנימי', 'יש לנו קול פנימי שמספר את הסיפור. לפעמים הוא נוקשה יותר ממה שמגיע לנו.', 'לשים לב היום למשפט ביקורתי אחד שאני אומר/ת לעצמי, ולכתוב אותו.', 'איך הייתי אומר/ת את אותו דבר לחבר/ה טוב/ה?'],
  ['מבט על השבוע השני', 'שבוע של קריאה מחדש. אולי חלק מהפרקים כבר נראים קצת אחרת.', 'לקרוא את מה שכתבתי השבוע, ולסמן מקום אחד שבו הסיפור התחיל להשתנות.', 'איזה פרק בסיפור שלי נראה היום אחרת?'],
  // שבוע 3: לכתוב את הפרק הבא
  ['מאין באתי', 'השבוע האחרון מוקדש לפרק הבא. נתחיל ממה שאנחנו מביאים איתנו מהבית.', 'לכתוב שלושה ערכים שקיבלתי מהבית או מהדרך שעברתי.', 'איזה מהם אני בוחר/ת להמשיך לקחת איתי?'],
  ['לאן אני הולך/ת', 'כשיש כיוון, גם צעד קטן מרגיש כמו התקדמות.', 'לתאר יום רגיל אחד, בעוד שנה, שהייתי שמח/ה לחיות.', 'מה ביום הזה נותן לי משמעות?'],
  ['מה החיים שואלים אותי', 'פרנקל הציע להפוך את השאלה: במקום לשאול מה המשמעות של החיים, לשים לב למה שהחיים שואלים אותנו.', 'לחשוב על משהו אחד שמחכה דווקא לי: אדם, משימה, רעיון.', 'מי ירוויח אם אענה לשאלה הזו?'],
  ['צעד קטן', 'שינוי גדול נבנה מצעדים קטנים מאוד.', 'לבחור צעד אחד של עשר דקות לכיוון שעלה אתמול, ולקבוע מתי אעשה אותו.', 'מה עלול לעצור אותי, ומה יעזור לי?'],
  ['מבט מרחוק', 'כשמתרחקים צעד אחד אחורה, אפילו בעיה כבדה יכולה להיראות אחרת, ולפעמים גם מצחיקה.', 'לבחור משהו שמטריד אותי, ולתאר אותו כאילו הוא סצנה בסרט.', 'מה רואים מרחוק שלא רואים מקרוב?'],
  ['לכתוב מחדש', 'עכשיו, עם כל מה שגילינו, אפשר לחזור לסיפור ולכתוב אותו מנקודת מבט חדשה.', 'לבחור פסקה אחת מהסיפור שלי ולכתוב אותה מחדש, מהמקום שבו אני עומד/ת היום.', 'מה השתנה בסיפור כשהמספר/ת השתנה?'],
  ['האור שלי', 'הגענו לערב האחרון. אותו אור, אותו סיפור, ופתאום רואים בו את כל הגוונים.', 'לכתוב מכתב קצר לעצמי, שאקרא בעוד חודש.', 'מה אני רוצה לזכור מהמסע הזה?']
];
