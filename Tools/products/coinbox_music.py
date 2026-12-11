"""Original 18 s instrumental for the CoinBox reel (B3D Labs owns it; no licence needed).

Same approved house style as the KeyCase track: warm downtempo lounge with Indian colour, 80 BPM,
bansuri-style flute, Rhodes-style keys, soft tabla, round bass, no distortion, soft high end.
New for CoinBox: G major (raga Yaman colour, C#), a different progression and melody, and a
santoor-like hammered shimmer on the intro and end card (a gentle nod to coins).

Bars are 3 s long so every bar line lands on the reel's structure:
intro 0-3 s, groove 3-15 s, outro on the end card 15-18 s.
"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
DUR = 18.0
N = int(SR * DUR)
BEAT = 0.75  # 80 BPM
rng = np.random.default_rng(23)
mtof = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x, axis=0)


def add(dst, sig, t, pan=0.0, gain=1.0):
    i = int(round(t * SR))
    if i >= N:
        return
    sig = sig[: N - i]
    if sig.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
        dst[i:i + len(sig), 0] += sig * gain * l
        dst[i:i + len(sig), 1] += sig * gain * r
    else:
        dst[i:i + len(sig)] += sig * gain


# ---------------------------------------------------------------- instruments

def santoor(m, dur=1.2, vel=1.0):
    """Hammered-dulcimer pluck: paired, slightly detuned strings, bright attack that softens fast."""
    t = np.arange(int(dur * SR)) / SR
    f = mtof(m)
    s = sum(a * np.sin(2 * np.pi * f * h * t * (1 + d)) * np.exp(-t / dc)
            for h, a, dc in ((1, 1.0, 0.7), (2, 0.35, 0.35), (3, 0.12, 0.18)) for d in (-0.0015, 0.0015))
    return filt(s * np.minimum(1, t / 0.002), "low", 5000) * vel * 0.18


def rhodes(m, dur, vel=1.0):
    """FM electric piano: soft tine bell on top of a round body, stereo tremolo."""
    f = mtof(m)
    t = np.arange(int(dur * SR)) / SR
    idx = (1.2 * vel) * np.exp(-t / 0.35) + 0.15
    body = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    tine = 0.12 * vel * np.sin(2 * np.pi * f * 7.0 * t) * np.exp(-t / 0.06)
    env = (1 - np.exp(-t / 0.004)) * np.exp(-t / 1.8) * np.minimum(1, (t[-1] - t) / 0.25)
    s = (body + tine) * env
    trem = 0.5 + 0.5 * np.sin(2 * np.pi * 3.2 * t)
    return np.stack([s * (0.75 + 0.25 * trem), s * (0.75 + 0.25 * (1 - trem))], 1)


def flute(m, dur, glide_from=None, glide=0.16, vib=True):
    """Bansuri-like tone: near-sine with soft breath, delayed vibrato, optional meend."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    pitch = np.full(n, float(m))
    if glide_from is not None:
        k = np.clip(t / glide, 0, 1)
        k = k * k * (3 - 2 * k)
        pitch = glide_from + (m - glide_from) * k
    if vib:
        depth = 0.18 * np.clip((t - 0.25) / 0.4, 0, 1)            # semitones
        pitch = pitch + depth * np.sin(2 * np.pi * 5.2 * t)
    f = mtof(pitch)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.32 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph) + 0.05 * np.sin(4 * ph)
    breath = filt(rng.normal(0, 1, n), "band", [800, 3500]) * 0.035
    env = np.minimum(1, t / 0.07) * np.minimum(1, (t[-1] - t) / 0.12)
    env *= 0.85 + 0.15 * np.minimum(1, t / 0.4)                     # gentle swell
    return (tone + breath) * env * 0.5


def tabla_na(f0=mtof(62), vel=1.0):
    """Dayan stroke: harmonic ring (the tabla's near-harmonic overtones), quick decay."""
    t = np.arange(int(0.6 * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f0 * h * t) * np.exp(-t / d)
            for h, a, d in ((1, 1.0, 0.28), (2, 0.5, 0.18), (3, 0.3, 0.12), (4, 0.15, 0.08)))
    tap = filt(rng.normal(0, 1, len(t)), "band", [1500, 4000]) * np.exp(-t / 0.004) * 0.2
    return (s + tap) * vel * 0.35


def tabla_ge(vel=1.0):
    """Bayan stroke: low boom with the characteristic upward pitch bend."""
    t = np.arange(int(0.7 * SR)) / SR
    f = 75 + 35 * (1 - np.exp(-t / 0.12))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.3)
    return s * np.minimum(1, t / 0.003) * vel * 0.6


def soft_kick():
    t = np.arange(int(0.5 * SR)) / SR
    f = 48 + 40 * np.exp(-t / 0.05)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.25)
    return filt(s * np.minimum(1, t / 0.002), "low", 900) * 0.9


def snap():
    t = np.arange(int(0.18 * SR)) / SR
    s = filt(rng.normal(0, 1, len(t)), "band", [1200, 3200]) * np.exp(-t / 0.03)
    return s * 0.3


def shaker():
    t = np.arange(int(0.12 * SR)) / SR
    s = filt(rng.normal(0, 1, len(t)), "band", [3000, 6500])
    return s * np.sin(np.pi * np.clip(t / 0.08, 0, 1)) * 0.08    # soft swell, no click


def bass(m, dur):
    t = np.arange(int(dur * SR)) / SR
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    env = np.minimum(1, t / 0.01) * np.exp(-t / 1.2) * np.minimum(1, (t[-1] - t) / 0.08)
    return s * env * 0.55


# ---------------------------------------------------------------- arrangement
keys, fl, perc, low = (np.zeros((N, 2)) for _ in range(4))
b2t = lambda b: b * BEAT

