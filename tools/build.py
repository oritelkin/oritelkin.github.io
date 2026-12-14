import math, random, pathlib
OUT = pathlib.Path(__file__).resolve().parent.parent
C = dict(red='#ec7a6e', orange='#f2a254', yellow='#f9dc66', green='#7cb95b', blue='#74b4dc', indigo='#4a5cb6', violet='#9c8dd7')

FILTERS = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
<filter id="wc1" x="-30%" y="-30%" width="160%" height="160%"><feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="4" seed="2"/><feDisplacementMap in="SourceGraphic" scale="16"/><feGaussianBlur stdDeviation="0.8"/></filter>
<filter id="wc2" x="-30%" y="-30%" width="160%" height="160%"><feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="3" seed="9"/><feDisplacementMap in="SourceGraphic" scale="10"/><feGaussianBlur stdDeviation="0.5"/></filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 -0.9 0.75" result="g"/><feComposite in="SourceGraphic" in2="g" operator="in"/></filter>
</defs></svg>'''

def blob_path(seed, n=11, irr=0.22, cx=100, cy=100, r=70, sx=1.0, sy=1.0):
    rnd = random.Random(seed)
    pts = []
    for i in range(n):
        a = 2*math.pi*i/n
        rr = r*(1+rnd.uniform(-irr, irr))
        pts.append((cx+rr*math.cos(a)*sx, cy+rr*math.sin(a)*sy))
    d = []
    for i in range(n):
        p0, p1, p2, p3 = pts[i-1], pts[i], pts[(i+1)%n], pts[(i+2)%n]
        c1 = (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6)
        c2 = (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        if i == 0: d.append(f'M{p1[0]:.1f},{p1[1]:.1f}')
        d.append(f'C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}')
    return ' '.join(d)+'Z'

def wash(color, seed, op=0.42, sx=1.0, sy=1.0):
    col = C[color]
    p1 = blob_path(seed, sx=sx, sy=sy)
    p2 = blob_path(seed+50, r=46, irr=0.3, cx=96, cy=104, sx=sx, sy=sy)
    return (f'<g filter="url(#wc1)"><path d="{p1}" fill="{col}" fill-opacity="{op}"/>'
            f'<path d="{p1}" fill="none" stroke="{col}" stroke-opacity="{op*0.7:.2f}" stroke-width="3"/></g>'
            f'<g filter="url(#wc2)"><path d="{p2}" fill="{col}" fill-opacity="{op*0.55:.2f}"/></g>')

def blot(color, seed, style, op=0.42, sx=1.0, sy=1.0):
    return f'<svg class="blot" style="{style}" viewBox="0 0 200 200" aria-hidden="true" focusable="false">{wash(color, seed, op, sx, sy)}</svg>'

def numblot(color, seed):
    return f'<svg viewBox="0 0 200 200" aria-hidden="true" focusable="false">{wash(color, seed, 0.5)}</svg>'

NAV = [('index.html','בית'),('workshop.html','הסדנה'),('journey.html','המסע היומי'),('inspiration.html','השראה'),('about.html','אודות'),('contact.html','יצירת קשר')]

def page(fname, title, desc, body):
    nav = '\n'.join(f'<a href="{h}"{" aria-current=\"page\"" if h==fname else ""}>{t}</a>' for h,t in NAV)
    html = f'''<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="אתר בעברית של אוריתא, סדנאות למשמעות ולסיפוק בחיים בהשראת הלוגותרפיה. כולל עמוד סדנה עם חמישה מפגשים, הרשמה למסע יומי במייל, עמוד ציטוטים להשראה, אודות וטופס יצירת קשר. עיצוב לבן ונקי עם קשת בצבעי מים וגופן בכתב יד.">
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="assets/logo.png">
<link rel="icon" type="image/png" href="assets/favicon.png">
<link rel="stylesheet" href="style.css">
</head>
<body>
{FILTERS}
<a class="skip" href="#main">דילוג לתוכן</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="אוריתא, לעמוד הבית"><img src="assets/mark.png" alt=""><span>אוריתא</span></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav">תפריט</button>
    <nav class="nav" id="nav" aria-label="ניווט ראשי">
{nav}
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <img src="assets/mark.png" alt="">
    <div class="tagline">ייעוץ ארגוני, הנחיה ונקודת מבט חדשה</div>
    <div class="links caption">
      <a href="contact.html">יצירת קשר</a>
      <a href="mailto:oritelkin@gmail.com">oritelkin@gmail.com</a>
      <a href="accessibility.html">נגישות ופרטיות</a>
    </div>
    <p class="caption" style="margin-top:16px">© אורית אלקין · אוריתא</p>
  </div>
