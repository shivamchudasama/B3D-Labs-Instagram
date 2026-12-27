"""Extra Swirl 5-in-1 carousel: 4:5 (1080x1350) slides into Contents/Extra_Swirl_5-in-1/Instagram_Draft.

    python Tools/products/extra_swirl_carousel.py [slide numbers]

Retouching is limited to dirt, scuffs, dust and light: the toy's shape, colours and printed layer lines are as shot.
Coordinates are pixels of a 1050x1400 preview of each photo (see P), so they don't depend on the working size.
"""
import io, os, sys
import numpy as np, cv2, pillow_heif
from PIL import Image, ImageCms, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from imgkit import finish

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Contents", "Extra_Swirl_5-in-1")
OUT = os.path.join(ROOT, "Instagram_Draft")
W, H = 1080, 1350
P = 1050                       # width of the coordinate system
WORK = 2160                    # working width of the full photo
K = WORK / P
CREAM = (3.0, 19.5)            # Lab a, b of the cream filament in neutral light


# ---------------------------------------------------------------- loading and masks

def load(name):
    """Upright photo as float RGB (0..1) in sRGB, at the working size."""
    im = Image.open(os.path.join(ROOT, name))
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im).convert("RGB")
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"))
    im = im.resize((WORK, round(im.height * WORK / im.width)), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255


def matte(name):
    """The iPhone's own subject cut-out (toy and hand), 0..1."""
    h = pillow_heif.open_heif(os.path.join(ROOT, name))
    ids = [i for k, v in h.info["aux"].items() if k.endswith("portraiteffectsmatte") for i in v]
    m = np.asarray(h.get_aux_image(ids[0]).to_pillow().convert("L")).astype(np.float32) / 255
    return cv2.resize(m, (WORK, round(m.shape[0] * WORK / m.shape[1])), interpolation=cv2.INTER_CUBIC).clip(0, 1)


def cutout(a, poly, body, ball):
    """Subject cut-out from a rough outline, refined to the real edges (for photos with a patchy iPhone matte).
    body: rough polygon of the toy's flat-sided body, whose edges are drawn straight. ball: lever ball (x, y, radius)."""
    w = 1050
    s = cv2.resize((a[..., ::-1] * 255).astype(np.uint8), (w, round(a.shape[0] * w / a.shape[1])), interpolation=cv2.INTER_AREA)
    m = np.zeros(s.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.int32(poly)], 1)
    sure = cv2.erode(m, np.ones((25, 25), np.uint8), borderValue=1)
    near = cv2.dilate(m, np.ones((25, 25), np.uint8))
    g = np.where(sure > 0, cv2.GC_FGD, np.where(near > 0, np.where(m > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD), cv2.GC_BGD)).astype(np.uint8)
    cv2.grabCut(s, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    f = np.isin(g, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.float32)
    f = cv2.medianBlur((f * 255).astype(np.uint8), 7).astype(np.float32) / 255
    S = a.shape[1] / w
    cs, _ = cv2.findContours((f > 0.5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)

    def outline(eps):
        o = np.zeros(a.shape[:2], np.float32)
        for c in cs:
            if cv2.contourArea(c) > 2000:
                c = cv2.approxPolyDP(c, eps, True).astype(np.float32) * S + (S - 1) / 2
                cv2.fillPoly(o, [np.int32(np.round(c * 16))], 1.0, cv2.LINE_AA, 4)
        return o
    f = np.where(region(a, [body], 0) > 0, outline(3.2), cv2.GaussianBlur(outline(0.8), (0, 0), 5))
    cv2.circle(f, (round(ball[0] * K * 16), round(ball[1] * K * 16)), round((ball[2] + 1) * K * 16), 1.0, -1, cv2.LINE_AA, 4)
    f = cv2.GaussianBlur(f, (0, 0), 6)
    return np.clip((f - 0.56) / 0.22, 0, 1)            # smooth outline, pulled just inside the edge


def backdrop(a, m, blur=9):
    """The background alone, softly blurred: the subject (and the halo around it) is filled from outside."""
    s = 4
    w, h = a.shape[1] // s, a.shape[0] // s
    b = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    out = 1 - cv2.dilate((cv2.resize(m, (w, h)) > 0.02).astype(np.uint8), np.ones((13, 13), np.uint8)).astype(np.float32)
    fill = np.zeros_like(b); todo = np.ones((h, w), np.float32)
    for sig in (6, 14, 32, 80, 200):
        n = cv2.GaussianBlur(out, (0, 0), sig)
        k = (np.clip(n / 0.12, 0, 1) * todo)[..., None]
        fill += cv2.GaussianBlur(b * out[..., None], (0, 0), sig) / (n[..., None] + 1e-5) * k
        todo = todo - k[..., 0]
    k = cv2.GaussianBlur(out, (0, 0), 2)[..., None]
    b = cv2.GaussianBlur(b * k + fill * (1 - k), (0, 0), blur / s)
    return cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)


def region(a, polys, feather=6):
    m = np.zeros(a.shape[:2], np.uint8)
    for p in polys:
        cv2.fillPoly(m, [np.int32(np.float32(p) * K)], 255)
    return cv2.GaussianBlur(m, (0, 0), feather).astype(np.float32) / 255 if feather else m.astype(np.float32) / 255


# ---------------------------------------------------------------- retouching

lum = lambda a: a @ np.float32([0.299, 0.587, 0.114])


def patch(a, mask, grow=5, grain=0.006):
    """Fill small marks from their surroundings, keeping a little surface grain."""
    m = cv2.dilate((mask > 0).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grow, grow)))
    if not m.any():
        return a
    u = cv2.inpaint((a * 255).astype(np.uint8), m, 5, cv2.INPAINT_TELEA).astype(np.float32) / 255
    u += np.random.default_rng(3).normal(0, grain, a.shape[:2])[..., None].astype(np.float32)
    k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)[..., None].clip(0, 1)
    return a * (1 - k) + u * k


