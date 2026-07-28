"""SQLite tabanli yerel vektor deposu.

Embedding'ler float32 BLOB olarak saklanir (JSON'dan hem kucuk hem hizli).
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Iterable, List, Sequence, Tuple

import numpy as np

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS chunks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    source      TEXT    NOT NULL,
    chunk_index INTEGER NOT NULL,
    content     TEXT    NOT NULL,
    embedding   BLOB    NOT NULL,
    dim         INTEGER NOT NULL,
    created_at  TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_chunks_source ON chunks(source);
"""


def connect(db_path=None) -> sqlite3.Connection:
    path = db_path or config.DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn


def reset(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM chunks")
    conn.commit()


def add_chunks(
    conn: sqlite3.Connection,
    rows: Iterable[Tuple[str, int, str, Sequence[float]]],
) -> int:
    now = datetime.now().isoformat(timespec="seconds")
    payload = []
    for source, idx, content, vector in rows:
        vec = np.asarray(vector, dtype=np.float32)
        payload.append((source, idx, content, vec.tobytes(), int(vec.size), now))
    conn.executemany(
        "INSERT INTO chunks (source, chunk_index, content, embedding, dim, created_at)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        payload,
    )
    conn.commit()
    return len(payload)


def load_all(conn: sqlite3.Connection):
    """Tum kayitlari dondurur: (matris, meta listesi)."""
    cur = conn.execute(
        "SELECT id, source, chunk_index, content, embedding, dim FROM chunks ORDER BY id"
    )
    vectors: List[np.ndarray] = []
    meta: List[dict] = []
    for row in cur.fetchall():
        _id, source, idx, content, blob, dim = row
        vectors.append(np.frombuffer(blob, dtype=np.float32))
        meta.append({"id": _id, "source": source, "chunk_index": idx, "content": content})
    if not vectors:
        return np.zeros((0, 0), dtype=np.float32), []
    return np.vstack(vectors), meta


def stats(conn: sqlite3.Connection) -> dict:
    total = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    sources = conn.execute("SELECT COUNT(DISTINCT source) FROM chunks").fetchone()[0]
    dim = conn.execute("SELECT dim FROM chunks LIMIT 1").fetchone()
    return {"chunks": total, "sources": sources, "dim": dim[0] if dim else 0}