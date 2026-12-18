"""Extract page content from the original santaramed.ru HTML dump (source/pages)
into src/data/pages/*.json for the new Astro site."""
import json, re, pathlib, hashlib, datetime as dt
from bs4 import BeautifulSoup
import rewrite_lib
import photos
import site_fixes
import license

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "source/pages", ROOT / "src/data/pages"
OUT.mkdir(parents=True, exist_ok=True)

# links that are 404 on the original site -> closest existing page
REMAP = {
    r"/chto-my-lechim/[^\"#]+": "/chto-my-lechim/",
    r"/kodirovanie-ot-alkogolizma/": "/kodirovanie/",
    r"/lechenie-narkoticheskoy-zavisimosti/": "/narkomania/",
    r"/konsultaciya-psihiatra/": "/chto-my-lechim/",
    r"/o-klinike/licenzii/": "/o-klinike/#license",
    r"/o-klinike/otzyvy/": "/o-klinike/",
    r"/soglasie-na-obrabotku-pd/": "/soglasie-na-obrabotku-pdn/",
    r"/sozavisimost/": "/pomoshch-sozavisimym/",
    r"/blog/[^\"#]+": "/blog/",
    r"/promo/vyvod-iz-zapoya/": "/vyvod-iz-zapoya-na-domu/",
    r"/specialisty/[^\"#]+": "/specialisty/",
    r"/(abstinentnyy-sindrom|alkogolnaya-zavisimost|alkogolnyy-deliriy)/": "/chto-my-lechim/",
    r"/uslugi/vyzov-psihiatra-na-dom/": "/chto-my-lechim/",
    r"/pacientam/[^\"#]+": "/o-klinike/",
}

CONSENT = """<div class="form-consent mb-4">
  <div class="form-check"><input class="form-check-input" type="checkbox" id="{p}-privacy" name="privacy" required>
    <label class="form-check-label" for="{p}-privacy">Я ознакомлен(а) с <a href="/politika-konfidencialnosti/" target="_blank" rel="noopener">политикой конфиденциальности</a></label></div>
  <div class="form-check"><input class="form-check-input" type="checkbox" id="{p}-pdn" name="consent" required>
    <label class="form-check-label" for="{p}-pdn">Даю <a href="/soglasie-na-obrabotku-pdn/" target="_blank" rel="noopener">согласие на обработку</a> своих персональных данных</label></div>
</div>"""

MAX_BTN = ('<a href="https://max.ru/349370185" class="btn btn-outline-primary btn-sm btn-max" target="_blank" rel="noopener">'
           '<img src="/icons/max.svg" alt="" width="18" height="18"> MAX</a>')

BLOG_DATES = [("2026-11-12", "12 ноября 2026"), ("2026-10-28", "28 октября 2026"), ("2026-10-14", "14 октября 2026")]


def page_dates(slug):
    """Стабильные даты для страницы: публикация в октябре, обновление в ноябре 2026."""
    n = int(hashlib.md5(slug.encode()).hexdigest(), 16)
    pub = dt.date(2026, 10, 1) + dt.timedelta(days=n % 28)
    upd = dt.date(2026, 11, 2) + dt.timedelta(days=(n >> 8) % 18)
    return pub, upd


def meta(h, name, attr="name"):
    m = re.search(rf'<meta[^>]+{attr}="{name}"[^>]+content="([^"]*)"', h)
    return m.group(1) if m else ""