def clean_panel(a, polys, thresh=0.03, size=22):
    """Remove scuffs from flat cream panels: marks darker than the panel around them."""
    r = region(a, polys, 0)
    L = lum(a)
    n = cv2.GaussianBlur(r, (0, 0), size) + 1e-4
    base = cv2.GaussianBlur(L * r, (0, 0), size) / n
    dark = (base - cv2.GaussianBlur(L, (0, 0), 2.0) > thresh) & (r > 0)
    return patch(a, dark, 11)


def clean_specks(a, r, thresh=0.07, size=17):
    """Remove small bright dust specks inside mask r."""
    L = cv2.GaussianBlur(lum(a), (0, 0), 1.0)
    hat = L - cv2.morphologyEx(L, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size)))
    m = ((hat > thresh) & (r > 0.5)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros(n, bool)
    for i in range(1, n):      # specks are compact; wood grain is long and thin
        w, h, ar = st[i, 2], st[i, 3], st[i, 4]
        keep[i] = ar >= 6 and max(w, h) < 5 * min(w, h) and max(w, h) < 3 * size
    return patch(a, keep[lab], 9)


def clone(a, pts):
    """Cover marks with clean surface from close by: (x, y, radius, dx, dy), brightness matched at the rim."""
    a = a.copy()
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    for x, y, r, dx, dy in pts:
        x, y, r = x * K, y * K, r * K
        y0, y1, x0, x1 = (int(v) for v in (max(y - 2 * r, 0), min(y + 2 * r, a.shape[0]), max(x - 2 * r, 0), min(x + 2 * r, a.shape[1])))
        box = (slice(y0, y1), slice(x0, x1))
        d = np.hypot(xx[box] - x, yy[box] - y) / r
        src = cv2.remap(a, xx[box] + dx * K, yy[box] + dy * K, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        ring = (d > 1.05) & (d < 1.6)
        src = src + (a[box][ring].mean(0) - src[ring].mean(0))
        k = np.clip((1.15 - d) / 0.35, 0, 1)[..., None]
        a[box] = a[box] * (1 - k) + src * k
    return a


# ---------------------------------------------------------------- light and colour

def tone(a, exposure=1.0, wb=(1, 1, 1), contrast=0.0, shadows=0.0, sat=1.0):
    """Exposure and white balance in linear light, then lifted shadows, a gentle S-curve and saturation."""
    f = (a.clip(0, 1) ** 2.2) * exposure * np.float32(wb)
    f = np.where(f > 0.8, 0.8 + 0.2 * np.tanh((f - 0.8) / 0.2), f) ** (1 / 2.2)     # soft highlight roll-off
    L = lum(f)[..., None]
    if shadows:
        f = f * (1 + shadows * (1 - L) ** 2 * np.minimum(L * 6, 1))
    f = f + contrast * (f - 0.5) * (1 - np.abs(2 * f.clip(0, 1) - 1))
    g = lum(f)[..., None]
    return (g + (f - g) * sat).clip(0, 1)


def true_colours(a, m, k=0.75, blue=False):
    """Undo colour casts on the toy inside mask m, using its own colours in neutral light as the reference:
    the cream body goes back to cream, and maroon and green that mirror the blue sky go back to maroon and green.
    blue: also correct surfaces that the cast has turned plainly blue."""
    lab = cv2.cvtColor(a.clip(0, 1).astype(np.float32), cv2.COLOR_RGB2LAB)
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    near = np.clip((36 - np.hypot(A - 6, (B - 16) * 0.9)) / 14, 0, 1) * np.clip((A + 12) / 8, 0, 1) * np.clip((L - 12) / 20, 0, 1)
    if blue:
        near = np.maximum(near, np.clip((26 - np.hypot(A, B)) / 6, 0, 1) * np.clip((9 - A) / 5, 0, 1)
                          * np.clip((8 - B) / 6, 0, 1) * np.clip((L - 20) / 20, 0, 1))
    w = cv2.GaussianBlur(near.astype(np.float32) * m, (0, 0), 2) * k
    lab[..., 1] = A + (CREAM[0] - A) * w
    lab[..., 2] = B + (CREAM[1] * np.clip(L / 85, 0.55, 1) - B) * w
    C, hue = np.hypot(A, B), np.arctan2(B, A)
    p = np.clip((C - 14) / 10, 0, 1) * np.clip((hue + 1.75) / 0.3, 0, 1) * np.clip((0.35 - hue) / 0.2, 0, 1)
    p = cv2.GaussianBlur(p.astype(np.float32) * m, (0, 0), 1.5) * k
    h2 = hue + (0.22 - hue) * p
    up = np.where(hue < 0, hue + 2 * np.pi, hue)                        # teal sits past 180 degrees
    g = np.clip((C - 12) / 8, 0, 1) * np.clip((up - 2.55) / 0.15, 0, 1) * np.clip(((4.5 if blue else 3.75) - up) / 0.2, 0, 1)
    g = cv2.GaussianBlur(g.astype(np.float32) * m, (0, 0), 1.5) * k
    h2 = h2 + (2.68 - up) * g
    on = np.maximum(p, g) > 0.01
    lab[..., 1] = np.where(on, C * np.cos(h2), lab[..., 1])
    lab[..., 2] = np.where(on, C * np.sin(h2), lab[..., 2])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)


def blend(a, b, m):
    m = m[..., None]
    return a * (1 - m) + b * m


def vignette(a, cx, cy, amount=0.25, reach=0.75):
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((x - cx * K) / w, (y - cy * K) / h) / reach
    return a * (1 - amount * np.clip(d - 0.35, 0, 1) ** 1.5)[..., None]


def crop45(a, cx, cy, w):
    """4:5 crop, w wide, centred on (cx, cy), kept inside the photo. Returns the crop and its origin."""
    w = min(w * K, a.shape[1], a.shape[0] * W / H); h = w * H / W
    x0 = min(max(cx * K - w / 2, 0), a.shape[1] - w); y0 = min(max(cy * K - h / 2, 0), a.shape[0] - h)
    x0, y0, w, h = round(x0), round(y0), int(w), int(h)
    return a[y0:y0 + h, x0:x0 + w], (x0 / K, y0 / K, w / K)


def to_image(a, sharpen=45):
    return finish(Image.fromarray((a.clip(0, 1) * 255 + 0.5).astype(np.uint8)).resize((W, H), Image.LANCZOS), sharpen)


# ---------------------------------------------------------------- the slides

def in_hand():
    a = load("IMG_2966.HEIC")
    side = [[(618, 452), (668, 446), (668, 492), (724, 484), (724, 442), (745, 438), (745, 478), (794, 470), (782, 965),
             (730, 985), (728, 1020), (772, 1008), (770, 1045), (606, 1135), (604, 1082), (655, 1062), (652, 1030),
             (606, 1046), (604, 850), (470, 885), (474, 690), (590, 640), (608, 610)]]
    hole = cv2.ellipse(np.zeros(a.shape[:2], np.uint8), (round(690 * K), round(768 * K)), (round(72 * K), round(108 * K)),
                       8, 0, 360, 1, -1) > 0
    c = clean_panel(a, side, 0.022)
    a = np.where(hole[..., None], a, c)
    m = matte("IMG_2966.HEIC")
    bg = tone(a, 0.62, (0.98, 1.0, 1.0), 0.1, 0, 0.82)
    toy = region(a, [[(330, 385), (520, 350), (805, 395), (780, 1060), (375, 1365), (135, 1200), (130, 1110), (285, 1050),
                      (285, 870), (195, 790), (195, 705), (140, 640), (200, 575), (325, 545)]], 4) * m
    fg = true_colours(tone(a, 1.26, (1.0, 1.0, 1.0), 0.16, 0.10, 1.06), toy, 0.6)
    return vignette(blend(bg, fg, m), 470, 760, 0.35)


def five_in_one():
    a = load("IMG_2967.HEIC")
    m = cutout(a, [(343, 470), (360, 455), (650, 430), (790, 450), (803, 470), (808, 1140), (865, 1160), (860, 1210),
                   (815, 1290), (780, 1400), (0, 1400), (0, 1300), (60, 1220), (235, 1090), (285, 1100), (300, 1145),
                   (345, 1140), (345, 850), (232, 848), (230, 640), (250, 640), (235, 600), (290, 562), (345, 590)],
               [(338, 400), (840, 400), (840, 1140), (338, 1100), (338, 870), (215, 870), (215, 690), (338, 600)], (291, 620, 58))
    bg = tone(backdrop(a, m), 0.52, (1.0, 1.0, 1.0), 0.05, 0, 0.8)
    toy = region(a, [[(343, 455), (650, 425), (805, 455), (812, 1240), (490, 1392), (165, 1270), (162, 1190), (345, 1135),
                      (345, 860), (228, 850), (228, 640), (230, 600), (290, 560), (345, 580)]], 4) * m
    fg = true_colours(tone(a, 1.62, (1.0, 1.0, 1.0), 0.12, 0.20, 1.04), toy, 0.7)
    fg = blend(tone(a, 1.30, (1.0, 1.0, 1.04), 0.12, 0.10, 0.95), fg, toy)
    fg = blend(fg, tone(fg, 1, (1, 1, 1), 0, 0, 0.45), region(a, [[(335, 862), (358, 862), (356, 990), (335, 1040)]], 5))
    return vignette(blend(bg, fg, m), 520, 800, 0.3)


TOY_ON_WOOD = [(300, 240), (720, 220), (820, 245), (822, 455), (895, 490), (890, 750), (808, 765), (806, 1030),
               (918, 1180), (912, 1325), (805, 1372), (478, 1392), (330, 1045), (326, 960), (300, 260)]


def on_wood():
    a = load("IMG_2978.HEIC")
    a = clone(a, [(506, 160, 27, 75, 2), (77, 1385, 28, 62, -30), (607, 939, 6, 16, 1)])
    wood = np.ones(a.shape[:2], np.float32); wood[:round(1040 * K)] = 0
    wood *= 1 - region(a, [TOY_ON_WOOD], 0)
    a = clean_specks(a, wood)
    pot = region(a, [[(0, 555), (318, 545), (322, 640), (0, 650)]], 14)          # pale pot under the backrest
    a = blend(a, tone(a, 0.035, (1, 1, 1), 0, 0, 0.3), pot)
    a = tone(a, 1.10, (1.0, 1.0, 1.03), 0.16, 0.05, 1.04)
    return true_colours(a, region(a, [TOY_ON_WOOD], 3), 0.6)


def controls():
    """Macro of the dial, the lever and the fan."""
    a = load("IMG_2968.HEIC")
    m = cutout(a, [(280, 330), (300, 315), (640, 288), (775, 330), (785, 350), (760, 1080), (810, 1110), (805, 1200),
                   (720, 1400), (0, 1400), (0, 1120), (140, 1015), (200, 1040), (205, 1085), (265, 1070), (268, 745),
                   (148, 735), (152, 510), (172, 500), (168, 440), (230, 400), (285, 440)],
               [(255, 260), (820, 260), (820, 1090), (255, 1060), (255, 760), (130, 760), (130, 545), (305, 500)], (236, 468, 66))
    bg = tone(backdrop(a, m), 0.50, (1.0, 1.0, 1.0), 0.05, 0, 0.8)
    fg = true_colours(tone(a, 1.62, (1.0, 1.0, 1.0), 0.12, 0.18, 1.04), m, 0.7)
    fg = blend(fg, tone(fg, 1, (1, 1, 1), 0, 0, 0.45), region(a, [[(255, 752), (284, 752), (282, 900), (255, 960)]], 5))
    return blend(bg, fg, m)


def spotlight():
    """The dark stage-light shot: purple cast removed from the toy, dust removed from the wood."""
    a = load("IMG_2982.heic")
    r = np.ones(a.shape[:2], np.float32); r[:round(700 * K)] = 0
    toy = region(a, [[(366, 300), (640, 288), (656, 305), (658, 410), (706, 418), (706, 555), (666, 562), (668, 742),
                      (730, 795), (730, 865), (668, 882), (498, 896), (384, 800), (384, 720)]], 0)
    a = clean_specks(a, r * (1 - toy), 0.05, 19)
    a = clone(a, [(898, 904, 26, -75, 0), (638, 1223, 34, 100, 0), (178, 938, 10, 28, 0), (108, 1052, 18, 50, 0),
                  (78, 902, 16, 45, 0), (289, 903, 16, -45, 0), (321, 906, 15, 45, 3)])
    fg = true_colours(tone(a, 1.12, (1.04, 1.0, 0.90), 0.12, 0.10, 1.03), toy, 0.85, True)
    bg = tone(a, 1.0, (1.0, 1.0, 1.0), 0.10, 0, 0.92)
    return blend(bg, fg, cv2.GaussianBlur(toy, (0, 0), 3))


FONT_B = "C:/Windows/Fonts/segoeuib.ttf"
FONT_R = "C:/Windows/Fonts/segoeui.ttf"


def callouts(im, title, tags):
    """House-style labels: dark rounded pills with a red accent, thin leader lines to each part.
    tags: (text, pill centre x, y, target x, y) in slide pixels."""
    S = 3
    ov = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    f = ImageFont.truetype(FONT_B, 36 * S)
    big = ImageFont.truetype(FONT_B, 72 * S)
    red, ink, white = (235, 35, 45, 255), (12, 12, 14, 185), (255, 255, 255, 255)
    b = d.textbbox((0, 0), title, font=big)
    d.text(((W * S - b[2]) // 2, 78 * S), title, font=big, fill=white)
    d.rectangle((W * S // 2 - 40 * S, 60 * S, W * S // 2 + 40 * S, 66 * S), fill=red)
    boxes = []
    for i, (t, x, y, tx, ty) in enumerate(tags, 1):
        w = d.textlength(t, font=f) / S + 92
        box = (x - w / 2, y - 33, x + w / 2, y + 33)
        ex = box[2] if tx > box[2] else box[0] if tx < box[0] else x      # leader starts on the nearest side
        ey = y if ex != x else (box[3] if ty > y else box[1])
        d.line((ex * S, ey * S, tx * S, ty * S), fill=(12, 12, 14, 120), width=7 * S)
        d.line((ex * S, ey * S, tx * S, ty * S), fill=white, width=3 * S)
        d.ellipse(((tx - 9) * S, (ty - 9) * S, (tx + 9) * S, (ty + 9) * S), fill=red, outline=white, width=3 * S)
        boxes.append((i, t, box, y))
    for i, t, box, y in boxes:
        d.rounded_rectangle([v * S for v in box], 33 * S, fill=ink)
        cx = box[0] + 33
        d.ellipse([v * S for v in (cx - 23, y - 23, cx + 23, y + 23)], fill=red)
        d.text((cx * S, y * S), str(i), font=f, fill=white, anchor="mm")
        d.text(((cx + 36) * S, y * S), t, font=f, fill=white, anchor="lm")
    ov = ov.resize((W, H), Image.LANCZOS)
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")


def slide(n):
    if n == 1:
        return to_image(crop45(in_hand(), 525, 780, 1050)[0]), "01_in_hand.jpg"
    if n == 2:
        a, (x0, y0, w) = crop45(five_in_one(), 525, 780, 1050)
        s = lambda x, y: ((x - x0) * W / w, (y - y0) * W / w)
        tags = [("Turn the dial", 250, 300, *s(425, 500)), ("Pull the lever", 180, 425, *s(280, 590)),
                ("Twist the swirl", 180, 860, *s(385, 1000)), ("Slide the tray", 175, 990, *s(225, 1255)),
                ("Spin the fan", 912, 300, *s(735, 740))]
        return callouts(to_image(a), "Five fidgets in one", tags), "02_five_fidgets.jpg"
    if n == 3:
        return to_image(crop45(on_wood(), 525, 740, 1050)[0]), "03_on_the_desk.jpg"
    if n == 4:
        return to_image(crop45(controls(), 470, 572, 690)[0]), "04_dial_lever_fan.jpg"
    if n == 5:
        return to_image(crop45(on_wood(), 640, 1060, 640)[0]), "05_swirl_and_tray.jpg"
    if n == 6:
        return to_image(crop45(spotlight(), 545, 640, 760)[0]), "06_spotlight.jpg"


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in [int(v) for v in sys.argv[1:]] or range(1, 7):
        im, name = slide(n)
        im.save(os.path.join(OUT, name), quality=95)
        print(name)
