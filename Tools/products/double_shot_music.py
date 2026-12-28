"""Original 21.7 s instrumental for the Double Shot 5-in-1 reel (B3D Labs owns it; no licence needed).

House style (warm lounge, bansuri-style flute, Rhodes-style keys, soft tabla, round bass, soft high end) as a small coffee
bar: G major at 90 BPM with lightly swung off-beats. A rising santoor note marks each of the five fidgets (G A B D G), and
soft percussion follows the moves on screen. All sounds are composed; nothing is recorded from the clips.

Cuts (double_shot_reel.py) fall on beats 4, 7, 10, 13, 17, 20, 24 and 28; the drums stop on the end card (beat 28).

    python Tools/products/double_shot_music.py <out.wav>
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from music_kit import (SR, rng, mtof, filt, add, santoor, rhodes, flute, tabla_na, tabla_ge, soft_kick, snap, shaker,
                       bass, make_ir, verb, write_wav)

BEAT = 60 / 90
END = 28                                  # the end card's first beat
SECONDS = END * BEAT + 3.0
N = int(round(SR * SECONDS))
SWING = 0.08                              # how late the off-beats come, in beats


def b2t(b):
    """Seconds of a beat; eighth-note off-beats are swung a little."""
    return (b + (SWING if abs(b % 1 - 0.5) < 1e-6 else 0)) * BEAT


keys, fl, perc, low, moves = (np.zeros((N, 2)) for _ in range(5))

# ---------------------------------------------------------------- harmony (4-beat bars)
Gmaj9 = [55, 59, 62, 66, 69]
Em9 = [52, 55, 59, 62, 66]
Cmaj9 = [48, 55, 59, 62, 64]
D9s = [50, 55, 57, 60, 64]
Am9 = [57, 60, 64, 67, 71]
Bm7 = [47, 54, 57, 62, 66]
bars = [(Gmaj9, 31), (Em9, 40), (Cmaj9, 36), (D9s, 38), (Bm7, 35), (Am9, 33), (D9s, 38)]

for bi, (ch, root) in enumerate(bars):
    t0 = 4 * bi
    if bi == 0:                           # rolled opening chord under the pull-back
        for k, m in enumerate(ch):
            add(keys, rhodes(m, 2.7, 0.8), b2t(t0) + 0.06 * k, gain=0.16)
        continue
    for m in ch:                          # on 1, a soft push before 3, and a light answer on the last off-beat
        add(keys, rhodes(m, 1.1, 0.85), b2t(t0), gain=0.14)
        add(keys, rhodes(m, 1.2, 0.55), b2t(t0 + 1.5), gain=0.10)
        add(keys, rhodes(m, 0.45, 0.4), b2t(t0 + 3.5), gain=0.06)
    add(low, bass(root, 1.0), b2t(t0), gain=0.95)
    add(low, bass(root + 12, 0.5), b2t(t0 + 1.5), gain=0.5)
    add(low, bass(root + 7, 0.75), b2t(t0 + 2.5), gain=0.7)
for k, m in enumerate([43 + 12, 62, 66, 69, 74]):       # end card: open G chord, rolled
    add(keys, rhodes(m, 2.9, 0.8), b2t(END) + 0.07 * k, gain=0.17)
add(low, bass(43, 2.8), b2t(END), gain=0.9)

# ---------------------------------------------------------------- santoor: one rising note per fidget
for k, m in enumerate([67, 71, 74, 78, 81]):
    add(keys, santoor(m, 1.3, 0.8 - 0.07 * k), b2t(0) + 0.17 * (k + 1), pan=-0.2 + 0.1 * k)
for b, m in ((4, 79), (7, 81), (10, 83), (13, 86), (17, 91)):
    add(keys, santoor(m, 1.5, 0.95), b2t(b), pan=-0.1)
    add(keys, santoor(m - 12, 1.5, 0.7), b2t(b), pan=0.15)
for k, m in enumerate([86, 83, 81, 78, 79]):
    add(keys, santoor(m, 1.5, 0.72 - 0.06 * k), b2t(END + 0.5) + 0.17 * k, pan=0.2 - 0.1 * k)

# ---------------------------------------------------------------- flute: (beat, midi, length in beats, glide-from)
mel = [
    (1.5, 74, 0.5, None), (2.0, 76, 0.45, None), (2.5, 79, 1.5, 78),
    (5.0, 78, 0.5, None), (5.5, 76, 0.5, None), (6.0, 74, 1.0, 76),
    (8.0, 71, 0.5, None), (8.5, 74, 0.5, None), (9.0, 76, 1.0, 74), (10.0, 79, 0.95, 78), (11.0, 76, 0.9, None),
    (12.5, 74, 0.5, None), (13.0, 78, 1.0, 76), (14.0, 76, 0.5, None), (14.5, 74, 0.5, None), (15.0, 69, 1.3, 71),
    (16.5, 71, 0.5, None), (17.0, 74, 0.95, None), (18.0, 78, 0.5, None), (18.5, 76, 1.3, 78),
    (20.0, 79, 0.95, 78), (21.0, 83, 1.4, 81), (22.5, 81, 0.5, None), (23.0, 79, 0.95, None),
    (24.0, 78, 0.5, None), (24.5, 79, 0.5, None), (25.0, 81, 1.4, 79), (26.5, 78, 0.5, None), (27.0, 76, 0.95, None),
    (28.0, 79, 3.2, 78),
]
for b, m, L, g in mel:
    add(fl, flute(m, L * BEAT + 0.05, glide_from=g, glide=0.13, vib=L >= 1.2), b2t(b), pan=0.1, gain=0.36)

# ---------------------------------------------------------------- groove (from the first bar line to the end card)
K, S = soft_kick(), snap()
for bi in range(1, 7):
    t0 = 4 * bi
    add(perc, K, b2t(t0), gain=0.8)
    add(perc, K, b2t(t0 + 2.5), gain=0.5)
    for b in (1, 3):
        add(perc, S, b2t(t0 + b), pan=0.1, gain=0.5)
    for e in range(8):
        add(perc, shaker(), b2t(t0 + e * 0.5), pan=-0.35, gain=0.85 if e % 2 else 0.5)
    for b, kind, v in ((0.5, "na", 0.42), (1.5, "na", 0.4), (2.0, "ge", 0.5), (2.75, "na", 0.32), (3.5, "na", 0.48)):
        add(perc, tabla_na(f0=mtof(67), vel=v) if kind == "na" else tabla_ge(v), b2t(t0 + b), pan=0.3 if kind == "na" else -0.1)
for b, v in ((3.0, 0.35), (3.5, 0.45), (3.75, 0.5)):    # pick-up into the groove
    add(perc, tabla_na(f0=mtof(67), vel=v), b2t(b), pan=0.3)
add(perc, tabla_ge(0.7), b2t(END))


# ---------------------------------------------------------------- the moves on screen (each shot's first beat + seconds into the shot)
def tick(f, dur=0.09, vel=1.0):
    """Small wooden tick."""
    t = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.012) + 0.4 * np.sin(2 * np.pi * f * 1.52 * t) * np.exp(-t / 0.007)
    return filt(s * np.minimum(1, t / 0.0012), "low", 3800) * vel * 0.35


def flutter(dur=0.7):
    """Soft fan flutter that slows down."""
    t = np.arange(int(dur * SR)) / SR
    s = filt(rng.normal(0, 1, len(t)), "band", [500, 1900]) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(26 * np.exp(-t / 0.9)) / SR)) ** 2
    return s * np.minimum(1, t / 0.03) * np.exp(-t / 0.32) * 0.28


for k in range(8):                                                  # dial: 0.15 to 1.9 s into the shot
    add(moves, tick(1150 + 60 * (k % 2), vel=0.55 + 0.1 * (k % 2)), b2t(4) + 0.18 + 0.22 * k, pan=-0.15)
add(moves, tick(520, 0.14, 1.1), b2t(7) + 0.88, pan=-0.1)          # lever down, lever up
add(moves, tick(760, 0.12, 0.9), b2t(7) + 1.62, pan=-0.1)
for k, m in enumerate([74, 76, 79, 81, 79]):                        # handle: a small turning figure, there and back
    add(moves, santoor(m, 0.8, 0.42), b2t(10) + 0.4 + 0.24 * k, pan=-0.2 + 0.08 * k)
for t, f in ((0.50, 480), (1.45, 620), (2.30, 480)):                # tray out, in, out
    add(moves, tick(f, 0.14, 1.0), b2t(13) + t, pan=-0.15)
for t in (0.82, 1.48):                                               # fan: two flicks
    add(moves, flutter(), b2t(17) + t, pan=0.2)

# ---------------------------------------------------------------- mix
ir = make_ir()
mix = (verb(keys, 0.32, ir) + verb(fl, 0.48, ir) * 1.12 + verb(perc, 0.16, ir) * 0.72 + verb(moves, 0.2, ir) * 0.7
       + low * 0.58)
mix = filt(mix, "high", 30)
mix = mix * 0.45 + filt(mix, "low", 2600, 1) * 0.55          # soft high-shelf cut: the highs stay as gentle as in the earlier tracks
write_wav(mix, sys.argv[1])
