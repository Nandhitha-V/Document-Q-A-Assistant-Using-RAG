# Document Q&A Assistant Using RAG

A small Retrieval-Augmented Generation (RAG) system that answers questions from a set of documents, shows the source of every answer, and runs **entirely locally with free, open-source tools** (no paid APIs).

The demo corpus is five Wikipedia articles on the Indian space programme: ISRO, Chandrayaan-3, Mars Orbiter Mission, Aditya-L1 and Gaganyaan.

*AI/ML Capstone Project 03, by Nandhitha V.*

## How it works

```
Indexing:  Documents -> Chunker -> Embedding model -> Vector index (index.json)
Querying:  Question  -> Embedding model -> Cosine search -> Top-k chunks -> Prompt -> LLM -> Answer + sources
```

1. **Load** the documents (plain text from the Wikipedia API).
2. **Chunk** each document (600 characters, 250 overlap; sentence-aware chunker by default).
3. **Embed** every chunk with all-MiniLM-L6-v2 (384-dimensional vectors, served through Ollama as `all-minilm`).
4. **Store** chunk text, source file and vector in `index.json`.
5. For a question: embed it, rank all chunks by cosine similarity, take the top k (default 4).
6. **Generate** an answer with Llama 3.2 (3B) through Ollama, using a prompt that tells the model to answer only from the retrieved context and to say so when the answer is not there.
7. Show the answer, the source documents and the retrieved passages in a Streamlit chat app.

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python 3.12 |
| Embeddings | all-MiniLM-L6-v2 via Ollama (`all-minilm`) |
| Vector search | Exact cosine similarity in plain Python over `index.json` |
| LLM | Llama 3.2 3B (`llama3.2:3b`) via Ollama, CPU |
| Interface | Streamlit |
| HTTP | requests |

> **Note on FAISS and sentence-transformers:** both were blocked by an Application Control policy on the development laptop (compiled DLLs could not load), so embeddings come from Ollama and search is exact cosine similarity in Python. For a corpus of a few hundred chunks this is effectively instant; FAISS only pays off at much larger scale.

## Setup (Windows, PowerShell)

1. Install [Python 3.12](https://www.python.org/) and [Ollama](https://ollama.com), and keep Ollama running.
2. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install the libraries (using `python -m pip` also works where `pip.exe` is blocked):
   ```
   python -m pip install requests streamlit
   ```
4. Download the models:
   ```
   ollama pull llama3.2:3b
   ollama pull all-minilm
   ```

## Run

```
python fetch_docs.py            # downloads the 5 articles into docs/
python ingest.py                # chunks, embeds and writes index.json
python -m streamlit run app.py  # starts the chat app
```

Command-line alternatives:

```
python retrieve.py              # inspect the top chunks for a question
python rag.py                   # ask questions in the terminal
python evaluate.py results.json # run the 16-question test set
python timing_test.py           # measure retrieval vs generation time
```

The first answer after starting Ollama is slower, because the model must load into memory.

## Project structure

| File | Purpose |
|---|---|
| `fetch_docs.py` | Downloads the articles as plain text into `docs/` |
| `chunker.py` | Fixed-size character chunker with overlap |
| `chunker_sentences.py` | Sentence-aware chunker (never starts mid-sentence) |
| `embedder.py` | Embedding call to Ollama and cosine similarity |
| `ingest.py` | Builds `index.json` from `docs/` |
| `retrieve.py` | Loads the index and returns the top-k chunks |
| `rag.py` | Grounded prompt and answer generation |
| `app.py` | Streamlit chat interface |
| `evaluate.py`, `grade.py`, `check_keywords.py` | Evaluation tools |
| `test_set.json` | 16 test questions with expected answers and keywords |

To use the fixed-size chunker instead, change the import line in `ingest.py` to `from chunker import chunk_text`, then re-run `python ingest.py`.

## Evaluation

The test set has 16 questions: 15 answerable from the documents and 1 off-topic question (the correct behaviour is refusal). Retrieval is scored by whether an exact keyword appears in the top-1 or top-4 chunks (hit@1, hit@4). Answers were graded manually against the expected answers.

| Configuration | Chunks | hit@1 | hit@4 | Correct answers |
|---|---|---|---|---|
| Fixed-size, 600 / 250 | 563 | 6/15 | 11/15 | 14/16 |
| Sentence-aware, 600 / 250 | 533 | 6/15 | 12/15 | 14/16 |

Main findings:
- Several chunks are needed: the top-ranked chunk often covers the right topic without containing the fact.
- Chunk boundaries caused the main errors (a name cut off from its sentence). Sentence-aware chunking fixed one such case and introduced another, so the net effect on answer quality was zero on this small test set.
- Cross-document, two-part questions are a weakness of the design.
- The keyword metric produces false misses when the document words a fact differently, so hit rates are conservative.

See the full report for the failure analysis.

## Limitations and ideas for improvement

- No relevance threshold: the system always retrieves k chunks, even for unrelated questions.
- A 3B model struggles with multi-part questions.
- Tables are lost in plain-text extraction.
- Possible improvements: section-aware chunks, query decomposition, cross-encoder re-ranking, hybrid keyword and vector search, a larger model where hardware allows, and FAISS at scale.

## Data licence

The documents are Wikipedia text, licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
