"""Turn the in-car prototype shot (white/grey filament) into the real all-black coin box.

Writes Contents/CoinBox/Edited/IMG_2337_black.png (git-ignored): the open box in the console slot, with the
insert and floor recoloured to black filament. Used by coinbox_carousel.py (slide 1) and coinbox_reel.py.

Note: recolouring keeps the prototype's shapes. The real box's interior layout may differ slightly.
The closed-lid (IMG_2335), second-angle (IMG_2336) and collage (IMG_2338) edits were dropped; see git history.
"""
import os, sys
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from imgkit import load

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "Contents", "CoinBox")
OUT = os.path.join(ROOT, "Edited")
p = lambda n: os.path.join(ROOT, n)


def black_filament(L, top=95):
    """Tone curve: light-grey filament luminance -> matte black filament, keeping the shading order."""
    return top * (1 - np.exp(-L / 150))


def to_black(a, mask, L, top=95):
    mf = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.6)[..., None]
    tone = np.repeat(black_filament(L, top)[..., None], 3, -1) * np.array([0.98, 1.0, 1.04])
    return np.clip(a * (1 - mf) + tone * mf, 0, 255).astype(np.uint8)


def proto_mask(a, poly, thr=60, sat_max=0.18, close=1, min_area=300):
    """Light, neutral pixels in poly: the main body's convex hull plus any smaller pieces (hinge tabs)."""
    L = a.astype(np.float32).mean(-1)
    sat = (a.max(-1).astype(int) - a.min(-1)) / np.maximum(a.max(-1), 1)
    region = np.zeros(L.shape, np.uint8); cv2.fillPoly(region, [np.array(poly, np.int32)], 1)
    m = ((L > thr) & (sat < sat_max) & (region > 0)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    if close > 1:
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((close, close), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    big = int(np.argmax(st[1:, cv2.CC_STAT_AREA])) + 1
    hull = cv2.convexHull(np.argwhere(lab == big)[:, ::-1].astype(np.int32))
    area = np.zeros(L.shape, np.uint8); cv2.fillPoly(area, [hull], 1)
    area = cv2.erode(area, np.ones((3, 3), np.uint8))
    tabs = np.isin(lab, [i for i in range(1, n) if i != big and st[i, cv2.CC_STAT_AREA] > min_area])
    tabs = cv2.dilate(tabs.astype(np.uint8), np.ones((7, 7), np.uint8))
    return np.maximum(area, tabs), L


def open_in_slot(name, poly, top=95):
    a = load(p(name), (1680, 2285, 60))  # inpaint the Gemini mark
    m, L = proto_mask(a, poly)
    return to_black(a, m, L, top)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    o2337 = open_in_slot("IMG_2337.PNG", [(735, 570), (1125, 570), (1125, 2100), (735, 2100)])
    Image.fromarray(o2337).save(os.path.join(OUT, "IMG_2337_black.png"))
    print("ok")
