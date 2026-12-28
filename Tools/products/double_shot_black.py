"""Black body for the Double Shot 5-in-1: turns the cream filament of the photographed toy into matte black.

Only the body changes. The dial knob, the 9, the dot and the marks stay cream, and every coloured part stays as it is.
The black is matched to a real part: the dial plate is black filament in the same light, and it reflects about 6 % as
much as the cream beside it. Shading, printed layer lines and edge highlights of the photographed body are kept.
Used by double_shot_carousel.py (photos) and double_shot_reel.py (clips). Coordinates as in double_shot_carousel.py.
"""
import inspect, json, os
import numpy as np, cv2
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d, median_filter

ALBEDO = 0.060                 # light reflected by the black plate, compared with the cream next to it
TINT = (0.6, -1.8)             # Lab a, b of the black plate

# outline of the cream knob, which stays cream
KNOB = dict(
    in_hand=[(403, 306), (405, 282), (414, 261), (429, 250), (451, 248), (481, 248), (493, 254), (501, 267), (511, 282), (514, 297), (513, 318), (505, 336), (490, 352), (472, 361), (454, 363), (432, 355), (416, 336), (407, 321)],
    open_in_hand=[(512, 398), (514, 384), (521, 371), (529, 362), (541, 359), (558, 359), (568, 362), (575, 369), (580, 381), (582, 395), (581, 412), (578, 423), (570, 434), (558, 439), (545, 439), (533, 438), (523, 429), (516, 415)],
    on_wood=[(493, 458), (497, 439), (506, 423), (519, 412), (541, 409), (559, 409), (570, 418), (578, 426), (589, 439), (593, 458), (590, 474), (582, 490), (570, 503), (554, 510), (541, 511), (522, 503), (506, 487), (497, 471)],
    tray_out=[(537, 419), (538, 402), (542, 385), (548, 373), (558, 367), (575, 366), (592, 366), (603, 371), (609, 381), (614, 398), (616, 415), (614, 436), (610, 451), (603, 461), (592, 464), (569, 464), (557, 461), (547, 451), (540, 436)],
    pour=[(356, 408), (360, 387), (372, 370), (387, 360), (407, 359), (431, 359), (443, 367), (453, 378), (462, 396), (463, 414), (460, 432), (452, 446), (440, 457), (419, 463), (398, 465), (381, 457), (366, 437), (358, 423)],
    side=[(447, 312), (450, 289), (457, 268), (470, 255), (486, 250), (522, 250), (535, 258), (545, 271), (553, 289), (556, 310), (555, 330), (548, 351), (538, 361), (522, 369), (496, 372), (475, 364), (460, 346), (451, 328)],
    spotlight=[(487, 322), (489, 310), (495, 298), (504, 290), (518, 289), (532, 289), (542, 294), (550, 304), (554, 316), (554, 328), (551, 342), (544, 349), (532, 356), (520, 358), (506, 356), (497, 348), (489, 334)],
    front=[(468, 479), (470, 460), (479, 449), (491, 442), (508, 441), (522, 444), (532, 455), (541, 468), (543, 482), (540, 496), (532, 507), (520, 515), (512, 513), (503, 504), (476, 501)],
)

# outline of the housing: everything inside is body unless it clearly has another part's colour
BODY = dict(
    in_hand=[(326, 142), (445, 118), (790, 124), (790, 172), (803, 190), (798, 838), (668, 944), (540, 905), (338, 800), (338, 658), (238, 643), (228, 625),
             (213, 432), (232, 410), (300, 388), (311, 378), (309, 207), (326, 190)],
    side=[(443, 138), (928, 138), (928, 194), (950, 212), (912, 990), (684, 1063), (535, 1012), (520, 940), (520, 728), (500, 730), (258, 655), (252, 545),
          (240, 400), (310, 402), (406, 392), (410, 215), (442, 196)],
    open_in_hand=[(516, 305), (690, 288), (828, 298), (828, 336), (845, 350), (820, 880), (650, 898), (484, 852), (484, 640), (380, 627), (380, 540), (392, 474),
                  (436, 466), (476, 466), (486, 460), (491, 448), (492, 345), (516, 335)],
    on_wood=[(440, 300), (862, 318), (862, 350), (875, 370), (836, 985), (702, 1067), (560, 1030), (398, 900), (398, 768), (314, 747), (314, 540), (400, 515), (418, 350)],
    tray_out=[(570, 258), (948, 294), (948, 345), (970, 365), (905, 1018), (662, 1051), (505, 930), (505, 770), (404, 695), (378, 672), (378, 590), (392, 474),
              (430, 470), (498, 470), (528, 440), (535, 320), (570, 305)],
    pour=[(285, 245), (718, 282), (715, 340), (658, 950), (545, 1033), (425, 1010), (240, 950), (240, 725), (157, 706), (163, 490), (258, 455), (265, 290)],
    spotlight=[(445, 218), (730, 230), (738, 262), (714, 690), (620, 733), (540, 705), (424, 690), (424, 535), (364, 522), (366, 378), (430, 355), (432, 250)],
    front=[(380, 375), (666, 385), (666, 415), (655, 440), (645, 720), (634, 934), (600, 937), (358, 922), (360, 708), (340, 701), (344, 545), (370, 535)],
)
# the coffee and the cup: not body, although the coffee's colour is close to shaded cream
KEEP = dict(
    in_hand=[[(345, 880), (530, 868), (543, 885), (543, 1000), (345, 1000)]],
    side=[[(330, 940), (530, 935), (546, 955), (546, 1100), (330, 1100)]],
    on_wood=[[(395, 990), (425, 972), (560, 980), (583, 995), (583, 1040), (600, 1045), (595, 1085), (540, 1125), (395, 1060)]],
    pour=[[(238, 960), (262, 950), (405, 956), (432, 972), (430, 1010), (452, 1020), (445, 1050), (380, 1095), (250, 1060)],
          [(258.7, 756.8), (276.7, 776), (271.9, 781.7), (294.7, 785), (294.7, 771.7), (271.9, 766.9)]],
    spotlight=[[(420, 690), (440, 672), (530, 676), (548, 690), (550, 715), (560, 730), (520, 770), (420, 745)],
          [(414, 608), (550, 600), (550, 672), (425, 678)]],
    front=[[(403, 893), (420, 880), (540, 880), (548, 905), (572, 925), (560, 955), (470, 990), (405, 940)]],
)
# around lever caps, screws and dark green: only what really looks cream is body here
NEAR = dict(
    in_hand=[[(228, 470), (228, 440), (240, 413), (307, 385), (335, 398), (404, 480), (403, 517), (386, 552), (350, 563), (330, 552), (245, 497)]],
    side=[[(160, 430), (170, 395), (235, 358), (258, 365), (358, 455), (367, 480), (355, 520), (320, 555), (290, 553), (175, 480)]],
    open_in_hand=[[(420, 642), (567, 656), (565, 668), (550, 681), (556, 690), (567, 698), (567, 723), (484, 730), (421, 722), (421, 702), (430, 695), (436, 683), (423, 668)],
          [(326, 470), (330, 440), (375, 414), (390, 422), (452, 490), (453, 510), (432, 540), (410, 543), (330, 490)]],
    tray_out=[[(404, 700), (430, 700), (528, 758), (584, 765), (584, 820), (500, 838), (403, 815)],
          [(275, 500), (275, 535), (380, 605), (400, 600), (438, 545), (440, 520), (352, 444), (315, 450)]],
    pour=[[(198, 490), (215, 472), (290, 460), (312, 480), (355, 575), (345, 610), (275, 625), (262, 615), (198, 520)]],
    spotlight=[[(382, 400), (395, 364), (435, 356), (450, 362), (482, 428), (482, 444), (468, 460), (432, 464), (384, 418)],
          [(680, 290), (688, 277), (697, 277), (700, 295), (694, 318), (684, 325), (678, 312)],
          [(712, 285), (722, 271), (731, 275), (731, 300), (722, 314), (712, 310)],
          [(635, 668), (645, 650), (655, 650), (656, 670), (646, 692), (636, 688)],
          [(688, 645), (698, 628), (707, 630), (708, 650), (698, 668), (689, 664)]],
    front=[[(431, 540), (445, 508), (480, 501), (512, 510), (523, 540), (518, 600), (490, 625), (460, 622), (443, 600)]],
)
# body parts whose colour is off because light shines through the thin cream wall
FORCE = dict(
    in_hand=[[(326, 140), (445, 116), (790, 120), (792, 174), (694, 208), (690, 186), (326, 190)], [(366, 564), (379, 588), (380, 616), (364, 616)]],
    side=[[(443, 140), (736, 137), (928, 137), (928, 194), (736, 208), (720, 208), (443, 194)], [(353, 574), (358, 574), (373, 603), (373, 640), (353, 640)],
          [(368, 482), (394, 482), (394, 516), (389, 516), (368, 499)]],
    open_in_hand=[[(516, 303), (690, 286), (828, 296), (828, 332), (690, 322), (516, 334)], [(446, 486), (486, 486), (486, 620), (467, 605), (468, 545), (447, 514)],
                  [(441, 560), (455, 592), (455, 605), (441, 605)], [(552.5, 680), (566, 664), (568, 664), (568, 698), (566, 698)]],
    on_wood=[[(442, 303), (755, 330), (862, 320), (862, 366), (752, 378), (442, 350)]],
    tray_out=[[(572, 264), (750, 300), (750, 350), (572, 306)], [(444, 500), (460, 480), (520, 480), (520, 690), (459, 680), (459, 575), (436, 555), (442, 528)],
              [(433, 618), (452, 640), (452, 655), (433, 655)], [(431, 508), (437, 506), (444, 520), (444, 532), (441, 526)],
              [(466, 720), (514, 755), (518, 762), (498, 757), (466, 737)], [(577, 764), (586, 764), (586, 782), (583, 782)], [(584, 808), (586, 808), (586, 822), (578, 822)],
              [(476, 726), (518, 746), (518, 758), (506, 758), (476, 734)], [(566, 761), (588, 761), (588, 790), (576, 776)]],
    front=[[(380, 373), (666, 383), (666, 414), (380, 404)], [(526, 548), (634, 548), (628, 715), (512, 712), (512, 630), (526, 615)],
           [(346, 548), (428, 548), (432, 610), (458, 628), (458, 710), (345, 700)]],
)
# the fan side: no red light falls on it, so even the pale highlights of its orange screws can be told apart
PANEL = dict(
    in_hand=[(694, 200), (803, 190), (798, 838), (668, 944), (676, 640), (585, 690), (590, 470), (680, 420)],
    side=[(735, 205), (950, 212), (912, 990), (684, 1063), (690, 700), (530, 728), (530, 480), (700, 440)],
    open_in_hand=[(690, 325), (845, 350), (820, 880), (655, 895), (655, 645), (550, 645), (555, 480), (665, 465)],
    on_wood=[(755, 375), (875, 370), (836, 985), (702, 1067), (712, 770), (630, 810), (640, 600), (735, 570)],
    tray_out=[(740, 350), (970, 365), (905, 1018), (662, 1051), (682, 745), (530, 758), (545, 560), (690, 545)],
    pour=[(632, 335), (715, 340), (658, 950), (545, 1033), (575, 740), (500, 770), (512, 560), (600, 510)],
    spotlight=[(660, 270), (738, 262), (714, 690), (620, 733), (632, 535), (570, 552), (580, 410), (640, 390)],
)


