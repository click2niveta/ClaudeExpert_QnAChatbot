"""Streamlit UI for the RAG chatbot. Usage: streamlit run app.py"""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from rag import RagIndex, answer_question, get_client  # noqa: E402

st.set_page_config(page_title="Claude Docs Q&A", page_icon="🤖")
st.title("🤖 Claude Docs Q&A")
st.caption("RAG chatbot answering questions from local Claude documentation excerpts.")


@st.cache_resource
def load_index() -> RagIndex:
    return RagIndex()


@st.cache_resource
def load_client():
    return get_client()


try:
    index = load_index()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

try:
    client = load_client()
except RuntimeError as e:
    st.error(str(e))
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("sources"):
            with st.expander("Sources"):
                for c in msg["sources"]:
                    st.markdown(f"**{c.source}** — {c.heading or 'intro'} (score {c.score:.3f})")
                    st.text(c.text[:400] + ("..." if len(c.text) > 400 else ""))

question = st.chat_input("Ask about Claude models, tool use, rate limits, context windows...")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving and thinking..."):
            answer, chunks = answer_question(index, client, question)
        st.markdown(answer)
        with st.expander("Sources"):
            for c in chunks:
                st.markdown(f"**{c.source}** — {c.heading or 'intro'} (score {c.score:.3f})")
                st.text(c.text[:400] + ("..." if len(c.text) > 400 else ""))

    st.session_state.messages.append({"role": "assistant", "content": answer, "sources": chunks})
