# Pamir Ali Koc

Foundry Local + RAG + SQLite ile tamamen cevrimdisi calisan yerel soru-cevap asistani.
Internet baglantisi olmadan, kendi dokumanlarinizdan cevap uretir.

## Mimari

```
Soru
  |
  v
[1] Embedding (Foundry Local)  ->  sorgu vektoru
  |
  v
[2] SQLite (chunks tablosu)    ->  kosinus benzerligi, top-K parca
  |
  v
[3] Prompt kurgusu             ->  sistem mesaji + baglam + soru
  |
  v
[4] Chat modeli (Foundry Local) -> kaynak gosteren cevap
```

## Kurulum

```powershell
winget install Microsoft.FoundryLocal   # bir kez
.\run.ps1 ingest                        # dokumanlari indeksle
.\run.ps1 cli                           # sohbet
```

Ilk calistirmada modeller indirilir (birkac GB, birkac dakika). Sonraki calistirmalar
onbellekten okur ve cevrimdisi calisir.

## Klasor yapisi

| Yol | Ne ise yarar |
|-----|--------------|
| `src/config.py` | Tum ayarlar (model, chunk boyutu, top-K, prompt) |
| `src/foundry_client.py` | Foundry Local erisimi (native SDK + REST yedegi) |
| `src/store.py` | SQLite semasi, vektor yazma/okuma |
| `src/ingest.py` | Dokuman -> parca -> embedding -> veritabani |
| `src/retriever.py` | Kosinus benzerligi ile top-K getirme |
| `src/rag.py` | Retrieve + Augment + Generate akisi |
| `src/cli.py` | Konsol arayuzu |
| `src/app_streamlit.py` | Web arayuzu |
| `src/evaluate.py` | Toplu test, `reports/test_results.md` uretir |
| `data/docs/` | Bilgi tabani (kendi .md/.txt dosyalarinizi buraya atin) |

## Kendi dokumanlarinizi kullanma

1. `data/docs/` icine `.md` veya `.txt` dosyalarinizi kopyalayin.
2. `.\run.ps1 ingest` calistirin (tablo sifirdan kurulur).
3. `.\run.ps1 cli` ile sorun.

## Ayarlari degistirme

```powershell
$env:PAK_CHAT_MODEL  = "qwen2.5-0.5b"   # daha hizli, daha zayif
$env:PAK_TOP_K       = "5"              # daha fazla baglam
$env:PAK_CHUNK_CHARS = "600"
```

Embedding modelini degistirirsen ingest'i tekrar calistirmak zorunlusun; iki farkli
modelin vektorleri ayni tabloda anlamli karsilastirilamaz.

## Sik karsilasilan sorunlar

| Belirti | Cozum |
|---------|-------|
| `Request to local service failed` | `foundry service start` sonra tekrar dene |
| `Model not found` | `foundry model list` ile mevcut alias'i bul, `PAK_CHAT_MODEL` ile ayarla |
| Cevaplar hep "I don't have that information" | `PAK_MIN_SCORE` degerini dusur (orn. 0.05) |
| Ilk cevap cok yavas | Normal: model ilk yuklemede bellege alinir |
| Embedding boyut hatasi | `.\run.ps1 ingest` ile yeniden indeksle |