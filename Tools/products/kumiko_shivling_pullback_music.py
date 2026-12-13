"""Original 12 s instrumental for the Kumiko Shivling pull-back reel (B3D Labs owns it; no licence needed).

Same sound world as kumiko_shivling_music.py (80 BPM, raga Malkauns on D, tanpura drone, bansuri-style flute),
arranged to follow the camera: 0-3 s drone and a lone flute on the macro, 3-6 s tabla and bass gather as the
view opens, 6-9 s the full chord and a temple bell as the whole panel is revealed, 9-12 s end card.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from music_kit import (SR, N, BEAT, mtof, filt, add, rhodes, flute, tabla_na, tabla_ge, soft_kick, shaker, bass,
                       bell, tanpura, make_ir, verb, write_wav)

b2t = lambda b: b * BEAT
keys, fl, perc, low, drone = (np.zeros((N, 2)) for _ in range(5))

Dq = [50, 55, 60, 65]
Gm7 = [43, 53, 58, 62, 67]
Bb9 = [46, 53, 58, 62, 72]

for k, m in enumerate(Dq):                                  # macro: one slow rolled chord
    add(keys, rhodes(m, 3.3, 0.6), 0.12 * k, gain=0.12)
for b, v in ((4, 0.6), (5, 0.4), (6, 0.7), (7, 0.55)):      # opening up: chords gather pace and weight
    for m in Gm7:
        add(keys, rhodes(m, 1.2, v), b2t(b), gain=0.12)
for k, m in enumerate(Bb9):                                 # reveal
    add(keys, rhodes(m, 3.2, 0.9), 6.0 + 0.03 * k, gain=0.17)
for k, m in enumerate(Dq + [74]):                           # end card
    add(keys, rhodes(m, 3.0, 0.75), 9.0 + 0.1 * k, gain=0.15)

for root, t, d, g in ((43, 3.0, 1.5, 0.7), (43, 4.5, 1.4, 0.85), (46, 6.0, 1.8, 1.0), (53, 7.875, 0.9, 0.6),
                      (38, 9.0, 3.0, 0.8)):
    add(low, bass(root, d), t, gain=g)
for bar in range(4):
    for b, m, pan in ((0, 43, -0.3), (1, 50, 0.2), (2, 50, -0.1), (3, 38, 0.0)):
        add(drone, tanpura(m, 3.2, 0.8), bar * 3.0 + b2t(b), pan=pan, gain=0.6)
add(drone, bell(74, 5.0, 1.0), 6.0, pan=0.1, gain=0.85)
add(drone, bell(74, 2.9, 0.8), 9.0, pan=0.1, gain=0.7)

# flute: (beat, midi, length in beats, glide-from); climbs with the pull-back and lands on the reveal
for b, m, L, g in ((0.5, 62, 1.4, None), (2.0, 65, 0.5, 62), (2.5, 67, 1.5, 65),
                   (4.0, 70, 1.0, 67), (5.0, 67, 0.5, None), (5.5, 70, 0.5, None), (6.0, 72, 1.0, 70),
                   (7.0, 70, 0.5, None), (7.5, 72, 0.5, None),
                   (8.0, 74, 2.4, 72), (10.5, 72, 0.5, None), (11.0, 70, 1.0, 72),
                   (12.0, 67, 1.0, 70), (13.0, 62, 2.6, 65)):
    add(fl, flute(m, L * BEAT + 0.06, glide_from=g, glide=0.2, vib=L >= 1.0), b2t(b), pan=0.08, gain=0.42)

K = soft_kick()
add(perc, K, 3.0, gain=0.45); add(perc, K, 6.0, gain=0.8)
for bar, lv in ((1, 0.75), (2, 1.0)):
    t0 = bar * 3.0
    for e in range(8):
        add(perc, shaker(), t0 + b2t(e * 0.5 + (0.08 if e % 2 else 0)), pan=-0.35, gain=lv * (0.8 if e % 2 else 0.45))
    for b, kind, v in ((0, "ge", 0.5), (1.0, "na", 0.55), (1.5, "na", 0.4), (2.0, "ge", 0.75), (2.5, "na", 0.4),
                       (3.0, "na", 0.6), (3.5, "na", 0.35), (3.75, "na", 0.4)):
        add(perc, tabla_na(f0=mtof(62), vel=v * lv) if kind == "na" else tabla_ge(v * lv), t0 + b2t(b),
            pan=0.3 if kind == "na" else -0.1)
add(perc, tabla_ge(0.8), 9.0)

ir = make_ir()
mix = (verb(keys, 0.4, ir) + verb(fl, 0.6, ir) * 1.2 + verb(perc, 0.22, ir) * 0.75 + verb(drone, 0.3, ir) * 0.75
       + low * 0.55)
mix = filt(mix, "high", 30)
mix = mix * 0.75 + filt(mix, "low", 8000, 1) * 0.25          # soft high-shelf cut
write_wav(mix[:int(12.0 * SR)], sys.argv[1])
