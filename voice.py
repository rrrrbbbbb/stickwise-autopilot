"""Narration with Kokoro (free, open-source, runs offline inside GitHub Actions).
One clip per beat, so every beat knows exactly how long its line is."""
import os, urllib.request, wave
from pathlib import Path
import numpy as np

SR = 48000
KDIR = Path(os.environ.get('KOKORO_DIR', Path.home() / '.kokoro'))
FILES = {'kokoro-v1.0.onnx': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx',
         'voices-v1.0.bin': 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin'}
_k = None


def _kokoro():
    global _k
    if _k is None:
        KDIR.mkdir(parents=True, exist_ok=True)
        for name, url in FILES.items():
            p = KDIR / name
            if not (p.exists() and p.stat().st_size > 1_000_000):
                print(f'  downloading voice model {name} (once)...', flush=True)
                tmp = p.with_suffix('.part'); urllib.request.urlretrieve(url, tmp); tmp.rename(p)
        from kokoro_onnx import Kokoro
        _k = Kokoro(str(KDIR / 'kokoro-v1.0.onnx'), str(KDIR / 'voices-v1.0.bin'))
    return _k


def say(text, voice='bm_george', speed=0.92):
    lang = 'en-gb' if voice.startswith('b') else 'hi' if voice.startswith('h') else 'en-us'
    x, sr = _kokoro().create(text, voice=voice, speed=speed, lang=lang)
    x = np.asarray(x, dtype=np.float32)
    if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
    return x


def silent(text):
    """Offline test mode: silence as long as the line would roughly take to say."""
    return np.zeros(int(SR * max(1.0, len(text.split()) / 2.6)), dtype=np.float32)


def write_wav(path, x, channels=1):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(channels); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def read_wav(path):
    with wave.open(path, 'rb') as w:
        n, ch, sr = w.getnframes(), w.getnchannels(), w.getframerate()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    return (x.reshape(-1, ch) if ch > 1 else x), sr
