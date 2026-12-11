"""Turn the in-car prototype shots (white/grey filament, grainy felt lid) into the real all-black coin box.

Writes Contents/CoinBox/Edited/:
  IMG_2337_black.png, IMG_2336_black.png  open box in the console slot: insert + floor recoloured to black filament
  IMG_2335_black.png                      closed: lid smoothed to matte black, embossed logo transplanted from IMG_2829
  IMG_2338_black.jpg                      the collage, rebuilt from the edited shots (the original had white parts)

Note: recolouring keeps the prototype's shapes. The real box's interior layout may differ slightly.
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
    a = load(p(name), (1680, 2285, 60) if name == "IMG_2337.PNG" else None)
    m, L = proto_mask(a, poly)
    return to_black(a, m, L, top)


# The real lid's top face in IMG_2829 (back edge measured from the silhouette), flattened to its true
# rectangle. The in-car lid (IMG_2335) is the same part seen from straight above.
LID_QUAD = np.float32([(355, 902), (2085, 174), (2090, 545), (330, 1345)])  # back-L, back-R, front-R, front-L
LID_LEN, LID_WID = 2100, 600          # lid is ~3.5:1 (measured on IMG_2335)
LOGO_U, LOGO_V = (650, 1530), (150, 500)  # logo window on the flattened lid (length, width)


def logo_relief():
    """The embossed lid logo from IMG_2829 at its true proportions, as a relief (high-pass) map."""
    src = np.array(Image.open(p("IMG_2829.PNG")).convert("RGB")).astype(np.float32).mean(-1)
    Hm = cv2.getPerspectiveTransform(LID_QUAD, np.float32([(0, 0), (LID_LEN, 0), (LID_LEN, LID_WID), (0, LID_WID)]))
    flat = cv2.warpPerspective(src, Hm, (LID_LEN, LID_WID), flags=cv2.INTER_CUBIC)
    rel = flat - cv2.GaussianBlur(flat, (0, 0), 12)
    return rel[LOGO_V[0]:LOGO_V[1], LOGO_U[0]:LOGO_U[1]]


def closed_in_slot():
    a = load(p("IMG_2335.HEIC"))
    hull = [(1040, 690), (1840, 690), (1890, 2250), (1885, 3470), (1040, 3500)]
    m, L = proto_mask(a, hull, thr=70, sat_max=0.2, close=15, min_area=2000)
    m = cv2.dilate(m, np.ones((7, 7), np.uint8))
    # matte top: an edge-preserving median removes the felt grain but keeps the rim and step edges
    L8 = np.clip(L, 0, 255).astype(np.uint8)
    med = cv2.bilateralFilter(cv2.medianBlur(cv2.medianBlur(L8, 31), 21).astype(np.float32), 15, 12, 9)
    lines = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (1, L.shape[1])).astype(np.float32), (0, 0), 1.2)
    inner = cv2.erode(m, np.ones((9, 9), np.uint8))
    ff = cv2.GaussianBlur(inner.astype(np.float32), (0, 0), 4)
    Ls = L * (1 - ff) + (med + np.repeat(lines, L.shape[0], 0) * 2.0) * ff
    # embossed logo at the real lid's position and scale. In IMG_2335 the hinge (back) edge is on the left
    # (x 1095), the front edge on the right (x 1880), and IMG_2829's far (stepped) end is at the top (y 690).
    x0, x1, y0, y1 = 1095, 1880, 690, 3460
    rel = np.rot90(logo_relief(), 1)  # length axis -> up, back-to-front -> left-to-right
    sc = ((y1 - y0) / LID_LEN + (x1 - x0) / LID_WID) / 2
    rel = cv2.resize(np.ascontiguousarray(rel), None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
    rh, rw = rel.shape; e = 14
    fade = np.ones_like(rel)
    fade[:e] *= np.linspace(0, 1, e)[:, None]; fade[-e:] *= np.linspace(1, 0, e)[:, None]
    fade[:, :e] *= np.linspace(0, 1, e)[None]; fade[:, -e:] *= np.linspace(1, 0, e)[None]
    cx = int(x0 + sum(LOGO_V) / 2 / LID_WID * (x1 - x0))
    cy = int(y1 - sum(LOGO_U) / 2 / LID_LEN * (y1 - y0))
    Ls[cy - rh // 2: cy - rh // 2 + rh, cx - rw // 2: cx - rw // 2 + rw] += rel * fade * 1.6
    return to_black(a, m, Ls, top=72)


def collage(open_img, closed_img, studio_name):
    """Rebuild the IMG_2338-style collage (1792x2400): open + studio on top, closed below."""
    W, H = 1792, 2400
    c = np.full((H, W, 3), 255, np.uint8)

    def fit(img, w, h, cx=0.5, cy=0.5):
        ih, iw = img.shape[:2]; s = max(w / iw, h / ih)
        r = cv2.resize(img, (int(iw * s) + 1, int(ih * s) + 1), interpolation=cv2.INTER_AREA)
        x0 = int((r.shape[1] - w) * cx); y0 = int((r.shape[0] - h) * cy)
        return r[y0:y0 + h, x0:x0 + w]
    g = 8
    c[:1180, :890] = fit(open_img[500:2250, 350:1450], 890, 1180)
    studio = load(p(studio_name), (2216, 1632, 34))
    c[:1180, 890 + g:] = fit(studio[150:1700, 300:2200], W - 890 - g, 1180)
    c[1180 + g:, :] = fit(np.rot90(closed_img[600:3600, 700:2300], -1), W, H - 1180 - g)
    return c


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    o2337 = open_in_slot("IMG_2337.PNG", [(735, 570), (1125, 570), (1125, 2100), (735, 2100)])
    o2336 = open_in_slot("IMG_2336.HEIC", [(1170, 700), (1915, 700), (1915, 3560), (1170, 3560)], top=62)
    c2335 = closed_in_slot()
    for img, n in ((o2337, "IMG_2337_black.png"), (o2336, "IMG_2336_black.png"), (c2335, "IMG_2335_black.png")):
        Image.fromarray(img).save(os.path.join(OUT, n))
    Image.fromarray(collage(o2337, c2335, "IMG_2828.PNG")).save(os.path.join(OUT, "IMG_2338_black.jpg"), quality=95)
    print("ok")
