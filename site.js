// אוריתא · הגדרות האתר
// אחרי פריסת Google Apps Script מדביקים כאן את כתובת ה-Web App.
// כל עוד הכתובת ריקה, הטפסים פועלים במצב תצוגה ולא שולחים דבר.
const SITE_CONFIG = {
  endpoint: "https://script.google.com/macros/s/AKfycbwuPkVY1pN8CRF0vcNSEQaS7nelT1nwUfRTdaDMUrU50NGyx-wP0Y_zhOKCDwNps7St/exec"
};

// תפריט במובייל
(function () {
  const btn = document.querySelector('.menu-btn');
  const nav = document.getElementById('nav');
  if (!btn || !nav) return;
  btn.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
})();

// בחירת סוג פנייה מתוך הקישור (contact.html?type=registration)
(function () {
  const sel = document.querySelector('select[name="type"]');
  if (!sel) return;
  const t = new URLSearchParams(location.search).get('type');
  if (t && [...sel.options].some(o => o.value === t)) sel.value = t;
})();

// שליחת טפסים
document.querySelectorAll('form[data-form]').forEach(form => {
  const status = form.querySelector('.status');
  const btn = form.querySelector('button[type=submit]');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    const data = new URLSearchParams(new FormData(form));
    data.set('form', form.dataset.form);
    data.set('page', location.pathname);
    const done = form.dataset.done || 'תודה, הפרטים התקבלו. אחזור אליך בהקדם.';
    btn.disabled = true;
    try {
      if (SITE_CONFIG.endpoint) {
        await fetch(SITE_CONFIG.endpoint, { method: 'POST', mode: 'no-cors', body: data });
        status.textContent = done;
        form.reset();
      } else {
        status.textContent = 'האתר עדיין במצב תצוגה, ולכן הפרטים לא נשלחו. אחרי ההפעלה תופיע כאן ההודעה: "' + done + '"';
      }
    } catch (err) {
      status.textContent = 'משהו השתבש בשליחה. אפשר לנסות שוב, או לכתוב ישירות ל-oritelkin@gmail.com';
    }
    status.classList.add('show');
    status.focus();
    btn.disabled = false;
  });
});

// סינון ציטוטים בעמוד ההשראה
(function () {
  const chips = document.querySelectorAll('.chip');
  if (!chips.length) return;
  chips.forEach(chip => chip.addEventListener('click', () => {
    chips.forEach(c => c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'));
    const who = chip.dataset.who;
    document.querySelectorAll('.qcard').forEach(q => {
      q.hidden = !(who === 'all' || q.dataset.who.split(' ').includes(who));
    });
  }));
})();
