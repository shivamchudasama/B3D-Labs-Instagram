"""B3D Labs music kit: synthesised instruments and mastering for original reel tracks.

House style: warm downtempo lounge with Indian colour, 80 BPM (3 s bars, so every bar line lands on a reel
cut), soft high end, no distortion. Used by Tools/products/*_music.py.
"""
import wave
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
    if i >= len(dst):
        return
    sig = sig[: len(dst) - i]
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


def bell(m, dur=5.0, vel=1.0):
    """Temple bell: inharmonic partials, the high ones dying first; soft strike."""
    t = np.arange(int(dur * SR)) / SR
    f = mtof(m)
    s = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t / d)
            for h, a, d in ((0.5, 0.5, 2.2), (1, 1.0, 1.8), (1.003, 0.5, 1.8), (1.19, 0.35, 1.1), (1.5, 0.2, 0.9),
                            (2.0, 0.35, 0.7), (2.67, 0.12, 0.35)))
    return filt(s * np.minimum(1, t / 0.006), "low", 3500) * np.minimum(1, (t[-1] - t) / 0.4) * vel * 0.2


def tanpura(m, dur=3.2, vel=1.0):
    """Drone string: slow bloom of overtones after the pluck."""
    t = np.arange(int(dur * SR)) / SR
    f = mtof(m)
    s = 0
    for h in range(1, 9):
        bloom = np.exp(-((t - 0.09 * h) / 0.8) ** 2) * 0.7 + 0.3
        s = s + np.sin(2 * np.pi * f * h * t + h) * bloom * np.exp(-t / 1.6) / h ** 1.1
    return filt(s * np.minimum(1, t / 0.03) * np.minimum(1, (t[-1] - t) / 0.4), "low", 2600) * vel * 0.16


# ---------------------------------------------------------------- space and master

def make_ir():
    ir_len = int(2.8 * SR)
    irt = np.arange(ir_len) / SR
    ir = np.stack([rng.normal(0, 1, ir_len), rng.normal(0, 1, ir_len)], 1)
    ir = filt(ir, "low", 4500) * np.exp(-irt / 0.65)[:, None]
    ir[: int(0.02 * SR)] = 0  # 20 ms pre-delay keeps the dry note clear
    ir /= np.sqrt((ir ** 2).sum(0))
    return ir


def verb(x, wet, ir):
    """Add a soft hall reverb (pass one make_ir() result for the whole track)."""
    return x + wet * np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)


def write_wav(mix, path):
    """Fade the tail, normalise and save as 16-bit stereo."""
    fade = np.ones(len(mix))
    fade[-int(1.0 * SR):] = np.linspace(1, 0, int(1.0 * SR)) ** 1.5
    mix = mix * fade[:, None]
    mix = mix * (0.89 / np.abs(mix).max())

    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype("<i2").tobytes())
    print("wrote", path)
