import streamlit as st
from retrieve import load_index, retrieve
from rag import generate

st.set_page_config(page_title="Indian Space Program Q&A", page_icon="🚀", layout="wide")

EXAMPLES = [
    "When was Chandrayaan-3 launched?",
    "Who was the project director of Aditya-L1?",
    "How many scientific instruments did the Mars Orbiter Mission carry?",
    "What is SAKHI in the Gaganyaan mission?",
]

@st.cache_resource
def get_index():
    return load_index()

index = get_index()

if "messages" not in st.session_state:
    st.session_state.messages = []

clicked = None
with st.sidebar:
    st.header("About this app")
    st.write(
        "A Retrieval-Augmented Generation (RAG) assistant that answers "
        "questions from 5 Wikipedia articles on the Indian space program."
    )
    st.markdown(
        f"- **Embeddings:** all-MiniLM-L6-v2\n"
        f"- **Generator:** Llama 3.2 3B (local, via Ollama)\n"
        f"- **Search:** cosine similarity over {len(index)} chunks"
    )
    k = st.slider("Passages retrieved (k)", 1, 8, 4)
    show_passages = st.checkbox("Show retrieved passages", value=True)
    st.subheader("Try an example")
    for q in EXAMPLES:
        if st.button(q):
            clicked = q
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

st.title("🚀 Indian Space Program Q&A")
st.caption("Answers come only from the documents. If the answer is not there, the assistant says so.")

def show_message(m):
    with st.chat_message(m["role"]):
        st.write(m["text"])
        if m.get("sources"):
            st.caption("Sources: " + ", ".join(m["sources"]))
        if show_passages and m.get("passages"):
            with st.expander("Retrieved passages"):
                for score, source, text in m["passages"]:
                    st.markdown(f"**{source}** (similarity {score:.3f})")
                    st.write(text)

for m in st.session_state.messages:
    show_message(m)

question = st.chat_input("Ask a question about the documents") or clicked
if question:
    user_msg = {"role": "user", "text": question}
    st.session_state.messages.append(user_msg)
    show_message(user_msg)
    with st.spinner("Searching documents and generating an answer..."):
        hits = retrieve(question, index, k)
        text = generate(question, hits)
        if "could not find this" in text.lower():
            hits = []
            
    sources = list(dict.fromkeys(rec["source"] for _, rec in hits))
    passages = [(score, rec["source"], rec["text"]) for score, rec in hits]
    bot_msg = {"role": "assistant", "text": text, "sources": sources, "passages": passages}
    st.session_state.messages.append(bot_msg)
    show_message(bot_msg)