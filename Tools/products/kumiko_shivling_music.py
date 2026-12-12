"""Original 18 s instrumental for the Kumiko Shivling reel (B3D Labs owns it; no licence needed).

House style (warm 80 BPM lounge, bansuri-style flute, Rhodes-style keys, soft tabla, round bass), but calmer
and more meditative: the five notes of raga Malkauns on D (D F G Bb C), a raga traditionally associated with
Shiva, over a soft tanpura-like drone, with one temple bell on the opening and one on the end card.

Bars are 3 s: intro 0-3 s, groove 3-15 s, outro on the end card 15-18 s.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from music_kit import (SR, N, BEAT, mtof, filt, add, rhodes, flute, tabla_na, tabla_ge, soft_kick, shaker, bass,
                       make_ir, verb, write_wav)

b2t = lambda b: b * BEAT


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


# ---------------------------------------------------------------- arrangement
keys, fl, perc, low, drone = (np.zeros((N, 2)) for _ in range(5))

Dq = [50, 55, 60, 65]            # D G C F: open, unresolved calm
Bb9 = [46, 53, 58, 62, 72 - 12]
Gm7 = [43, 53, 58, 62, 67]
C7s = [48, 55, 58, 65]
bars = [(Dq, 38), (Bb9, 34), (Gm7, 31), (C7s, 36), (Bb9, 34), (Dq, 38)]

for bi, (ch, root) in enumerate(bars):
    t0 = bi * 3.0
    if bi in (0, 5):
        for k, m in enumerate(ch + [70] if bi == 0 else ch + [74]):
            add(keys, rhodes(m, 3.3, 0.75), t0 + 0.1 * k, gain=0.15)
    else:
        for m in ch:
            add(keys, rhodes(m, 1.6, 0.8), t0, gain=0.14)
            add(keys, rhodes(m, 1.5, 0.5), t0 + b2t(2), gain=0.09)
    if 1 <= bi <= 4:
        add(low, bass(root, 1.6), t0, gain=0.95)
        add(low, bass(root + 12, 0.9), t0 + b2t(2.5), gain=0.6)
    # tanpura cycle tuned Ma-Sa-Sa-Sa (G D D D), as is usual for Malkauns
    for b, m, pan in ((0, 43, -0.3), (1, 50, 0.2), (2, 50, -0.1), (3, 38, 0.0)):
        add(drone, tanpura(m, 3.2, 0.8), t0 + b2t(b), pan=pan, gain=0.55)
add(low, bass(38, 3.0), 15.0, gain=0.8)

add(drone, bell(74, 5.0, 1.0), 0.1, pan=0.1, gain=0.8)
add(drone, bell(74, 2.9, 0.9), 15.0, pan=0.1, gain=0.8)

# flute melody: (beat, midi, length in beats, glide-from midi or None)
mel = [
    (1.5, 67, 0.5, None), (2.0, 70, 1.9, 67),
    (4.0, 72, 1.0, 70), (5.0, 70, 0.5, None), (5.5, 67, 0.5, None), (6.0, 65, 0.5, None), (6.5, 67, 1.6, 65),
    (8.5, 70, 0.5, None), (9.0, 72, 0.5, None), (9.5, 74, 2.0, 72), (11.5, 72, 0.5, None),
    (12.0, 70, 1.0, 72), (13.0, 72, 0.5, None), (13.5, 70, 0.5, None), (14.0, 67, 1.9, 70),
    (16.0, 65, 0.5, None), (16.5, 67, 0.5, None), (17.0, 70, 1.0, 67), (18.0, 72, 0.5, None),
    (18.5, 70, 0.5, None), (19.0, 67, 0.9, None),
    (20.0, 65, 1.0, 67), (21.0, 62, 2.6, 65),
]
for b, m, L, g in mel:
    add(fl, flute(m, L * BEAT + 0.06, glide_from=g, glide=0.2, vib=L >= 1.0), b2t(b), pan=0.08, gain=0.42)

# percussion: sparse, hand-played feel, no snap (bars 1-4 only)
K = soft_kick()
for bi in range(1, 5):
    t0 = bi * 3.0
    add(perc, K, t0, gain=0.7)
    for e in range(8):
        add(perc, shaker(), t0 + b2t(e * 0.5 + (0.08 if e % 2 else 0)), pan=-0.35, gain=0.8 if e % 2 else 0.45)
    for b, kind, v in ((0, "ge", 0.5), (1.0, "na", 0.55), (1.5, "na", 0.4), (2.0, "ge", 0.75), (2.5, "na", 0.4),
                       (3.0, "na", 0.6), (3.75, "na", 0.35)):
        add(perc, tabla_na(f0=mtof(62), vel=v) if kind == "na" else tabla_ge(v), t0 + b2t(b),
            pan=0.3 if kind == "na" else -0.1)
add(perc, tabla_ge(0.8), 15.0)

# ---------------------------------------------------------------- mix
ir = make_ir()
mix = (verb(keys, 0.4, ir) + verb(fl, 0.6, ir) * 1.2 + verb(perc, 0.22, ir) * 0.75 + verb(drone, 0.3, ir) * 0.7
       + low * 0.55)
mix = filt(mix, "high", 30)
mix = mix * 0.75 + filt(mix, "low", 8000, 1) * 0.25          # soft high-shelf cut
write_wav(mix, sys.argv[1])