Gmaj9 = [43, 47, 50, 54, 57]
Em9 = [52, 55, 59, 62, 66]
Cmaj9 = [48, 52, 55, 59, 62]
Am9D = [45, 52, 55, 59, 60]
Bm7 = [47, 50, 54, 57, 62]
bars = [(Gmaj9, 31), (Em9, 40), (Cmaj9, 36), (Bm7, 35), (Am9D, 38), (Gmaj9, 31)]

for bi, (ch, root) in enumerate(bars):
    t0 = bi * 3.0
    if bi in (0, 5):     # rolled, spacious chord in intro/outro
        for k, m in enumerate(ch + [71] if bi == 5 else ch):
            add(keys, rhodes(m, 3.4 if bi == 5 else 3.1, 0.8), t0 + 0.07 * k, gain=0.16)
    else:                # gentle comp: on 1, and a soft push on the "and" of 2
        for m in ch:
            add(keys, rhodes(m, 1.4, 0.9), t0, gain=0.15)
            add(keys, rhodes(m, 1.6, 0.6), t0 + b2t(1.5), gain=0.11)
    if 1 <= bi <= 4:
        add(low, bass(root, 1.4), t0, gain=1.0)
        add(low, bass(root + (7 if bi % 2 else 12), 0.9), t0 + b2t(2.5), gain=0.8)
add(low, bass(31, 3.0), 15.0, gain=0.9)

# santoor shimmer: a rising arpeggio on the hook, a falling one on the end card
for k, m in enumerate([67, 71, 74, 78, 79, 83]):
    add(keys, santoor(m, 1.4, 0.9 - 0.08 * k), 0.15 + 0.16 * k, pan=-0.25 + 0.1 * k)
for k, m in enumerate([83, 81, 78, 74, 71, 67]):
    add(keys, santoor(m, 1.6, 0.8 - 0.07 * k), 15.2 + 0.2 * k, pan=0.25 - 0.1 * k)

# flute melody: (beat, midi, length in beats, glide-from midi or None)
mel = [
    (1.5, 71, 0.5, None), (2.0, 74, 1.0, 72), (3.0, 76, 0.5, None), (3.5, 74, 0.5, None),
    (4.0, 71, 1.5, None), (5.5, 69, 0.5, None),
    (6.0, 67, 0.5, None), (6.5, 69, 0.5, None), (7.0, 71, 1.5, 69),
    (8.5, 72, 0.5, None), (9.0, 74, 0.5, None), (9.5, 76, 0.5, None), (10.0, 79, 1.5, 76),
    (11.5, 78, 0.25, None), (11.75, 76, 0.25, None),
    (12.0, 74, 1.0, None), (13.0, 76, 0.5, None), (13.5, 74, 0.5, None), (14.0, 73, 0.5, None),
    (14.5, 69, 1.3, None),
    (16.5, 71, 0.5, None), (17.0, 72, 0.5, None), (17.5, 74, 0.5, None), (18.0, 78, 1.0, 76),
    (19.0, 76, 0.9, None),
    (20.0, 74, 1.0, None), (21.0, 71, 2.6, 72),
]
for b, m, L, g in mel:
    add(fl, flute(m, L * BEAT + 0.06, glide_from=g, vib=L >= 1.0), b2t(b), pan=0.1, gain=0.42)

# percussion: half-time groove, tabla accents (bars 1-4 only)
K, S = soft_kick(), snap()
for bi in range(1, 5):
    t0 = bi * 3.0
    add(perc, K, t0, gain=0.9)
    add(perc, K, t0 + b2t(2.5), gain=0.55)
    add(perc, S, t0 + b2t(1), pan=0.1, gain=0.6)
    add(perc, S, t0 + b2t(3), pan=0.1, gain=0.6)
    for e in range(8):   # swung shaker 8ths
        add(perc, shaker(), t0 + b2t(e * 0.5 + (0.08 if e % 2 else 0)), pan=-0.35,
            gain=1.0 if e % 2 else 0.6)
    for b, kind, v in ((0.5, "na", 0.6), (1.5, "na", 0.5), (2.0, "ge", 0.7), (2.75, "na", 0.45),
                       (3.5, "na", 0.6)):
        add(perc, tabla_na(f0=mtof(67), vel=v) if kind == "na" else tabla_ge(v), t0 + b2t(b),
            pan=0.3 if kind == "na" else -0.1)
add(perc, tabla_ge(0.9), 15.0)
add(perc, tabla_na(f0=mtof(67), vel=0.6), 15.0 + b2t(0.5), pan=0.3)

# ---------------------------------------------------------------- mix
ir_len = int(2.8 * SR)
irt = np.arange(ir_len) / SR
ir = np.stack([rng.normal(0, 1, ir_len), rng.normal(0, 1, ir_len)], 1)
ir = filt(ir, "low", 4500) * np.exp(-irt / 0.65)[:, None]
ir[: int(0.02 * SR)] = 0  # 20 ms pre-delay keeps the dry note clear
ir /= np.sqrt((ir ** 2).sum(0))


def verb(x, wet):
    return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in range(2)], 1)


mix = verb(keys, 0.35) + verb(fl, 0.5) * 1.25 + verb(perc, 0.18) * 0.8 + low * 0.6
mix = filt(mix, "high", 30)
mix = mix * 0.8 + filt(mix, "low", 9000, 1) * 0.2          # soft high-shelf cut
fade = np.ones(N)
fade[-int(1.0 * SR):] = np.linspace(1, 0, int(1.0 * SR)) ** 1.5
mix *= fade[:, None]
mix *= 0.89 / np.abs(mix).max()

with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
