import time
from embedder import embed, cosine
from retrieve import load_index

index = load_index()
q = "When was Chandrayaan-3 launched?"

t0 = time.perf_counter(); qv = embed([q])[0]; t1 = time.perf_counter()
scores = [cosine(qv, r["vector"]) for r in index]; t2 = time.perf_counter()
print(f"embed question: {t1 - t0:.2f} s")
print(f"cosine over {len(index)} chunks: {t2 - t1:.3f} s")