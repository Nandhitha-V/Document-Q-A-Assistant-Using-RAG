import json
import sys
from pathlib import Path
from retrieve import load_index, retrieve
from rag import answer

out_file = sys.argv[1] if len(sys.argv) > 1 else "results.json"

index = load_index()
tests = json.loads(Path("test_set.json").read_text(encoding="utf-8"))

results = []
hit1 = hit4 = 0
n_answerable = 0
for t in tests:
    keyword = t.get("keyword")
    answerable = t.get("answerable", True) and isinstance(keyword, str) and keyword != ""
    in_top1 = in_top4 = None
    if answerable:
        n_answerable += 1
        hits = retrieve(t["question"], index, k=4)
        keyword = keyword.lower()
        in_top1 = keyword in hits[0][1]["text"].lower()
        in_top4 = any(keyword in rec["text"].lower() for _, rec in hits)
        hit1 += in_top1
        hit4 += in_top4
    elif t.get("answerable", True):
        print("WARNING: no usable keyword for:", t["question"])
    reply, sources = answer(t["question"], index)
    results.append({
        "question": t["question"], "expected": t["expected"],
        "answer": reply, "sources": sources,
        "retrieved_top1": in_top1, "retrieved_top4": in_top4,
    })
    print(t["question"], "| top1:", in_top1, "| top4:", in_top4)
    Path(out_file).write_text(json.dumps(results, indent=2), encoding="utf-8")

print(f"\nRetrieval hit@1: {hit1}/{n_answerable}  hit@4: {hit4}/{n_answerable}")