import math
import requests

def embed(texts):
    r = requests.post(
        "http://localhost:11434/api/embed",
        json={"model": "all-minilm", "input": texts},
        timeout=120,
    )
    return r.json()["embeddings"]

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    len_a = math.sqrt(sum(x * x for x in a))
    len_b = math.sqrt(sum(y * y for y in b))
    return dot / (len_a * len_b)