</footer>
<script src="site.js"></script>
</body>
</html>
'''
    (OUT/fname).write_text(html, encoding='utf-8')

WS = 'הסיפור שלי באור חדש'

# ---------- בית ----------
page('index.html', 'אוריתא · אורית אלקין', 'סדנאות למשמעות ולסיפוק בחיים בהשראת הלוגותרפיה. אוריתא: ייעוץ ארגוני, הנחיה ונקודת מבט חדשה.', f'''
<section class="hero">
  <div class="wrap">
    
    <h1 style="margin:0"><img class="logo" src="assets/logo.png" alt="אוריתא: ייעוץ ארגוני, הנחיה ונקודת מבט חדשה"></h1>
    <p class="quote">״אם רוצים את הקשת,<br>צריך לעבור את הגשם״</p>
    <span class="tagline sig">דולי פרטון</span>
  </div>
</section>

<section class="deep">
  <div class="wrap narrow center stack">
    <h2>אותו סיפור, אור אחר</h2>
    <p>לפעמים החיים מלאים, ובכל זאת משהו חסר. לא תמיד צריך לשנות את מה שקרה. לפעמים מספיק להסתכל עליו מזווית אחרת, ולגלות שיש בו גוונים שלא ראינו קודם.</p>
    <p>אני מזמינה אתכם לעצור, לשאול שאלות, לכתוב מחדש, ולמצוא את מה שנותן לחיים שלכם משמעות.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="cards">
      <article class="card has-blot">
        {blot('blue', 11, 'width:170px;top:-50px;left:-40px', 0.35)}
        <span class="tagline">סדנה בחמישה מפגשים</span>
        <h3 class="title" style="margin:8px 0 16px">{WS}</h3>
        <p>מסע חווייתי לחיזוק תחושת הסיפוק והמשמעות, בהשראת הלוגותרפיה ובכתיבה מחדש של סיפור החיים.</p>
        <a class="btn" href="workshop.html">לפרטים על הסדנה</a>
      </article>
      <article class="card has-blot">
        {blot('orange', 23, 'width:170px;top:-50px;left:-40px', 0.35)}
        <span class="tagline">21 ערבים, 21 צעדים קטנים</span>
        <h3 class="title" style="margin:8px 0 16px">המסע היומי</h3>
        <p>בכל ערב בשעה 19:00 יגיע אליכם מייל קצר: מחשבה להשראה, משימה קטנה ליום ושאלה אחת לכתיבה. בלי תשלום.</p>
        <a class="btn" href="journey.html">להצטרפות למסע</a>
      </article>
    </div>
  </div>
</section>

<section class="deep">
  <div class="wrap about">
    <div class="photo"><img src="assets/orit.jpg" alt="אורית אלקין, מחייכת באור שמש חם"></div>
    <div class="stack">
      <span class="tagline">נעים להכיר</span>
      <h2>אורית אלקין</h2>
      <p>לוגותרפיסטית מוסמכת, מנחת קבוצות ומרצה במרכז האקדמי אונו, עם 26 שנות ניסיון בפיתוח ארגוני ומשאבי אנוש. בסדנאות שלי יש מקום לשקט, לכתיבה, לשיחה וגם לצחוק.</p>
      <a class="btn ghost" href="about.html">עוד עליי</a>
    </div>
  </div>
</section>

<section class="quote-block has-blot">
  {blot('violet', 5, 'width:240px;top:10px;right:8%', 0.25)}
  <div class="wrap narrow">
    <p class="quote">״כשאיננו יכולים עוד לשנות מצב,<br>אנחנו נדרשים לשנות את עצמנו״</p>
    <span class="tagline sig">ויקטור פרנקל</span>
    <div class="actions" style="justify-content:center;margin-top:48px"><a class="btn" href="contact.html?type=registration">אני רוצה להצטרף לסדנה</a></div>
  </div>
