# СантараМед — новый сайт (черновик)

Статический сайт на [Astro](https://astro.build). Структура и тексты перенесены с santaramed.ru, дизайн новый.

- `source/pages/` — исходный HTML страниц santaramed.ru (снимок от 21.11.2026)
- `public/img/` — фото и документы с исходного сайта
- `scripts/extract.py` — переносит контент из `source/` в `src/data/pages/*.json`
- `src/styles/theme.css` — новое оформление
- `src/components/` — шапка, меню, подвал

```bash
npm install
npm run dev        # локально: http://localhost:4321
python3 scripts/extract.py   # после правок в source/
```

Публикация: GitHub Actions → GitHub Pages при каждом push в `main`.
На время черновика стоит `noindex`, чтобы поисковики не считали сайт дублем.
Заявки с формы пока уходят в WhatsApp клиники (на статическом хостинге нет сервера).
