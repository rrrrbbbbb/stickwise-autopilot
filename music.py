"""Original background music in popular short-video styles, generated fresh for each episode (no samples, no
copyright claims): 'phonk' (distorted 808 + cowbell melody + rolling hats), 'lofi' (jazzy keys, swung drums,
vinyl crackle) or 'cinematic' (no beat: score.py's own documentary pads). The beat starts on the title impact,
drops out for the twist sting, and hits harder during the climax."""
import numpy as np

SR = 48000
NOTE = lambda n: 440.0 * 2 ** ((n - 69) / 12)   # MIDI note -> Hz


def _lp(x, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f > hi] *= np.exp(-(f[f > hi] - hi) / (hi * 0.4)); return np.fft.irfft(X, len(x))


def _hp(x, lo):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f < lo] = 0; return np.fft.irfft(X, len(x))


def _env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


class _Bus:
    def __init__(self, n): self.x = np.zeros(n)

    def add(self, sig, at, g=1.0):
        i = int(at * SR)
        if i >= len(self.x) or i < 0: return
        k = min(len(sig), len(self.x) - i); self.x[i:i + k] += sig[:k] * g


def _sections(beats, total):
    """Where the beat plays (start, end, intensity): from the end of the cold open to the end, silent during sting beats."""
    cold_end = max([b['start'] + b['dur'] for b in beats if b['mode'] == 'COLD_OPEN'] or [0])
    segs = []
    for b in beats:
        a, z = b['start'], b['start'] + b['dur']
        if z <= cold_end or b.get('sting'): continue
        a = max(a, cold_end)
        level = 1.25 if b['mode'] == 'CLIMAX' else 1.0
        segs.append((a, z, level))
    return cold_end, segs


def _level_curve(n, segs, fade=0.25):
    e = np.zeros(n)
    for a, z, v in segs:
        i0, i1 = int(a * SR), min(n, int(z * SR)); e[i0:i1] = np.maximum(e[i0:i1], v)
    k = int(fade * SR); w = np.ones(k) / k
    return np.convolve(e, w, 'same')


