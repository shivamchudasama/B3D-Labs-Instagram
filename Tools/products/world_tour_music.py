"""Original 19.25 s instrumental for the World Tour 5-in-1 reel (B3D Labs owns it; no licence needed).

House style (warm lounge, bansuri-style flute, Rhodes-style keys, soft tabla, round bass, soft high end) with a travelling
feel: D major at 96 BPM, a tanpura drone under the opening and a santoor run at each new move. All sounds are composed;
nothing is recorded from the clips.

Cuts (world_tour_reel.py) fall on beats 4, 7, 11, 15, 18, 22 and 26; the drums stop on the end card (beat 26).

    python Tools/products/world_tour_music.py <out.wav>
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from music_kit import (SR, mtof, filt, add, santoor, rhodes, flute, tabla_na, tabla_ge, soft_kick, snap, shaker, bass,
                       tanpura, make_ir, verb, write_wav)

BEAT = 60 / 96
END = 26
N = int(round(SR * (END * BEAT + 3.0)))
b2t = lambda b: b * BEAT
keys, fl, perc, low = (np.zeros((N, 2)) for _ in range(4))

# ---------------------------------------------------------------- harmony: one chord per shot (first beat, beats, chord, root)
D9, Bm9, Gmaj7, A9s, Em9, Fsm7 = [50, 54, 57, 61, 64], [47, 54, 57, 61, 62], [43, 50, 54, 59, 62], [45, 52, 57, 59, 62], [40, 50, 55, 59, 66], [42, 52, 57, 61, 64]
parts = [(0, 4, D9, 38), (4, 3, Bm9, 35), (7, 4, Gmaj7, 31), (11, 4, Em9, 40), (15, 3, A9s, 33), (18, 4, Fsm7, 42), (22, 2, Gmaj7, 31), (24, 2, A9s, 33)]
for t0, n, ch, root in parts:
    if t0 == 0:
        for k, m in enumerate(ch):
            add(keys, rhodes(m + 12 * (m < 48), 2.6, 0.75), b2t(0) + 0.06 * k, gain=0.15)
        for b in (0, 2):
            add(keys, tanpura(50, 2.6, 0.9), b2t(b), pan=-0.2, gain=0.5)
            add(keys, tanpura(57, 2.6, 0.8), b2t(b + 1), pan=0.2, gain=0.4)
        continue
    for m in ch:
        m += 12 * (m < 48)
        add(keys, rhodes(m, 1.1, 0.8), b2t(t0), gain=0.13)
        add(keys, rhodes(m, 0.9, 0.5), b2t(t0 + 1.5), gain=0.09)
        if n == 4:
            add(keys, rhodes(m, 0.8, 0.5), b2t(t0 + 3), gain=0.07)
    add(low, bass(root, 0.95), b2t(t0), gain=0.95)
    add(low, bass(root + 12, 0.4), b2t(t0 + 1.5), gain=0.5)
    if n > 2:
        add(low, bass(root + 7, 0.55), b2t(t0 + 2), gain=0.65)
for k, m in enumerate([50, 57, 62, 66, 69, 73]):                    # end card: open D major seventh, rolled
    add(keys, rhodes(m, 2.9, 0.8), b2t(END) + 0.07 * k, gain=0.15)
add(low, bass(38, 2.8), b2t(END), gain=0.9)

# ---------------------------------------------------------------- santoor: a turning run into each move
for b, run in ((0, [74, 78, 81, 85, 86]), (4, [78, 81, 83]), (7, [79, 83, 86]), (11, [79, 78, 83]), (15, [81, 85, 88]), (18, [81, 85, 88]), (22, [83, 86, 90]), (26, [86, 85, 81, 78, 74])):
    for k, m in enumerate(run):
        add(keys, santoor(m, 1.4, 0.8 - 0.07 * k), b2t(b) + 0.125 * BEAT * 2 * k, pan=-0.25 + 0.12 * k)

# ---------------------------------------------------------------- flute: (beat, midi, length in beats, glide-from)
for b, m, L, g in [(1.0, 69, 0.5, None), (1.5, 74, 1.0, 71), (2.5, 76, 0.5, None), (3.0, 78, 1.0, 76),
                   (4.5, 78, 0.5, None), (5.0, 76, 0.5, None), (5.5, 74, 1.4, 76),
                   (7.5, 71, 0.5, None), (8.0, 74, 0.5, None), (8.5, 78, 1.5, 76), (10.0, 76, 0.9, None),
                   (11.5, 74, 0.5, None), (12.0, 76, 0.5, None), (12.5, 79, 1.4, 78), (14.0, 78, 0.9, None),
                   (15.5, 76, 0.5, None), (16.0, 73, 0.5, None), (16.5, 76, 1.4, 74),
                   (18.0, 81, 1.8, 78), (20.0, 78, 0.5, None), (20.5, 76, 0.5, None), (21.0, 78, 0.9, None),
                   (22.0, 83, 1.4, 81), (23.5, 81, 0.5, None), (24.0, 78, 0.9, None), (25.0, 76, 0.9, 78), (26.0, 74, 3.6, 76)]:
    add(fl, flute(m, L * BEAT + 0.05, glide_from=g, glide=0.14, vib=L >= 1.3), b2t(b), pan=0.1, gain=0.36)

# ---------------------------------------------------------------- groove, restarted on every cut
K, S = soft_kick(), snap()
na = lambda v: tabla_na(f0=mtof(62), vel=v)
for t0, n, *_ in parts[1:]:
    for q in range(2 * n):
        b = t0 + q / 2
        add(perc, shaker(), b2t(b), pan=-0.35, gain=0.8 if q % 2 else 0.45)
    add(perc, K, b2t(t0), gain=0.8)
    add(perc, tabla_ge(0.5), b2t(t0), pan=-0.1)
    for b, v in ((0.5, 0.4), (0.75, 0.3), (1.5, 0.45)):
        add(perc, na(v), b2t(t0 + b), pan=0.3)
    add(perc, S, b2t(t0 + 1), pan=0.1, gain=0.45)
    if n > 2:
        add(perc, K, b2t(t0 + 2), gain=0.5)
        add(perc, na(0.45), b2t(t0 + 2.5), pan=0.3)
    if n > 3:
        add(perc, S, b2t(t0 + 3), pan=0.1, gain=0.45)
        add(perc, na(0.4), b2t(t0 + 3.5), pan=0.3)
for b, v in ((3.0, 0.35), (3.5, 0.42), (3.75, 0.5)):
    add(perc, na(v), b2t(b), pan=0.3)
add(perc, tabla_ge(0.7), b2t(END))

ir = make_ir()
mix = verb(keys, 0.32, ir) + verb(fl, 0.48, ir) * 1.12 + verb(perc, 0.16, ir) * 0.72 + low * 0.58
mix = filt(mix, "high", 30)
mix = mix * 0.45 + filt(mix, "low", 2600, 1) * 0.55                # the highs stay as gentle as in the earlier tracks
write_wav(mix, sys.argv[1])
