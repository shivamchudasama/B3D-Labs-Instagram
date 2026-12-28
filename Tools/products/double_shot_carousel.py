"""Double Shot 5-in-1 carousel: 4:5 (1080x1350) slides into Contents/Double_Shot_5-in-1/Instagram_Draft.

    python Tools/products/double_shot_carousel.py [slide numbers]

The toy was photographed with a cream body and is shown with a black one (double_shot_black.py); BODY = "cream" gives the
slides as shot. Uses the retouching helpers of extra_swirl_carousel.py. Otherwise retouching is limited to dirt, dust,
background and light: the toy's shape, the other colours and the printed layer lines are as shot. Coordinates are pixels of a 1050x1400 preview of each photo.
"""
import os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extra_swirl_carousel as es
import double_shot_black as black
from extra_swirl_carousel import K, W, H, backdrop, blend, callouts, clean_specks, crop45, region, to_image, tone, vignette

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Contents", "Double_Shot_5-in-1"))
OUT = os.path.join(ROOT, "Instagram_Draft")
BODY = "black"                 # or "cream", as photographed
load = lambda name: es.load(os.path.join(ROOT, name))
matte = lambda name: es.matte(os.path.join(ROOT, name))
clone = lambda a, pts: es.clone(a, pts).clip(0, 1)

# the toy's filaments in neutral light, measured on IMG_2990 and IMG_2991: Lab a, b of the cream; hues of the others
CREAM, RED, MAROON, GREEN, YELLOW = (2.5, 17.5), 0.52, 0.32, 2.68, 1.46


def ramp(x, lo, hi):
    return np.clip((x - lo) / (hi - lo), 0, 1)


def true_colours(a, m, k=0.7):
    """Undo the blue cast of open shade on the toy (inside mask m): cream back to cream, pink back to red, purple back to
    maroon, teal back to green. Colours that are already right are left alone."""
    lab = cv2.cvtColor(a.clip(0, 1).astype(np.float32), cv2.COLOR_RGB2LAB)
    L, A, B = cv2.split(lab)
    C, hue = np.hypot(A, B), np.arctan2(B, A)
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((15, 15), np.uint8)), (0, 0), 3)        # reach the rims as well
    soft = lambda w, s: cv2.GaussianBlur((w * m).astype(np.float32), (0, 0), s) * k
    pale = np.maximum(ramp(A, -13, -8), ramp(L, 72, 80) * ramp(A, -26, -20))           # bright and only just teal: tinted cream
    cream = soft(ramp(L, 30, 48) * ramp(A, 13, 8) * pale * ramp(B, 30, 24) * ramp(C, 30, 24), 2)
    warm = np.float32(CREAM[1]) * np.clip(L / 85, 0.55, 1)
    A2, B2 = A + (CREAM[0] - A) * cream, B + np.maximum(warm - B, 0) * cream           # only ever warmer
    reds = soft(ramp(C, 16, 26) * ramp(hue, -1.5, -1.2) * ramp(hue, 0.62, 0.5), 1.5)
    aim = MAROON + (RED - MAROON) * np.maximum(ramp(C, 56, 66), ramp(L, 54, 60))       # the bright parts are the red ones
    h = hue + np.maximum(aim - hue, 0) * reds
    up = np.where(hue < 0, hue + 2 * np.pi, hue)
    greens = (1 - cream / k) * soft(ramp(C, 12, 20) * ramp(up, 2.6, 2.75) * ramp(up, 3.9, 3.7), 1.5)
    h = np.where(greens > 0.01, up + np.minimum(GREEN - up, 0) * greens, h)
    lemon = soft(ramp(C, 35, 45) * ramp(hue, 1.46, 1.52) * ramp(hue, 1.85, 1.75), 1.5)
    h = h + np.minimum(YELLOW - hue, 0) * lemon
    on = np.maximum(np.maximum(reds, greens), lemon) > 0.01
    lab = cv2.merge([L, np.where(on, C * np.cos(h), A2).astype(np.float32), np.where(on, C * np.sin(h), B2).astype(np.float32)])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB).clip(0, 1)


