"""Kumiko Shivling reel (silent): five 3 s scenes (cuts land on the music's bar lines) + the standard end card.

Captions always sit on plain wall, never on the Shivling: the subject is sacred, so no text may cover it.
Scenes 2-5 show the photo in the lower 3:4 of the frame under a wall-coloured band that holds the caption.
"""
import os, sys
import numpy as np, cv2
import kumiko_shivling_photos as k
from reel_kit import view, ease, render_reel, W, H

BAND = 480          # caption band above the photo (the house caption ends at about y = 450)
PH = H - BAND       # photo window: 1080 x 1440


def main(out):
    front = k.front()
    fs = front.shape[1]
    side = int(fs * 0.04)
    tall = int((fs + 2 * side) * H / W) - front.shape[0]
    top = int(tall * 0.56)
    front = k.on_wall(front, k.PANEL, top, tall - top, side, side)
    wall = front[:40].reshape(-1, 3).mean(0)
    fw, fh = front.shape[1], front.shape[0]

    def under_band(a, start, end):
        """Glide between two (cx, cy, width) framings of a photo; fractions, width 1 = the widest 3:4 crop."""
        h, w = a.shape[:2]
        full = min(w, h * W / PH)
        def fn(q):
            e = ease(q)
            cx, cy, z = (s + (t - s) * e for s, t in zip(start, end))
            vw = z * full; vh = vw * PH / W
            x0 = min(max(cx * w - vw / 2, 0), w - vw); y0 = min(max(cy * h - vh / 2, 0), h - vh)
            s = W / vw
            fr = np.empty((H, W, 3), np.uint8); fr[:BAND] = wall
            fr[BAND:] = cv2.warpAffine(a, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, PH),
                                       flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            return fr
        return fn

    scenes = [
        (3.0, lambda q: view(front, fw / 2, fh / 2, fw * (1 - 0.05 * ease(q))),
         "Devotion, in geometry.", "Kumiko-style Shivling · B3D Labs"),
        (3.0, under_band(k.detail(), (0.40, 0.60, 0.80), (0.50, 0.50, 1.0)),
         "One triangle at a time", "inspired by Japanese kumiko lattice"),
        (3.0, under_band(k.from_right(), (0.5, 0.5, 1.0), (0.42, 0.46, 0.86)),
         "Depth that plays with light", None),
        (3.0, under_band(k.from_left(), (0.56, 0.48, 0.86), (0.5, 0.5, 1.0)),
         "Designed & 3D printed", "in-house at B3D Labs"),
        (3.0, under_band(k.in_room(), (0.489, 0.545, 0.66), (0.489, 0.6075, 0.785)),
         "A quiet presence at home", None),
    ]
    print("seconds", render_reel(scenes, out, stills=(45, 80, 100, 135, 170, 190, 225, 260, 280, 315, 350, 370, 405,
                                                      440, 511)))


if __name__ == "__main__":
    main(sys.argv[1])
