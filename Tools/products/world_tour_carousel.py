"""World Tour 5-in-1 carousel: 4:5 (1080x1350) slides into Contents/World_Tour_5-in-1/Instagram_Draft.

    python Tools/products/world_tour_carousel.py [slide numbers]

The halves of the globe were about 30 degrees out of line when the photos were taken; world_tour_globe.py lines them up as
on a real globe. Otherwise retouching is limited to light, colour, background and dust. Coordinates are pixels of a
1050x1400 preview of each photo.
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extra_swirl_carousel as es
import world_tour_globe as wg
from extra_swirl_carousel import K, W, H, blend, callouts, clean_specks, crop45, region, to_image, tone, vignette

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Contents", "World_Tour_5-in-1"))
OUT = os.path.join(ROOT, "Instagram_Draft")
TURN = 30                      # degrees the lower half has to go east
WEST = (-90, -31, -60, -4)     # the Pacific, west of South America

# globe in each photo: x, y, radius and axis (see world_tour_globe); lon: longitude to add for the same place in IMG_3033;
# sea: boxes known to be open sea in the finished picture
GLOBE = {
    "IMG_3032.HEIC": dict(pose=(434.48, 589.54, 170.69, 0.0073, -0.9998), lon=94, madagascar=-29, sea=[(-38, -18, -60, -4), (-90, -18, -60, -34)]),
    "IMG_3033.HEIC": dict(pose=(508.00, 620.00, 178.70, -0.3143, -0.9309)),
    "IMG_3043.heic": dict(pose=(510.62, 612.37, 153.50, -0.3145, -0.9412), sea=[WEST], band=9),
    "IMG_3045.heic": dict(pose=(501.28, 776.25, 155.88, -0.2787, -0.9410), sea=[WEST]),
    "IMG_3046.HEIC": dict(pose=(536.32, 727.99, 216.56, -0.3210, -0.9268), sea=[WEST]),
    "IMG_3047.heic": dict(pose=(478.58, 661.77, 157.41, -0.3659, -0.9186), lon=83,
                          madagascar=-19, sea=[(-29, -8, -60, -4), (-90, -8, -60, -34)]),
}


def load(name):
    return es.load(os.path.join(ROOT, name))


def pose(name):
    x, y, r, *axis = GLOBE[name]["pose"]
    return x * K, y * K, r * K, *axis


def aligned(name):
    """The photo with both halves of the globe in line."""
    a, g = load(name)[..., ::-1], GLOBE[name]
    donor = (load("IMG_3033.HEIC")[..., ::-1], pose("IMG_3033.HEIC"), g["lon"]) if "lon" in g else None
    return wg.realign(a, pose(name), TURN, donor=donor, sea=g["sea"], madagascar=g.get("madagascar"), band=g.get("band", 6))[..., ::-1].clip(0, 1).astype(np.float32)


def matte(name):
    """The iPhone's cut-out of toy and hand, kept just inside the edge."""
    m = np.clip((es.matte(os.path.join(ROOT, name)) - 0.45) / 0.4, 0, 1)
    return cv2.GaussianBlur(m, (0, 0), 1.2)


def true_reds(f):
    """The phone shows the red slider and button as pink where they shine; turn that hue back. f: BGR, 0..255."""
    lab = cv2.cvtColor((f / 255).clip(0, 1).astype(np.float32), cv2.COLOR_BGR2LAB)
    L, A, B = cv2.split(lab)
    C, h = np.hypot(A, B), np.arctan2(B, A)
    ramp = lambda x, lo, hi: np.clip((x - lo) / (hi - lo), 0, 1)
    k = ramp(C, 30, 42) * ramp(h, -0.6, -0.35) * ramp(h, 0.45, 0.3) * 0.8
    h = h + np.maximum(0.38 - h, 0) * k
    out = cv2.cvtColor(cv2.merge([L, C * np.cos(h), C * np.sin(h)]).astype(np.float32), cv2.COLOR_LAB2BGR) * 255
    return np.where(k[..., None] > 0, out, f).astype(np.float32)


def reds(a):
    return true_reds(a[..., ::-1] * 255)[..., ::-1] / 255


def in_the_garden():
    """India in front, on the palm."""
    n = "IMG_3047.heic"
    a, m = aligned(n), matte(n)
    fg = tone(a, 1.16, (1.0, 1.0, 1.04), 0.14, 0.14, 1.06)
    bg = tone(a, 0.62, (0.98, 1.0, 1.0), 0.08, 0, 0.88)
    return vignette(blend(bg, reds(fg), m), 500, 700, 0.3)


