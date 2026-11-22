"""Сохраняет переписанные блоки: python3 scripts/rw_save.py <страница> < rewrites.json"""
import json, pathlib, sys
p = pathlib.Path(__file__).resolve().parent.parent / "content/rewrites" / f"{sys.argv[1]}.json"
cur = json.loads(p.read_text()) if p.exists() else {}
cur.update(json.load(sys.stdin))
p.write_text(json.dumps(cur, ensure_ascii=False, indent=1))
print(sys.argv[1], len(cur))
