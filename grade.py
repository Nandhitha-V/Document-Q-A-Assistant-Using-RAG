import json
import sys
from pathlib import Path

path = sys.argv[1]
results = json.loads(Path(path).read_text(encoding="utf-8"))

for r in results:
    print("\n" + "=" * 70)
    print("Q:", r["question"])
    print("EXPECTED:", r["expected"])
    print("ANSWER:  ", r["answer"])
    choice = ""
    while choice not in ("y", "n"):
        choice = input("Correct? (y/n): ").strip().lower()
    r["correct"] = choice == "y"

Path(path).write_text(json.dumps(results, indent=2), encoding="utf-8")
total = sum(r["correct"] for r in results)
print(f"\nCorrect: {total}/{len(results)}")