def ramp(x, lo, hi):
    return np.clip((x - lo) / (hi - lo), 0, 1)


def fill(mask, polys, k, value):
    for p in polys:
        cv2.fillPoly(mask, [np.int32(np.float32(p) * k * 16)], value, cv2.LINE_AA, 4)
    return mask


def other_part(lab):
    """How clearly a pixel belongs to a coloured part (0..1). Cream that a red or orange part shines on is not one."""
    L, A, B = cv2.split(lab)
    C, hue = np.hypot(A, B), np.arctan2(B, A)
    vivid = ramp(C, 48, 54)
    maroon = ramp(C, 23, 28) * ramp(hue, 0.62, 0.52) * ramp(hue, -1.2, -1.0) * ramp(L, 60, 54)
    pale = 9 * ramp(L, 45, 62)                                                         # cream lit by the green collar is pale
    green = ramp(C - pale, 11, 15) * np.where((hue > 1.80) | (hue < -2.4), 1, 0)
    return np.maximum(np.maximum(vivid, maroon), green).astype(np.float32)


def tidy(m, small):
    """Drop specks and fill pinholes smaller than `small` pixels."""
    m = (m > 0.5).astype(np.uint8)
    for v in (1, 0):
        n, lab, st, _ = cv2.connectedComponentsWithStats((m == v).astype(np.uint8), connectivity=4)
        m[(st[:, 4] < small)[lab] & (m == v)] = 1 - v
    return m


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)