</section>
''')

# ---------- הסדנה ----------
sessions = [
  ('red', 'פותחים את הסיפור', 'היכרות, בניית אמון במעגל ובחירת מטאפורה אישית שתלווה אותנו לאורך המסע. המטאפורה נותנת לנו שפה משותפת להתבונן דרכה על החיים.', 'אם החיים שלי היו סיפור, איזה סיפור הוא היה?'),
  ('orange', 'שלושה נתיבים למשמעות', 'לפי ויקטור פרנקל, משמעות נמצאת בשלושה נתיבים: במה שאנחנו נותנים לעולם, במה שאנחנו מקבלים ממנו, ובעמדה שאנחנו בוחרים מול מה שאינו בשליטתנו. נגלה איפה כל אחד מהם כבר פועל בחיים שלנו.', 'איפה המשמעות כבר נמצאת בחיים שלי?'),
  ('green', 'לבחור עמדה', 'נחזור לפרקים בסיפור החיים ונתבונן בהם מחדש. לא כדי לשנות את מה שקרה, אלא כדי לבחור איך אנחנו עומדים מולו היום.', 'מה עוד אפשר לראות באותו פרק?'),
  ('blue', 'מאין באתי ולאן אני הולכת', 'נחבר בין העבר לעתיד: הערכים והכוחות שקיבלנו בדרך, והכיוון שאליו אנחנו רוצים להמשיך.', 'מה אני לוקחת איתי להמשך הדרך?'),
  ('violet', 'נקודת מבט חדשה ביום־יום', 'נתרגם את מה שגילינו לצעדים קטנים ומעשיים, ונבנה לכל משתתף ומשתתפת דרך ליישום בחיי היום־יום.', 'מה ישתנה כבר מחר בבוקר?'),
]
names = ['ראשון','שני','שלישי','רביעי','חמישי']
sess_html = '\n'.join(f'''      <li class="session">
        <div class="num">{numblot(c, 31+i*7)}<b>{i+1}</b></div>
        <div>
          <span class="caption">מפגש {names[i]}</span>
          <h3>{t}</h3>
          <p style="margin:0">{d}</p>
          <p class="ask">״{q}״</p>
        </div>
      </li>''' for i,(c,t,d,q) in enumerate(sessions))

page('workshop.html', f'{WS} · סדנה עם אורית אלקין', 'סדנה חווייתית בחמישה מפגשים להגברת תחושת הסיפוק והמשמעות בחיים, בהשראת הלוגותרפיה וכתיבה מחדש של סיפור החיים.', f'''
<section class="hero has-blot">
  {blot('yellow', 3, 'width:300px;top:20px;right:6%', 0.35)}
  {blot('blue', 8, 'width:220px;bottom:40px;left:8%', 0.28)}
  <div class="wrap narrow">
    <span class="tagline">סדנה בחמישה מפגשים</span>
    <h1 class="display" style="margin:16px 0 24px">{WS}</h1>
    <p style="font-size:20px;line-height:32px">סדנה חווייתית להגברת תחושת הסיפוק והמשמעות בחיים, בהשראת הלוגותרפיה של ויקטור פרנקל ובכתיבה מחדש של סיפור החיים שלנו.</p>
    <div class="actions" style="justify-content:center;margin-top:32px">
      <a class="btn" href="contact.html?type=registration">אני רוצה להצטרף</a>
      <a class="btn ghost" href="#sessions">איך זה בנוי</a>
    </div>
  </div>
</section>

<section class="deep tight">
  <div class="wrap">
    <ul class="facts" aria-label="פרטי הסדנה">
      <li><b>5</b><span>מפגשים</span></li>
      <li><b>3</b><span>שעות כל מפגש</span></li>
      <li><b>09:30</b><span>עד 12:30</span></li>
      <li><b>אחת</b><span>לשבועיים</span></li>
      <li><b>15</b><span>שעות של מסע</span></li>
    </ul>
    <p class="caption center" style="margin:24px 0 0">מועד הפתיחה והמיקום יפורסמו בקרוב. אפשר כבר עכשיו לשמור מקום.</p>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="narrow center stack" style="margin-bottom:48px">
      <h2>על מה נעבוד</h2>
      <p>כולנו מספרים לעצמנו סיפור על החיים שלנו: מי אנחנו, מה עבר עלינו ולאן אנחנו הולכים. הסיפור הזה משפיע על האופן שבו אנחנו חווים כל יום. בסדנה נלמד לקרוא אותו מחדש, למצוא בו את מה שכבר נותן משמעות, ולכתוב את הפרק הבא מתוך בחירה.</p>
    </div>
    <div class="cards">
      <div class="card has-blot">{blot('green', 41, 'width:120px;top:-30px;left:-20px', 0.4)}<h3>יסודות תיאורטיים</h3><p style="margin:0">רעיונות מרכזיים מהלוגותרפיה ומהגישה הנרטיבית, בשפה פשוטה ונגישה.</p></div>
      <div class="card has-blot">{blot('blue', 47, 'width:120px;top:-30px;left:-20px', 0.4)}<h3>התנסות חווייתית</h3><p style="margin:0">שיחה בקבוצה קטנה, מטאפורות, קלפים וכתיבה, על מנת להעביר את הרעיונות מהראש לחוויה הפיזית.</p></div>
      <div class="card has-blot">{blot('violet', 53, 'width:120px;top:-30px;left:-20px', 0.4)}<h3>פרקטיקה ליום־יום</h3><p style="margin:0">כלים קטנים ומעשיים שאפשר לקחת הביתה ולהמשיך איתם גם אחרי שהסדנה מסתיימת.</p></div>
    </div>
  </div>
