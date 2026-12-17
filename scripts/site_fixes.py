"""Правки клиники от 17.12.2026: врачи, цены, формулировки.

Вызывается из extract.py после rewrite_lib.apply и photos.apply.
- на сайте только реальные специалисты (Абредж, Гришко, Котов, Гаврилова, Кулинчик):
  шаблонный Болотов заменён на Гришко И. В., шаблонная команда в «О клинике» — на реальную;
- цены: кодирование от 7 000 ₽, приём психиатра / психиатра-нарколога 5 000 ₽,
  психиатр-нарколог к.м.н. 6 000 ₽, консилиум специалистов 15 000 ₽;
- «Лечение наркомании» → «Лечение других видов зависимостей».
"""
import re

IMG = "/img/storage/app/media/specialisty/"
GRISHKO = dict(name="Гришко Ирина Валерьевна", spec="Нарколог, психиатр", exp="Стаж 35 лет",
               photo="grishko.jpg",
               bio="Нарколог высшей категории, стаж 35 лет. Занимается комплексным лечением зависимостей и профилактикой срывов.")
KOTOV_PHOTO = "kotov.jpg"

TEAM = [  # (фото, ФИО, специальность, стаж)
    ("abredzh.jpg", "Абредж Мариета Шамсудиновна", "Главный врач, терапевт", "Стаж 7 лет"),
    ("grishko.jpg", "Гришко Ирина Валерьевна", "Нарколог, психиатр", "Стаж 35 лет"),
    ("kotov.jpg", "Котов Константин Николаевич", "Руководитель, клинический психолог", "Стаж 13 лет"),
    ("gavrilova.jpg", "Гаврилова Ульяна Владимировна", "Медицинская сестра", "Стаж 10 лет"),
    ("kulinchik.jpg", "Кулинчик Диана Александровна", "Медицинская сестра", "Стаж 7 лет"),
]


def _img(file, alt, w=302, h=340):
    return f'<img src="{IMG}{file}" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async">'


def _sub(html, pat, repl, count=0, need=True):
    new, n = re.subn(pat, repl, html, count=count, flags=re.S)
    if need:
        assert n, f"site_fixes.py: не найдено {pat[:80]}"
    return new


def price(html, label, value, old):
    """Цена в ближайшем после названия услуги элементе с классом *price*; old — ожидаемая прежняя цена."""
    pat = rf'({re.escape(label)}</(?:strong|span|h3|div|td)>(?:(?!</section>).){{0,700}}?class="[^"]*price[^"]*">)([^<]*)'
    m = re.search(pat, html, flags=re.S)
    assert m and m.group(2).strip() == old, f"site_fixes.py: {label}: {m and m.group(2)!r} вместо {old!r}"
    return html[:m.start(2)] + value + html[m.end(2):]


def doctors(html):
    g = GRISHKO
    # карточка шаблонного «Болотова» → Гришко И. В.
    html = re.sub(
        r'<div class="doctor-card__placeholder"><i class="bi bi-person"></i></div>'
        r'(\s*</div>\s*<div class="doctor-card__body">\s*<h3 class="doctor-card__name">)Болотов Михаил Владимирович'
        r'(</h3>\s*<span class="doctor-card__specialty">)[^<]*(</span>\s*<span class="doctor-card__category">)[^<]*',
        lambda m: (f'<div class="doctor-card__placeholder">{_img(g["photo"], g["name"] + ", " + g["spec"].lower())}</div>'
                   f'{m.group(1)}{g["name"]}{m.group(2)}{g["spec"]}{m.group(3)}{g["exp"]}'),
        html, flags=re.S)
    # блок «Автор страницы»
    html = re.sub(
        r'<div class="author-block__photo"><i class="bi bi-person"></i></div>(.*?author-block__name">)Болотов Михаил Владимирович'
        r'(</h3>\s*<span class="author-block__title">)[^<]*(</span>\s*<p class="author-block__bio">)[^<]*',
        lambda m: (f'<div class="author-block__photo">{_img(g["photo"], g["name"], 84, 84)}</div>{m.group(1)}{g["name"]}'
                   f'{m.group(2)}{g["spec"]}{m.group(3)}{g["bio"]}'),
        html, flags=re.S)
    html = re.sub(
        r'<div class="author-block__photo"><i class="bi bi-person"></i></div>(?=.{0,400}?author-block__name">Котов)',
        f'<div class="author-block__photo">{_img(KOTOV_PHOTO, "Котов Константин Николаевич", 84, 84)}</div>',
        html, flags=re.S)
    assert "Болотов" not in html, "site_fixes.py: остался Болотов"
    return html


def team_okl(html):
    cards = "".join(
        f'<div class="col-lg col-md-4 col-6" data-aos="fade-up"><div class="doctor-card"><div class="doctor-card__photo">'
        f'<div class="doctor-card__placeholder">{_img(ph, f"{n}, {s.lower()}")}</div></div>'
        f'<div class="doctor-card__body"><h3 class="doctor-card__name">{n}</h3><span class="doctor-card__specialty">{s}</span>'
        f'<span class="doctor-card__category">{e}</span></div></div></div>'
        for ph, n, s, e in TEAM)
    html = _sub(html, r'(<section[^>]*id="team">.*?<div class="row g-4 mt-2">).*?(</div>\s*<div class="text-center mt-4">)',
                lambda m: m.group(1) + cards + m.group(2), 1)
    return _sub(html, r'(id="team">.*?section__description">)[^<]*',
                lambda m: m.group(1) + "Врачи, клинический психолог и медицинские сёстры клиники.", 1)


