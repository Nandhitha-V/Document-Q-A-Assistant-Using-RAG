import time
from retrieve import load_index, retrieve
from rag import generate

index = load_index()
q = "When was Chandrayaan-3 launched?"

t0 = time.perf_counter()
hits = retrieve(q, index, 4)
t1 = time.perf_counter()
text = generate(q, hits)
t2 = time.perf_counter()

print(f"retrieval:  {t1 - t0:.2f} s")
print(f"generation: {t2 - t1:.2f} s")