</section>

<section class="deep" id="sessions">
  <div class="wrap">
    <div class="center" style="margin-bottom:48px">
      <span class="tagline">המסע</span>
      <h2>חמישה מפגשים, צבע אחד לכל שלב</h2>
    </div>
    <ol class="journey">
{sess_html}
    </ol>
  </div>
</section>

<section>
  <div class="wrap stack">
    <h2 class="center">למי זה מתאים</h2>
    <div class="cards">
      <div class="card"><p style="margin:0">למי שמרגישים שהחיים מלאים, אבל מחפשים בהם יותר עומק וכיוון.</p></div>
      <div class="card"><p style="margin:0">למי שעומדים בצומת או בתקופת מעבר, ורוצים לעצור ולהסתכל על התמונה הרחבה.</p></div>
      <div class="card"><p style="margin:0">למי שאוהבים לכתוב, לשאול שאלות וללמוד מתוך מפגש עם אחרים.</p></div>
    </div>
    <p class="center">אין צורך בידע קודם. מה שצריך זה סקרנות ונכונות לפגוש את הסיפור שלכם בעיניים חדשות.</p>
  </div>
</section>

<section class="deep quote-block">
  <div class="wrap narrow">
    <p class="quote">״הכול אפשר לקחת מאדם,<br>חוץ מדבר אחד:<br>האחרונה שבחירויות האדם,<br>לבחור את עמדתו בכל מצב נתון״</p>
    <span class="tagline sig">ויקטור פרנקל</span>
  </div>
</section>

<section>
  <div class="wrap narrow center stack">
    <h2>באווירה ביתית</h2>
    <p>המפגשים מתקיימים בקבוצה קטנה ובאווירה ביתית ונעימה, עם קפה, זמן לשקט ומקום לכל אחד ואחת.</p>
    <div class="actions"><a class="btn" href="contact.html?type=registration">לשמירת מקום</a><a class="btn ghost" href="contact.html?type=question">יש לי שאלה</a></div>
  </div>
</section>
''')

# ---------- אודות ----------
cv_edu = [
  ('B.A. במדעי ההתנהגות', 'אוניברסיטת בן־גוריון'),
  ('MBA במנהל עסקים, התמחות בייעוץ ארגוני', 'המכללה למינהל'),
  ('לוגותרפיסטית מוסמכת', 'מכון מצפן, אוניברסיטת תל אביב'),
  ('השתלמות בגישה הנרטיבית', 'ס.מ.ל, סיפורים מובילים להצלחה'),
]
edu_html = '\n'.join(f'<li class="card" style="padding:24px"><h3 style="font-size:28px;line-height:34px">{t}</h3><p class="caption" style="margin:4px 0 0">{w}</p></li>' for t,w in cv_edu)
page('about.html', 'אודות · אורית אלקין', 'אורית אלקין: לוגותרפיסטית מוסמכת, מנחת קבוצות ומרצה, עם 26 שנות ניסיון בפיתוח ארגוני ומשאבי אנוש.', f'''
<section>
  <div class="wrap about">
    <div class="photo"><img src="assets/orit.jpg" alt="אורית אלקין, מחייכת באור שמש חם"></div>
    <div class="stack">
      <span class="tagline">נעים להכיר</span>
      <h1 class="display">אורית אלקין</h1>
      <p style="font-size:20px;line-height:32px">לוגותרפיסטית מוסמכת, מנחת קבוצות ומרצה. כבר יותר מעשרים וחמש שנה אני עובדת עם אנשים, צוותים וארגונים, ושואלת איתם את אותה שאלה: מה יעזור לנו לראות את עצמנו ואת המצב שלנו בעיניים חדשות?</p>
      <p>היום אני מרצה במרכז האקדמי אונו בקורסים של משאבי אנוש והנחיית קבוצות, מנחה במרכז מהותי של קרן הריסון, ורצה למרחקים ארוכים.</p>
      <p>את רוב הדרך המקצועית עשיתי בעולם הארגוני. במשך 14 שנה ניהלתי את תחום הלמידה והפיתוח הארגוני בבזק בינלאומי, ובתשע השנים שאחר כך הייתי סמנכ״לית משאבי האנוש של צבר רפואה, ארגון בריאות של כ־900 עובדים בפריסה ארצית. ליוויתי מנהלים, הובלתי תהליכי שינוי גדולים ופיתחתי תוכניות למידה ומנהיגות.</p>
      <p>לאורך כל השנים האלה גיליתי שהשאלה שהכי מעניינת אותי היא מה נותן לחיים שלנו משמעות. היא הובילה אותי ללוגותרפיה, הגישה שפיתח ויקטור פרנקל, ולגישה הנרטיבית, שעוסקת בסיפורים שאנחנו מספרים לעצמנו על מי שאנחנו ובאפשרות לכתוב אותם מחדש.</p>
      <div class="actions"><a class="btn" href="workshop.html">לסדנה</a><a class="btn ghost" href="contact.html">לכתוב לי</a></div>
    </div>
  </div>
