"""Black body for the Double Shot 5-in-1: turns the cream filament of the photographed toy into matte black.

Only the body changes. The dial knob, the 9, the dot and the marks stay cream, and every coloured part stays as it is.
The black is matched to a real part: the dial plate is black filament in the same light, and it reflects about 6 % as
much as the cream beside it. Shading, printed layer lines and edge highlights of the photographed body are kept.
Used by double_shot_carousel.py (photos) and double_shot_reel.py (clips). Coordinates as in double_shot_carousel.py.
"""
import json, os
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


def spread(a, m, sigma):
    """Colours of the area m carried on a little beyond its border."""
    m = m.astype(np.float32)
    out, w = np.zeros_like(a), np.zeros(m.shape, np.float32)
    for s in (sigma, 3 * sigma):
        n = cv2.GaussianBlur(m, (0, 0), s)
        k = (1 - w) * np.clip(n / 0.15, 0, 1)
        out += cv2.GaussianBlur(a * m[..., None], (0, 0), s) / (n[..., None] + 1e-5) * k[..., None]
        w += k
    return out + a * (1 - w)[..., None]


def paint(a, body, px=2.0, fill_light=1.0, sheen=1.0):
    """a: RGB float 0..1; body: mask 0/1. Repaint the body black. px: width of the soft edge in the photo's pixels."""
    e = max(3, int(round(px * 2)) | 1)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (e, e))
    core, other = cv2.erode(body, k), 1 - cv2.dilate(body, k)
    edge = (1 - core - other).astype(bool)
    lab = cv2.cvtColor(a.astype(np.float32), cv2.COLOR_RGB2LAB)
    L = lab[..., 0].copy()
    L[edge] = spread(lab, core, px)[..., 0][edge]                                      # the edge pixels are part background
    y = np.where(L > 8, ((L + 16) / 116) ** 3, L / 903.3) * ALBEDO * fill_light
    base = np.where(y > 0.008856, 116 * np.cbrt(y) - 16, 903.3 * y)
    n = cv2.GaussianBlur(core.astype(np.float32), (0, 0), 4 * px) + 1e-4
    fine = L - cv2.GaussianBlur(L * core, (0, 0), 4 * px) / n                          # layer lines, bevels
    base = base + sheen * np.clip(np.where(fine > 0, 1.1 * fine, 0.6 * fine), -5, 16) * core
    dark = cv2.merge([np.clip(base, 1.5, 70), np.full_like(L, TINT[0]), np.full_like(L, TINT[1])]).astype(np.float32)
    dark = cv2.cvtColor(dark, cv2.COLOR_LAB2RGB)
    rest = a.copy()
    rest[edge] = spread(a, other, px)[edge]                                            # no cream left in the edge of the neighbours
    s = cv2.GaussianBlur(body.astype(np.float32), (0, 0), 0.45 * px)[..., None]
    return (dark * s + rest * (1 - s)).clip(0, 1).astype(np.float32)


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
    return paint(a, photo_mask(a, name, toy, k), 2.0, fill_light)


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
    turn[mid] = far(mid, out[mid], np.zeros(2))
    for step in (1, -1):
        k, last = mid + step, turn[mid] if turn[mid] is not None else np.zeros(2)
        while 0 <= k < len(G):
            A, _ = fit(k, out[k - step])
            out[k], n2 = fit(k, A); seen.append(n2)
            turn[k] = far(k, out[k], last)
            last = turn[k] if turn[k] is not None else last
            k += step
    known = [k for k, t in enumerate(turn) if t is not None]
    if known:
        t = np.array([np.interp(np.arange(len(G)), known, median_filter([turn[k][a] for k in known], 7, mode="nearest")) for a in (0, 1)]).T
    else:
        t = np.zeros((len(G), 2))
    return out, gaussian_filter1d(t, 1.2, axis=0, mode="nearest"), f"{min(seen)}+ points, turn seen in {len(known)} of {len(G)} frames, turn up to {np.abs(t).max():.1f}"


