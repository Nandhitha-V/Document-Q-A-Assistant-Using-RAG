import html

import requests
import streamlit as st

from retrieve import load_index, retrieve
from rag import generate

st.set_page_config(
    page_title="Indian Space Program Q&A",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

SOURCE_LABELS = {
    "isro.txt": "ISRO",
    "chandrayaan3.txt": "Chandrayaan-3",
    "aditya_l1.txt": "Aditya-L1",
    "gaganyaan.txt": "Gaganyaan",
    "mars_orbiter_mission.txt": "Mars Orbiter Mission",
}

EXAMPLES = [
    "When was Chandrayaan-3 launched?",
    "Who was the project director of Aditya-L1?",
    "How many scientific instruments did the Mars Orbiter Mission carry?",
    "What is SAKHI in the Gaganyaan mission?",
]

# ---------------------------------------------------------------------------
# Visual theme: deep green-black base, mint highlights, signal-red display type,
# a red light beam and a glossy red-green floor glow.
# ---------------------------------------------------------------------------
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Bodoni+Moda:opsz,wght@6..96,400..900&family=Jost:wght@300..500&display=swap');

:root {
  --ink: #07110E;
  --panel: rgba(216, 241, 230, 0.045);
  --line: rgba(216, 241, 230, 0.14);
  --mint: #D8F1E6;
  --sage: #8DBBA9;
  --muted: #98B3A8;
  --red: #E3202F;
  --red-glow: rgba(227, 32, 47, 0.42);
  --display: 'Bodoni Moda', 'Bodoni 72', 'Didot', 'Playfair Display', Georgia, serif;
  --ui: 'Jost', 'Century Gothic', 'Avenir Next', 'Segoe UI', sans-serif;
}

/* ---- page, lighting ---------------------------------------------------- */
.stApp {
  background:
    radial-gradient(60vw 55vh at 18% 62%, rgba(141, 187, 169, 0.20), transparent 70%),
    radial-gradient(70vw 60vh at 88% 4%, rgba(20, 58, 48, 0.85), transparent 70%),
    linear-gradient(180deg, #0A1814 0%, #07110E 60%, #050B09 100%);
  color: var(--mint);
  font-family: var(--ui);
}
.stApp::before {
  content: "";
  position: fixed; top: 0; left: 15vw; width: 9vw; height: 64vh;
  pointer-events: none; z-index: 0;
  background: linear-gradient(180deg, rgba(227, 32, 47, 0) 0%, rgba(227, 32, 47, 0.62) 42%, rgba(227, 32, 47, 0.06) 100%);
  transform: skewX(-14deg);
  filter: blur(1.5px);
}
.stApp::after {
  content: "";
  position: fixed; left: 0; right: 0; bottom: 0; height: 42vh;
  pointer-events: none; z-index: 0;
  background:
    radial-gradient(55% 100% at 28% 100%, rgba(227, 32, 47, 0.34), transparent 72%),
    radial-gradient(45% 90% at 82% 100%, rgba(141, 187, 169, 0.16), transparent 72%);
}
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stAppViewContainer"] { position: relative; z-index: 1; }
[data-testid="stToolbar"], [data-testid="stDecoration"], footer, #MainMenu { display: none !important; }
.block-container { max-width: 1180px; padding: 1rem 2.2rem 7rem; }
::selection { background: rgba(227, 32, 47, 0.5); color: #fff; }
::-webkit-scrollbar { width: 10px; }
::-webkit-scrollbar-thumb { background: rgba(216, 241, 230, 0.18); border-radius: 10px; }

/* ---- top bar ------------------------------------------------------------ */
.topbar {
  display: flex; justify-content: space-between; align-items: center;
  padding: 0.6rem 0 0.8rem; margin-bottom: 1.2rem;
  border-bottom: 1px solid var(--line);
}
.brand { font: 500 12px var(--ui); letter-spacing: 0.32em; text-transform: uppercase; color: var(--mint); }
.meta { display: flex; gap: 2.2rem; }
.meta span { font: 400 11px var(--ui); letter-spacing: 0.28em; text-transform: uppercase; color: var(--muted); }

/* ---- hero --------------------------------------------------------------- */
.hero {
  display: flex; justify-content: space-between; align-items: flex-end; gap: 2rem;
  margin: 0.6rem 0 1.6rem; padding-left: min(30vw, 380px);
}
.hero-text { flex: 1 1 auto; min-width: 0; }
.eyebrow { font: 400 11px/1.9 var(--ui); letter-spacing: 0.3em; text-transform: uppercase; color: var(--muted); margin: 0 0 1rem; }
.h-red {
  display: block; text-transform: uppercase; color: var(--red);
  font: 900 clamp(72px, min(10vw, 17vh), 150px)/0.84 var(--display); letter-spacing: -0.02em;
  text-shadow: 0 0 60px rgba(227, 32, 47, 0.28);
}
.h-mint {
  display: block; text-transform: uppercase; color: var(--mint);
  font: 400 clamp(30px, min(4.2vw, 7vh), 62px)/1 var(--display); letter-spacing: -0.01em; white-space: nowrap;
}
.lede { max-width: 36ch; font: 300 16px/1.7 var(--ui); color: var(--muted); margin: 1.2rem 0 0; }
.stat {
  flex: 0 0 auto; width: 210px; height: 150px; padding: 1.1rem 1.2rem; border-radius: 22px;
  display: flex; flex-direction: column; justify-content: flex-end; color: #F2FBF7;
  background: linear-gradient(140deg, rgba(141, 187, 169, 0.95) 0%, #3B7A66 46%, #A30F1C 100%);
  box-shadow: 0 30px 70px -28px var(--red-glow), inset 0 1px 0 rgba(255, 255, 255, 0.35);
}
.stat b { font: 700 46px/1 var(--display); }
.stat small { font: 500 11px var(--ui); letter-spacing: 0.2em; text-transform: uppercase; }

.compact { display: flex; align-items: baseline; gap: 0.9rem; margin: 0.4rem 0 1.6rem; }
.c-red { font: 900 clamp(44px, 5vw, 64px)/1 var(--display); color: var(--red); text-transform: uppercase; }
.c-mint { font: 400 clamp(20px, 2.4vw, 30px)/1 var(--display); color: var(--mint); text-transform: uppercase; }

/* ---- chat --------------------------------------------------------------- */
[data-testid="stChatMessage"] {
  background: var(--panel); border: 1px solid var(--line); border-radius: 22px;
  padding: 1.15rem 1.5rem; margin-bottom: 0.9rem; gap: 0;
  backdrop-filter: blur(10px); box-shadow: 0 18px 50px -26px rgba(0, 0, 0, 0.85);
  font-family: var(--ui);
}
[data-testid="stChatMessage"]:has(.who.user) { background: rgba(227, 32, 47, 0.07); border-color: rgba(227, 32, 47, 0.28); }
[data-testid^="stChatMessageAvatar"] { display: none !important; }
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li { font: 300 17px/1.7 var(--ui); color: var(--mint); }
.who { display: block; margin-bottom: 0.5rem; font: 500 11px var(--ui); letter-spacing: 0.3em; text-transform: uppercase; }
.who.user { color: var(--red); }
.who.bot { color: var(--sage); }
.chip {
  display: inline-block; margin: 0.5rem 0.45rem 0 0; padding: 0.28rem 0.8rem;
  border: 1px solid var(--line); border-radius: 999px;
  font: 400 11px var(--ui); letter-spacing: 0.14em; text-transform: uppercase; color: var(--sage);
}

[data-testid="stExpander"] { margin-top: 0.8rem; }
[data-testid="stExpander"] details { border: 1px solid var(--line); border-radius: 16px; background: rgba(7, 17, 14, 0.35); }
[data-testid="stExpander"] summary { font: 400 12px var(--ui); letter-spacing: 0.2em; text-transform: uppercase; color: var(--sage); }
.passage { padding: 0.9rem 0; border-top: 1px solid var(--line); }
.passage:first-child { border-top: 0; }
.p-head { display: flex; justify-content: space-between; font: 500 11px var(--ui); letter-spacing: 0.2em; text-transform: uppercase; color: var(--sage); }
.bar { height: 2px; margin: 0.5rem 0 0.7rem; background: var(--line); border-radius: 2px; }
.bar i { display: block; height: 100%; border-radius: 2px; background: linear-gradient(90deg, var(--red), var(--sage)); }
.passage p { margin: 0; font: 300 14px/1.65 var(--ui); color: var(--muted); }

/* ---- input -------------------------------------------------------------- */
[data-testid="stBottom"] { background: linear-gradient(to top, rgba(7, 17, 14, 0.94) 50%, rgba(7, 17, 14, 0)); }
[data-testid="stBottom"] > div { background: transparent !important; }
[data-testid="stChatInput"] {
  border-radius: 999px; border: 1px solid rgba(216, 241, 230, 0.22);
  background: rgba(10, 24, 20, 0.78) !important; backdrop-filter: blur(14px);
  box-shadow: 0 24px 60px -30px rgba(0, 0, 0, 0.9);
  transition: border-color 0.2s, box-shadow 0.2s;
}
[data-testid="stChatInput"] > div { background: transparent !important; border: 0 !important; }
[data-testid="stChatInput"]:focus-within { border-color: var(--red); box-shadow: 0 0 0 1px var(--red), 0 0 46px -8px var(--red-glow); }
[data-testid="stChatInput"] textarea { font: 300 16px var(--ui) !important; color: var(--mint) !important; }
[data-testid="stChatInput"] textarea::placeholder { color: var(--muted); letter-spacing: 0.02em; }

/* ---- buttons ------------------------------------------------------------ */
.stButton > button {
  width: 100%; min-height: 3.2rem; justify-content: flex-start; text-align: left;
  padding: 0.7rem 1.5rem; border-radius: 28px;
  border: 1px solid rgba(216, 241, 230, 0.38); background: rgba(216, 241, 230, 0.03);
  color: var(--mint); font: 400 14px var(--ui); letter-spacing: 0.04em;
  transition: border-color 0.2s, box-shadow 0.2s, background 0.2s, color 0.2s;
}
.stButton > button div, .stButton > button p { font: inherit; white-space: normal !important; text-overflow: clip !important; text-align: left !important; justify-content: flex-start !important; }
.stButton > button:hover { border-color: var(--red); background: rgba(227, 32, 47, 0.08); color: #fff; box-shadow: 0 0 0 1px var(--red), 0 14px 44px -14px var(--red-glow); }
.stButton > button:focus-visible { outline: 2px solid var(--red); outline-offset: 3px; }

/* ---- sidebar ------------------------------------------------------------ */
[data-testid="stSidebar"] { background: rgba(7, 17, 14, 0.9); border-right: 1px solid var(--line); backdrop-filter: blur(16px); }
.side-title { font: 500 11px var(--ui); letter-spacing: 0.3em; text-transform: uppercase; color: var(--sage); margin: 0.4rem 0 1rem; }
.side-note { font: 300 14px/1.7 var(--ui); color: var(--muted); }
.side-note b { font-weight: 500; color: var(--mint); }

@media (max-width: 820px) {
  .hero { padding-left: 0; flex-direction: column; align-items: flex-start; }
  .meta span:nth-child(n+2) { display: none; }
  .stApp::before { left: -4vw; width: 16vw; }
  .block-container { padding: 0.6rem 1.1rem 7rem; }
  .stat { display: none; }
  .lede { font-size: 15px; }
}
"""
CHAT_CSS = """
.stApp::before { left: 2vw; width: 6vw; opacity: 0.55; }
"""
st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
@st.cache_resource
def get_index():
    return load_index()


def label(source):
    return SOURCE_LABELS.get(source, html.escape(source))


def passages_html(passages):
    parts = []
    for score, source, text in passages:
        width = max(4, min(100, round(score * 100)))
        clean = html.escape(" ".join(text.split()))
        parts.append(
            '<div class="passage"><div class="p-head">'
            f"<span>{label(source)}</span><span>{score:.3f}</span></div>"
            f'<div class="bar"><i style="width:{width}%"></i></div>'
            f"<p>{clean}</p></div>"
        )
    return "".join(parts)


def render_message(msg, show_passages):
    with st.chat_message(msg["role"]):
        is_user = msg["role"] == "user"
        st.markdown(
            f'<span class="who {"user" if is_user else "bot"}">{"You" if is_user else "Archive"}</span>',
            unsafe_allow_html=True,
        )
        st.markdown(msg["text"])
        if msg.get("sources"):
            chips = "".join(f'<span class="chip">{label(s)}</span>' for s in msg["sources"])
            st.markdown(chips, unsafe_allow_html=True)
        if show_passages and msg.get("passages"):
            with st.expander(f"Retrieved passages ({len(msg['passages'])})"):
                st.markdown(passages_html(msg["passages"]), unsafe_allow_html=True)


def queue_question(q):
    st.session_state.pending = q


def clear_chat():
    st.session_state.messages = []


# ---------------------------------------------------------------------------
# State and sidebar
# ---------------------------------------------------------------------------
index = get_index()

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.markdown('<p class="side-title">Settings</p>', unsafe_allow_html=True)
    k = st.slider("Passages retrieved", 1, 8, 4)
    show_passages = st.toggle("Show retrieved passages", value=True)
    st.button("Clear chat", on_click=clear_chat, use_container_width=True)
    st.markdown(
        '<p class="side-note"><b>Embeddings</b><br>all-MiniLM-L6-v2<br><br>'
        "<b>Generator</b><br>Llama 3.2 3B, local via Ollama<br><br>"
        f"<b>Search</b><br>Cosine similarity over {len(index)} passages</p>",
        unsafe_allow_html=True,
    )

pending = st.session_state.pop("pending", None)
question = st.chat_input("Ask about the missions") or pending

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="topbar"><span class="brand">Mission Archive</span>'
    '<span class="meta"><span>Runs locally</span><span>Llama 3.2 3B</span>'
    f"<span>{len(index)} passages</span></span></div>",
    unsafe_allow_html=True,
)

if not st.session_state.messages and not question:
    st.markdown(
        '<div class="hero"><div class="hero-text">'
        '<p class="eyebrow">Five articles<br>One local model</p>'
        '<div role="heading" aria-level="1"><span class="h-red">Ask</span>'
        '<span class="h-mint">the archive</span></div>'
        '<p class="lede">Answers come only from five Wikipedia articles on the Indian space programme. '
        "If the answer is not there, the assistant says so.</p></div>"
        f'<div class="stat"><b>{len(index)}</b><small>Passages indexed</small></div></div>',
        unsafe_allow_html=True,
    )
    _, right = st.columns([1, 2.2])
    with right:
        left_col, right_col = st.columns(2)
        for i, q in enumerate(EXAMPLES):
            with (left_col if i % 2 == 0 else right_col):
                st.button(q, key=f"example_{i}", on_click=queue_question, args=(q,), use_container_width=True)
else:
    st.markdown("<style>" + CHAT_CSS + "</style>", unsafe_allow_html=True)
    st.markdown(
        '<div class="compact"><span class="c-red">Ask</span>'
        '<span class="c-mint">the archive</span></div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Conversation
# ---------------------------------------------------------------------------
for msg in st.session_state.messages:
    render_message(msg, show_passages)

if question:
    user_msg = {"role": "user", "text": question}
    st.session_state.messages.append(user_msg)
    render_message(user_msg, show_passages)
    try:
        with st.spinner("Searching the archive and composing an answer..."):
            hits = retrieve(question, index, k)
            text = generate(question, hits)
    except requests.exceptions.RequestException:
        st.error("The local model did not respond. Check that Ollama is running, then ask again.")
    else:
        refused = "could not find this" in text.lower()
        sources = [] if refused else list(dict.fromkeys(rec["source"] for _, rec in hits))
        passages = [(score, rec["source"], rec["text"]) for score, rec in hits]
        bot_msg = {"role": "assistant", "text": text, "sources": sources, "passages": passages}
        st.session_state.messages.append(bot_msg)
        render_message(bot_msg, show_passages)