</section>

<section class="deep">
  <div class="wrap">
    <div class="center" style="margin-bottom:48px"><span class="tagline">היום</span><h2>מה אני עושה עכשיו</h2></div>
    <div class="cards">
      <div class="card has-blot">{blot('red', 111, 'width:120px;top:-30px;left:-20px', 0.4)}<h3>מרצה במרכז האקדמי אונו</h3><p style="margin:0">מלמדת את הקורסים ״צוות והנחיית קבוצות״ ו״אומנות הראיון״ בתואר הראשון במשאבי אנוש.</p></div>
      <div class="card has-blot">{blot('green', 115, 'width:120px;top:-30px;left:-20px', 0.4)}<h3>מנחת קבוצות בארגונים</h3><p style="margin:0">במרכז מהותי של קרן הריסון אני מנחה קבוצות מנהלים ועובדים בארגונים עסקיים וציבוריים, בנושאי משמעות, מודעות וחוסן.</p></div>
      <div class="card has-blot">{blot('blue', 119, 'width:120px;top:-30px;left:-20px', 0.4)}<h3>הנחיה נרטיבית</h3><p style="margin:0">בס.מ.ל, סיפורים מובילים להצלחה, אני מנחה תהליכים קבוצתיים על בסיס הגישה הנרטיבית.</p></div>
    </div>
  </div>
</section>

<section>
  <div class="wrap narrow stack">
    <div class="center"><span class="tagline">שליחות</span><h2>התנדבות</h2></div>
    <div class="card has-blot">{blot('violet', 123, 'width:140px;top:-36px;left:-26px', 0.4)}<h3>ליווי חיילים ושורדי הנובה</h3><p style="margin:0">אני מלווה חיילים ושורדי מסיבת הנובה בכלים של לוגותרפיה, דרך ״מדיקל קר״ ובתוכנית ״שבילים״. זה המקום שבו השאלה על משמעות נעשית הכי מוחשית, והכי חשובה.</p></div>
    <div class="card has-blot">{blot('orange', 127, 'width:140px;top:-36px;left:-26px', 0.4)}<h3>תנועת הנוער ביישוב</h3><p style="margin:0">הקמתי את סניף תנועת הנוער ביישוב שלי, ובמשך 11 שנה הובלתי את ועדת הנוער.</p></div>
  </div>
</section>

<section class="deep">
  <div class="wrap">
    <div class="center" style="margin-bottom:48px"><span class="tagline">הדרך</span><h2>לימודים והכשרה</h2></div>
    <ul class="cards" style="list-style:none;margin:0;padding:0;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">
{edu_html}
    </ul>
  </div>
</section>

<section>
  <div class="wrap narrow center stack">
    <h2>למה אוריתא</h2>
    <p>השם <strong>אוריתא</strong> מתחיל ב״אור״. קשת היא אור שעובר דרך טיפות גשם ונפתח לצבעים. ככה אני רואה גם את העבודה שלי: לא לשנות את מה שקרה, אלא להסתכל עליו מזווית אחרת ולגלות בו גוונים שלא ראינו קודם.</p>
    <p>בסדנאות שלי יש מקום לשקט, לכתיבה, לשיחה וגם לצחוק.</p>
  </div>
</section>

