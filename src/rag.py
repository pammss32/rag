"""RAG akisi: Retrieve -> Augment -> Generate."""
from __future__ import annotations

from typing import List, Tuple

import config
from foundry_client import get_backend
from retriever import Retriever

NO_INFO = "I don't have that information in my documents."


class RagAssistant:
    def __init__(self):
        self.backend = get_backend()
        self.retriever = Retriever(self.backend)

    def answer(self, question: str) -> Tuple[str, List[dict]]:
        question = (question or "").strip()
        if not question:
            return "Lutfen bir soru yazin.", []

        hits = self.retriever.search(question)
        if not hits:
            return NO_INFO, []

        context = "\n\n---\n\n".join(
            f"[{h['source']} #{h['chunk_index']}]\n{h['content']}" for h in hits
        )
        messages = [
            {"role": "system", "content": config.SYSTEM_PROMPT},
            {
                "role": "user",
                "content": config.USER_TEMPLATE.format(context=context, question=question),
            },
        ]
        return self.backend.chat(messages), hits

    def close(self) -> None:
        self.backend.close()