def phonk(beats, total, rng):
    n = int(total * SR); bus = _Bus(n); bpm = 130.0; sb = 60 / bpm / 4   # one sixteenth
    root = 42                                                               # F#2 (bass), key F# minor
    cold_end, segs = _sections(beats, total)
    bass_line = [0, 0, 0, 3, 0, 0, -2, 0, 0, 0, 0, 5, 3, 0, -2, -4]          # per beat (4 bars of 4 beats), semitones
    bell_line = [12, 15, 12, 19, 17, 15, 12, 10, 12, 15, 17, 19, 22, 19, 17, 15]  # cowbell melody per 8th, 2 bars
    hat = _hp(rng.standard_normal(int(0.05 * SR)), 7000) * _env(int(0.05 * SR), 0.0005, 0.012)
    clap_n = int(0.25 * SR)
    clap = _lp(rng.standard_normal(clap_n), 6000) * _env(clap_n, 0.001, 0.06) * 0.9 + np.sin(2 * np.pi * 190 * np.arange(clap_n) / SR) * _env(clap_n, 0.001, 0.04) * 0.4

    def bass808(freq, dur, slide_from=None):
        m = int(dur * SR); t = np.arange(m) / SR
        f = np.full(m, freq) if slide_from is None else freq + (slide_from - freq) * np.exp(-t * 18)
        f = f * (1 + 2.0 * np.exp(-t * 45))                                   # punchy attack pitch drop
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.002) * np.exp(-t * 1.6)
        return np.tanh(s * 3.2) * 0.75                                        # distortion = phonk grit

    def cowbell(freq, dur=0.22):
        m = int(dur * SR); t = np.arange(m) / SR
        sq = lambda f: np.sign(np.sin(2 * np.pi * f * t))
        s = (sq(freq) + sq(freq * 1.48)) * 0.5
        return _lp(_hp(s, 400), 5200) * _env(m, 0.0008, 0.07) * 0.5

    t = cold_end; step = 0; prev = None
    while t < total - 0.2:
        beat = step // 4; bar_pos = step % 16
        if step % 4 == 0:                                                     # 808 on every beat, line over 4 bars
            note = root + bass_line[beat % 16]; fr = NOTE(note)
            bus.add(bass808(fr, sb * 4 * 0.98, slide_from=NOTE(prev) if prev and prev != note and rng.random() < 0.5 else None), t, 1.0)
            prev = note
        if bar_pos in (8,):                                                   # half-time clap on beat 3
            bus.add(clap, t, 0.7)
        roll = (beat % 8 == 7) and step % 4 >= 2                              # 32nd-note hat rolls at the end of phrases
        bus.add(hat, t, 0.35 if step % 2 == 0 else 0.22)
        if roll: bus.add(hat, t + sb / 2, 0.25)
        if step % 2 == 0:                                                     # cowbell melody on 8ths
            k = (step // 2) % len(bell_line)
            if bell_line[k] is not None and rng.random() > 0.12:
                bus.add(cowbell(NOTE(root + 24 + bell_line[k])), t, 0.55)
        t += sb; step += 1
    lvl = _level_curve(n, segs)
    return bus.x * lvl


def lofi(beats, total, rng):
    n = int(total * SR); bus = _Bus(n); bpm = 84.0; eighth = 60 / bpm / 2; swing = 0.16
    cold_end, segs = _sections(beats, total)
    chords = [[65, 69, 72, 76], [64, 67, 71, 74], [62, 65, 69, 72], [60, 64, 67, 71]]   # Fmaj7 Em7 Dm7 Cmaj7
    bar = 60 / bpm * 4

    def keys(notes, dur):
        m = int(dur * SR); t = np.arange(m) / SR; s = np.zeros(m)
        for nt in notes:
            f = NOTE(nt - 12)
            s += (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3) + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 5))
        trem = 1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)
        return s * trem * np.minimum(1, t / 0.01) * np.exp(-t * 0.55) / len(notes) * 0.55

    def kick():
        m = int(0.35 * SR); t = np.arange(m) / SR; return np.sin(2 * np.pi * (52 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 11)

    def snare():
        m = int(0.25 * SR); return _lp(_hp(rng.standard_normal(m), 900), 4500) * _env(m, 0.001, 0.07) * 0.55

    hat = _lp(_hp(rng.standard_normal(int(0.06 * SR)), 6000), 9000) * _env(int(0.06 * SR), 0.001, 0.02)
    t = cold_end; i = 0
    while t < total - 0.2:
        b8 = i % 8                                                            # eighth-notes in a bar
        tt = t + (swing * eighth if i % 2 else 0)
        if b8 == 0: bus.add(keys(chords[(i // 8) % 4], bar * 1.02), t, 1.0)
        if b8 in (0, 5): bus.add(kick(), tt, 0.9)
        if b8 in (2, 6): bus.add(snare(), tt, 0.7)
        bus.add(hat, tt, 0.18 if i % 2 else 0.26)
        t += eighth; i += 1
    crackle = np.zeros(n); idx = rng.integers(0, n - 50, size=int(total * 9))
    for j in idx: crackle[j:j + 40] += rng.uniform(-1, 1) * np.exp(-np.arange(40) / 6)
    hiss = _lp(rng.standard_normal(n), 3000) * 0.012
    x = _lp(bus.x, 3600) + crackle * 0.05 + hiss
    lvl = _level_curve(n, segs)
    return x * lvl


STYLES = {'phonk': phonk, 'lofi': lofi}


def pick(style, ep_id):
    if style in ('phonk', 'lofi', 'cinematic'): return style
    order = ['phonk', 'lofi', 'cinematic']                                    # 'rotate'
    try: num = int(str(ep_id)[:3])
    except ValueError: num = sum(map(ord, str(ep_id)))
    return order[(num - 1) % 3]


def make(style, beats, total, seed=5):
    if style not in STYLES: return None
    x = STYLES[style](beats, total, np.random.default_rng(seed))
    on = np.abs(x) > 1e-4                                   # balance by average loudness while the beat plays, not by peaks
    rms = np.sqrt((x[on] ** 2).mean()) if on.any() else 1.0
    return np.tanh(x / (rms + 1e-9) * 0.22 / 0.8) * 0.8
