"""CoinBox reel (silent): five 3 s scenes (cuts land on the music's bar lines) + the standard 3 s end card."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from imgkit import load, grade, studio_white, studio_extend, STUDIO
from reel_kit import view, ease, render_reel, W, H
from coinbox_carousel import SRC, EDITED

p = lambda n: os.path.join(SRC, n)
e = lambda n: os.path.join(EDITED, n)


def studio(name, crop, margin=0.0):
    """Studio shot: watermark removed, white backdrop evened, side margin added, extended to 9:16."""
    y0, y1, x0, x1 = crop
    a = studio_white(grade(load(p(name), (2216, 1632, 34)), 1.05, 1)[y0:y1, x0:x1])
    m = int(a.shape[1] * margin)
    c = np.empty((a.shape[0], a.shape[1] + 2 * m, 3), np.uint8); c[:] = STUDIO; c[:, m:m + a.shape[1]] = a
    return studio_extend(c, W, H)


def main(out):
    fitted = grade(load(e("IMG_2337_black.png")), 1.05, 3)
    coins = studio("IMG_2827.PNG", (60, 1752, 150, 2050))
    opened = studio("IMG_2828.PNG", (150, 1700, 420, 2140), 0.06)
    lid = studio("IMG_2829.PNG", (150, 1700, 120, 2180), 0.06)
    fw = fitted.shape[0] * W / H
    ow, lw = opened.shape[1], lid.shape[1]

    scenes = [
        (3.0, lambda q: view(fitted, 880, 1290 + 40 * q, fw / (1 + 0.14 * ease(q))),
         "Loose change, sorted.", "Custom coin box · B3D Labs"),
        # second look at the same clean shot: closer, panning down the box towards the parking-brake buttons
        # (IMG_2336 is no longer used: dust, scratches and glare on the console that the edit didn't fix)
        (3.0, lambda q: view(fitted, 930 + 120 * ease(q), 1000 + 450 * ease(q), 960),
         "Made for its own slot", "drops right into the console"),
        (3.0, lambda q: view(coins, coins.shape[1] / 2, coins.shape[0] / 2, coins.shape[1] * (1 - 0.15 * ease(q))),
         "No more rattling change", None),
        (3.0, lambda q: view(opened, ow * (0.5 + 0.02 * q), opened.shape[0] / 2, ow * (1 - 0.08 * ease(q))),
         "Designed & 3D printed", "in-house, one by one"),
        (3.0, lambda q: view(lid, lw / 2, lid.shape[0] / 2, lw * (0.9 + 0.1 * ease(q))),
         "Slim. Precise. Made to fit.", None),
    ]
    print("seconds", render_reel(scenes, out, stills=(10, 45, 85, 135, 225, 315, 405, 500)))


if __name__ == "__main__":
    main(sys.argv[1])