def disc(r):
    r = max(int(round(r)), 1)
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def carry(a, m, sigmas):
    """Colours of the area m carried on beyond its border."""
    out, w, am, (h, wd) = np.zeros_like(a), np.zeros(m.shape, np.float32), a * m[..., None], m.shape
    for s in sigmas:
        if s < 6:
            x, n = blur(am, s), blur(m, s)
        else:                                                   # wide ones on a small picture
            x, n = (cv2.resize(blur(cv2.resize(v, (wd // 4 + 1, h // 4 + 1), interpolation=cv2.INTER_AREA), s / 4), (wd, h),
                               interpolation=cv2.INTER_LINEAR) for v in (am, m))
        k = (1 - w) * np.clip(n / 0.12, 0, 1)
        out += x / (n[..., None] + 1e-6) * k[..., None]
        w += k
    return out / (w[..., None] + 1e-6)


def soft_edge(A, body, u, hole_width=1.2, near_by=7, keep=None, alpha=None):
    """The edge as it was filmed. A: linear light; body: mask 0/1; u: how soft edges are; 1 for the clips, 0.7 for the
    much sharper photos.
    Returns how much of each pixel is body (0..1), the body's own colour, and the surroundings without any cream in them.
    A hard mask edge looks cut out: real edges fade over 2 to 8 pixels. So the mask only says roughly where to look; the
    outline is the half-way level of the filmed edge, smoothed, and it fades as fast as it does there."""
    core, thin, away = cv2.erode(body, disc(5 * u)), cv2.erode(body, disc(2 * u)), 1 - cv2.dilate(body, disc(9 * u))
    core = np.maximum(core, thin * (cv2.dilate(core, disc(9 * u)) == 0)).astype(np.float32)
    near = 1 - cv2.dilate(body, disc(2 * u))
    away = np.maximum(away, near * (cv2.dilate(away, disc(11 * u)) == 0)).astype(np.float32)
    F, B = (carry(A, m, (3 * u, 8 * u, 24 * u)) for m in (core, away))
    d = F - B
    t = np.clip(((A - B) * d).sum(2) / ((d * d).sum(2) + 1e-6), 0, 1).astype(np.float32)          # share of body colour in the pixel
    dist = cv2.distanceTransform(body, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - body, cv2.DIST_L2, 5)
    if alpha is None:
        lab = [cv2.cvtColor((np.clip(v, 0, 1) ** (1 / 2.2)).astype(np.float32), cv2.COLOR_RGB2LAB) for v in (F, B)]
        c2 = ((lab[0] - lab[1]) ** 2).sum(2)
        sure = c2 ** 2 / (c2 ** 2 + 32.0 ** 4)                      # with little contrast (skin), or in holes with a dark gap round
        n, lb, st, _ = cv2.connectedComponentsWithStats(1 - body, connectivity=4)                   # the part, the mask decides
        inside = (st[:, 0] > 0) & (st[:, 1] > 0) & (st[:, 0] + st[:, 2] < body.shape[1]) & (st[:, 1] + st[:, 3] < body.shape[0])
        hole = (inside[lb] & (body == 0)).astype(np.uint8)
        sure = blur(np.where(cv2.dilate(hole, disc(10 * u)) > 0, 0, sure).astype(np.float32), 2 * u)
        m = sure * t + (1 - sure) * blur(body.astype(np.float32), 2 * u)
        m = blur(np.where(dist > near_by * u, 1, np.where(dist < -near_by * u, 0, m)).astype(np.float32), 1.1 * u)     # never far from the mask
        b = (cv2.resize(m, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) > 0.5).astype(np.uint8)
        D = blur(cv2.distanceTransform(b, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - b, cv2.DIST_L2, 5), 1.4) / 2
        D = cv2.resize(D, (body.shape[1], body.shape[0]), interpolation=cv2.INTER_AREA)              # distance to the outline, below a pixel
        t = blur(t, 1.1 * u)
        slope = np.hypot(cv2.Sobel(t, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(t, cv2.CV_32F, 0, 1, ksize=3)) / 8
        here = ((np.abs(D) < u) & (slope > 0.02 / u)).astype(np.float32) * sure ** 2
        width = np.clip(1 / (np.sqrt(2 * np.pi) * np.maximum(slope, 0.02 / u)), 0, 5 * u)
        width = np.sqrt(np.maximum(width ** 2 - (1.25 * u) ** 2, (0.55 * u) ** 2))                  # without the smoothing done here
        width = (blur(width * here, 5 * u) + 1e-3 * hole_width * u) / (blur(here, 5 * u) + 1e-3)
        alpha = np.clip((0.5 * (1 + np.tanh(0.8 * D / width)) - 0.02) / 0.96, 0, 1).astype(np.float32)
    B = np.minimum(B, blur(cv2.erode(A, disc(3 * u)), u))       # whatever is brighter than the surroundings near the edge is cream
    k = np.clip((dist + 18 * u) / (9 * u), 0, 1)
    k = k if keep is None else k * (1 - keep)                   # the cream marks on the dial are not leftovers
    rest = A - np.maximum(A - B, 0) * (k * k * (3 - 2 * k)).astype(np.float32)[..., None]
    return alpha, F, rest


def darken(L, u=1.0, fill_light=1.0):
    """Lightness of the cream filament to the colour of the black one, in linear light."""
    lum = np.where(L > 8, ((L + 16) / 116) ** 3, L / 903.3) * ALBEDO * fill_light
    base = np.where(lum > 0.008856, 116 * np.cbrt(lum) - 16, 903.3 * lum)
    fine = L - blur(L, 6 * u)                                   # layer lines, bevels
    base = base + np.clip(np.where(fine > 0, 1.1 * fine, 0.6 * fine), -5, 16)
    dark = cv2.merge([np.clip(base, 1.5, 70), np.full_like(L, TINT[0]), np.full_like(L, TINT[1])]).astype(np.float32)
    return cv2.cvtColor(dark, cv2.COLOR_LAB2RGB).clip(0, 1) ** 2.2


def paint(a, body, u=1.0, fill_light=1.0, slack=1.0, keep=None, alpha=None):
    """a: RGB float 0..1; body: mask 0/1. Repaint the body black. u: see soft_edge. slack: how much brighter than filmed a
    pixel at the edge may get; above 1 for clips that the phone sharpened, to lose their dark line around the body."""
    if body.sum() < 50:
        return a
    x, y, w, h = cv2.boundingRect(body)
    g = int(40 * u)
    s = (slice(max(y - g, 0), y + h + g), slice(max(x - g, 0), x + w + g))
    body, A = body[s].astype(np.uint8), (a[s].clip(0, 1) ** 2.2).astype(np.float32)
    look = (1.2, 5) if slack == 1 else (0.75, 2)                # the 4K clips are sharper
    alpha, F, rest = soft_edge(A, body, u, *look, None if keep is None else keep[s], None if alpha is None else alpha[s])
    k = blur(cv2.erode(body, disc(4 * u)).astype(np.float32), u)[..., None]
    dark = darken(cv2.cvtColor(((A * k + F * (1 - k)).clip(0, 1) ** (1 / 2.2)).astype(np.float32), cv2.COLOR_RGB2LAB)[..., 0], u, fill_light)
    alpha = alpha[..., None]
    mix = dark * alpha + rest * (1 - alpha)                     # mixed in linear light, as a lens does
    mix = np.minimum(mix, np.where(alpha > 0.995, 9, A * slack + 0.002))         # cream turned black only ever gets darker
    out = a.copy()
    out[s] = np.where((alpha > 0) | (np.abs(rest - A).max(2, keepdims=True) > 1e-4), mix.clip(0, 1) ** (1 / 2.2), a[s])
    return out.astype(np.float32)


def photo_mask(a, name, toy, k):
    """The body in a photo: the housing's outline without coloured parts, the dial and the coffee."""
    lab = cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), 1.2).astype(np.float32), cv2.COLOR_RGB2LAB)
    house = fill(np.zeros(a.shape[:2], np.uint8), [BODY[name]], k, 1)
    house = cv2.dilate(house, np.ones((13, 13), np.uint8)) * cv2.dilate((toy > 0.15).astype(np.uint8), np.ones((5, 5), np.uint8))
    part = other_part(lab)
    if name in PANEL:
        panel = fill(np.zeros(a.shape[:2], np.uint8), [PANEL[name]], k, 1)
        part = np.maximum(part, ramp(np.hypot(lab[..., 1], lab[..., 2]), 31, 38) * ramp(np.arctan2(lab[..., 2], lab[..., 1]), 1.12, 1.02) * panel)
    m = (1 - part) * house
    knob = fill(np.zeros(m.shape, np.uint8), [KNOB[name]], k, 1)
    x, y, w, h = cv2.boundingRect(np.int32(np.float32(KNOB[name]) * k))
    zone = np.zeros(m.shape, np.uint8); zone[max(y - h // 3, 0):y + h + h // 3, max(x - int(1.2 * w), 0):x + int(2.4 * w)] = 1
    lit = np.median(lab[..., 0][(zone > 0) & (house > 0) & (lab[..., 0] > 30)])        # the plate is far darker than the cream round it
    plate = ((lab[..., 0] < 0.45 * lit) & (np.hypot(lab[..., 1], lab[..., 2]) < 16)).astype(np.uint8) * zone * (toy > 0.5)
    plate = cv2.morphologyEx(np.maximum(plate, knob), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(plate)
    plate = (lb == np.bincount(lb[knob > 0]).argmax()).astype(np.uint8)
    cs, _ = cv2.findContours(plate, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(plate, cs, -1, 1, -1)                                             # with the 9, the dot and the marks
    A, B = lab[..., 1], lab[..., 2]
    C, hue = np.hypot(A, B), np.arctan2(B, A)
    close = fill(np.zeros(m.shape, np.uint8), NEAR.get(name, []), k, 1) > 0
    m[close & (((C > 20) & (hue < 0.75) & (hue > -1)) | (C > 34) | ((C > 7) & ((hue > 1.75) | (hue < -2.4))) | (lab[..., 0] < 28))] = 0
    m[fill(np.zeros(m.shape, np.uint8), KEEP.get(name, []), k, 1) > 0] = 0
    m = np.maximum(m, fill(np.zeros(m.shape, np.uint8), FORCE.get(name, []), k, 1) * house)
    m[plate > 0] = 0
    return tidy(m, 260)


def blacken(a, name, toy, k, fill_light=1.0):
    """A finished photo with the body in black. toy: cut-out of the whole toy."""
    return paint(a, photo_mask(a, name, toy, k), 0.7, fill_light)          # photos fade over two or three pixels


# ---------------------------------------------------------------- the clips
# The traced outlines are in double_shot_black.json, on 540x960 frames of the finished (steadied, graded) shots:
# rigid: body and dial in one frame of the dial, the lever, the tray and the fan shot; the toy is tracked from there through the five
# moves. The third number of a point says how far it lies across the toy, from the fan side (0) to the far side (1): when
# the hand turns the toy a little, the far side moves against the fan side. outline and knob: key frames for the pull-back (0) and the turn (6), where the toy changes shape. tips: the two
# fingers in the dial shot.

RIGID = {1: "dial", 2: "moves", 3: "moves", 4: "tray", 5: "fan"}
Z = 2                          # finished frames are twice the size of the traced ones


def traced():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "double_shot_black.json")) as fh:
        return json.load(fh)


def between(keys, k):
    """Key-framed numbers at frame k, along a smooth curve."""
    f = sorted(keys, key=int)
    return PchipInterpolator([int(v) for v in f], np.array([keys[v] for v in f], float), axis=0)(k)


def bgr_lab(f, blur=1.2):
    return cv2.cvtColor(cv2.GaussianBlur(f, (0, 0), blur).astype(np.float32) / 255, cv2.COLOR_BGR2LAB)


def hold(ref, frames, maps, panel):
    """Tracked maps made steady. A finger over the toy can pull the point tracking off by a few pixels for a frame or two. So
    turn and size, which change slowly, are smoothed over time, and the position is measured on the lower end of the fan
    side, which no hand ever covers."""
    def gray(f):
        return blur(cv2.cvtColor(cv2.resize(f, None, fx=1 / Z, fy=1 / Z, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32), 1.0)
    R, M = gray(ref), np.array(maps, float)
    x, y = (int(max(q[c] for q in panel)) for c in (0, 1))
    area = np.zeros(R.shape, np.uint8)
    area[y - 150:y + 60, max(x - 170, 0):x + 14] = 255
    c = np.array([x - 78.0, y - 45.0])
    at = M[:, :, :2] @ c + M[:, :, 2]
    L = gaussian_filter1d(median_filter(M[:, :, :2], (9, 1, 1), mode="nearest"), 1.5, axis=0, mode="nearest")
    out = []
    for f, turn, p in zip(frames, L, at):
        A = np.column_stack([turn, p - turn @ c])
        size = (R.shape[1], R.shape[0])
        try:
            _, W = cv2.findTransformECC(cv2.warpAffine(R, A, size), gray(f), np.float32([[1, 0, 0], [0, 1, 0]]), cv2.MOTION_TRANSLATION,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5), cv2.warpAffine(area, A, size, flags=cv2.INTER_NEAREST), 3)
            if np.abs(W[:, 2]).max() < 8:
                A[:, 2] += W[:, 2]
        except cv2.error:                                       # no match: the tracked position stays
            pass
        out.append(A)
    return out


def follow(ref, frames, r, spinning, cup):
    """Where the toy of the reference picture is in every frame: an affine map for the fan side, from points that agree with
    each other (hands and moving parts drop out), and how far the far side has moved against it, from the dial plate, the
    green collar and, when they stand still in this shot (cup), the holder and the cup."""
    def gray(f):
        g = cv2.cvtColor(cv2.resize(f, None, fx=1 / Z, fy=1 / Z, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        return cv2.createCLAHE(2.5, (8, 8)).apply(g)
    R, G = gray(ref), [gray(f) for f in frames]
    b = np.float32(r["body"])
    x0, x1 = b[:, 0].max() - 165, b[:, 0].max() + 6
    m = np.zeros_like(R)
    cv2.rectangle(m, (int(x0), int(b[:, 1].min()) - 4), (int(x1), int(b[:, 1].max()) + 110), 255, -1)
    m[: int(b[:, 1].min() + 150), : int(r["front"][0]) + 6] = 0
    if spinning:                                                # the fan turns in this shot
        cv2.circle(m, (int(x1 - 75), int(b[:, 1].min() + 230)), 60, 0, -1)
    plate = np.zeros_like(R)
    cv2.fillPoly(plate, [np.int32([q[:2] for q in r["dial"]])], 255)
    cv2.fillPoly(plate, [np.int32([q[:2] for q in r["knob"]])], 0)       # not the knob
    sift = cv2.SIFT_create(3000)
    p, dp = sift.detectAndCompute(R, m)
    mid = len(G) // 2
    q, dq = sift.detectAndCompute(G[mid], None)
    good = [a for a, c in cv2.BFMatcher().knnMatch(dp, dq, k=2) if a.distance < 0.75 * c.distance]
    M, _ = cv2.estimateAffinePartial2D(np.float32([p[g.queryIdx].pt for g in good]), np.float32([q[g.trainIdx].pt for g in good]), ransacReprojThreshold=2)
    pts = cv2.goodFeaturesToTrack(R, 700, 0.003, 5, mask=m)
    dots = cv2.goodFeaturesToTrack(R, 120, 0.01, 4, mask=plate)
    across = np.clip((r["front"][0] - dots[:, 0, 0]) / r["front"][1], 0.05, 1)
    for name in ("collar", "cup") if cup else ("collar",):      # these stand in the middle of the toy
        middle = np.zeros_like(R)
        if r[name]:
            cv2.fillPoly(middle, [np.int32(r[name])], 255)
            more = cv2.goodFeaturesToTrack(R, 120, 0.01, 4, mask=middle)
            dots, across = np.vstack([dots, more]), np.append(across, np.full(len(more), 0.5))
    size = (R.shape[1], R.shape[0])

    def flow(W, g, at):
        u, s1, _ = cv2.calcOpticalFlowPyrLK(W, g, at, at.copy(), winSize=(23, 23), maxLevel=2, flags=cv2.OPTFLOW_USE_INITIAL_FLOW)
        v, s2, _ = cv2.calcOpticalFlowPyrLK(g, W, u, u.copy(), winSize=(23, 23), maxLevel=2)
        return u, (s1[:, 0] == 1) & (s2[:, 0] == 1) & (np.abs(v - at).max(2)[:, 0] < 0.4)

    def fit(k, guess):
        at = cv2.transform(pts, guess).astype(np.float32)
        u, ok = flow(cv2.warpAffine(R, guess, size), G[k], at)                          # compare like with like: the reference moved into place
        A, inl = cv2.estimateAffine2D(pts[ok], u[ok], ransacReprojThreshold=0.7, maxIters=4000, confidence=0.999)
        return A, int(inl.sum())

    def far(k, A, was):
        """Movement of the far side against the fan side, or None when the hand hides the plate."""
        for _ in range(2):
            B = A.copy(); B[:, 2] += 0.5 * was
            at = cv2.transform(dots, B).astype(np.float32)
            u, ok = flow(cv2.warpAffine(R, B, size), G[k], at)
            if ok.sum() < 6:
                return None
            v = (u - cv2.transform(dots, A))[ok][:, 0] / across[ok][:, None]
            c = np.median(v, 0)
            near = np.hypot(*(v - c).T) * across[ok] < 1.0
            if near.sum() < 10 or np.abs(c).max() > 26:
                return None
            w = across[ok][near] ** 2
            was = (v[near] * w[:, None]).sum(0) / w.sum()
        return was
    A, n = fit(mid, M)
    out, turn, seen = [None] * len(G), [None] * len(G), []
    out[mid], n2 = fit(mid, A); seen.append(n2)
    for step in (1, -1):
        k = mid + step
        while 0 <= k < len(G):
            A, _ = fit(k, out[k - step])
            out[k], n2 = fit(k, A); seen.append(n2)
            k += step
    out = hold(ref, frames, out, r["panel"])
    turn[mid] = far(mid, out[mid], np.zeros(2))
    for step in (1, -1):
        k, last = mid + step, turn[mid] if turn[mid] is not None else np.zeros(2)
        while 0 <= k < len(G):
            turn[k] = far(k, out[k], last)
            last = turn[k] if turn[k] is not None else last
            k += step
    known = [k for k, t in enumerate(turn) if t is not None]
    if known:
        t = np.array([np.interp(np.arange(len(G)), known, median_filter([turn[k][a] for k in known], 7, mode="nearest")) for a in (0, 1)]).T
    else:
        t = np.zeros((len(G), 2))
    return out, gaussian_filter1d(t, 1.2, axis=0, mode="nearest"), f"{min(seen)}+ points, turn seen in {len(known)} of {len(G)} frames, turn up to {np.abs(t).max():.1f}"


def edge_width(f, line, nor, span):
    """How softly the filmed edge fades across an outline (standard deviation, frame pixels), and how sure that is."""
    x0, y0 = np.maximum(line.min(0) - span - 4, 0).astype(int)
    x1, y1 = np.minimum(line.max(0) + span + 4, (f.shape[1], f.shape[0])).astype(int)
    if x1 - x0 < 8 or y1 - y0 < 8:
        return np.full(len(line), 1.4), np.zeros(len(line))
    lab, far = bgr_lab(f[y0:y1, x0:x1], 0.6), np.arange(-span, span + 1)
    at = [np.float32(line[:, c, None] + nor[:, c, None] * far - (x0, y0)[c]) for c in (0, 1)]
    v = cv2.remap(lab, at[0], at[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ins, outs = (gaussian_filter1d(c, 4, axis=0, mode="wrap")[:, None] for c in (v[:, :4].mean(1), v[:, -4:].mean(1)))
    d = ins - outs
    c2 = (d ** 2).sum(2)
    t = np.clip(((v - outs) * d).sum(2) / (c2 + 1e-3), 0, 1)
    c2 = c2[:, 0]
    seen = (line[:, 0] > 3) & (line[:, 0] < f.shape[1] - 3) & (line[:, 1] > 3) & (line[:, 1] < f.shape[0] - 3)
    t = gaussian_filter1d(t, 0.8, axis=1)                       # from the steepest place: shading beside the edge doesn't count
    slope = np.maximum(-np.diff(t[:, 3:-3], axis=1).min(1), 0.02)
    return np.sqrt(np.maximum((0.399 / slope) ** 2 - 1.0, 0.25)), c2 ** 2 / (c2 ** 2 + 32.0 ** 4) * seen


def settle(frames, polys, reach, ks, tight=None, calm=None, span=14):
    """Outlines pulled onto the filmed edges. polys: the traced or tracked outline for every frame, with the same points;
    reach: how far (frame pixels) the edge may be; tight: {side: (inwards, outwards)} for sides with skin behind them. Along the outline the shift may only change slowly, so it can't jump into
    a neighbour of similar colour, and it is smoothed over time, so the edge doesn't wobble. Returns {frame: outline}.
    calm: for a tracked, rigid outline: how slowly (in frames) it may drift from the track; 0 for a hand. Then the softness of
    the edge is measured as well, one value per point for the whole shot (for a hand: per frame), so it can't pulse.
    Returns {frame: outline} and {frame: softness}. span: how far (frame pixels) to look for the soft edge."""
    P = np.array(polys, float) * Z
    n = np.maximum(np.ceil(np.linalg.norm(np.roll(P, -1, 1) - P, axis=2).max(0) / 3).astype(int), 2)
    off, need = np.arange(-reach, reach + 1), sorted({q for k in ks for q in range(max(k - 2, 0), min(k + 3, len(frames)))}) if not calm else range(len(frames))
    side = np.repeat(np.arange(len(n)), n)
    free = np.array([(tight or {}).get(i, (reach, reach)) for i in side])
    pts, nor, shift = {}, {}, {}
    for k in need:
        p = np.concatenate([P[k, i] + (P[k, (i + 1) % len(n)] - P[k, i]) * (np.arange(m) / m)[:, None] for i, m in enumerate(n)])
        t = sum(np.roll(p, -a, 0) - np.roll(p, a, 0) for a in (1, 2, 3, 4))
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-6
        area = (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()
        q = np.column_stack([t[:, 1], -t[:, 0]]) * np.sign(area)                       # outwards
        lab = bgr_lab(frames[k], 1.0)
        far = np.arange(-reach - 3, reach + 4)
        at = [np.float32(p[:, c, None] + q[:, c, None] * far) for c in (0, 1)]
        v = cv2.remap(lab, at[0], at[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        edge = np.linalg.norm(v[:, 5:-1] - v[:, 1:-5], axis=2)                         # colour step across each place
        ins, outs = (gaussian_filter1d(c, 4, axis=0, mode="wrap")[:, None] for c in (v[:, :5].mean(1), v[:, -5:].mean(1)))
        a, b = np.linalg.norm(v - ins, axis=2), np.linalg.norm(v - outs, axis=2)
        like = np.cumsum(b / (a + b + 4) - 0.5, axis=1)                                 # body colour on one side, surroundings on the other
        both = (2 * like - like[:, -1:])[:, 3:-3] / (reach + 3)
        both *= (lambda d: d / (d + 12))(np.linalg.norm(ins - outs, axis=2))
        cost = -0.6 * np.minimum(edge, 45) / 45 - 1.4 * both + 0.35 * (off / reach) ** 2
        cost = cost + 0.5 * np.maximum(np.maximum(-off - free[:, :1], off - free[:, 1:]), 0)
        cost = np.concatenate([cost, cost, cost])                                       # three times round; the middle one counts
        best, back = cost[0].copy(), np.zeros(cost.shape, np.int8)
        for a in range(1, len(cost)):
            c = np.stack([np.r_[9, best[:-1]] + 0.22, best, np.r_[best[1:], 9] + 0.22])
            back[a] = c.argmin(0) - 1
            best = c.min(0) + cost[a]
        x, line = int(best.argmin()), np.zeros(len(cost), int)
        for a in range(len(cost) - 1, -1, -1):
            line[a] = x
            x += back[a, x]
        pts[k], nor[k], shift[k] = p, q, off[line[len(p):2 * len(p)]].astype(float)
    if calm is not None:
        o = np.array([shift[k] for k in need])
        if calm:                                                # stray readings out, then only slow drift
            o = gaussian_filter1d(median_filter(o, (7, 1), mode="nearest"), calm, axis=0, mode="nearest")
        o = gaussian_filter1d(o, 3, axis=1, mode="wrap")
        line = {k: pts[k] + nor[k] * v[:, None] for k, v in zip(need, o)}
        got = {k: edge_width(frames[k], line[k], nor[k], span) for k in need}
        sums = {k: np.array([v[0] * v[1], v[1]]) for k, v in got.items()}
        if calm:
            whole = sum(sums.values())
            sums = {k: whole / len(sums) for k in sums}
        soft = {k: gaussian_filter1d(v, 8, axis=1, mode="wrap") for k, v in sums.items()}
        return ({k: line[k] / Z for k in ks}, {k: np.clip((soft[k][0] + 0.03 * 1.4) / (soft[k][1] + 0.03), 0.9, 4.5 if calm else 9) for k in ks})
    out = {}
    for k in ks:
        near = [q for q in range(k - 2, k + 3) if q in shift]
        o = np.average([shift[q] for q in near], axis=0, weights=[np.exp(-(q - k) ** 2 / 2.4) for q in near])
        o = gaussian_filter1d(o, 3, mode="wrap")
        out[k] = (pts[k] + nor[k] * o[:, None]) / Z
    return out


def dial_zone(lab, knob):
    """The dial in the 4K shots: the dark plate next to the knob, with everything it encloses, and the knob."""
    pts = np.vstack([cv2.ellipse2Poly((int(8 * Z * x), int(8 * Z * y)), (int(8 * Z * a), int(8 * Z * b)), 0, 0, 360, 12) for x, y, a, b in knob]).astype(np.float32) / 8
    hull = cv2.convexHull(pts)[:, 0]
    k = fill(np.zeros(lab.shape[:2], np.uint8), [hull], 1, 1)
    x, y, a, b = knob[1] * Z
    zone = np.zeros_like(k)
    cv2.rectangle(zone, (int(x - 3.6 * b), int(y - 1.6 * b)), (int(x + 3.6 * b), int(y + 1.6 * b)), 1, -1)
    C = np.hypot(lab[..., 1], lab[..., 2])
    plate = ((lab[..., 0] < 46) & (C < 14)).astype(np.uint8) * zone                    # also where its rim catches the light
    size = max(int(0.16 * b) | 1, 5)
    plate = cv2.morphologyEx(np.maximum(plate, k), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size)))
    n, lb = cv2.connectedComponents(plate)
    if k.any():
        plate = (lb == np.bincount(lb[k > 0]).argmax()).astype(np.uint8)
    cv2.drawContours(plate, cv2.findContours(plate, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, 1, -1)
    return np.maximum(plate, k)


def clip_part(lab, panel=None, front=None, glow=61):
    """Coloured parts in the clips (0..1); the traced outlines already leave out the rails and the cup. panel: the fan side,
    where no red light falls; front: the face behind the lever, which glows red."""
    L, A, B = cv2.split(lab)
    C, hue = np.hypot(A, B), np.arctan2(B, A)
    green = ramp(C - 9 * ramp(L, 45, 62), 11, 15) * np.where((hue > 1.80) | (hue < -2.4), 1, 0)
    lo = np.full_like(C, 46)
    if front is not None:
        lo[front > 0] = np.where(hue[front > 0] > 0.5, glow, 46)
        lo[panel > 0] = 33
    return np.maximum(ramp(C, lo, lo + 6), green).astype(np.float32)


def lever_and_screws(lab, house):
    """In the turn: the area around the lever, whose red shines on the body, and the orange screws with their highlights."""
    L, A, B = cv2.split(lab)
    C, hue = np.hypot(A, B), np.arctan2(B, A)
    cap = ((C > 58) & (hue > -0.1) & (hue < 0.62) & (L < 68)).astype(np.uint8)
    cap[:620] = 0; cap[920:] = 0
    cap = cv2.morphologyEx(cap, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(cap)
    near = np.zeros(L.shape, np.uint8)
    if n > 1:
        near = (cv2.distanceTransform(1 - (lb == 1 + np.argmax(st[1:, 4])).astype(np.uint8), cv2.DIST_L2, 5) < 100).astype(np.uint8)
    warm = ((L > 50) & (C > 20) & (hue > 0.3) & (hue < 1.12) & (near == 0) & (house > 0)).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(warm)
    core = np.bincount(lb[(C > 45) & (warm > 0)], minlength=n)
    keep = (core > 40) & (st[:, 4] < 9000); keep[0] = False
    return near, cv2.morphologyEx(keep[lb].astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))


def knob_at(frames, keys, k):
    """The knob's ellipses at frame k: between the key frames, then shifted to where the knob really is."""
    e = np.array(between(keys, k))
    key = min(keys, key=lambda q: abs(int(q) - k))
    r0 = np.array(keys[key], float)
    if int(key) == k:
        return e
    g = lambda j: cv2.cvtColor(cv2.resize(frames[j], None, fx=1 / Z, fy=1 / Z, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    a, b, s = g(int(key)), g(k), e[0, 3] / r0[0, 3]
    x0, y0 = np.maximum((r0[:, :2] - r0[:, 2:]).min(0) - 3, 0).astype(int)
    x1, y1 = np.minimum((r0[:, :2] + r0[:, 2:]).max(0) + 3, (a.shape[1], a.shape[0])).astype(int)
    if x1 - x0 < 14 or y1 - y0 < 14:
        return e
    t = cv2.resize(a[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    want = e[:, :2].mean(0) + (np.array([x0, y0]) - r0[:, :2].mean(0)) * s
    u, v = np.maximum(want - 8, 0).astype(int)
    area = b[v:v + t.shape[0] + 16, u:u + t.shape[1] + 16]
    if area.shape[0] < t.shape[0] or area.shape[1] < t.shape[1]:
        return e
    _, score, _, at = cv2.minMaxLoc(cv2.matchTemplate(area, t, cv2.TM_CCOEFF_NORMED))
    if score > 0.85:
        e[:, :2] += np.array([u + at[0], v + at[1]]) - want
    return e


def coffee(lab, limit):
    """The coffee between the orange holder and the yellow cup, which looks like shaded body. limit: only left of this x."""
    L, A, B = cv2.split(lab)
    C, hue = np.hypot(A, B), np.arctan2(B, A)
    o = (C > 68) & (hue > 0.66) & (hue < 1.02); y = (C > 42) & (hue > 1.12) & (hue < 1.7)
    o[:, limit:] = y[:, limit:] = False
    o = cv2.morphologyEx(o.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    m = np.zeros(L.shape, np.uint8)
    box = np.zeros_like(o); box[1040:1275, max(limit - 370, 0):limit] = 1       # not the lever's arm and not the table
    o = cv2.morphologyEx(o * box, cv2.MORPH_CLOSE, np.ones((5, 61), np.uint8))         # across its highlight
    n, lb, st, _ = cv2.connectedComponentsWithStats(o)
    if n < 2:
        return m
    o = (lb == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    cols = np.where(o.sum(0) > 20)[0]
    if len(cols):
        for x in range(cols.min(), cols.max() - 24):
            a = np.where(o[:, x])[0]
            c = np.where(y[a.max():, x])[0] if len(a) else []
            if len(c) and c[0] < 110:
                m[a.max() - 2:a.max() + c[0] + 3, x] = 1
    return m


def fade(D, width):
    return np.clip((0.5 * (1 + np.tanh(0.8 * D / width)) - 0.02) / 0.96, 0, 1).astype(np.float32)


def distance(b):
    """Signed distance to the outline of a mask that is twice the size of the result, in pixels of the result."""
    D = blur(cv2.distanceTransform(b, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - b, cv2.DIST_L2, 5), 1.4) / 2
    return cv2.resize(D, (b.shape[1] // 2, b.shape[0] // 2), interpolation=cv2.INTER_AREA)


def feather(shape, line, width):
    """Soft mask (0..1) of an outline in pixels. width: softness of the edge, one number or one per point."""
    out, g = np.zeros(shape, np.float32), 40
    x0, y0 = np.clip(np.floor(line.min(0)).astype(int) - g, 0, (shape[1], shape[0]))
    x1, y1 = np.clip(np.ceil(line.max(0)).astype(int) + g, 0, (shape[1], shape[0]))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return out
    b, p = np.zeros((2 * (y1 - y0), 2 * (x1 - x0)), np.uint8), line - (x0, y0)
    cv2.fillPoly(b, [np.int32(np.round(((p + 0.5) * 2 - 0.5) * 16))], 255, cv2.LINE_AA, 4)
    if np.ndim(width):
        n, v = np.zeros(((y1 - y0) // 4 + 2, (x1 - x0) // 4 + 2), np.float32), None
        q = np.round(p / 4).astype(int)
        ok = (q[:, 0] >= 0) & (q[:, 1] >= 0) & (q[:, 0] < n.shape[1]) & (q[:, 1] < n.shape[0])
        v = n.copy()
        np.add.at(n, (q[ok, 1], q[ok, 0]), 1); np.add.at(v, (q[ok, 1], q[ok, 0]), width[ok])
        n, v = (sum(blur(c, z) for z in (4, 12)) for c in (n, v))
        width = cv2.resize((v + 1e-5 * np.median(width)) / (n + 1e-5), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    out[y0:y1, x0:x1] = fade(distance((b > 127).astype(np.uint8)), width)
    return out


def soften(m, width):
    """The same for a mask of pixels."""
    return fade(distance((cv2.resize(blur(m.astype(np.float32), 1.1), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) > 0.5).astype(np.uint8)), width)


def paint_soft(f, box, mask):
    """Repaint a BGR frame of the five moves. box: x, y of the masks; mask: how much of each pixel is body, and the zones
    of the fan (1 to 127) and of the dial (from 128). Everything here changes gradually with the pixel's colour: a yes or no
    would blink from frame to frame."""
    (x, y), (h, w) = box, mask.shape[:2]
    s = (slice(y, y + h), slice(x, x + w))
    a, alpha = f[s][..., ::-1].astype(np.float32) / 255, mask[..., 0].astype(np.float32) / 255
    fan = np.where(mask[..., 1] < 128, mask[..., 1] / 127.0, 0).astype(np.float32)
    dial = np.where(mask[..., 1] >= 128, (mask[..., 1] - 128.0) / 127, 0).astype(np.float32)
    lab = cv2.cvtColor(blur(a, 0.8), cv2.COLOR_RGB2LAB)
    C = np.hypot(lab[..., 1], lab[..., 2])
    k = 0.8 * dial * ramp(lab[..., 0], 40, 30) * ramp(C, 24, 16)                       # the plate loses its brown cast
    own = cv2.cvtColor(a, cv2.COLOR_RGB2LAB)
    for c in (1, 2):
        own[..., c] += (TINT[c - 1] - own[..., c]) * k
    a = np.where(k[..., None] > 0, cv2.cvtColor(own.astype(np.float32), cv2.COLOR_LAB2RGB), a).astype(np.float32)
    out = paint(a, (alpha > 0.5).astype(np.uint8), 1.0, 1.0, 1.0, blur(cv2.erode(dial, disc(2)), 1.0), alpha)
    k = (fan * ramp(lab[..., 1], -13, -3) * ramp(lab[..., 0], 48, 36))[..., None]      # between the spokes one looks into the body
    out = ((out.clip(0, 1) ** 2.2 * (1 - k) + darken(own[..., 0]) * k).clip(0, 1) ** (1 / 2.2)).astype(np.float32)
    whole = f.copy()
    whole[s] = np.where((alpha[..., None] > 0) | (np.abs(out - f[s][..., ::-1] / 255.0).max(2, keepdims=True) > 0.002), out[..., ::-1] * 255 + 0.5, f[s]).clip(0, 255).astype(np.uint8)
    return whole


def paint_clip(f, mask, slack=1.0):
    """paint() on the part of a BGR frame that holds the body (1); the dark dial plate (2) only loses its brown cast."""
    body = (mask == 1).astype(np.uint8)
    if body.sum() < 50:
        return f
    x, y, w, h = cv2.boundingRect((mask > 0).astype(np.uint8))
    s = (slice(max(y - 44, 0), y + h + 44), slice(max(x - 44, 0), x + w + 44))
    a = f[s][..., ::-1].astype(np.float32) / 255
    keep = None
    if (mask == 2).any():
        plate = cv2.morphologyEx((mask[s] == 2).astype(np.uint8), cv2.MORPH_CLOSE, disc(12))
        cs, _ = cv2.findContours(plate, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(plate, cs, -1, 1, -1)
        keep = blur(cv2.erode(plate, disc(2)).astype(np.float32), 1.0)
        k = cv2.GaussianBlur((mask[s] == 2).astype(np.float32), (0, 0), 1.2) * 0.8
        lab = cv2.cvtColor(a, cv2.COLOR_RGB2LAB)
        k = k * ramp(lab[..., 0], 40, 30)
        for c in (1, 2):
            lab[..., c] += (TINT[c - 1] - lab[..., c]) * k
        a = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    else:                                                       # 4K shots: the dial is the hole in the body that is mostly dark plate
        lab = bgr_lab(f[s])
        dark = (lab[..., 0] < 36) & (np.hypot(lab[..., 1], lab[..., 2]) < 15)
        n, lb, st, _ = cv2.connectedComponentsWithStats((mask[s] == 0).astype(np.uint8), connectivity=4)
        share = np.bincount(lb[dark], minlength=n) / np.maximum(st[:, 4], 1)
        dial = (share > 0.3) & (st[:, 4] > 4000) & (st[:, 4] < 90000)
        dial[0] = False
        keep = blur(cv2.erode(dial[lb].astype(np.uint8), disc(3)).astype(np.float32), 1.0) if dial.any() else None
    out = f.copy()
    out[s] = (paint(a, body[s], 1.0, 1.0, slack, keep) * 255 + 0.5).clip(0, 255).astype(np.uint8)[..., ::-1]
    return out


def clip_masks(shot, frames, ref=None, only=None):
    """Body masks for the finished frames of a shot. ref: reference picture for the five moves; only: just these frames."""
    data, out = traced(), []
    if shot in RIGID:
        r = data["rigid"][RIGID[shot]]
        maps, turns, info = follow(ref, frames, r, shot == 5, shot in (1, 2, 5))
        rl = bgr_lab(ref, 2.0)
        if "hide" in r:                                         # a finger in the reference picture
            rl[fill(np.zeros(ref.shape[:2], np.uint8), [r["hide"]], Z, 1) > 0] = (52, 8, 24)
        ks, N = list(only or range(len(frames))), len(frames)
        move = lambda q, k: cv2.transform(np.float32([p[:2] for p in q])[None], maps[k])[0] + np.float32([p[2] * turns[k] for p in q])
        place = lambda n, k: move(r[n], k)
        # parts that sit still on the toy are found once, in the reference picture, and move with it
        rl = bgr_lab(ref)
        whole, none = (lambda n: fill(np.zeros(ref.shape[:2], np.uint8), [[p[:2] for p in r[n]]], Z, 1)), np.zeros(ref.shape[:2], np.uint8)
        panel, dial, knob = whole("panel"), whole("dial"), whole("knob")
        lines = lambda m, small: [c[:, 0] / Z for c in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(c) > small]
        red = tidy((clip_part(rl, np.ones_like(none), none) > 0.5) & (rl[..., 1] > 15) & (panel > 0), 300)
        screws = [[(x, y, 0) for x, y in c] for c in lines(red, 500)]
        green = cv2.morphologyEx(((rl[..., 1] < -9) & (panel > 0)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        fan = [(x, y, 0) for x, y in cv2.convexHull(np.float32(np.vstack([c for c in lines(green, 300)])))[:, 0]]
        border = (cv2.erode(dial, np.ones((11, 11), np.uint8)) == 0) & (rl[..., 0] > 27) & (np.hypot(rl[..., 1], rl[..., 2]) > 11) & (cv2.dilate(knob, np.ones((9, 9), np.uint8)) == 0)
        plate = max(lines(tidy((dial > 0) & ~border, 900), 900), key=len)             # at its rim only what is really dark
        plate = [(x, y, float(np.clip((r["front"][0] - x) / r["front"][1], 0, 1))) for x, y in plate]

        house, width = settle(frames, [place("body", k) for k in range(N)], 14, ks, calm=3)
        hands = []
        for n, tip in enumerate(data["tips"].get(str(shot), [])):
            hands.append(settle(frames, [between(tip, k) for k in range(N)], 4 if (shot, n) == (5, 1) else 10, ks, calm=4 if (shot, n) == (5, 1) else 0, span=18))
        every = np.vstack([house[k] for k in ks]) * Z
        x0, y0 = np.maximum(every.min(0).astype(int) - 60, 0)
        x1, y1 = np.minimum(every.max(0).astype(int) + 60, (frames[0].shape[1], frames[0].shape[0]))
        at, shape = (int(x0), int(y0)), (int(y1 - y0), int(x1 - x0))
        px = lambda q: np.asarray(q, float) * Z - at

        def colour(k):
            """Lever, collar and coffee, by colour."""
            f = frames[k]
            lab, zero = bgr_lab(f), np.zeros(f.shape[:2], np.uint8)
            area = lambda n: fill(zero.copy(), [place(n, k)], Z, 1)
            side, top, glow = area("panel"), area("body"), area("face")
            t = int(place("body", k)[:, 1].min() * Z)
            glow[:t + 110] = top[:t + 110] * (side[:t + 110] == 0)                      # light shines through the rim on top
            m = ((clip_part(lab, side, glow) > 0.5) & (side == 0)).astype(np.uint8)
            if shot == 4:
                m = np.maximum(m, coffee(lab, int(np.float32([q[0] for q in r["panel"]]).min() * Z) + 60))
            return tidy(m[at[1]:at[1] + shape[0], at[0]:at[0] + shape[1]], 260)
        seen = {}
        for k in ks:
            near = [min(max(q, 0), N - 1) for q in (k - 1, k, k + 1)]
            for q in near:
                if q not in seen:
                    seen[q] = colour(q)
            part = np.median(np.stack([seen[q] for q in near]), axis=0)                  # nothing appears for a single frame
            low = int(px(place("face", k))[:, 1].max())
            if shot != 2:                                       # the lever stands still on the toy: average it over seven frames
                sums = 0
                for q in range(max(k - 3, 0), min(k + 4, N)):
                    if q not in seen:
                        seen[q] = colour(q)
                    inv = cv2.invertAffineTransform(maps[q])
                    A = maps[k][:, :2] @ inv[:, :2]
                    b = Z * (maps[k][:, :2] @ inv[:, 2] + maps[k][:, 2] - A @ (0.5 * turns[q]) + 0.5 * turns[k])
                    b = b + A @ np.array(at, float) - at
                    w = np.exp(-(q - k) ** 2 / 6.0)
                    sums = sums + w * np.dstack([cv2.warpAffine(v, np.column_stack([A, b]), shape[::-1]) for v in (seen[q].astype(np.float32), np.ones(shape, np.float32))])
                part = np.where(np.arange(shape[0])[:, None] < low, sums[..., 0] / np.maximum(sums[..., 1], 1e-3), part)
            seen = {q: v for q, v in seen.items() if q >= k - 3}
            hand, about = np.zeros(shape, np.float32), np.zeros(shape, np.float32)
            for line, soft in hands:
                hand = np.maximum(hand, feather(shape, px(line[k]), soft[k]))
                about = np.maximum(about, feather(shape, px(line[k]), 2 * soft[k] + 1.5))
            face, gap = feather(shape, px(move(plate, k)), 1.2), feather(shape, px(move(fan, k)), 1.3)
            m = feather(shape, px(house[k]), width[k]) * (1 - soften(part, 1.2)) * (1 - face) * (1 - gap) * (1 - hand)
            for c in screws:
                m *= 1 - feather(shape, px(move(c, k)), 1.2)
            face, gap = face * (1 - hand), gap * (1 - np.maximum(hand, np.clip(1.6 * about, 0, 1)))
            out.append(np.dstack([m * 255 + 0.5, np.where(face > gap, 128 + 127 * face, 127 * gap) + 0.5]).clip(0, 255).astype(np.uint8))
        return (at, out), info
    o, kn = data["outline"][str(shot)], data["knob"][str(shot)]
    ks = list(only or range(len(frames)))
    house_at = settle(frames, [between(o, k) for k in range(len(frames))], 14, ks, {15: (1, 6), 7: (3, 3)} if shot == 0 else {11: (1, 6)})
    for k in ks:
        f = frames[k]
        lab = bgr_lab(f)
        part = clip_part(lab)
        house = fill(np.zeros(f.shape[:2], np.uint8), [house_at[k]], Z, 1)
        if shot == 6:
            near, screws = lever_and_screws(lab, house)
            part = np.maximum(clip_part(lab, np.zeros_like(near), near, 62), screws)
        m = house * (1 - part)
        m[dial_zone(lab, knob_at(frames, kn, k)) > 0] = 0
        m = tidy(m, 4000 if shot == 0 else 120)                 # in the pull-back, highlights on the green collar
        n, lb, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
        m[(st[:, 4] < 700)[lb] & (m == 1)] = 0                  # dots in the screws, which came and went
        out.append(m)
    return out, "key-framed"


def mask_code(shot):
    """Everything the masks of a shot depend on, so that they are only worked out again when it changes (not for the paint)."""
    data, n = traced(), str(shot)
    own = [data["rigid"][RIGID[shot]], data["tips"].get(n)] if shot in RIGID else [data["outline"][n], data["knob"][n]]
    used = (ramp, fill, tidy, between, bgr_lab, hold, follow, settle, dial_zone, clip_part, lever_and_screws, knob_at, coffee, blur, distance, fade, feather, soften, edge_width, clip_masks)
    return "".join(inspect.getsource(f) for f in used) + json.dumps(own)
