from embedder import embed
import json
from pathlib import Path
from chunker_sentences import chunk_text

CHUNK_SIZE = 600
OVERLAP = 250


records = []
for path in sorted(Path("docs").glob("*.txt")):
    text = path.read_text(encoding="utf-8")
    pieces = chunk_text(text, CHUNK_SIZE, OVERLAP)
    print(path.name, len(pieces), "chunks")
    for i in range(0, len(pieces), 32):
        batch = pieces[i:i + 32]
        vectors = embed(batch)
        for piece, vec in zip(batch, vectors):
            records.append({"source": path.name, "text": piece, "vector": vec})

Path("index.json").write_text(json.dumps(records), encoding="utf-8")
print("saved", len(records), "chunks")