NARKO = [  # «Лечение наркомании» → «Лечение других видов зависимостей»
    (r"Лечение наркомании", "Лечение других видов зависимостей"),
    (r"лечение наркомании", "лечение других видов зависимостей"),
    (r"лечения наркомании", "лечения других видов зависимостей"),
    (r"лечении наркомании", "лечении других видов зависимостей"),
    (r"Как мы лечим наркоманию", "Как мы лечим другие виды зависимостей"),
]


def wording(html):
    for a, b in NARKO:
        html = html.replace(a, b)
    return html


CONSULT = "5 000 ₽"
PRICES = {  # страница: [(услуга, было, стало)]
    "index": [("Кодирование от алкогольной зависимости", "от 5 000 ₽", "от 7 000 ₽"),
              ("Приём психиатра-нарколога", "от 4 000 ₽", CONSULT)],
    "kodirovanie": [("Медикаментозное кодирование", "от 5 000 ₽", "от 7 000 ₽")],
    "kompleksnoe-lechenie-alkogolizma": [("Кодирование в составе программы", "от 5 000 ₽", "от 7 000 ₽"),
                                         ("Первичная консультация нарколога и психолога", "от 4 000 ₽", CONSULT)],
    "kodirovanie-vivitrolom": [("Консультация нарколога", "от 2 500 ₽", CONSULT)],
    "kodirovanie-dovzhenko": [("Консультация нарколога", "от 2 500 ₽", CONSULT)],
    "podshivka-espiral-torpedo": [("Консультация нарколога", "от 2 500 ₽", CONSULT)],
    "raskodirovanie": [("Консультация нарколога", "от 2 500 ₽", CONSULT)],
    "ubod": [("Консультация нарколога и анестезиолога", "от 2 500 ₽", CONSULT)],
    "konsultaciya-narkologa": [("Консультация в клинике", "от 2 500 ₽", CONSULT)],
    "vyvod-iz-zapoya-v-stacionare": [("Консультация психиатра-нарколога", "от 3 000 ₽", CONSULT)],
    "ceny": [("Кодирование от алкоголизма", "уточняется на консультации", "от 7 000 ₽"),
             ("Консультация нарколога", "уточняется на консультации", CONSULT),
             ("Первичная консультация врача-психиатра", "от 4 000 ₽", CONSULT),
             ("Первичная консультация врача-психиатра, к.м.н.", "от 5 000 ₽", "6 000 ₽"),
             ("Консилиум специалистов", "от 8 000 ₽", "15 000 ₽")],
}


def prices(stem, html):
    for label, old, new in PRICES.get(stem, []):
        html = price(html, label, new, old)
    if stem == "ceny":
        html = _sub(html, r"<strong>Первичная консультация врача-психиатра</strong>",
                    "<strong>Приём врача-психиатра или психиатра-нарколога</strong>", 1)
        html = _sub(html, r"<strong>Первичная консультация врача-психиатра, к.м.н.</strong>",
                    "<strong>Приём психиатра-нарколога, кандидата медицинских наук</strong>", 1)
        html = _sub(html, r"Первичная консультация психиатра стоит\s*(<[^>]+>)?\s*от 4 000 ₽\s*(</[^>]+>)?\s*\(50–60 минут\), повторная — от 3 000 ₽, консультация психиатра, к\.м\.н\. — от 5 000 ₽\.",
                    lambda m: (f"Приём психиатра или психиатра-нарколога стоит {m.group(1) or ''}5 000 ₽{m.group(2) or ''} (50–60 минут), "
                               "повторная консультация — от 3 000 ₽, приём психиатра-нарколога, кандидата медицинских наук, — 6 000 ₽."), 1)
    return html


SERVICE = ('<div class="col-auto"><span class="doctor-profile__service">{name} - <strong>{price}</strong></span></div>')


def specialists(html):
    """Цены приёма в профилях врачей: Гришко 5 000 ₽ (не к.м.н.), у кого цены не было — добавлены."""
    html = _sub(html, r'(Первичная консультация - <strong>)6 000 ₽', r"\g<1>5 000 ₽", 1)
    html = _sub(html, r'(Повторная консультация - <strong>)(</strong>)', r"\1от 3 000 ₽\2", 1)
    block = ('<div class="doctor-profile__services"><h3 class="doctor-profile__section-title">Приём ведёт:</h3>'
             '<div class="row g-2">' + SERVICE.format(name="Первичная консультация", price="5 000 ₽")
             + SERVICE.format(name="Повторная консультация", price="от 3 000 ₽") + '</div></div>')
    btn = ('<a class="btn btn-accent" href="#appointment"><i class="bi bi-calendar-check"></i> Записаться к врачу</a>')
    # у Абредж М. Ш. (главный врач) блока цен не было
    return _sub(html, r'(Абредж Мариета Шамсудиновна</h.*?</ul>\s*</div>\s*)(<div class="doctor-profile__actions">)',
                lambda m: m.group(1) + block + m.group(2) + btn, 1)


def apply(stem, html):
    html = doctors(html)
    if stem == "specialisty":
        html = specialists(html)
    if stem == "o-klinike":
        html = team_okl(html)
    html = prices(stem, html)
    return wording(html)
