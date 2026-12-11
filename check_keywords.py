import json
from pathlib import Path

tests = json.loads(Path("test_set.json").read_text(encoding="utf-8"))
docs = {p.name: p.read_text(encoding="utf-8").lower() for p in Path("docs").glob("*.txt")}

for t in tests:
    kw = t.get("keyword", "").lower()
    if not kw:
        print("NO KEYWORD :", t["question"])
        continue
    found_in = [name for name, text in docs.items() if kw in text]
    status = "FOUND  " if found_in else "MISSING"
    print(status, kw, "->", found_in)