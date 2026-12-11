import json
from pathlib import Path
from embedder import embed, cosine

def load_index(path="index.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def retrieve(question, index, k=4):
    q_vec = embed([question])[0]
    scored = []
    for record in index:
        score = cosine(q_vec, record["vector"])
        scored.append((score, record))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:k]

if __name__ == "__main__":
    index = load_index()
    while True:
        question = input("\nQuestion (blank to quit): ").strip()
        if not question:
            break
        for score, record in retrieve(question, index):
            print(f"\n[{score:.3f}] {record['source']}")
            print(record["text"][:300])