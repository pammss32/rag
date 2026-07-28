"""Pamir Ali Koc - merkezi ayarlar.

Tum sabitler burada. Ortam degiskeni ile ezilebilir, ornegin:
    $env:PAK_CHAT_MODEL = "qwen2.5-0.5b"
"""
from __future__ import annotations

import os
from pathlib import Path

PROJECT_NAME = "Pamir Ali Koc"
APP_NAME = "pamir_ali_koc"

ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "data" / "docs"
DB_PATH = ROOT / "data" / "pamir_ali_koc.db"
REPORTS_DIR = ROOT / "reports"

# --- Modeller -------------------------------------------------------------
# Alias bulunamazsa sirayla yedeklere dusulur (bkz. foundry_client.py).
CHAT_MODEL = os.getenv("PAK_CHAT_MODEL", "phi-3.5-mini")
CHAT_FALLBACKS = ["qwen2.5-1.5b", "qwen2.5-0.5b", "phi-4-mini"]

EMBED_MODEL = os.getenv("PAK_EMBED_MODEL", "qwen3-embedding-0.6b")
EMBED_FALLBACKS = ["all-minilm-l6-v2", "text-embedding-3-small"]

# --- RAG parametreleri ----------------------------------------------------
CHUNK_CHARS = int(os.getenv("PAK_CHUNK_CHARS", "800"))
CHUNK_OVERLAP = int(os.getenv("PAK_CHUNK_OVERLAP", "120"))
TOP_K = int(os.getenv("PAK_TOP_K", "3"))
MIN_SCORE = float(os.getenv("PAK_MIN_SCORE", "0.15"))
EMBED_BATCH = int(os.getenv("PAK_EMBED_BATCH", "16"))

# --- Prompt ---------------------------------------------------------------
SYSTEM_PROMPT = """You are a local, offline Q&A assistant.

Rules:
1. Answer ONLY using the CONTEXT provided below.
2. If the context does not contain the answer, reply exactly:
   "I don't have that information in my documents."
3. Cite the source file name in brackets at the end, e.g. [foundry_local.md].
4. Be concise: at most 5 sentences. Do not invent facts.
"""

USER_TEMPLATE = """CONTEXT:
{context}

QUESTION: {question}

ANSWER:"""