def snap(f, poly, sure_not, reach=5):
    """Pull a key-framed outline onto the real edges, at most `reach` units away (graph cut on colours)."""
    g = cv2.resize(f, None, fx=1 / Z, fy=1 / Z, interpolation=cv2.INTER_AREA)
    m = fill(np.zeros(g.shape[:2], np.uint8), [poly], 1, 1)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * reach + 1, 2 * reach + 1))
    lab = np.where(cv2.erode(m, k) > 0, cv2.GC_FGD, np.where(cv2.dilate(m, k) == 0, cv2.GC_BGD, np.where(m > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD))).astype(np.uint8)
    lab[cv2.resize(sure_not, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_NEAREST) > 0] = cv2.GC_BGD
    x, y, w, h = cv2.boundingRect(cv2.dilate(m, k))
    x0, y0, x1, y1 = max(x - 40, 0), max(y - 30, 0), min(x + w + 40, g.shape[1]), min(y + h + 30, g.shape[0])
    part = lab[y0:y1, x0:x1].copy()
    cv2.grabCut(g[y0:y1, x0:x1].copy(), part, None, np.zeros((1, 65)), np.zeros((1, 65)), 2, cv2.GC_INIT_WITH_MASK)
    out = np.zeros(g.shape[:2], np.float32)
    out[y0:y1, x0:x1] = np.isin(part, (cv2.GC_FGD, cv2.GC_PR_FGD))
    out[cv2.erode(m, k) > 0] = 1                                                       # coloured parts are taken out later
    return (cv2.GaussianBlur(cv2.resize(out, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_CUBIC), (0, 0), 2.2) > 0.5).astype(np.uint8)


def dial_zone(lab, knob):
    """The dial in the 4K shots: the dark plate next to the knob, with everything it encloses, and the knob."""
    pts = np.vstack([cv2.ellipse2Poly((int(8 * Z * x), int(8 * Z * y)), (int(8 * Z * a), int(8 * Z * b)), 0, 0, 360, 12) for x, y, a, b in knob]).astype(np.float32) / 8
    hull = cv2.convexHull(pts)[:, 0]
    k = fill(np.zeros(lab.shape[:2], np.uint8), [hull], 1, 1)
    x, y, a, b = knob[1] * Z
    zone = np.zeros_like(k)
    cv2.rectangle(zone, (int(x - 3.6 * b), int(y - 1.6 * b)), (int(x + 3.6 * b), int(y + 1.6 * b)), 1, -1)
    C = np.hypot(lab[..., 1], lab[..., 2])
    plate = ((lab[..., 0] < 36) & (C < 15)).astype(np.uint8) * zone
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


def rim(lab, house, cream, reach):
    """Pixels of the body that the outline has missed: cream-looking ones next to it, up to `reach` pixels away."""
    k = np.ones((3, 3), np.uint8)
    grown = house.copy()
    for _ in range(reach):
        grown = np.maximum(grown, cv2.dilate(grown, k) * cream)
    # without crumbs: only what is still there after rounding off, so stray leaf pixels at a corner are dropped
    return np.maximum(house, cv2.morphologyEx(grown, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))))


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


