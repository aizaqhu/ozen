# tiktok-transcribe

Простой CLI: качает видео по ссылке (TikTok, YouTube и всё, что поддерживает `yt-dlp`),
извлекает аудио и транскрибирует через `faster-whisper` локально.

## Запуск через Docker

Собрать образ:

```sh
docker build -t tiktok-transcribe .
```

Запустить (модель кэшируется в томе `whisper-cache`, чтобы не качать её каждый раз):

```sh
docker run --rm -v whisper-cache:/cache tiktok-transcribe \
  "https://vt.tiktok.com/ZS9nVTpBP/"
```

## Опции

```
transcribe.py <url> [--model SIZE] [--language CODE] [--timestamps] [--keep-audio PATH]
```

- `--model` — `tiny`, `base`, `small` (по умолчанию), `medium`, `large-v3`.
  Чем больше, тем точнее и медленнее. Для русской речи `medium` — разумный минимум.
- `--language ru` — форсировать язык (иначе автодетект).
- `--timestamps` — печатать сегменты с таймкодами.
- `--keep-audio out.mp3` — сохранить извлечённый аудио-файл.

## Локальный запуск (без Docker)

Нужны `ffmpeg` в системе и Python 3.10+:

```sh
pip install -r requirements.txt
python transcribe.py "https://vt.tiktok.com/ZS9nVTpBP/"
```
