"""Рерайт текстов: выборка текстовых блоков страницы и подстановка переписанных версий.

Каждый текстовый блок (абзац, пункт списка, ответ FAQ, описание карточки)
идентифицируется хешем исходного HTML. Переписанные версии хранятся в
content/rewrites/<страница>.json как {хеш: новый_html}.
"""
import hashlib, json, pathlib, re, sys
from bs4 import BeautifulSoup, NavigableString

ROOT = pathlib.Path(__file__).resolve().parent.parent
RW = ROOT / "content/rewrites"
BLOCK = {"p", "div", "ul", "ol", "li", "h1", "h2", "h3", "h4", "h5", "table", "section", "form", "nav"}
MIN_LEN = 45


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def key(html):
    return hashlib.md5(norm(html).encode()).hexdigest()[:10]


def segments(soup):
    for el in soup.find_all(True):
        if el.name in {"script", "style", "button", "label", "a", "strong", "h1", "h2", "h3", "h4", "h5"}:
            continue
        if el.find(lambda t: t.name in BLOCK):
            continue
        if el.find_parent(["form", "nav", "table"]) or el.find_parent(class_="breadcrumb"):
            continue
        if not any(isinstance(c, NavigableString) and norm(c) for c in el.children):
            continue
        text = norm(el.get_text(" "))
        if len(text) < MIN_LEN:
            continue
        yield el


HEADS = ["h1", "h2", "h3", "h4", "h5"]


def headings(soup):
    """Заголовки без кнопок и ссылок внутри (вопросы FAQ-аккордеона не трогаем)."""
    for el in soup.find_all(HEADS):
        if el.find(["button", "a"]) or el.find_parent(["form", "nav", "button", "a"]):
            continue
        if el.find_parent(class_="breadcrumb"):
            continue
        if len(norm(el.get_text(" "))) < 8:
            continue
        yield el


def dump(page, heads=False):
    d = json.loads((ROOT / f"src/data/pages/{page}.json").read_text())
    soup = BeautifulSoup(d["html"], "html.parser")
    out = {}
    for el in (headings(soup) if heads else segments(soup)):
        inner = norm(el.decode_contents())
        out[key(inner)] = inner
    return out


def meta(page):
    f = RW / "_meta.json"
    return json.loads(f.read_text()).get(page, {}) if f.exists() else {}


def apply(page, html):
    rw = {}
    for f in (RW / "_common.json", RW / f"{page}.json"):  # общие блоки + блоки страницы
        if f.exists():
            rw.update(json.loads(f.read_text()))
    if not rw:
        return html
    soup = BeautifulSoup(html, "html.parser")
    for el in list(segments(soup)) + list(headings(soup)):
        k = key(el.decode_contents())
        if k in rw:
            el.clear()
            el.append(BeautifulSoup(rw[k], "html.parser"))
    return str(soup)


if __name__ == "__main__":
    segs = dump(sys.argv[1], heads=len(sys.argv) > 2 and sys.argv[2] == "h")
    print(json.dumps(segs, ensure_ascii=False, indent=0))
