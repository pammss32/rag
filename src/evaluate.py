"""Toplu test: tests/questions.json icindeki sorulari calistirir, rapor uretir.

Calistirma:  python src\\evaluate.py
Cikti:       reports/test_results.md
"""
from __future__ import annotations

import json
import sys
import time
from datetime import datetime

import config
from rag import NO_INFO, RagAssistant

QUESTIONS = config.ROOT / "tests" / "questions.json"


def main() -> int:
    cases = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    assistant = RagAssistant()

    lines = [
        f"# {config.PROJECT_NAME} - Test Sonuclari",
        "",
        f"Tarih: {datetime.now():%Y-%m-%d %H:%M}",
        f"Chat modeli: `{config.CHAT_MODEL}` | Embedding: `{config.EMBED_MODEL}` | Top-K: {config.TOP_K}",
        "",
        "| # | Soru | Beklenti | Sonuc | Sure (s) |",
        "|---|------|----------|-------|----------|",
    ]

    passed = 0
    details = []

    for i, case in enumerate(cases, start=1):
        question = case["question"]
        expects_answer = case.get("answerable", True)

        t0 = time.perf_counter()
        answer, hits = assistant.answer(question)
        elapsed = time.perf_counter() - t0

        refused = answer.strip().startswith(NO_INFO[:20]) or not hits
        ok = (not refused) if expects_answer else refused
        passed += int(ok)

        lines.append(
            f"| {i} | {question} | {'cevap' if expects_answer else 'bilmiyorum'} "
            f"| {'GECTI' if ok else 'KALDI'} | {elapsed:.1f} |"
        )
        details.append((i, question, answer, hits))

    lines += ["", f"**Sonuc: {passed}/{len(cases)} test gecti.**", "", "## Cevaplar", ""]
    for i, question, answer, hits in details:
        srcs = ", ".join(f"{h['source']}#{h['chunk_index']}" for h in hits) or "-"
        lines += [f"### {i}. {question}", "", answer, "", f"_Kaynaklar: {srcs}_", ""]

    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out = config.REPORTS_DIR / "test_results.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    assistant.close()

    print(f"\n[ok] {passed}/{len(cases)} test gecti -> {out}")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())