def cutout(a, poly, hand=None, holes=(), keep=()):
    """Toy cut-out from a traced outline, snapped to the real edges and drawn with clean straight lines; hand: the
    iPhone's cut-out of the hand to add; holes: gaps where the background shows through; keep: parts it tends to lose."""
    s = cv2.resize((a[..., ::-1] * 255).astype(np.uint8), (es.P, round(a.shape[0] / K)), interpolation=cv2.INTER_AREA)
    m = np.zeros(s.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.int32(poly)], 1)
    sure, near = cv2.erode(m, np.ones((17, 17), np.uint8)), cv2.dilate(m, np.ones((17, 17), np.uint8))
    g = np.where(sure > 0, cv2.GC_FGD, np.where(near > 0, np.where(m > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD), cv2.GC_BGD)).astype(np.uint8)
    if hand is not None:
        skin = cv2.resize(hand, (s.shape[1], s.shape[0]))
        g[(skin > 0.9) & (sure == 0)] = cv2.GC_FGD
    for q in keep:
        cv2.fillPoly(g, [np.int32(q)], int(cv2.GC_FGD))
        cv2.fillPoly(sure, [np.int32(q)], 1)
    cv2.setRNGSeed(1)                                           # the same cut-out every time
    cv2.grabCut(s, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    f = np.isin(g, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8) * 255
    f = cv2.medianBlur(f, 7)
    if hand is not None:
        f[(sure == 0) & (skin > 0.5) & (near == 0)] = 0                                # the hand's own edge is finer
    o = np.zeros(a.shape[:2], np.float32)
    for c in cv2.findContours(f, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        if cv2.contourArea(c) > 1500:
            c = cv2.approxPolyDP(c, 1.8, True).astype(np.float32) * K + (K - 1) / 2
            cv2.fillPoly(o, [np.int32(np.round(c * 16))], 1.0, cv2.LINE_AA, 4)
    f = np.clip((cv2.GaussianBlur(o, (0, 0), 3) - 0.55) / 0.3, 0, 1)                   # smooth, just inside the edge
    if hand is not None:
        f = np.maximum(f, np.clip((hand - 0.6) / 0.35, 0, 1))
    return f * (1 - region(a, holes, 1.5)) if len(holes) else f


def body(a, name, outline, fill_light=1.0):
    """The finished photo with the body in the chosen colour."""
    if BODY == "cream":
        return a
    toy = cutout(a, outline)
    if name == "pour":                                          # its left edge is hard to tell from the wood: as traced
        traced = region(a, [black.BODY[name]], 0); traced[round(692 * K):] = 0
        toy = np.maximum(toy, traced)
    return black.blacken(a.clip(0, 1).astype(np.float32), name, toy, K, fill_light)


def behind(cream, dark):
    """Exposure of the background: a black body needs a lighter one than a cream body to stand out."""
    return cream if BODY == "cream" else dark


# ---------------------------------------------------------------- the photos

IN_HAND = [(326, 142), (445, 118), (790, 124), (790, 172), (803, 190), (798, 838), (792, 842), (792, 925), (780, 945), (780, 985),
           (530, 1252), (216, 1140), (214, 1082), (198, 1062), (196, 985), (212, 965), (350, 883), (322, 878), (318, 890),
           (174, 913), (166, 802), (310, 790), (322, 800), (330, 762), (340, 757), (332, 742), (343, 700), (330, 690), (329, 658),
           (238, 641), (228, 625), (213, 432), (232, 410), (300, 388), (311, 378), (309, 207), (326, 190)]

PALM = [(170, 994), (224, 925), (236, 909), (300, 896), (342, 884), (342, 892), (271, 932), (214, 975), (196, 996), (170, 1004)]     # skin behind the tray


def in_hand():
    a = load("IMG_2990.HEIC")
    hand = matte("IMG_2990.HEIC")
    m = cutout(a, IN_HAND, hand, keep=[PALM])
    toy = region(a, [IN_HAND], 3)
    bg = tone(backdrop(a, m, 16), behind(0.50, 0.85), (1.0, 1.0, 0.98), 0.06, 0, 0.85)
    fg = true_colours(tone(a, 1.16, (1.0, 1.0, 1.02), 0.14, 0.12, 1.05), toy, 0.5)
    fg = blend(tone(a, 1.04, (1.0, 1.0, 1.04), 0.10, 0.06, 0.92), fg, toy)
    return body(vignette(blend(bg, fg, m), 500, 720, 0.32), "in_hand", IN_HAND)


SIDE = [(443, 138), (928, 138), (928, 194), (950, 212), (912, 985), (912, 1096), (895, 1112), (893, 1185), (412, 1380), (190, 1200),
        (188, 1130), (174, 1112), (172, 1015), (330, 965), (332, 935), (302, 935), (140, 925), (134, 850), (160, 810), (300, 820),
        (325, 808), (322, 790), (345, 745), (320, 715), (320, 678), (256, 652), (252, 545), (165, 470), (160, 430), (240, 358),
        (310, 402), (406, 392), (410, 215), (442, 196)]


def side():
    """From the fan side, with all five moving parts in view."""
    a = load("IMG_2991.HEIC")
    m = cutout(a, SIDE, matte("IMG_2991.HEIC"))
    toy = region(a, [SIDE], 3)
    bg = tone(backdrop(a, m, 16), behind(0.46, 0.80), (1.0, 1.0, 0.98), 0.06, 0, 0.85)
    fg = true_colours(tone(a, 1.20, (1.0, 1.0, 1.02), 0.14, 0.14, 1.05), toy, 0.5)
    fg = blend(tone(a, 1.04, (1.0, 1.0, 1.04), 0.10, 0.06, 0.92), fg, toy)
    return body(blend(bg, fg, m), "side", SIDE)


OPEN = [(516, 305), (690, 288), (828, 298), (828, 336), (845, 350), (820, 880), (814, 960), (800, 968), (802, 1018), (455, 1084),
        (335, 1008), (250, 1012), (176, 975), (172, 920), (285, 905), (282, 818), (218, 805), (215, 750), (235, 735), (280, 735),
        (435, 732), (438, 815), (420, 850), (484, 852), (484, 728), (420, 722), (420, 638), (380, 625), (380, 540), (325, 480),
        (330, 450), (375, 414), (436, 466), (476, 466), (486, 460), (491, 448), (492, 345), (516, 335)]


GAPS = [[(421, 722), (432, 723), (450, 728), (482, 731), (482, 851), (470, 853), (436, 858), (433, 852), (412, 851), (410, 843), (417, 823),
         (430, 820), (437, 811), (437, 757), (433, 752), (437, 742), (437, 736), (430, 731)],
        [(280, 818), (296, 820), (303, 829), (307, 839), (305, 847), (294, 849), (283, 854), (280, 856)]]
NECK = [(440, 470), (478, 468), (488, 461), (494, 448), (520, 448), (520, 480), (440, 480)]
PALM_OPEN = [(-10, 1410), (-10, 1100), (85, 1150), (85, 1020), (178, 978), (335, 1010), (455, 1086), (798, 1020), (800, 890), (1020, 880),
             (1020, 1020), (420, 1410)]


def open_in_hand():
    """Tray out, on the palm, with space around the toy for labels."""
    a = load("IMG_3006.heic")
    m = cutout(a, OPEN, matte("IMG_3006.heic") * region(a, [PALM_OPEN], 1), GAPS, [NECK])
    toy = region(a, [OPEN], 3)
    bg = tone(backdrop(a, m, 14), behind(0.30, 0.48), (1.0, 1.0, 1.0), 0.04, 0, 0.75)
    fg = true_colours(tone(a, 1.62, (0.94, 1.0, 1.06), 0.12, 0.28, 1.02), toy, 0.6)
    fg = blend(tone(a, 1.15, (1.0, 1.0, 1.05), 0.10, 0.06, 0.92), fg, toy)
    return body(vignette(blend(bg, fg, m), 520, 700, 0.3), "open_in_hand", OPEN)


ON_WOOD = [(440, 300), (862, 318), (875, 370), (836, 985), (814, 1160), (540, 1345), (262, 1240), (252, 1070), (400, 985), (240, 970),
           (242, 870), (398, 885), (398, 770), (314, 745), (314, 540), (400, 515), (418, 350)]


def on_wood():
    a = load("IMG_2998.HEIC")
    toy = region(a, [ON_WOOD], 0)
    wood = np.ones(a.shape[:2], np.float32); wood[:round(800 * K)] = 0
    a = clean_specks(a, wood * (1 - cv2.dilate(toy, np.ones((25, 25), np.uint8))), 0.06, 21)
    a = clone(a, [(894, 981, 14, 45, 4), (814, 1240, 12, 40, 0)])
    dust = region(a, [[(842, 850), (882, 850), (882, 880), (842, 880)]], 4) * (1 - region(a, [ON_WOOD], 2))
    a = blend(a, np.roll(a, -round(44 * K), 1), dust)                                         # too close to the toy for clone()
    pot = region(a, [[(842, 706), (1060, 700), (1060, 838), (842, 838)]], 10) * (1 - region(a, [ON_WOOD], 2))
    a = blend(a, tone(a, 0.10, (1, 1, 1), 0, 0, 0.4), pot)                                    # white pot behind the bench
    back = region(a, [[(-50, -50), (1100, -50), (1100, 332), (862, 326), (440, 306), (-50, 325)]], 8)
    a = blend(a, tone(a, 0.55, (1, 1, 1), 0, 0, 0.8), back)
    a = tone(a, 1.02, (1.02, 1.0, 0.96), 0.14, 0.05, 1.0)
    return body(vignette(true_colours(a, region(a, [ON_WOOD], 3), 0.8), 560, 800, 0.3), "on_wood", ON_WOOD)


TRAY = [(570, 262), (948, 298), (948, 340), (964, 348), (970, 365), (905, 1015), (880, 1190), (405, 1272), (325, 1170), (180, 1192), (86, 1140), (86, 1062),
        (225, 985), (212, 885), (180, 860), (185, 800), (230, 780), (410, 805), (415, 920), (505, 925), (505, 840), (400, 825),
        (404, 712), (404, 692), (381, 671), (381, 600), (274, 535), (274, 500), (352, 442), (392, 474), (498, 470), (528, 440), (535, 320), (570, 305)]


def tray_out():
    a = load("IMG_3005.HEIC")
    toy = region(a, [TRAY], 0)
    wood = np.ones(a.shape[:2], np.float32); wood[:round(690 * K)] = 0
    a = clean_specks(a, wood * (1 - cv2.dilate(toy, np.ones((25, 25), np.uint8))), 0.06, 21)
    a = clone(a, [(753, 1346, 24, 75, 0), (278, 707, 24, -70, 2), (520, 1307, 16, 45, 0)])
    pot = region(a, [[(60, 590), (384, 590), (384, 672), (410, 700), (60, 684)]], 10) * (1 - region(a, [TRAY], 2))
    a = blend(a, tone(a, 0.10, (1, 1, 1), 0, 0, 0.4), pot)
    back = region(a, [[(-50, -50), (1100, -50), (1100, 960), (960, 900), (965, 365), (945, 300), (570, 262), (-50, 245)]], 8) * (1 - region(a, [TRAY], 2))
    a = blend(a, tone(a, 0.50, (1, 1, 1), 0, 0, 0.8), back)
    a = tone(a, 1.04, (1.02, 1.0, 0.95), 0.14, 0.05, 1.0)
    return body(vignette(true_colours(a, region(a, [TRAY], 3), 0.85), 540, 760, 0.3), "tray_out", TRAY)


POUR = [(285, 245), (718, 282), (715, 340), (658, 950), (632, 1125), (405, 1322), (85, 1230), (80, 1030), (235, 950), (74, 945),
        (74, 832), (240, 840), (240, 725), (155, 705), (160, 490), (255, 455), (262, 290)]


def pour():
    a = load("IMG_3004.HEIC")
    a = clone(a, [(815, 1040, 56, 120, 14), (980, 958, 16, -40, 0), (915, 1236, 22, 55, 0), (288, 1332, 24, 70, 4)])
    a = tone(a, 1.02, (1.02, 1.0, 0.95), 0.14, 0.06, 1.0)
    return body(true_colours(a, region(a, [POUR], 3), 0.85), "pour", POUR)


SPOT = [(445, 218), (730, 230), (738, 262), (714, 690), (698, 808), (525, 902), (328, 850), (322, 730), (420, 690), (318, 672), (318, 604),
        (424, 608), (424, 535), (364, 520), (366, 378), (430, 355), (432, 250)]


def spotlight():
    a = load("IMG_3001.heic")
    a = clone(a, [(894, 888, 52, -112, 4), (1036, 820, 16, -45, 0), (404, 1034, 22, 60, 0), (470, 1103, 20, 60, 0)])
    r = np.ones(a.shape[:2], np.float32); r[:round(840 * K)] = 0
    a = clean_specks(a, r * (1 - region(a, [SPOT], 0)), 0.05, 19)
    toy = region(a, [SPOT], 3)
    fg = true_colours(tone(a, 1.0, (1.05, 1.0, 0.88), 0.14, 0.12, 1.02), toy, 0.9)
    return body(blend(tone(a, 1.05, (1.0, 1.0, 1.0), 0.10, 0, 0.95), fg, toy), "spotlight", SPOT, 1.5)


FRONT = [(380, 375), (666, 385), (666, 415), (655, 440), (645, 720), (634, 930), (622, 1075), (592, 1136), (470, 1124), (312, 1080),
         (308, 965), (358, 918), (362, 900), (310, 903), (298, 855), (320, 817), (360, 814), (360, 708), (340, 700), (344, 545), (370, 535)]


def front():
    """From the front on the palm, with room above the toy: the reel cover."""
    a = load("IMG_2987.heic")
    m = np.maximum(cutout(a, FRONT), np.clip((matte("IMG_2987.heic") - 0.6) / 0.35, 0, 1))
    toy = region(a, [FRONT], 3)
    bg = tone(backdrop(a, m, 12), behind(0.34, 0.50), (1.0, 1.0, 1.0), 0.04, 0, 0.7)
    fg = true_colours(tone(a, 1.55, (0.95, 1.0, 1.06), 0.12, 0.25, 1.02), toy, 0.6)
    fg = blend(tone(a, 1.12, (1.0, 1.0, 1.05), 0.10, 0.06, 0.92), fg, toy)
    return body(vignette(blend(bg, fg, m), 500, 760, 0.3), "front", FRONT)


# ---------------------------------------------------------------- the slides

def slide(n):
    if n == 1:
        return to_image(crop45(in_hand(), 525, 712, 1050)[0]), "01_in_hand.jpg"
    if n == 2:
        a, (x0, y0, w) = crop45(open_in_hand(), 525, 690, 1050)
        s = lambda x, y: ((x - x0) * W / w, (y - y0) * W / w)
        tags = [("Turn the dial", 235, 300, *s(548, 398)), ("Pull the lever", 185, 425, *s(375, 480)),
                ("Twist the handle", 200, 660, *s(238, 775)), ("Slide the tray", 175, 1010, *s(212, 972)),
                ("Spin the fan", 912, 700, *s(770, 632))]
        return callouts(to_image(a), "Five fidgets in one", tags), "02_five_fidgets.jpg"
    if n == 3:
        return to_image(crop45(on_wood(), 540, 800, 1050)[0]), "03_on_the_table.jpg"
    if n == 4:
        return to_image(crop45(tray_out(), 530, 740, 1050)[0]), "04_tray_out.jpg"
    if n == 5:
        return to_image(crop45(pour(), 325, 935, 650)[0]), "05_the_pour.jpg"
    if n == 6:
        return to_image(crop45(side(), 560, 600, 880)[0]), "06_dial_lever_fan.jpg"
    if n == 7:
        return to_image(crop45(spotlight(), 522, 572, 710)[0]), "07_spotlight.jpg"


def save(n):
    im, name = slide(n)
    im.save(os.path.join(OUT, name), quality=95)
    return name


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        print(*ex.map(save, [int(v) for v in sys.argv[1:]] or range(1, 8)), sep="\n")