<section class="deep quote-block">
  <div class="wrap narrow">
    <p class="quote">״תגלו מי אתם,<br>ותעשו את זה בכוונה״</p>
    <span class="tagline sig">דולי פרטון</span>
  </div>
</section>
''')

# ---------- השראה ----------
quotes = [
  ('frankl','ויקטור פרנקל','הכול אפשר לקחת מאדם,|חוץ מדבר אחד:|האחרונה שבחירויות האדם,|לבחור את עמדתו בכל מצב נתון.','red'),
  ('parton','דולי פרטון','אם רוצים את הקשת,|צריך לעבור את הגשם.','orange'),
  ('lukas','אליזבת לוקאס','הרוח אינה שואפת לעונג.|היא זקוקה למשמעות.','green'),
  ('frankl','ויקטור פרנקל','כשאיננו יכולים עוד לשנות מצב,|אנחנו נדרשים לשנות את עצמנו.','blue'),
  ('parton','דולי פרטון','אם הדרך שאתם הולכים בה|לא מוצאת חן בעיניכם,|תתחילו לסלול דרך אחרת.','violet'),
  ('frankl','ויקטור פרנקל','בסופו של דבר,|אל לו לאדם לשאול|מהי משמעות חייו.|עליו להבין שהוא זה שנשאל.','yellow'),
  ('lukas','אליזבת לוקאס','מפתיע כמה אנשים יכולים לטעות|בחשבון הטוב והרע שבחייהם,|כשהם מקבעים|את תשומת הלב בצרות.','indigo'),
  ('parton','דולי פרטון','תגלו מי אתם,|ותעשו את זה בכוונה.','red'),
  ('parton','דולי פרטון','סערות גורמות לעצים|להעמיק שורשים.','green'),
  ('white epston','מייקל וייט ודייוויד אפסטון','הבעיה היא הבעיה,|האדם אינו הבעיה.','violet'),
  ('white','מייקל וייט','התהליך הטיפולי|החזק ביותר שאני מכיר|הוא לתרום|לפיתוח עשיר של הסיפור.','blue'),
  ('epston','דייוויד אפסטון','בכל פעם שאנחנו שואלים שאלה,|אנחנו יוצרים|גרסה אפשרית של חיים.','orange'),
]
qhtml = '\n'.join(f'''      <figure class="qcard has-blot" data-who="{w}" style="margin:0">
        {blot(col, 60+i*3, 'width:130px;top:-34px;left:-28px', 0.4)}
        <blockquote class="quote" style="margin:0">״{'<br>'.join(t.split('|'))}״</blockquote>
        <figcaption class="tagline">{n}</figcaption>
      </figure>''' for i,(w,n,t,col) in enumerate(quotes))
page('inspiration.html', 'השראה · אוריתא', 'ציטוטים להשראה על משמעות, בחירה ונקודת מבט חדשה: ויקטור פרנקל, אליזבת לוקאס, דולי פרטון, מייקל וייט ודייוויד אפסטון.', f'''
<section class="hero">
  <div class="wrap narrow">
    <img src="assets/mark.png" alt="" style="width:150px;margin:0 auto 24px">
    <h1 class="display">השראה</h1>
    <p style="margin-top:16px">משפטים שמלווים אותי בדרך. אפשר לקחת אחד, לעצור איתו לרגע ולשאול: מה הוא אומר לי היום?</p>
  </div>
</section>
<section class="deep">
  <div class="wrap">
    <div class="filters" role="group" aria-label="סינון לפי דובר">
      <button class="chip" data-who="all" aria-pressed="true">הכול</button>
      <button class="chip" data-who="frankl" aria-pressed="false">ויקטור פרנקל</button>
      <button class="chip" data-who="lukas" aria-pressed="false">אליזבת לוקאס</button>
      <button class="chip" data-who="parton" aria-pressed="false">דולי פרטון</button>
      <button class="chip" data-who="white" aria-pressed="false">מייקל וייט</button>
      <button class="chip" data-who="epston" aria-pressed="false">דייוויד אפסטון</button>
    </div>
    <div class="quote-grid">
{qhtml}
    </div>
    <p class="caption center" style="margin-top:48px">הציטוטים מובאים בתרגום חופשי.</p>
  </div>
</section>
<section>
  <div class="wrap narrow center stack">
    <h2>רוצים השראה בכל ערב?</h2>
    <p>במסע היומי מגיע אליכם בכל ערב מייל קצר עם מחשבה, משימה קטנה ושאלה אחת לכתיבה.</p>
    <div class="actions"><a class="btn" href="journey.html">להצטרפות למסע היומי</a></div>
  </div>
