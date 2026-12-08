# muse-ai-client

Klien Python kecil untuk muse.ai video API (https://muse.ai/api).

## Persiapan

```bash
pip install requests
export MUSE_KEY="your_key"
```

Dapatkan key di aplikasi muse.ai, di Settings.

## Penggunaan

```bash
python muse_client.py list
python muse_client.py upload video.mp4 public
python muse_client.py transcribe audio.wav
```

Skrip ini mencakup upload, list, get, update dan delete video, collections, dan speech-to-text. Setiap request mengirim key di header `Key`.
