"""Original 18 s instrumental for the CoinBox reel (B3D Labs owns it; no licence needed).

Same approved house style as the KeyCase track: warm downtempo lounge with Indian colour, 80 BPM,
bansuri-style flute, Rhodes-style keys, soft tabla, round bass, no distortion, soft high end.
New for CoinBox: G major (raga Yaman colour, C#), a different progression and melody, and a
santoor-like hammered shimmer on the intro and end card (a gentle nod to coins).

Bars are 3 s long so every bar line lands on the reel's structure:
intro 0-3 s, groove 3-15 s, outro on the end card 15-18 s.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from music_kit import (N, BEAT, mtof, filt, add, santoor, rhodes, flute, tabla_na, tabla_ge, soft_kick, snap,
                       shaker, bass, make_ir, verb, write_wav)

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
ir = make_ir()
mix = verb(keys, 0.35, ir) + verb(fl, 0.5, ir) * 1.25 + verb(perc, 0.18, ir) * 0.8 + low * 0.6
mix = filt(mix, "high", 30)
mix = mix * 0.8 + filt(mix, "low", 9000, 1) * 0.2          # soft high-shelf cut
write_wav(mix, sys.argv[1])
