"""Extract page content from the original santaramed.ru HTML dump (source/pages)
into src/data/pages/*.json for the new Astro site."""
import json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "source/pages", ROOT / "src/data/pages"
OUT.mkdir(parents=True, exist_ok=True)

# links that are 404 on the original site -> closest existing page
REMAP = {
    r"/chto-my-lechim/[^\"#]+": "/chto-my-lechim/",
    r"/kodirovanie-ot-alkogolizma/": "/kodirovanie/",
    r"/lechenie-narkoticheskoy-zavisimosti/": "/narkomania/",
    r"/konsultaciya-psihiatra/": "/chto-my-lechim/",
    r"/o-klinike/(otzyvy|licenzii)/": "/o-klinike/",
    r"/soglasie-na-obrabotku-pd/": "/soglasie-na-obrabotku-pdn/",
    r"/sozavisimost/": "/pomoshch-sozavisimym/",
    r"/blog/[^\"#]+": "/blog/",
    r"/promo/vyvod-iz-zapoya/": "/vyvod-iz-zapoya-na-domu/",
    r"/specialisty/[^\"#]+": "/specialisty/",
    r"/(abstinentnyy-sindrom|alkogolnaya-zavisimost|alkogolnyy-deliriy)/": "/chto-my-lechim/",
    r"/uslugi/vyzov-psihiatra-na-dom/": "/chto-my-lechim/",
    r"/pacientam/[^\"#]+": "/o-klinike/",
}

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
    og = meta(h, "og:image", "property").replace("https://santaramed.ru/", "/")
    og = re.sub(r"^/(themes|storage)/", r"/img/\1/", og)
    data = dict(slug=slug, title=title.replace("&quot;", "\""),
                description=meta(h, "description"), ogImage=og, html=main.strip())
    (OUT / f"{f.stem}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f.stem, len(main))