</section>
''')

# ---------- המסע היומי ----------
page('journey.html', 'המסע היומי · 21 ערבים של משמעות', 'מסע של 21 ערבים: בכל ערב בשעה 19:00 מייל קצר עם מחשבה, משימה ושאלה לרפלקציה. בלי תשלום.', f'''
<section class="hero has-blot">
  {blot('orange', 71, 'width:280px;top:30px;left:7%', 0.3)}
  {blot('green', 77, 'width:200px;bottom:30px;right:9%', 0.28)}
  <div class="wrap narrow">
    <span class="tagline">בלי תשלום · מתחילים מתי שרוצים</span>
    <h1 class="display" style="margin:16px 0 24px">המסע היומי</h1>
    <p style="font-size:20px;line-height:32px">21 ערבים, 21 צעדים קטנים לכיוון חיים עם יותר משמעות. בכל ערב בשעה 19:00 יגיע אליכם מייל קצר, שאפשר לקרוא בדקה ולהישאר איתו כל הערב.</p>
    <div class="actions" style="justify-content:center;margin-top:32px"><a class="btn" href="#join">אני רוצה להצטרף</a></div>
  </div>
</section>

<section class="deep">
  <div class="wrap">
    <h2 class="center" style="margin-bottom:48px">מה יש בכל מייל</h2>
    <div class="cards">
      <div class="card has-blot">{blot('yellow', 81, 'width:120px;top:-30px;left:-20px', 0.45)}<h3>מחשבה</h3><p style="margin:0">רעיון קצר להשראה, שפותח את הערב בנקודת מבט חדשה.</p></div>
      <div class="card has-blot">{blot('blue', 85, 'width:120px;top:-30px;left:-20px', 0.4)}<h3>משימה קטנה</h3><p style="margin:0">משהו פשוט לעשות או לשים לב אליו, בעשר דקות או פחות.</p></div>
      <div class="card has-blot">{blot('violet', 89, 'width:120px;top:-30px;left:-20px', 0.4)}<h3>שאלה לכתיבה</h3><p style="margin:0">שאלה אחת לרפלקציה. מומלץ להחזיק מחברת קטנה לאורך המסע.</p></div>
    </div>
    <p class="center" style="margin:48px 0 0">שלושה שבועות, שלושה שלבים: <strong>לשים לב</strong> למה שכבר נותן משמעות, <strong>לקרוא מחדש</strong> את הסיפור שלנו, ו<strong>לכתוב</strong> את הפרק הבא.</p>
  </div>
</section>

<section>
  <div class="wrap narrow">
    <div class="qcard has-blot" style="min-height:0">
      {blot('red', 93, 'width:150px;top:-40px;left:-30px', 0.4)}
      <span class="tagline">טעימה מהערב הראשון</span>
      <h3 class="title" style="margin:8px 0 24px">נקודת התחלה</h3>
      <p><strong>המשימה:</strong> לכתוב שלוש שורות על המקום שבו אני נמצא/ת היום בחיים. בלי לשפוט ובלי לתקן, רק לתאר.</p>
      <p class="quote" style="font-size:34px;line-height:42px;margin:0">״מה הייתי רוצה שיהיה אחרת בעוד 21 יום?״</p>
    </div>
  </div>
</section>

<section class="deep" id="join">
  <div class="wrap narrow">
    <div class="form-box">
      <h2 class="center" style="margin-bottom:24px">הצטרפות למסע</h2>
      <form data-form="journey" data-done="איזה כיף שהצטרפת. מייל ברוכים הבאים כבר בדרך, והערב הראשון יגיע בשעה 19:00 הקרובה.">
        <div class="row">
          <div><label for="j-name">שם פרטי</label><input id="j-name" name="name" type="text" required autocomplete="given-name"></div>
          <div><label for="j-email">מייל</label><input id="j-email" name="email" type="email" required autocomplete="email" dir="ltr"></div>
        </div>
        <label class="check"><input type="checkbox" name="consent" value="yes" required> אני מסכים/ה לקבל מאורית אלקין (אוריתא) מייל יומי במשך 21 יום. אפשר להפסיק בכל רגע בלחיצה על הקישור שבתחתית כל מייל.</label>
        <input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
        <div><button class="btn" type="submit">יוצאים לדרך</button></div>
        <div class="status" role="status" tabindex="-1"></div>
      </form>
    </div>
  </div>
