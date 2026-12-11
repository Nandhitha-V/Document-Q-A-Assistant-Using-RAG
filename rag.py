import requests
from retrieve import load_index, retrieve

PROMPT = """You are a document assistant. Answer the question using ONLY the context below.
If the answer is not in the context, say exactly: I could not find this in the documents.
Otherwise answer in 2 to 4 complete sentences. Do not repeat yourself.

Context:
{context}

Question: {question}
Answer:"""

def generate(question, hits):
    context = "\n\n".join(record["text"] for _, record in hits)
    prompt = PROMPT.format(context=context, question=question)
    r = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": "llama3.2:3b", "prompt": prompt, "stream": False},
        timeout=300,
    )
    return r.json()["response"]

def answer(question, index, k=4):
    hits = retrieve(question, index, k)
    sources = list(dict.fromkeys(record["source"] for _, record in hits))
    return generate(question, hits), sources

if __name__ == "__main__":
    index = load_index()
    while True:
        question = input("\nQuestion (blank to quit): ").strip()
        if not question:
            break
        text, sources = answer(question, index)
        print("\n" + text)
        print("Sources:", ", ".join(sources))