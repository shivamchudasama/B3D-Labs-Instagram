"""Original 20.9 s instrumental for the Extra Swirl 5-in-1 reel (B3D Labs owns it; no licence needed).

House style (warm lounge, bansuri-style flute, Rhodes-style keys, soft tabla, round bass, soft high end), a little
lighter and livelier: D major at 94 BPM. A rising santoor note marks each of the five fidgets (D F# A B D), and
soft percussion follows the moves on screen: ticks for the dial, knocks for the lever and tray, a flutter for the fan.

Cuts (extra_swirl_reel.py) fall on beats 4, 7, 10, 13, 16, 20, 24 and 28; the drums stop on the end card (beat 28).
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from music_kit import (SR, rng, mtof, filt, add, santoor, rhodes, flute, tabla_na, tabla_ge, soft_kick, snap, shaker,
                       bass, make_ir, verb, write_wav)

BEAT = 60 / 94
END = 28                                  # the end card's first beat
SECONDS = END * BEAT + 3.0
N = int(SR * SECONDS)
b2t = lambda b: b * BEAT
keys, fl, perc, low, moves = (np.zeros((N, 2)) for _ in range(5))

# ---------------------------------------------------------------- harmony (4-beat bars)
Dmaj9 = [50, 54, 57, 61, 64]
Bm9 = [47, 50, 54, 57, 61]
Gmaj9 = [43, 50, 54, 57, 59]
A9s = [45, 50, 52, 55, 59]
Em9 = [52, 55, 59, 62, 66]
bars = [(Dmaj9, 38), (Bm9, 35), (Gmaj9, 31), (A9s, 33), (Bm9, 35), (Em9, 40), (A9s, 33)]

for bi, (ch, root) in enumerate(bars):
    t0 = b2t(4 * bi)
    if bi == 0:                           # rolled opening chord
        for k, m in enumerate(ch):
            add(keys, rhodes(m, 2.8, 0.8), t0 + 0.06 * k, gain=0.16)
        continue
    for m in ch:                          # on 1, and a soft push before 3
        add(keys, rhodes(m, 1.2, 0.85), t0, gain=0.14)
        add(keys, rhodes(m, 1.3, 0.55), t0 + b2t(1.5), gain=0.10)
    add(low, bass(root, 1.1), t0, gain=0.95)
    add(low, bass(root + 12, 0.55), t0 + b2t(1.5), gain=0.5)
    add(low, bass(root + 7, 0.8), t0 + b2t(2.5), gain=0.7)
for k, m in enumerate([38 + 12, 57, 61, 64, 69]):       # end card: open D chord, rolled
    add(keys, rhodes(m, 2.9, 0.8), b2t(END) + 0.07 * k, gain=0.17)
add(low, bass(38, 2.8), b2t(END), gain=0.9)

# ---------------------------------------------------------------- santoor: one rising note per fidget
for k, m in enumerate([62, 66, 69, 73, 76]):
    add(keys, santoor(m, 1.3, 0.8 - 0.07 * k), b2t(0.25 + 0.25 * k), pan=-0.2 + 0.1 * k)
for b, m in ((4, 74), (7, 78), (10, 81), (13, 83), (16, 86)):
    add(keys, santoor(m, 1.5, 1.15), b2t(b), pan=-0.1)
    add(keys, santoor(m - 12, 1.5, 0.7), b2t(b), pan=0.15)
for k, m in enumerate([86, 83, 81, 78, 74]):
    add(keys, santoor(m, 1.5, 0.75 - 0.06 * k), b2t(END + 0.5 + 0.25 * k), pan=0.2 - 0.1 * k)

# ---------------------------------------------------------------- flute: (beat, midi, length in beats, glide-from)
mel = [
    (1.75, 74, 0.5, None), (2.25, 76, 0.5, None), (2.75, 78, 1.9, 76),
    (6.0, 76, 0.5, None), (6.5, 74, 1.4, None),
    (8.0, 71, 0.5, None), (8.5, 74, 0.45, None), (9.5, 76, 0.5, None), (10.0, 78, 1.0, 76), (11.0, 76, 0.9, None),
    (12.5, 74, 0.5, None), (13.0, 76, 0.5, None), (13.5, 71, 1.3, None),
    (15.5, 74, 0.5, None), (16.0, 78, 0.9, 76), (17.0, 76, 0.5, None), (17.5, 74, 0.5, None), (18.0, 71, 0.95, 74),
    (19.5, 74, 0.5, None), (20.0, 79, 1.4, 78), (21.5, 78, 0.5, None), (22.0, 76, 0.95, None), (23.0, 74, 0.9, 76),
    (24.0, 76, 0.5, None), (24.5, 78, 0.5, None), (25.0, 81, 1.5, 78), (26.5, 78, 0.5, None), (27.0, 76, 0.95, None),
    (28.0, 74, 3.2, 76),
]
for b, m, L, g in mel:
    add(fl, flute(m, L * BEAT + 0.05, glide_from=g, glide=0.13, vib=L >= 1.2), b2t(b), pan=0.1, gain=0.38)

# ---------------------------------------------------------------- groove (from the first bar line to the end card)
K, S = soft_kick(), snap()
for bi in range(1, 7):
    t0 = b2t(4 * bi)
    add(perc, K, t0, gain=0.8)
    add(perc, K, t0 + b2t(2.5), gain=0.5)
    for b in (1, 3):
        add(perc, S, t0 + b2t(b), pan=0.1, gain=0.5)
    for e in range(8):
        add(perc, shaker(), t0 + b2t(e * 0.5 + (0.07 if e % 2 else 0)), pan=-0.35, gain=0.9 if e % 2 else 0.5)
    for b, kind, v in ((0.5, "na", 0.45), (1.5, "na", 0.4), (2.0, "ge", 0.55), (2.75, "na", 0.35), (3.5, "na", 0.5)):
        add(perc, tabla_na(f0=mtof(62), vel=v) if kind == "na" else tabla_ge(v), t0 + b2t(b), pan=0.3 if kind == "na" else -0.1)
for b, v in ((3.0, 0.35), (3.5, 0.45), (3.75, 0.5)):    # pick-up into the groove
    add(perc, tabla_na(f0=mtof(62), vel=v), b2t(b), pan=0.3)
add(perc, tabla_ge(0.7), b2t(END))


# ---------------------------------------------------------------- the moves on screen (each shot's first beat + seconds into the shot)
def tick(f, dur=0.09, vel=1.0):
    """Small wooden tick."""
    t = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.012) + 0.4 * np.sin(2 * np.pi * f * 1.52 * t) * np.exp(-t / 0.007)
    return filt(s * np.minimum(1, t / 0.0012), "low", 3800) * vel * 0.35


def flutter(dur=0.95):
    """Soft fan flutter that slows down."""
    t = np.arange(int(dur * SR)) / SR
    rate = 26 * np.exp(-t / 0.9)
    s = filt(rng.normal(0, 1, len(t)), "band", [500, 1900]) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rate) / SR)) ** 2
    return s * np.minimum(1, t / 0.03) * np.exp(-t / 0.38) * 0.28


for k in range(7):                        # dial, beats 5.25 to 6.75
    add(moves, tick(1150 + 60 * (k % 2), vel=0.55 + 0.1 * (k % 2)), b2t(5.25 + 0.25 * k), pan=-0.15)
add(moves, tick(520, 0.14, 1.1), b2t(7) + 0.64, pan=-0.1)        # lever down, lever up
add(moves, tick(760, 0.12, 0.9), b2t(7) + 1.36, pan=-0.1)
for k, m in enumerate([69, 71, 74, 76, 78, 76]):         # swirl: a small turning figure
    add(moves, santoor(m, 0.8, 0.45), b2t(10.75 + 0.25 * k), pan=-0.2 + 0.08 * k)
add(moves, tick(480, 0.14, 1.0), b2t(13) + 0.86, pan=-0.2)        # tray out, tray in
add(moves, tick(620, 0.14, 1.0), b2t(13) + 1.34, pan=-0.05)
for t in (b2t(16) + 0.86, b2t(16) + 1.38):                         # fan flicks
    add(moves, flutter(), t, pan=0.2)

# ---------------------------------------------------------------- mix
ir = make_ir()
mix = (verb(keys, 0.32, ir) + verb(fl, 0.48, ir) * 1.15 + verb(perc, 0.16, ir) * 0.75 + verb(moves, 0.2, ir) * 0.7
       + low * 0.58)
mix = filt(mix, "high", 30)
mix = mix * 0.75 + filt(mix, "low", 8500, 1) * 0.25          # soft high-shelf cut
write_wav(mix, sys.argv[1])