def for_labels():
    n = "IMG_3045.heic"
    a, m = aligned(n), matte(n)
    fg = tone(a, 1.10, (1.0, 1.0, 1.02), 0.14, 0.16, 1.05)
    bg = tone(a, 0.40, (1.0, 1.0, 1.0), 0.05, 0, 0.8)
    return vignette(blend(bg, reds(fg), m), 500, 780, 0.3)


def on_wood():
    n = "IMG_3032.HEIC"
    a = aligned(n)
    toy = region(a, [[(355, 225), (515, 225), (625, 420), (625, 760), (590, 900), (620, 1010), (560, 1065), (300, 1065), (245, 1010), (290, 900), (250, 760), (250, 420)]], 0)
    wood = np.ones(a.shape[:2], np.float32); wood[:round(560 * K)] = 0
    a = clean_specks(a, wood * (1 - toy), 0.06, 21)
    a = es.clone(a, [(467, 1365, 24, 75, 0)]).clip(0, 1)
    s = cv2.resize((a[..., ::-1] * 255).astype(np.uint8), (1050, 1400), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV); near = cv2.resize(toy, (1050, 1400)) > 0.5
    wood_like = (hsv[..., 0] < 19) & (hsv[..., 1] > 110)
    g = np.where(near, np.where(wood_like, cv2.GC_PR_BGD, cv2.GC_PR_FGD), cv2.GC_BGD).astype(np.uint8)
    cv2.setRNGSeed(1)
    cv2.grabCut(s, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    toy = cv2.medianBlur((np.isin(g, (1, 3)) * 255).astype(np.uint8), 7).astype(np.float32) / 255
    toy = cv2.resize(toy, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    fg = tone(a, 1.06, (1.10, 1.0, 0.84), 0.12, 0.12, 1.0)
    bg = tone(a, 0.84, (1.0, 1.0, 1.0), 0.10, 0, 0.88)
    return vignette(blend(bg, fg, cv2.GaussianBlur(toy, (0, 0), 3)), 440, 660, 0.35)


def controls():
    """The button, the slider and the knob, from behind."""
    a = load("IMG_3049.HEIC")
    m = matte("IMG_3049.HEIC")
    fg = tone(a, 1.45, (1.0, 1.0, 1.02), 0.14, 0.22, 1.06)
    return blend(tone(a, 0.62, (1, 1, 1), 0.05, 0, 0.8), fg, m)


def close_up():
    n = "IMG_3046.HEIC"
    a = aligned(n)
    return vignette(tone(a, 1.08, (1.0, 1.0, 1.02), 0.15, 0.12, 1.05), 520, 700, 0.3)


def by_the_pool():
    n = "IMG_3043.heic"
    a, m = aligned(n), matte(n)
    fg = tone(a, 1.70, (1.03, 1.0, 0.98), 0.14, 0.26, 1.08)
    bg = tone(a, 0.78, (1.0, 1.0, 1.0), 0.06, 0, 1.0)
    return vignette(blend(bg, fg, m), 500, 660, 0.25)


def slide(n):
    if n == 1:
        return to_image(crop45(in_the_garden(), 480, 730, 900)[0]), "01_india_in_hand.jpg"
    if n == 2:
        a, (x0, y0, w) = crop45(for_labels(), 480, 800, 1050)
        s = lambda x, y: ((x - x0) * W / w, (y - y0) * W / w)
        tags = [("Spin the globe", 900, 520, *s(600, 700)), ("Slide the slider", 185, 440, *s(318, 672)),
                ("Twist the halves", 885, 745, *s(652, 775)), ("Turn the ring", 170, 1010, *s(355, 1070))]
        return callouts(to_image(a), "The world is yours to spin", tags), "02_how_it_moves.jpg"
    if n == 3:
        return to_image(crop45(on_wood(), 435, 650, 900)[0]), "03_on_the_table.jpg"
    if n == 4:
        return to_image(crop45(close_up(), 480, 740, 860)[0]), "04_every_layer.jpg"
    if n == 5:
        return to_image(crop45(controls(), 590, 650, 520)[0]), "05_button_slider_knob.jpg"
    if n == 6:
        return to_image(crop45(by_the_pool(), 480, 690, 900)[0]), "06_by_the_pool.jpg"


def save(n):
    im, name = slide(n)
    im.save(os.path.join(OUT, name), quality=95)
    return name


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        print(*ex.map(save, [int(v) for v in sys.argv[1:]] or range(1, 7)), sep="\n")