</section>
''')

# ---------- יצירת קשר ----------
page('contact.html', 'הרשמה ויצירת קשר · אוריתא', 'הרשמה לסדנה, שאלות ופניות לאורית אלקין.', f'''
<section class="hero has-blot">
  {blot('blue', 101, 'width:240px;top:20px;right:8%', 0.3)}
  <div class="wrap narrow">
    <h1 class="display">בואו נדבר</h1>
    <p style="margin-top:16px">רוצים לשמור מקום בסדנה, לשאול שאלה או לברר על סדנה לקבוצה או לארגון? כתבו לי כאן ואחזור אליכם בהקדם. את פרטי התשלום נסגור יחד בשיחה.</p>
  </div>
</section>
<section class="deep">
  <div class="wrap narrow">
    <div class="form-box">
      <form data-form="contact">
        <div>
          <label for="c-type">במה אפשר לעזור?</label>
          <select id="c-type" name="type">
            <option value="registration">הרשמה לסדנה ״{WS}״</option>
            <option value="group">סדנה לקבוצה או לארגון</option>
            <option value="question">שאלה כללית</option>
          </select>
        </div>
        <div class="row">
          <div><label for="c-name">שם מלא</label><input id="c-name" name="name" type="text" required autocomplete="name"></div>
          <div><label for="c-phone">טלפון</label><input id="c-phone" name="phone" type="tel" required autocomplete="tel" dir="ltr"></div>
        </div>
        <div><label for="c-email">מייל</label><input id="c-email" name="email" type="email" required autocomplete="email" dir="ltr"></div>
        <div><label for="c-msg">מה תרצו לספר או לשאול?</label><textarea id="c-msg" name="message" placeholder="כמה מילים עליכם, מה מושך אתכם לסדנה, או כל שאלה"></textarea></div>
        <input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
        <p class="caption" style="margin:0">הפרטים ישמשו רק כדי לחזור אליכם בנוגע לפנייה. <a href="accessibility.html#privacy">פרטיות</a></p>
        <div><button class="btn" type="submit">שליחה</button></div>
        <div class="status" role="status" tabindex="-1"></div>
      </form>
    </div>
    <p class="center" style="margin-top:48px">אפשר גם לכתוב ישירות: <a href="mailto:oritelkin@gmail.com" dir="ltr">oritelkin@gmail.com</a></p>
  </div>
</section>
''')

# ---------- נגישות ופרטיות ----------
page('accessibility.html', 'נגישות ופרטיות · אוריתא', 'הצהרת נגישות ומדיניות פרטיות של אתר אוריתא.', '''
<section>
  <div class="wrap narrow stack">
    <h1 class="display">נגישות ופרטיות</h1>
    <h2 id="accessibility">הצהרת נגישות</h2>
    <p>חשוב לי שכל אחד ואחת יוכלו להשתמש באתר בנוחות. האתר נבנה בהתאם להנחיות הנגישות לתכני אינטרנט (WCAG 2.1) ברמה AA, ככל האפשר: הוא מותאם לקוראי מסך ולניווט במקלדת, כולל ניגודיות צבעים מספקת, טקסט חלופי לתמונות ותוויות לכל שדות הטפסים. הוא מותאם גם לטלפונים ולמסכים בכל גודל.</p>
    <p>אם נתקלתם בבעיה כלשהי בגלישה באתר, אשמח לשמוע ולתקן. אפשר לכתוב לי לכתובת <a href="mailto:oritelkin@gmail.com" dir="ltr">oritelkin@gmail.com</a>.</p>
    <p class="caption">הצהרת הנגישות עודכנה בדצמבר 2026.</p>
    <h2 id="privacy">פרטיות</h2>
    <p>כשאתם ממלאים טופס באתר, הפרטים שלכם (שם, טלפון, מייל ותוכן הפנייה) נשמרים בגיליון פרטי בחשבון Google של אורית אלקין, ומשמשים רק כדי לחזור אליכם ולשלוח את מה שביקשתם. הם לא מועברים לאף אחד אחר.</p>
    <p>מי שהצטרפו למסע היומי יקבלו מייל אחד בכל ערב במשך 21 יום, ואפשר להפסיק בכל רגע דרך הקישור שבתחתית כל מייל. כדי לבקש לעיין בפרטים שלכם או למחוק אותם, כתבו לי ואטפל בזה.</p>
    <p>האתר לא משתמש בעוגיות למעקב או לפרסום.</p>
  </div>
</section>
''')
print('ok')
