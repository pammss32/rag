"""Ingest: dokumanlari oku -> parcala -> embedding uret -> SQLite'a yaz.

Calistirma:  python src\\ingest.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import List

import config
import store
from foundry_client import get_backend

SUPPORTED = {".md", ".txt"}


def chunk_text(text: str, size: int = None, overlap: int = None) -> List[str]:
    """Paragraf sinirlarini koruyarak ~size karakterlik parcalar uretir."""
    size = size or config.CHUNK_CHARS
    overlap = overlap or config.CHUNK_OVERLAP

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: List[str] = []
    current = ""

    for para in paragraphs:
        if len(para) > size:  # tek basina cok uzun paragraf: sert kes
            if current:
                chunks.append(current)
                current = ""
            for i in range(0, len(para), size - overlap):
                chunks.append(para[i : i + size])
            continue
        if len(current) + len(para) + 2 <= size:
            current = f"{current}\n\n{para}" if current else para
        else:
            chunks.append(current)
            tail = current[-overlap:] if overlap else ""
            current = f"{tail}\n\n{para}" if tail else para

    if current:
        chunks.append(current)
    return [c.strip() for c in chunks if c.strip()]


def read_documents(docs_dir: Path) -> List[tuple]:
    files = sorted(p for p in docs_dir.rglob("*") if p.suffix.lower() in SUPPORTED)
    if not files:
        raise SystemExit(f"[hata] {docs_dir} icinde .md/.txt dosyasi yok.")
    out = []
    for path in files:
        text = path.read_text(encoding="utf-8", errors="ignore")
        for i, chunk in enumerate(chunk_text(text)):
            out.append((path.name, i, chunk))
    return out


def main() -> int:
    print(f"=== {config.PROJECT_NAME} | ingest ===\n")
    records = read_documents(config.DOCS_DIR)
    print(f"{len(records)} parca hazirlandi. Embedding uretiliyor...\n")

    backend = get_backend()
    conn = store.connect()
    store.reset(conn)

    written = 0
    batch = config.EMBED_BATCH
    for start in range(0, len(records), batch):
        slice_ = records[start : start + batch]
        vectors = backend.embed([r[2] for r in slice_])
        rows = [(src, idx, txt, vec) for (src, idx, txt), vec in zip(slice_, vectors)]
        written += store.add_chunks(conn, rows)
        print(f"  yazildi: {written}/{len(records)}")

    info = store.stats(conn)
    conn.close()
    backend.close()

    print(
        f"\n[ok] Bitti. {info['chunks']} parca / {info['sources']} dosya / "
        f"{info['dim']} boyut -> {config.DB_PATH}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())