def fingers(f, soft, redder, lighter, house, face):
    """The hand where it covers the body: started from pixels much redder than the body is there without a hand, and cut out
    along the real edges."""
    small = lambda v: cv2.resize(v.astype(np.float32), None, fx=1 / Z, fy=1 / Z, interpolation=cv2.INTER_AREA)
    L, A, B = (small(soft[..., c]) for c in range(3))
    C, hue, red, light, h = np.hypot(A, B), np.arctan2(B, A), small(redder), small(lighter), small(house) > 0.5
    skin = (A > 13) & (B < 27) & (C < 48) & (hue < 1.05) & (hue > 0.05)
    never = small(face) > 0.2                                   # glows red, and no finger comes there
    k = lambda n: np.ones((n, n), np.uint8)
    sure = cv2.erode(((red > 10) & skin & h).astype(np.uint8), k(3))
    if sure.sum() < 60:
        return np.zeros(house.shape, np.uint8)
    body = cv2.erode(((red < 3.5) & (np.abs(light) < 12) & h).astype(np.uint8), k(3))
    lab = np.where(h, np.where((red > 6) & skin | (light > 14) & (A > 3), cv2.GC_PR_FGD, cv2.GC_PR_BGD), np.where(skin, cv2.GC_PR_FGD, cv2.GC_BGD)).astype(np.uint8)
    lab[body > 0] = cv2.GC_BGD; lab[sure > 0] = cv2.GC_FGD; lab[never] = cv2.GC_BGD
    x, y, w, hh = cv2.boundingRect(cv2.dilate(h.astype(np.uint8), k(41)))
    g = cv2.resize(f, None, fx=1 / Z, fy=1 / Z, interpolation=cv2.INTER_AREA)
    cut = (slice(y, y + hh), slice(x, x + w))
    part = lab[cut].copy()
    cv2.grabCut(g[cut].copy(), part, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    m = np.zeros(h.shape, np.uint8)
    m[cut] = np.isin(part, (cv2.GC_FGD, cv2.GC_PR_FGD))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k(3))
    n, lb = cv2.connectedComponents(m)                          # only pieces that hold clear skin
    m = np.isin(lb, [v for v in np.unique(lb[sure > 0]) if v]).astype(np.uint8)
    m = tidy(m, 900) * (~never)                                 # small holes belong to the finger
    return (cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_CUBIC), (0, 0), 1.8) > 0.55).astype(np.uint8)


