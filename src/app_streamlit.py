"""Basit web arayuzu.  Calistirma: streamlit run src\\app_streamlit.py"""
from __future__ import annotations

import streamlit as st

import config
from rag import RagAssistant

st.set_page_config(page_title=f"{config.PROJECT_NAME} - Local RAG", page_icon="*")


@st.cache_resource(show_spinner="Model yukleniyor (ilk acilis uzun surebilir)...")
def load_assistant():
    return RagAssistant()


st.title(config.PROJECT_NAME)
st.caption("Foundry Local + RAG + SQLite | tamamen cevrimdisi calisir")

with st.sidebar:
    st.subheader("Ayarlar")
    st.write(f"Chat modeli: `{config.CHAT_MODEL}`")
    st.write(f"Embedding: `{config.EMBED_MODEL}`")
    st.write(f"Top-K: `{config.TOP_K}`")
    st.write(f"DB: `{config.DB_PATH.name}`")

assistant = load_assistant()

if "history" not in st.session_state:
    st.session_state.history = []

for role, text, hits in st.session_state.history:
    with st.chat_message(role):
        st.write(text)
        if hits:
            with st.expander("Kaynaklar"):
                for h in hits:
                    st.markdown(f"**{h['source']}** #{h['chunk_index']} - skor {h['score']:.3f}")
                    st.code(h["content"][:400])

question = st.chat_input("Sorunuzu yazin...")
if question:
    st.session_state.history.append(("user", question, []))
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Dusunuyor..."):
            answer, hits = assistant.answer(question)
        st.write(answer)
        if hits:
            with st.expander("Kaynaklar"):
                for h in hits:
                    st.markdown(f"**{h['source']}** #{h['chunk_index']} - skor {h['score']:.3f}")
                    st.code(h["content"][:400])
    st.session_state.history.append(("assistant", answer, hits))