"""Foundry Local erisim katmani.

Iki backend denenir:
  1) native  -> foundry_local_sdk (guncel SDK, surec ici inference)
  2) compat  -> OpenAI uyumlu yerel REST ucu (http://localhost:5272/v1)

Ogrenci makinelerinde SDK surumu farkli olabilecegi icin ikisi de destekleniyor.
Disariya acilan tek arayuz: get_backend().embed(texts) ve .chat(messages)
"""
from __future__ import annotations

import os
from typing import List, Sequence

import config


class BackendError(RuntimeError):
    pass


def _progress(label: str):
    def _cb(pct: float):
        print(f"\r  {label}: {pct:5.1f}%", end="", flush=True)
    return _cb


# ---------------------------------------------------------------- native SDK
class NativeBackend:
    name = "foundry_local_sdk (native)"

    def __init__(self) -> None:
        from foundry_local_sdk import Configuration, FoundryLocalManager

        FoundryLocalManager.initialize(Configuration(app_name=config.APP_NAME))
        self.manager = FoundryLocalManager.instance

        # Donanim hizlandirici paketlerini indir/kaydet (varsa).
        try:
            self.manager.download_and_register_eps(
                progress_callback=lambda ep, pct: print(
                    f"\r  EP {ep:<28} {pct:5.1f}%", end="", flush=True
                )
            )
            print()
        except Exception as exc:  # EP olmayan platformlarda sorun degil
            print(f"[bilgi] execution provider adimi atlandi: {exc}")

        self._chat_client = None
        self._embed_client = None
        self._models = []

    def _load(self, aliases: Sequence[str]):
        last = None
        for alias in aliases:
            try:
                model = self.manager.catalog.get_model(alias)
                if model is None:
                    continue
                model.download(_progress(alias))
                print()
                model.load()
                print(f"  [ok] model yuklendi: {alias}")
                self._models.append(model)
                return model
            except Exception as exc:
                last = exc
                print(f"  [atlandi] {alias}: {exc}")
        raise BackendError(f"Hicbir model yuklenemedi: {list(aliases)} ({last})")

    def embed(self, texts: Sequence[str]) -> List[List[float]]:
        if self._embed_client is None:
            model = self._load([config.EMBED_MODEL, *config.EMBED_FALLBACKS])
            self._embed_client = model.get_embedding_client()
        resp = self._embed_client.generate_embeddings(list(texts))
        return [item.embedding for item in resp.data]

    def chat(self, messages: List[dict]) -> str:
        if self._chat_client is None:
            model = self._load([config.CHAT_MODEL, *config.CHAT_FALLBACKS])
            self._chat_client = model.get_chat_client()

        client = self._chat_client
        if hasattr(client, "complete_chat"):
            try:
                resp = client.complete_chat(messages)
                return (resp.choices[0].message.content or "").strip()
            except Exception:
                pass  # streaming'e dus

        parts = []
        for chunk in client.complete_streaming_chat(messages):
            if not chunk.choices:
                continue
            piece = chunk.choices[0].delta.content
            if piece:
                parts.append(piece)
        return "".join(parts).strip()

    def close(self) -> None:
        for model in self._models:
            try:
                model.unload()
            except Exception:
                pass


# ------------------------------------------------------- OpenAI uyumlu REST
class CompatBackend:
    name = "OpenAI uyumlu REST ucu"

    def __init__(self) -> None:
        from openai import OpenAI

        base_url, api_key = self._discover()
        self.client = OpenAI(base_url=base_url, api_key=api_key)
        try:
            self.served = [m.id for m in self.client.models.list().data]
        except Exception as exc:
            raise BackendError(f"Yerel servise baglanilamadi ({base_url}): {exc}")
        print(f"  [ok] endpoint: {base_url} | model sayisi: {len(self.served)}")

    @staticmethod
    def _discover():
        url = os.getenv("PAK_ENDPOINT")
        if url:
            return url, os.getenv("PAK_API_KEY", "not-needed")
        try:  # eski SDK servisi kendisi baslatabiliyor
            from foundry_local import FoundryLocalManager

            mgr = FoundryLocalManager(config.CHAT_MODEL)
            return mgr.endpoint, (mgr.api_key or "not-needed")
        except Exception:
            return "http://localhost:5272/v1", "not-needed"

    def _pick(self, aliases: Sequence[str]) -> str:
        for alias in aliases:
            for served in self.served:
                if alias.lower() in served.lower():
                    return served
        if not self.served:
            raise BackendError("Yerel serviste yuklu model yok. 'foundry model list' calistirin.")
        return self.served[0]

    def embed(self, texts: Sequence[str]) -> List[List[float]]:
        model = self._pick([config.EMBED_MODEL, *config.EMBED_FALLBACKS, "embed"])
        resp = self.client.embeddings.create(model=model, input=list(texts))
        return [item.embedding for item in resp.data]

    def chat(self, messages: List[dict]) -> str:
        model = self._pick([config.CHAT_MODEL, *config.CHAT_FALLBACKS])
        resp = self.client.chat.completions.create(
            model=model, messages=messages, temperature=0.2, max_tokens=400
        )
        return (resp.choices[0].message.content or "").strip()

    def close(self) -> None:
        pass


_BACKEND = None


def get_backend():
    """Calisan ilk backend'i dondurur ve onbellekler."""
    global _BACKEND
    if _BACKEND is not None:
        return _BACKEND

    errors = []
    for factory in (NativeBackend, CompatBackend):
        try:
            print(f"[backend] deneniyor: {factory.name}")
            _BACKEND = factory()
            print(f"[backend] aktif: {factory.name}\n")
            return _BACKEND
        except Exception as exc:
            errors.append(f"  - {factory.name}: {exc}")

    raise BackendError(
        "Foundry Local'a baglanilamadi.\n"
        + "\n".join(errors)
        + "\n\nKontrol listesi:\n"
        "  1) winget install Microsoft.FoundryLocal\n"
        "  2) foundry service start\n"
        "  3) foundry model list\n"
    )