"""Konsol arayuzu.  Calistirma: python src\\cli.py"""
from __future__ import annotations

import sys

import config
from rag import RagAssistant

BANNER = f"""
==========================================
  {config.PROJECT_NAME} - Local RAG Assistant
  Cikmak icin: exit / quit / bos satir
==========================================
"""


def main() -> int:
    print(BANNER)
    assistant = RagAssistant()
    print("Hazir. Sorunuzu yazin.\n")

    try:
        while True:
            try:
                question = input("Soru > ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not question or question.lower() in {"exit", "quit", "q"}:
                break

            answer, hits = assistant.answer(question)
            print(f"\nCevap: {answer}\n")
            if hits:
                print("Kaynaklar:")
                for h in hits:
                    preview = h["content"][:70].replace("\n", " ")
                    print(f"  - {h['source']} #{h['chunk_index']} (skor {h['score']:.3f}) {preview}...")
            print()
    finally:
        assistant.close()

    print("Gorusuruz.")
    return 0


if __name__ == "__main__":
    sys.exit(main())