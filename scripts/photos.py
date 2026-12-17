"""Реальные фото клиники (public/img/clinic/) вместо заглушек-иконок.

Исходники присланы клиникой 17.12.2026; обработаны в webp (кадрирование,
на фото с парковкой заблюрен госномер, ёлка на ресепшене и плакат ГО
обрезаны). Вызывается из extract.py после rewrite_lib.apply.
"""
import re

# имя файла: (ширина, высота, alt)
PHOTOS = {
    "fasad": (1200, 1000, "Фасад клиники «Сантара Мед»: вывеска, входная группа с пандусом и лестницей"),
    "fasad-parkovka": (1400, 1050, "Здание клиники «Сантара Мед» и парковка перед входом"),
    "resepshen": (485, 360, "Стойка ресепшена в холле клиники"),
    "zona-ozhidaniya": (1200, 483, "Зона ожидания: два дивана и столик с антисептиком"),
    "kabinet-vracha": (960, 720, "Кабинет приёма врача: рабочий стол, стулья для пациента, кушетка и ростомер"),
    "procedurnyj": (960, 720, "Процедурный кабинет: кушетка и столик с аппаратом ЭКГ"),
    "procedurnyj-2": (1100, 825, "Кабинет с медицинской кушеткой для процедур"),
    "palata-1": (1100, 825, "Одноместная палата стационара: кровать, кресло, капельная стойка, умывальник"),
    "palata-2": (1100, 825, "Палата стационара с телевизором и капельной стойкой"),
    "palata-3": (1100, 825, "Светлая палата с панорамным окном, кроватью и креслом"),
    "dver-palaty": (1100, 825, "Дверь палаты №5 в отделении стационара"),
    "koridor": (1100, 825, "Коридор отделения стационара с палатами"),
    "holl": (1100, 825, "Холл отделения с кулером для воды"),
}


def img(name, cls="", eager=False):
    w, h, alt = PHOTOS[name]
    c = f' class="{cls}"' if cls else ""
    load = "" if eager else ' loading="lazy"'
    return (f'<img src="/img/clinic/{name}.webp" alt="{alt}" width="{w}" height="{h}"'
            f'{load} decoding="async"{c}>')


def tile(name, caption, extra=""):
    return (f'<div class="gallery-placeholder gallery-photo{extra}">{img(name)}'
            f'<span class="gallery-photo__cap">{caption}</span></div>')


def _sub(html, pattern, repl, count=0):
    new, n = re.subn(pattern, repl, html, count=count, flags=re.S)
    assert n, f"photos.py: не найдено {pattern[:70]}"
    return new


def _ph(label, cls="gallery-placeholder"):
    """Заглушка вида <div class="gallery-placeholder ..."><i ...></i><span>label</span></div>."""
    return rf'<div class="({cls}[^"]*)"[^>]*>\s*<i class="bi [^"]*"></i>\s*<span>{label}</span>\s*</div>'


KOTOV = ('<div class="doctor-card__placeholder"><img src="/img/storage/app/media/specialisty/kotov.jpg" '
         'alt="Котов Константин Николаевич, руководитель клиники, клинический психолог" width="302" height="340" '
         'loading="lazy" decoding="async"></div>')

LICENSES = ('<div class="license-placeholder"><img class="img-fluid" src="/img/storage/app/media/license/'
            'license-narkology-krasnodar-{n}.jpg" alt="{alt}" width="196" height="261" loading="lazy"></div>')


def apply(stem, html):
    # фото руководителя вместо силуэта во всех карточках «Котов К. Н.»
    html = re.sub(r'<div class="doctor-card__placeholder"><i class="bi bi-person"></i></div>'
                  r'(?=\s*</div>\s*<div class="doctor-card__body">\s*<h3 class="doctor-card__name">\s*Котов)',
                  KOTOV, html)

    if stem == "o-klinike":
        for label, name, cap in [
            ("Фасад клиники", "fasad", "Фасад клиники"),
            ("Рецепция", "resepshen", "Ресепшен"),
            ("Кабинет врача", "kabinet-vracha", "Кабинет врача"),
            ("Палата", "palata-1", "Палата стационара"),
            ("Зона отдыха", "zona-ozhidaniya", "Зона ожидания"),
        ]:
            html = _sub(html, _ph(label), tile(name, cap), 1)
        more = "".join(f'<div class="col-lg-4 col-6">{tile(n, c)}</div>' for n, c in [
            ("procedurnyj", "Процедурный кабинет"), ("koridor", "Коридор отделения"), ("holl", "Холл")])
        html = _sub(html, _ph("Территория") + r"\s*</div>",
                    tile("fasad-parkovka", "Вход и парковка") + "</div>" + more, 1)

    elif stem == "statsionar":
        html = _sub(html, _ph("Палата"), tile("palata-3", "Палата"), 1)
        html = _sub(html, _ph("Зона отдыха"), tile("zona-ozhidaniya", "Зона ожидания"), 1)
        html = _sub(html, _ph("Общий вид"), lambda m: tile("koridor", "Отделение", " gallery-placeholder--wide"), 1)
        # двухместной и VIP-палаты на присланных фото нет: для «Стандарт» — дверь палаты,
        # VIP остаётся заглушкой до отдельной съёмки
        html = _sub(html, _ph("Стандартная палата"), lambda m: f'<div class="gallery-placeholder">{img("dver-palaty")}</div>', 1)
        html = _sub(html, _ph("Индивидуальная палата"), lambda m: f'<div class="gallery-placeholder">{img("palata-2")}</div>', 1)

    elif stem == "index":
        html = _sub(html, _ph("Кабинет"), lambda m: f'<div class="gallery-placeholder">{img("kabinet-vracha", "rounded-3")}</div>', 1)

    elif stem == "reabilitacia":
        for label, name in [("Стандарт", "kabinet-vracha"), ("Популярный", "procedurnyj-2"), ("VIP", "palata-1")]:
            html = _sub(html, r'<div class="room-card__placeholder"><i class="bi bi-door-open"></i></div>'
                              rf'(\s*<span class="room-card__label[^"]*">{label}</span>)',
                        lambda m, n=name: img(n) + m.group(1), 1)

    elif stem == "ceny":
        html = _sub(html, r'<div class="license-placeholder">\s*<i class="bi bi-file-earmark-text"></i>\s*<small>Лицензия</small>\s*</div>',
                    lambda m: LICENSES.format(n=1, alt="Лицензия на медицинскую деятельность, страница 1"), 1)
        html = _sub(html, r'<div class="license-placeholder">\s*<i class="bi bi-file-earmark-text"></i>\s*<small>Приложение</small>\s*</div>',
                    lambda m: LICENSES.format(n=2, alt="Приложение к лицензии на медицинскую деятельность"), 1)

    elif stem == "kontakty":
        photos = ('<div class="row g-3 mt-3" data-aos="fade-up">'
                  f'<div class="col-md-6">{tile("fasad-parkovka", "Парковка у входа")}</div>'
                  f'<div class="col-md-6">{tile("fasad", "Вход в клинику: пандус и лестница")}</div></div>')
        html = _sub(html, r'(id="how-to-get">.*?</div>\s*</div>\s*</div>)(\s*<div class="content-highlight)',
                    lambda m: m.group(1) + photos + m.group(2), 1)
    return html
