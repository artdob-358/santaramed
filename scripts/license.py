"""Лицензия клиники по выписке из реестра лицензий от 16.10.2026 (прислана 18.12.2026).

Вызывается из extract.py последним шагом (после site_fixes.apply).
- лицензия Л041-01168-01/06023722 от 13.08.2026, выдана Министерством здравоохранения
  Республики Адыгея (не Росздравнадзором), переоформлена приказом № 786 от 16.10.2026;
- сама выписка: public/docs/vypiska-iz-reestra-licenziy.pdf, страницы — public/img/license/vypiska-{1,2}.webp;
- блоки «Лицензия» на главной, в ценах и контактах показывают выписку и ведут на /o-klinike/#license,
  где теперь есть раздел с полными сведениями и перечнем лицензированных работ;
- почтовый индекс по лицензии 385140 (на старом сайте был 385100).
"""
import re

NUMBER = "Л041-01168-01/06023722"
DATE = "13.08.2026"
ISSUER = "Министерство здравоохранения Республики Адыгея"
ISSUER_GEN = "Министерства здравоохранения Республики Адыгея"
PDF = "/docs/vypiska-iz-reestra-licenziy.pdf"

WORKS = [  # (условия оказания помощи, работы и услуги) — п. 8 выписки
    ("Амбулаторно, доврачебная помощь", "сестринское дело, функциональная диагностика"),
    ("Амбулаторно, врачебная помощь", "терапия"),
    ("Амбулаторно, специализированная помощь",
     "психиатрия, психиатрия-наркология, психотерапия, организация здравоохранения и общественное здоровье, эпидемиология"),
    ("Дневной стационар", "психиатрия-наркология"),
    ("Круглосуточный стационар", "психиатрия-наркология, сестринское дело"),
]


def _sub(html, pat, repl, count=0):
    new, n = re.subn(pat, repl, html, count=count, flags=re.S)
    assert n, f"license.py: не найдено {pat[:80]}"
    return new


def thumbs(col="col-6"):
    out = ['<div class="row g-3 license-docs">']
    for n, cap in ((1, "Выписка, стр. 1"), (2, "Выписка, стр. 2")):
        out.append(
            f'<div class="{col}"><a class="license-placeholder license-doc" href="{PDF}" target="_blank" rel="noopener" '
            f'title="Открыть выписку из реестра лицензий (PDF)">'
            f'<img class="img-fluid" src="/img/license/vypiska-{n}.webp" '
            f'alt="Выписка из реестра лицензий ООО «СантараМед», страница {n}" width="900" height="1197" loading="lazy" decoding="async">'
            f'<small>{cap}</small></a></div>')
    out.append('</div>')
    return "\n".join(out)


PDF_BTN = (f'<a class="btn btn-outline-primary btn-sm" href="{PDF}" target="_blank" rel="noopener">'
           '<i class="bi bi-file-earmark-pdf"></i> Выписка из реестра (PDF)</a>')
MORE_BTN = ('<a class="btn btn-outline-primary btn-sm" href="/o-klinike/#license">'
            'Подробнее о лицензии <i class="bi bi-arrow-right"></i></a>')
SHORT = (f'<p>Медицинская деятельность ООО «СантараМед» ведётся по лицензии {ISSUER_GEN}: '
         'психиатрия-наркология амбулаторно, в дневном и круглосуточном стационаре, а также психиатрия, психотерапия и терапия.</p>\n'
         f'<p class="text-muted">Лицензия № {NUMBER} от {DATE} г.</p>\n'
         f'<div class="d-flex flex-wrap gap-2 mt-2">{PDF_BTN}{MORE_BTN}</div>')