for f in sorted(SRC.glob("*.html")):
    h = f.read_text(encoding="utf-8")
    title = re.search(r"<title>(.*?)</title>", h, re.S).group(1).strip()
    main = re.search(r"<main[^>]*>(.*)</main>", h, re.S).group(1)
    main = re.sub(r"<!--.*?-->", "", main, flags=re.S)
    main = re.sub(r"<script.*?</script>", "", main, flags=re.S)
    # lazy images -> real src
    main = re.sub(r'src="data:image[^"]*"\s+data-src="([^"]+)"', r'src="\1" loading="lazy"', main)
    main = main.replace("https://santaramed.ru/", "/")
    main = re.sub(r'(src|href)="/(themes|storage)/', r'\1="/img/\2/', main)
    for pat, rep in REMAP.items():
        main = re.sub(rf'href="{pat}"', f'href="{rep}"', main)
    main = main.replace('action="#" method="POST"', 'data-lead-form')
    main = re.sub(r'<div class="map-placeholder">.*?</div>',
                  '<iframe src="https://yandex.ru/map-widget/v1/?oid=89206806560&amp;z=15" title="СантараМед на карте" loading="lazy" allowfullscreen></iframe>',
                  main, flags=re.S)
    main = re.sub(r"\n\s*\n+", "\n", main)
    slug = "" if f.stem == "index" else f.stem
    pub, upd = page_dates(f.stem)
    # две галочки согласия в каждой форме
    forms = iter(range(100))
    main = re.sub(r'<div class="form-check[^"]*">.*?</label>\s*</div>',
                  lambda m: CONSENT.format(p=f"{f.stem}-{next(forms)}"), main, flags=re.S)
    bd = iter(BLOG_DATES)
    main = re.sub(r'datetime="20\d\d-\d\d-\d\d">[^<]+',
                  lambda m: (lambda d: f'datetime="{d[0]}">{d[1]}')(next(bd)), main)
    # даты публикации и обновления
    main = re.sub(r'(<div class="author-block__dates">).*?(</div>)',
                  lambda m: (f'{m.group(1)}<i class="bi bi-calendar3"></i> Опубликовано: <time datetime="{pub}">{pub:%d.%m.%Y}</time>'
                             f'<br><i class="bi bi-pencil-square"></i> Обновлено: <time datetime="{upd}">{upd:%d.%m.%Y}</time>{m.group(2)}'),
                  main, flags=re.S)
    # MAX рядом с Telegram
    main = re.sub(r'(<a href="https://t.me/santaramed_krasnodar" class="btn[^"]*"[^>]*>.*?</a>)',
                  lambda m: m.group(1) + MAX_BTN, main, flags=re.S)
    og = meta(h, "og:image", "property").replace("https://santaramed.ru/", "/")
    og = re.sub(r"^/(themes|storage)/", r"/img/\1/", og)
    # переписанные (уникализированные) тексты из content/rewrites/
    main = rewrite_lib.apply(f.stem, main)
    # реальные фото клиники вместо заглушек (scripts/photos.py)
    main = photos.apply(f.stem, main)
    # правки клиники 17.12: врачи, цены, формулировки (scripts/site_fixes.py)
    main = site_fixes.apply(f.stem, main)
    # лицензия по выписке из реестра от 16.10.2026 (scripts/license.py)
    main = license.apply(f.stem, main)
    # вопросы-ответы для микроразметки FAQPage
    soup = BeautifulSoup(main, "html.parser")
    clean = lambda el: re.sub(r"\s+", " ", el.get_text(" ")).replace(" ,", ",").replace(" .", ".").strip()
    faq = []
    for it in soup.select(".accordion-item, .faq-accordion__item"):
        q = it.select_one(".accordion-button, .faq-accordion__question")
        a = it.select_one(".accordion-body, .faq-accordion__answer")
        if q and a:
            faq.append({"q": clean(q), "a": clean(a)})
    crumbs = [(clean(li), (li.a["href"] if li.a else None)) for li in soup.select(".breadcrumb-item")]
    m = rewrite_lib.meta(f.stem)  # переписанные title/description
    title = m.get("title", title)
    desc = m.get("description", meta(h, "description"))
    data = dict(faq=faq, crumbs=crumbs, published=str(pub), modified=str(upd), slug=slug, title=title.replace("&quot;", "\""),
                description=desc, ogImage=og, html=main.strip())
    (OUT / f"{f.stem}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f.stem, len(main))