def paint_clip(f, mask):
    """paint() on the part of a BGR frame that holds the body (1); the dark dial plate (2) only loses its brown cast."""
    body = (mask == 1).astype(np.uint8)
    if body.sum() < 50:
        return f
    x, y, w, h = cv2.boundingRect((mask > 0).astype(np.uint8))
    s = (slice(max(y - 24, 0), y + h + 24), slice(max(x - 24, 0), x + w + 24))
    a = f[s][..., ::-1].astype(np.float32) / 255
    if (mask == 2).any():
        k = cv2.GaussianBlur((mask[s] == 2).astype(np.float32), (0, 0), 1.2) * 0.8
        lab = cv2.cvtColor(a, cv2.COLOR_RGB2LAB)
        k = k * ramp(lab[..., 0], 40, 30)
        for c in (1, 2):
            lab[..., c] += (TINT[c - 1] - lab[..., c]) * k
        a = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    out = f.copy()
    out[s] = (paint(a, body[s], 1.5) * 255 + 0.5).clip(0, 255).astype(np.uint8)[..., ::-1]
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
        for k in only or range(len(frames)):
            f, M, t = frames[k], maps[k], turns[k]
            lab, size, none = bgr_lab(f), (f.shape[1], f.shape[0]), np.zeros(f.shape[:2], np.uint8)
            area = lambda n: fill(none.copy(), [cv2.transform(np.float32([q[:2] for q in r[n]])[None], M)[0] + np.float32([q[2] * t for q in r[n]])], Z, 1)
            soft = cv2.GaussianBlur(lab, (0, 0), 1.6)
            redder, lighter = np.full(none.shape, 99, np.float32), np.full(none.shape, 99, np.float32)
            for w in (0, 0.5, 1):                               # compared with the toy without a hand, for near and far parts
                A = M.copy(); A[:, 2] = Z * (A[:, 2] + w * t)
                was = cv2.warpAffine(rl, A, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                redder = np.minimum(redder, soft[..., 1] - was[..., 1]); lighter = np.minimum(lighter, soft[..., 0] - was[..., 0])
            face, panel, top = area("face"), area("panel"), area("body")
            y0 = int(np.float32([cv2.transform(np.float32([q[:2]])[None], M)[0, 0, 1] for q in r["body"]]).min() * Z)
            glow = face.copy(); glow[:y0 + 110] = top[:y0 + 110] * (panel[:y0 + 110] == 0)        # light shines through the rim on top
            part = clip_part(lab, panel, glow)
            screws = cv2.warpAffine((clip_part(rl, np.ones(none.shape, np.uint8), none) * (rl[..., 1] > 20)).astype(np.float32),
                                    np.column_stack([M[:, :2], Z * M[:, 2]]), size) * panel
            hand = none
            if shot == 1:                                       # pale nails on a pale body: traced by hand
                for tip in data["tips"]["1"]:
                    hand = np.maximum(hand, snap(f, between(tip, k), none, 3))
            elif shot == 5:
                hand = fingers(f, soft, redder, lighter, top * (face == 0), np.maximum(face, area("clear")))
            house = snap(f, [np.float32(q[:2]) for q in (cv2.transform(np.float32([q[:2] for q in r["body"]])[None], M)[0] + np.float32([q[2] * t for q in r["body"]]))],
                         np.maximum(hand, (part > 0.5).astype(np.uint8)), 4)
            L, A, B = cv2.split(lab)
            cream = ((L > 48) & (A > -3) & (A < 14) & (B > 12) & (B < 46) & (np.arctan2(B, A) > 1.1) & (hand == 0)).astype(np.uint8)
            cream[y0 + 110:] = 0                                # the thin back-lit rim on top
            house = rim(lab, house, cream, 7)
            m = house.astype(np.float32) * (1 - part) * (1 - np.clip(screws * 1.5, 0, 1)) * (1 - hand)
            dial = area("dial")                                 # at its rim only what is really dark belongs to the plate
            border = (cv2.erode(dial, np.ones((11, 11), np.uint8)) == 0) & (lab[..., 0] > 27) & (np.hypot(lab[..., 1], lab[..., 2]) > 11) & (cv2.dilate(area("knob"), np.ones((9, 9), np.uint8)) == 0)
            m[(dial > 0) & ~border] = 0
            if shot == 4:
                m[coffee(lab, int(np.float32([q[0] for q in r["panel"]]).min() * Z) + 60) > 0] = 0
            m = tidy(m, 260)
            m[(cv2.erode(dial, np.ones((3, 3), np.uint8)) > 0) & (m == 0) & (lab[..., 0] < 38) & (np.hypot(lab[..., 1], lab[..., 2]) < 20)] = 2
            out.append(m)
        return out, info
    o, kn = data["outline"][str(shot)], data["knob"][str(shot)]
    for k in only or range(len(frames)):
        f = frames[k]
        lab = bgr_lab(f)
        part = clip_part(lab)
        outline = between(o, k)
        if shot == 6:
            near, screws = lever_and_screws(lab, fill(np.zeros(f.shape[:2], np.uint8), [outline], Z, 1))
            part = np.maximum(clip_part(lab, np.zeros_like(near), near, 62), screws)
        house = snap(f, outline, (part > 0.5).astype(np.uint8))
        if shot == 6:                                           # pale skin is a little redder than the cream, the bracket behind bluer
            L, A, B = cv2.split(lab)
            cream = ((L > 70) & (A > -4.5) & (A < 1.5) & (B > 1.5) & (np.hypot(A, B) < 24)).astype(np.uint8)
            house = rim(lab, house, cream, 12)
            house = rim(lab, house, ((L > 40) & (A < 22) & (B > 6) & (np.hypot(A, B) < 34)).astype(np.uint8), 4)      # its blurred edge
        m = house * (1 - part)
        m[dial_zone(lab, knob_at(frames, kn, k)) > 0] = 0
        out.append(tidy(m, 4000 if shot == 0 else 120))                                # in the pull-back, highlights on the green collar
    return out, "key-framed"