def section_okl():
    rows = "\n".join(f'<tr><td>{a}:</td><td>{b}</td></tr>' for a, b in [
        ("Номер лицензии", NUMBER),
        ("Дата предоставления", f"{DATE} г."),
        ("Лицензирующий орган", ISSUER),
        ("Статус", "действует"),
        ("Вид деятельности", "медицинская деятельность"),
        ("Лицензиат", "ООО «СантараМед», ОГРН 1260100000115, ИНН 0100014335"),
        ("Адрес оказания услуг", "385140, Республика Адыгея, Тахтамукайский район, пгт Яблоновский, ул. Дорожная, 1/4"),
    ])
    works = "\n".join(f'<li><strong>{a}:</strong> {b}.</li>' for a, b in WORKS)
    return f'''<section class="section section--light" id="license">
<div class="container">
<div class="section__header text-center" data-aos="fade-up">
<span class="section__label">Документы</span>
<h2 class="section__title">Лицензия на медицинскую деятельность</h2>
</div>
<div class="row g-4 mt-2 align-items-start">
<div class="col-lg-7" data-aos="fade-right">
<table class="legal-table">
{rows}
</table>
<h3 class="h5 mt-4 mb-3">Работы и услуги по лицензии</h3>
<ul class="license-works">
{works}
</ul>
<p class="text-muted small mt-3">Сведения приведены по выписке из реестра лицензий по состоянию на 16.10.2026 г.
(приказ лицензирующего органа № 786 от 16.10.2026, выдача лицензии — приказ № 625 от {DATE}).</p>
<div class="mt-2">{PDF_BTN}</div>
</div>
<div class="col-lg-5" data-aos="fade-left">
{thumbs()}
</div>
</div>
</div>
</section>
'''


def apply(stem, html):
    # лицензию выдал Минздрав Республики Адыгея, а не Росздравнадзор
    html = re.sub(r"лицензи(я|и) Росздравнадзора", lambda m: f"лицензи{m.group(1)} {ISSUER_GEN}", html)
    html = html.replace("385100", "385140")

    if stem == "index":
        html = _sub(html, r'(<section[^>]*id="licenses">.*?<h2[^>]*>.*?</h2>).*?(</div>\s*<div class="col-lg-6" data-aos="fade-left">).*?(</div>\s*</div>\s*</div>\s*</section>)',
                    lambda m: m.group(1) + "\n" + SHORT + "\n" + m.group(2) + "\n" + thumbs() + "\n" + m.group(3), 1)
    elif stem == "ceny":
        html = _sub(html, r'(<section[^>]*id="license">.*?<h2[^>]*>.*?</h2>).*?(</div>\s*<div class="col-lg-4" data-aos="fade-left">).*?(</div>\s*</div>\s*</div>\s*</section>)',
                    lambda m: m.group(1) + "\n" + SHORT + "\n" + m.group(2) + "\n" + thumbs() + "\n" + m.group(3), 1)
    elif stem == "kontakty":
        html = _sub(html, r'(<tr><td>Юридический адрес:</td><td>)[^<]*(</td></tr>)',
                    lambda m: m.group(1) + "385140, Республика Адыгея, Тахтамукайский район, пгт Яблоновский, ул. Дорожная, 1/4" + m.group(2)
                    + f'\n<tr><td>Лицензия:</td><td>№ {NUMBER} от {DATE} г., выдана Министерством здравоохранения Республики Адыгея</td></tr>', 1)
        html = _sub(html, r'(<h2 class="h4 mb-3">)Лицензии(</h2>)\s*<div class="row g-3">.*?</div>\s*</div>\s*</div>\s*<a [^>]*>\s*Все документы <i class="bi bi-arrow-right"></i>\s*</a>',
                    lambda m: m.group(1) + "Лицензия" + m.group(2) + "\n" + thumbs() +
                    f'\n<div class="d-flex flex-wrap gap-2 mt-3">{PDF_BTN}{MORE_BTN}</div>', 1)
    elif stem == "o-klinike":
        html = _sub(html, r'(?=<section class="section section--white" id="contacts">)', lambda m: section_okl(), 1)
    return html
