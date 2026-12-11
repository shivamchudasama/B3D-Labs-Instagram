"""CoinBox carousel: six 4:5 (1080x1350) slides into Contents/CoinBox/Instagram_Draft."""
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from imgkit import load, grade, soft_extend, to_size, finish, studio_white, studio_extend

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "Contents", "CoinBox")
EDITED = os.path.join(ROOT, "Edited")  # made by coinbox_black_sources.py
SRC, OUT = ROOT, os.path.join(ROOT, "Instagram_Draft")
W, H = 1080, 1350
p = lambda n: os.path.join(SRC, n)


def clean_mat(a):
    """IMG_2335: remove crumbs and dust from the rubber mat of the neighbouring tray."""
    x0, y0, x1, y1 = 2250, 1130, 2960, 1830
    r = a[y0:y1, x0:x1].astype(int)
    m = (((r[..., 0] - r[..., 2]) > 25) & (r.mean(-1) > 80)) | (r.mean(-1) > 125)
    full = np.zeros(a.shape[:2], np.uint8)
    full[y0:y1, x0:x1] = m * 255
    full = cv2.dilate(full, np.ones((15, 15), np.uint8))
    a = cv2.inpaint(a, full, 11, cv2.INPAINT_TELEA)
    return clean_gloss_dust(a)


def clean_gloss_dust(a):
    """Remove small bright dust specks sitting on dark gloss plastic (icons and trim are larger/brighter areas)."""
    g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
    tophat = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    dark = cv2.medianBlur(g, 41) < 45
    m = ((tophat > 18) & dark).astype(np.uint8)
    m[690:3500, 1040:1890] = 0  # leave the coin box (and its embossed lid) alone
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] < 400
    m = cv2.dilate((keep[lab] * 255).astype(np.uint8), np.ones((7, 7), np.uint8))
    return cv2.inpaint(a, m, 7, cv2.INPAINT_TELEA)


def crop45(a, cx, cy, w):
    h = int(round(w * H / W))
    x0 = int(min(max(cx - w / 2, 0), a.shape[1] - w)); y0 = int(min(max(cy - h / 2, 0), a.shape[0] - h))
    return a[y0:y0 + h, x0:x0 + w]


def save(a, name, amount=40):
    finish(to_size(a, W, H), amount).save(os.path.join(OUT, name), quality=95)


def main():
    for f in os.listdir(OUT):  # drop slides from earlier versions
        if f[:2].isdigit() and f.endswith(".jpg"):
            os.remove(os.path.join(OUT, f))
    e = lambda n: os.path.join(EDITED, n)

    # 1 cover: the black box open in its console slot
    a = grade(load(e("IMG_2337_black.png")), 1.05, 3)
    save(crop45(a, 896, 1110, 1792), "01_fitted_in_console.jpg")

    # 2 with coins (studio)
    a = grade(load(p("IMG_2827.PNG"), (2216, 1632, 34)), 1.04, 1)
    save(studio_extend(studio_white(a[60:1752, 150:2050]), W, H), "02_with_coins.jpg")

    # 3 open, studio
    a = grade(load(p("IMG_2828.PNG"), (2216, 1632, 34)), 1.05, 1)
    save(studio_extend(studio_white(a[150:1700, 420:2140]), W, H), "03_open_studio.jpg")

    # 4 closed, embossed lid (studio)
    a = grade(load(p("IMG_2829.PNG"), (2216, 1632, 34)), 1.05, 1)
    save(studio_extend(studio_white(a[150:1700, 120:2180]), W, H), "04_closed_lid.jpg")
    print("ok")


if __name__ == "__main__":
    main()
