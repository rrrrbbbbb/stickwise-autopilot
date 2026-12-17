"""Procedural documentary score, built from the episode's beats (no music files, no licences needed):
cold-open heartbeat + hook hits, whooshes and impacts on cuts, a riser into the title, thunder on lightning,
rain or shower beds, ticking tension under chalk diagrams, drums in the climax, a sting for the twist,
a resolving chord at the end, narration ducking. Loudness is normalised to -14 LUFS afterwards."""
import subprocess
import numpy as np
from voice import SR, write_wav


def _lp(x, hi, lo=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(f)
    m[f < lo] = 0; m[f > hi] = np.exp(-(f[f > hi] - hi) / (hi * 0.5)); return np.fft.irfft(X * m, len(x))


def make(beats, vo_clips, vo_offsets, out_wav, seed=11, style='cinematic'):
    rng = np.random.default_rng(seed); beat_music = style in ('phonk', 'lofi')
    total = beats[-1]['start'] + beats[-1]['dur']; N = int(total * SR)
    L = np.zeros(N); R = np.zeros(N); M = np.zeros(N)

    def add(buf, sig, at, g=1.0):
        i = int(at * SR)
        if i < 0: sig = sig[-i:]; i = 0
        n = min(len(sig), N - i)
        if n > 0: buf[i:i + n] += sig[:n] * g

    def env(segs, ramp=0.15):
        e = np.zeros(N)
        for a, b, v in segs:
            i0, i1 = int(a * SR), min(N, int(b * SR)); r = max(1, min(int(ramp * SR), (i1 - i0) // 2))
            w = np.full(i1 - i0, v, float); w[:r] *= np.linspace(0, 1, r); w[-r:] *= np.linspace(1, 0, r); e[i0:i1] += w
        return e

    def boom(dur=2.2, f0=90, f1=32, g=1.0):
        n = int(dur * SR); t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t * 6)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) + _lp(rng.standard_normal(n), 1800) * np.exp(-t * 18) * 0.6) * g

    def whoosh(dur=0.7):
        n = int(dur * SR); t = np.arange(n) / SR; return _lp(rng.standard_normal(n), 3500, 300) * (t / dur) ** 2.5 * 0.5

    def thunder(dur=3.4):
        n = int(dur * SR); br = np.cumsum(rng.standard_normal(n)); br -= np.convolve(br, np.ones(2400) / 2400, 'same'); br /= np.abs(br).max() + 1e-9
        t = np.arange(n) / SR; e = (1 - np.exp(-t * 30)) * np.exp(-t * 1.3) * (1 + 0.6 * np.sin(t * 11) * np.exp(-t)); return _lp(br * e, 380, 20) * 0.9

    def thump(g=1.0):
        n = int(0.35 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (48 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 14) * g

    def tick():
        n = int(0.05 * SR); t = np.arange(n) / SR; return _lp(rng.standard_normal(n), 9000, 2500) * np.exp(-t * 120) * 0.25

    def kick():
        n = int(0.4 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (45 + 110 * np.exp(-t * 40)) * t) * np.exp(-t * 9)

    def chord(freqs, dur, att=1.5, rel=2.0, bright=4):
        n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
        for f in freqs:
            for h in range(1, bright + 1):
                for det in (-0.12, 0.12): s += np.sin(2 * np.pi * f * h * (1 + det / 100) * t + rng.uniform(0, 6)) / (h ** 1.6)
        e = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel)); return s * e / len(freqs) / 6

    def riser(dur=4.2):
        n = int(dur * SR); t = np.arange(n) / SR
        return (_lp(rng.standard_normal(n), 6000, 500) * 0.25 + np.sin(2 * np.pi * np.cumsum(200 + 1000 * (t / dur) ** 2) / SR) * 0.12) * (t / dur) ** 2.2

    # beds: rain / shower
    rl = _lp(rng.standard_normal(N), 5000, 400); rr = _lp(rng.standard_normal(N), 5000, 400); k = 0.05 / (np.std(rl) + 1e-9)
    rain_segs = [(b['start'], b['start'] + b['dur'], 1.15 if b['mode'] == 'CLIMAX' else 0.9) for b in beats if b.get('rain') and not (isinstance(b['rain'], dict) and b['rain'].get('zone'))]
    shower_segs = [(b['start'], b['start'] + b['dur'], 0.8) for b in beats if isinstance(b.get('rain'), dict) and b['rain'].get('zone')]
    rE = env(rain_segs); sE = env(shower_segs)
    sh = _lp(rng.standard_normal(N), 9000, 1500); sh *= 0.05 / (np.std(sh) + 1e-9)
    L += rl * k * rE + sh * sE; R += rr * k * rE + sh * sE

    cold = [b for b in beats if b['mode'] == 'COLD_OPEN']
    if cold:  # heartbeat under the cold open, hook hits, riser into the last cold-open beat (the title)
        end = cold[-1]['start']; hb = 0.0
        while hb < end - 0.3:
            add(M, thump(0.55), hb); add(M, thump(0.35), hb + 0.22); hb += 0.92 - 0.25 * (hb / max(end, 1))
        if end > 4.5: add(M, riser(min(4.2, end - 0.5)), end - min(4.2, end - 0.5))
        add(M, boom(g=1.3), end); add(M, chord([55, 82.4, 110], 5.0, att=0.02, rel=4.5, bright=3) * 2.2, end)
        for b in cold:
            for h in b.get('hooks', []): add(M, thump(0.9), b['start'] + h['t'])
    for b in beats:
        if b.get('cutFlash') and b['start'] > 0.1: add(M, whoosh(0.7), b['start'] - 0.7, 0.8)
        if b.get('cutFlash'): add(M, boom(g=0.7), b['start'])
        for f in b.get('flashes', []):
            th = thunder(); add(L, th, b['start'] + f + 0.28); add(R, th, b['start'] + f + 0.29)
        if b['mode'] == 'CLIMAX' and not beat_music:
            x = b['start']
            while x < b['start'] + b['dur'] - 0.2: add(M, kick() * 0.8, x); add(M, tick(), x + 0.25, 1.2); x += 0.5
            for h in b.get('hooks', []): add(M, boom(g=1.0), b['start'] + h['t'])
        if b.get('sting'):
            add(M, chord([103.8, 110, 155.6, 233], 3.5, att=0.05, rel=3, bright=5) * 1.4, b['start'])
    # pads per chapter (minor colours), ticks under chalk diagrams (cinematic style only)
    pads = [[110, 130.8, 164.8], [98, 116.5, 146.8], [87.3, 110, 130.8], [103.8, 123.5, 155.6], [92.5, 110, 138.6]]
    body = [b for b in beats if b['mode'] not in ('COLD_OPEN', 'CLIMAX')]
    groups = []
    for b in body:
        if groups and groups[-1][0] == b.get('chapter') and abs(groups[-1][2] - b['start']) < 0.01: groups[-1][2] = b['start'] + b['dur']
        else: groups.append([b.get('chapter'), b['start'], b['start'] + b['dur']])
    for gi, (ch, a, z) in enumerate([] if beat_music else (groups[:-1] if len(groups) > 1 else groups)):
        add(M, chord(pads[gi % len(pads)], z - a + 0.5, att=2, rel=2) * 0.9, a)
    if len(groups) > 1 and not beat_music:
        a, z = groups[-1][1], groups[-1][2]; add(M, chord([110, 138.6, 164.8, 220], z - a, att=1.2, rel=3) * 1.2, a)
    for b in ([] if beat_music else body):
        if b['set'] == 'void':
            x = b['start']
            while x < b['start'] + b['dur'] - 0.1: add(M, tick(), x, 0.9 if int((x - b['start']) * 2) % 4 == 0 else 0.5); x += 0.5
    # narration + ducking
    vo = np.zeros(N)
    for clip, at in zip(vo_clips, vo_offsets): add(vo, clip, at)
    vo *= 0.92 / (np.abs(vo).max() + 1e-9)
    act = np.convolve((np.abs(vo) > 0.015).astype(float), np.ones(int(0.25 * SR)) / (0.25 * SR), 'same'); duck = 1 - 0.5 * np.clip(act * 3, 0, 1)
    M = M / (np.abs(M).max() + 1e-9) * 0.55
    if beat_music:
        import music
        mus = music.make(style, beats, total, seed)
        if mus is not None:
            mus = mus[:N] if len(mus) >= N else np.pad(mus, (0, N - len(mus)))
            duck_m = 1 - 0.62 * np.clip(act * 3, 0, 1)            # music dips further under the narrator
            M = M + mus * 0.5 * duck_m / np.maximum(duck, 1e-3)    # (the general duck is applied below)
    L = (L + M) * duck + vo; R = (R + M) * duck + vo
    fade = np.ones(N); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo)
    mix = np.stack([L * fade, R * fade], 1); mix = np.tanh(mix * 1.1 / (np.abs(mix).max() + 1e-9)) * 0.97
    raw = out_wav.replace('.wav', '_raw.wav'); write_wav(raw, mix.reshape(-1), channels=2)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), out_wav], check=True)
    return out_wav
