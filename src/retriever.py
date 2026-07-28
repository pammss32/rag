"""Getirme (retrieval) katmani: sorguyu embed et, kosinus benzerligi ile top-K bul."""
from __future__ import annotations

from typing import List

import numpy as np

import config
import store


def _normalize(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms


class Retriever:
    def __init__(self, backend):
        self.backend = backend
        conn = store.connect()
        matrix, self.meta = store.load_all(conn)
        conn.close()
        if len(self.meta) == 0:
            raise SystemExit("[hata] Veritabani bos. Once: python src\\ingest.py")
        self.matrix = _normalize(matrix.astype(np.float32))

    def search(self, query: str, top_k: int = None) -> List[dict]:
        top_k = top_k or config.TOP_K
        q = np.asarray(self.backend.embed([query])[0], dtype=np.float32)
        q /= np.linalg.norm(q) or 1.0

        if q.shape[0] != self.matrix.shape[1]:
            raise SystemExit(
                "[hata] Embedding boyutu uyusmuyor. Model degistiyse ingest'i tekrar calistirin."
            )

        scores = self.matrix @ q
        order = np.argsort(-scores)[:top_k]
        return [
            {**self.meta[i], "score": float(scores[i])}
            for i in order
            if scores[i] >= config.MIN_SCORE
        ]