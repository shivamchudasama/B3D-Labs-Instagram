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


def smooth_sea(name, b):
    """For close-ups: where land was moved away, lay the sea anew. Its light is carried across from the sea around it, its
    layer lines are the photographed ones mirrored along each line of latitude. Other sea goes back to the photo.
    b: aligned(name)."""
    a, p = load(name), pose(name)
    cx, cy, R = p[:3]
    h, w = a.shape[:2]
    y0, y1, x0, x1 = int(cy - 0.5 * R), min(int(cy + 1.1 * R), h), int(cx - 1.1 * R), min(int(cx + 1.1 * R), w)
    a, new = a[y0:y1, x0:x1], b[y0:y1, x0:x1]
    p = (cx - x0, cy - y0, *p[2:])
    y, x = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    lon, lat, z = wg.lonlat(p, x, y)
    rad, px = np.sqrt(np.clip(1 - z, 0, None)), R / 57.3
    disc = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(px * d) + 1,) * 2)

    def largest(m):
        _, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, disc(0.5)))
        return (lab == 1 + st[1:, 4].argmax()).astype(np.uint8)

    lower = (lat < -3) & (rad < 0.985)
    was = largest((wg.pale(a[..., ::-1], 1.0) > 0.4) & lower & (np.abs(lon) < 40))
    H, S, V = cv2.split(cv2.cvtColor((cv2.GaussianBlur(a, (0, 0), 1.5) * 255).astype(np.uint8), cv2.COLOR_RGB2HSV))
    blue = cv2.morphologyEx(((H > 97) & (H < 135) & (S > 60)).astype(np.uint8), cv2.MORPH_CLOSE, disc(0.8))
    hole = cv2.dilate(was, disc(1.6)) > 0
    good = (blue > 0) & (rad < 0.97) & (lat < -2) & ~hole
    good = cv2.erode(good.astype(np.uint8), disc(0.7)) > 0
    # light: a smooth sheet through the sea around the gap
    g = good.astype(np.float32)[..., None]
    s = R * 0.035
    soft = cv2.GaussianBlur(a * g, (0, 0), s) / (cv2.GaussianBlur(g[..., 0], (0, 0), s)[..., None] + 1e-4)
    q = 8
    size = (a.shape[1] // q, a.shape[0] // q)
    lo, gl = cv2.resize(soft, size, interpolation=cv2.INTER_AREA), cv2.resize(g[..., 0], size, interpolation=cv2.INTER_AREA) > 0.99
    v = np.where(gl[..., None], lo, lo[gl].mean(0)).astype(np.float32)
    ker = np.float32([[0, 1, 0], [1, 0, 1], [0, 1, 0]]) / 4
    for _ in range(6000):
        v = np.where(gl[..., None], lo, cv2.filter2D(v, -1, ker, borderType=cv2.BORDER_REPLICATE))
    sheet = np.where(g > 0, soft, cv2.resize(v, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC))
    # the land in its new place, shaded parts included: there is far more red in cream than in the sea
    now = largest((cv2.GaussianBlur(new, (0, 0), 1.0)[..., 0] > sheet[..., 0] * 1.5 + 0.06) & (lat < -3) & (rad < 0.99) & (lon > -12))
    # layer lines, on a grid of longitude and latitude
    n = 1 / px / 1.5
    lons, lats = np.arange(-75, 75, n), np.arange(-1, -75, -n)
    gx, gy, gz = wg.project(p, *np.meshgrid(lons, lats))
    gx, gy = gx.astype(np.float32), gy.astype(np.float32)
    T = cv2.remap((a / (soft + 1e-3)).clip(0.5, 1.8).astype(np.float32), gx, gy, cv2.INTER_CUBIC)
    G = (cv2.remap(g[..., 0], gx, gy, cv2.INTER_LINEAR) > 0.99) & (gz > 0.02)
    out = np.ones_like(T)
    for r in range(len(lats)):
        ok = np.flatnonzero(G[r])
        if len(ok) < 20:
            continue
        out[r, ok] = T[r, ok]
        gaps = np.flatnonzero(np.diff(ok) > 1)
        for i in gaps:
            l, e = ok[i], ok[i + 1]
            k = np.arange(l + 1, e)
            fold = lambda d, m: np.abs((d - 1) % (2 * m) - m + 0.5).astype(int).clip(0, m - 1) if m > 0 else d * 0
            left = ok[:i + 1][::-1]; right = ok[i + 1:]
            L, Rr = left[len(left) - 1 - fold(k - l, len(left))], right[len(right) - 1 - fold(e - k, len(right))]
            t = np.clip(((k - l) / (e - l) - 0.5) * 4 + 0.5, 0, 1)
            if len(left) < 60: t = t * 0 + 1
            if len(right) < 60: t = t * 0
            t = t[:, None]
            out[r, k] = (T[r, L] * (1 - t) + T[r, Rr] * t - 1) / np.sqrt(t * t + (1 - t) ** 2) * 0.95 + 1
    tex = cv2.remap(out, ((lon + 75) / n).astype(np.float32), ((-1 - lat) / n).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    fresh = (sheet * tex).clip(0, 1)
    m = cv2.GaussianBlur((cv2.dilate(hole.astype(np.uint8), disc(0.6)) > 0).astype(np.float32), (0, 0), px * 0.35)[..., None]
    sea = a * (1 - m) + fresh * m
    # only sea, clear of the land in its new place, the band, the frame and the outline
    other = cv2.morphologyEx(((new[..., 0] > new[..., 2] * 1.5) & (S > 150)).astype(np.uint8), cv2.MORPH_OPEN, disc(0.4))
    keep = cv2.GaussianBlur((cv2.dilate(now, disc(1.4)) > 0).astype(np.float32), (0, 0), px * 0.4)
    ours = ((blue > 0) | hole) & (rad < 0.985) & (lat < -3) & (other == 0)
    ours = cv2.GaussianBlur(cv2.erode(ours.astype(np.uint8), disc(0.4)).astype(np.float32), (0, 0), px * 0.25)
    k = (ours * (1 - keep))[..., None]
    b = b.copy()
    b[y0:y1, x0:x1] = new * (1 - k) + sea * k
    return b.clip(0, 1).astype(np.float32)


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


def deep_red(a, boxes):
    """The sky's reflection turned the button magenta and pale here: give the red parts inside the boxes the hue and depth
    they have on the other slides. The layer lines keep their contrast."""
    where = np.zeros(a.shape[:2], np.float32)
    for x0, y0, x1, y1 in boxes:
        where[round(y0 * K):round(y1 * K), round(x0 * K):round(x1 * K)] = 1
    where = cv2.GaussianBlur(where, (0, 0), 3 * K)
    L, A, B = cv2.split(cv2.cvtColor(a.clip(0, 1).astype(np.float32), cv2.COLOR_RGB2LAB))
    C, h = np.hypot(A, B), np.arctan2(B, A)
    ramp = lambda x, lo, hi: np.clip((x - lo) / (hi - lo), 0, 1)
    k = ramp(C, 12, 24) * ramp(h, -1.0, -0.8) * ramp(h, 0.75, 0.6) * where
    h = h + (0.44 - h) * k * 0.9
    shine = ramp(cv2.GaussianBlur(L, (0, 0), 6 * K), 38, 62) * k
    L = L - 13 * shine
    C = C * (1 + 0.38 * shine + 0.08 * k)
    return cv2.cvtColor(cv2.merge([L, C * np.cos(h), C * np.sin(h)]).astype(np.float32), cv2.COLOR_LAB2RGB).clip(0, 1)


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
    return blend(tone(a, 0.62, (1, 1, 1), 0.05, 0, 0.8), deep_red(fg, [(425, 400, 595, 555), (495, 695, 745, 830), (495, 830, 695, 870)]), m)


def close_up():
    n = "IMG_3046.HEIC"
    a = smooth_sea(n, aligned(n))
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
