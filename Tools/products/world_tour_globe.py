"""World Tour 5-in-1: line the two halves of the globe up like a real world map.

The upper and lower half of the globe turn against each other (one of the five fidgets), and the toy was photographed and
filmed with the lower half about a quarter of a continent out of place. realign() turns the lower half about the globe's
axis inside the picture itself: every pixel is moved along its line of latitude, so the printed layer lines, the relief
and the blur stay as photographed, and the light is corrected for the new position.

A pose is (cx, cy, R, ax, ay): centre and radius of the globe's outline in pixels, and the x and y (down) of the unit
vector along the axis, towards north. The toy was close to the phone, so the perspective counts: D is the distance.
"""
import os
import numpy as np, cv2

D = 6.4                        # camera distance in globe radii: makes India, the Horn of Africa and Malaysia lie as far apart as they do

MADAGASCAR = [(49.3, -12), (50.4, -15.8), (49.4, -18), (48.4, -21.5), (47.2, -25), (45.2, -25.6), (43.6, -23.5), (43.3, -21.8), (44.4, -20), (44.0, -17), (45.5, -15.9), (47.3, -15), (48.4, -13.4)]


def frame(pose):
    cx, cy, R, ax, ay, *s = pose
    n = np.array([ax, ay, (s[0] if s else 1) * np.sqrt(max(1 - ax * ax - ay * ay, 0))])      # s: -1 when the north end points away
    e0 = np.array([0, 0, 1.0]) - n[2] * n                                                     # longitude 0 faces the camera
    e0 /= np.linalg.norm(e0)
    e1 = np.cross(e0, n)                                                                       # east is right when north is up
    return n, e0, e1


def lonlat(pose, x, y):
    """Longitude and latitude (degrees) of picture points, and how far inside the outline they are (below 0: outside)."""
    n, e0, e1 = frame(pose)
    X, Y = (x - pose[0]) / pose[2], (y - pose[1]) / pose[2]
    f = np.sqrt(D * D - 1)                                       # ray from the camera (0, 0, D) through the point
    q = (X * X + Y * Y) / (f * f) + 1
    t = (D - np.sqrt(np.clip(D * D - q * (D * D - 1), 0, None))) / q
    P = (X * t / f, Y * t / f, D - t)
    dot = lambda v: P[0] * v[0] + P[1] * v[1] + P[2] * v[2]
    return np.degrees(np.arctan2(dot(e1), dot(e0))), np.degrees(np.arcsin(np.clip(dot(n), -1, 1))), 1 - X * X - Y * Y


def project(pose, lon, lat):
    """Picture position of a point on the globe; the third value is above 0 on the side the camera sees."""
    n, e0, e1 = frame(pose)
    a, b = np.radians(lon), np.radians(lat)
    P = [np.cos(b) * np.cos(a) * e0[i] + np.cos(b) * np.sin(a) * e1[i] + np.sin(b) * n[i] for i in range(3)]
    k = np.sqrt(D * D - 1) / (D - P[2])
    return pose[0] + pose[2] * P[0] * k, pose[1] + pose[2] * P[1] * k, P[2] - 1 / D


def colours(bgr):
    """Masks of the globe's blue, its cream continents and the yellow band. bgr: uint8."""
    h, s, v = cv2.split(cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV))
    return (h > 100) & (h < 130) & (s > 95), (s < 95) & (v > 90), (h > 17) & (h < 30) & (s > 170) & (v > 110)


def pale(bgr, sigma=0.6, dim=0):
    """How much each pixel is cream rather than blue, 0..1; in shade the blue is dull, so its hue counts as well.
    dim: brightness (0..255) that cream always exceeds, for pictures where the sea mirrors warm wood."""
    if sigma:
        bgr = cv2.GaussianBlur(bgr, (0, 0), sigma)
    h, s, v = cv2.split(cv2.cvtColor((bgr.clip(0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2HSV))
    ramp = lambda v, lo, hi: np.clip((v.astype(np.float32) - lo) / (hi - lo), 0, 1)
    bluish = ramp(h, 88, 96) * ramp(h, 150, 135)
    return (ramp(v, dim, dim * 1.25) if dim else 1) * ramp(s, 165, 135) * (1 - bluish * ramp(s.astype(np.float32) - 26 * ramp(v, 90, 130), 40, 56))


def reach(pose, lat):
    """Longitude at which the globe's edge is seen, for each latitude."""
    n, e0, _ = frame(pose)
    b = np.radians(np.clip(lat, -89.5, 89.5))
    return np.degrees(np.arccos(np.clip((1 / D - np.sin(b) * n[2]) / (np.cos(b) * np.sqrt(1 - n[2] ** 2)), -1, 1)))


def harmonics(X, Y):
    """Second-order lighting terms of the surface facing the camera at (X, Y)."""
    X, Y = X.ravel(), Y.ravel()
    Z = np.sqrt(np.clip(1 - X * X - Y * Y, 0, 1))
    return np.stack([np.ones_like(X), X, Y, Z, X * Y, X * Z, Y * Z, X * X - Y * Y, 3 * Z * Z - 1], 1)


def light(img, pose, step=3):
    """How bright the blue and the cream are, depending on the direction the surface faces: (9 x 3) terms for each.
    img and pose can be lists of frames."""
    if isinstance(img, list):
        both = [samples(i, p, step) for i, p in zip(img, pose)]
        return [terms(*(np.concatenate([b[c][j] for b in both]) for j in (0, 1))) for c in (0, 1)]
    return [terms(A, t) for A, t in samples(img, pose, step)]


def terms(A, t):
    W = np.ones(len(t))
    for _ in range(4):                                          # edges of the relief and stray pixels count less
        c = np.linalg.solve((A * W[:, None]).T @ A + np.diag([1e-3] * 4 + [0.03 * len(t)] * 5), (A * W[:, None]).T @ t)
        e = np.abs(A @ c - t).mean(1)
        W = 1 / (1 + (e / (np.median(e) * 2 + 1e-6)) ** 2)
    return c


def samples(img, pose, step):
    h, w = img.shape[:2]
    cx, cy, R = pose[:3]
    y, x = np.mgrid[max(int(cy - R), 0):min(int(cy + R), h):step, max(int(cx - R), 0):min(int(cx + R), w):step].astype(np.float32)
    X, Y = (x - cx) / R, (y - cy) / R
    soft = cv2.GaussianBlur(img, (0, 0), 1.5)
    px = soft[y.astype(int), x.astype(int)].astype(np.float64)
    lon, lat, _ = lonlat(pose, x, y)
    blue, cream, _ = colours((soft.clip(0, 1) * 255).astype(np.uint8))
    out = []
    for m, lower in ((blue, True), (cream, False)):
        k = m[y.astype(int), x.astype(int)] & (np.hypot(X, Y) < 0.94) & (lat < (-9 if lower else 70)) & (np.abs(lat) > 8)
        out.append((harmonics(X[k], Y[k]), px[k]))
    return out


def south():
    """The land south of the equator (traced from IMG_3032, 3033 and 3045): 0..1, longitude -180..180, latitude -3..-62, 4 px a degree."""
    return cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), "world_tour_south.png"), 0).astype(np.float32) / 255


def phase(img, pose, chart, dim=0, near=None):
    """Which true longitude of the lower half faces the camera: the best match of the land in the picture with the chart.
    near: (longitude, reach) to search around. Returns the longitude and how good the match is."""
    lon, lat = np.meshgrid(np.arange(-62, 62.1, 1.0), np.arange(-9, -46, -1.0))
    u, v, z = project(pose, lon, lat)
    t = cv2.remap(img.astype(np.float32), u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR)
    P, w = pale(t, 0, dim), (z > 0.05) * np.clip(z, 0, 1)
    c = cv2.GaussianBlur(np.hstack([chart, chart, chart]), (0, 0), 4)[24:172:4, ::4]
    best = (-2, 0)
    for f in np.arange(-180, 180) if near is None else np.arange(near[0] - near[1], near[0] + near[1] + 1):
        i = int(round((f - 62) % 360)) + 180
        q = c[:, i:i + lon.shape[1]]
        a, b = P - (P * w).sum() / w.sum(), q - (q * w).sum() / w.sum()
        r = (a * b * w).sum() / np.sqrt((a * a * w).sum() * (b * b * w).sum() + 1e-6)
        best = max(best, (r, f))
    return best[1], best[0]


def realign(img, pose, turn, lit=None, keep=None, band=6.0, donor=None, sea=(), madagascar=None, dim=0, chart=None):
    """The picture with the lower half of the globe turned `turn` degrees to the east. img: float BGR 0..1; keep: mask of
    things in front of the globe; lit: light() of a reference frame, so that a clip can't flicker; donor: (picture, pose, lon) of another photo that shows
    the coast coming into view at the western edge; lon is added to a longitude here to get the one there.
    sea: boxes (west, east, south, north) in the finished picture that are known to be open sea.
    madagascar: its longitude in the finished picture; at the globe's edge it was photographed too soft to be moved, so its
    outline is drawn afresh in the cream and with the layer lines found there.
    chart: (south(), longitude facing the camera, blur in degrees) paints the land from the chart, for clips of the globe
    spinning, where the coast coming into view is nowhere else in the frame.
    Sea that stays sea is left exactly as photographed."""
    pose = tuple(float(v) for v in pose)
    h, w = img.shape[:2]
    cx, cy, R = pose[:3]
    x0, x1, y0, y1 = max(int(cx - R * 1.06), 0), min(int(cx + R * 1.06), w), max(int(cy - R * (0.95 if dim else 0.6)), 0), min(int(cy + R * 1.06), h)
    a = img[y0:y1, x0:x1].astype(np.float32)
    p = (cx - x0, cy - y0, *pose[2:])
    y, x = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(np.float32)
    lon, lat, z = lonlat(p, x, y)
    px = R / 57.3                                               # pixels per degree in the middle of the globe
    u8 = (cv2.GaussianBlur(a, (0, 0), 0.8).clip(0, 1) * 255).astype(np.uint8)
    H, S, V = cv2.split(cv2.cvtColor(u8, cv2.COLOR_BGR2HSV))
    ramp = lambda v, lo, hi: np.clip((v.astype(np.float32) - lo) / (hi - lo), 0, 1)
    other = ramp(S, 150, 185) * ramp(H, 8, 14) * ramp(H, 38, 34) * ramp(V, max(50, dim), max(80, dim * 1.3))                                 # the yellow band and pins
    if dim:                                                     # cream lit by warm wood is orange too, but paler, and lies away from the band (only on the side facing the wood)
        other = other * np.maximum(ramp(S, 180, 205) * ramp(lat, -band - 9, -band - 5), ramp(lon, -25, -12))
    other = cv2.morphologyEx(other.astype(np.float32), cv2.MORPH_CLOSE, np.ones((2 * round(px * 2) + 1,) * 2, np.uint8))
    if lit is not None:                                         # clips: a reflection as yellow as the band is not the band
        _, lab, st, _ = cv2.connectedComponentsWithStats((other > 0.02).astype(np.uint8))
        other = other * (st[:, 4] >= 0.02 * R * R)[lab]
    other = np.maximum(other, ramp(S, 60, 95) * ramp(H, 40, 46) * ramp(H, 97, 90) * ramp(V, 25, 45))                 # the green frame
    other = np.maximum(other, ramp(S, 130, 160) * ramp(H, 158, 164) * ramp(V, 40, 60))                               # the red slider
    if keep is not None:
        other = np.maximum(other, keep[y0:y1, x0:x1])
    grown = cv2.dilate((other > 0.25).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=max(1, round(px * 0.45)))
    # clean source: the outline takes the colour just inside it, the band and the frame that of the globe next to them
    rad = np.sqrt(np.clip(1 - z, 0, None))
    q = np.minimum(1, 0.965 / np.maximum(rad, 1e-3)).astype(np.float32)
    rx, ry = p[0] + (x - p[0]) * q, p[1] + (y - p[1]) * q
    src = cv2.remap(a, rx, ry, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    bad = cv2.remap(((grown > 0) | (lat > -band * 0.6)).astype(np.uint8), rx, ry, cv2.INTER_NEAREST) * ((lat < 6) & (rad < 1.06)).astype(np.uint8)
    src = np.where(bad[..., None] > 0, cv2.inpaint((src.clip(0, 1) * 255).astype(np.uint8), bad, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255, src)
    # where each pixel comes from: turned back by `turn`; next to the western edge the visible strip is stretched instead
    lm = reach(p, lat)
    u = np.clip(lon + lm, 0, None)
    if turn > 0:
        f = np.where(u > 2 * turn, u - turn, u * u / (4 * turn))
    else:
        v = np.clip(lm - lon, 0, None); t = -turn
        f = 2 * lm - np.where(v > 2 * t, v - t, v * v / (4 * t))
    sx, sy, _ = project(p, f - lm, lat)
    sx, sy = sx.astype(np.float32), sy.astype(np.float32)
    out = cv2.remap(src, sx, sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    # light: what the same surface would look like in its new place
    blue, cream = lit if lit is not None else light(img, pose)
    lum = np.float32([0.114, 0.587, 0.299])
    c0 = pale(out, dim=dim)[..., None]
    even = lambda g: np.repeat((g @ np.float32([0.2, 0.45, 0.35]))[..., None], 3, 2)      # the sea: brightness only, its red is close to nothing
    N, M = harmonics((x - p[0]) / R, (y - p[1]) / R), harmonics((sx - p[0]) / R, (sy - p[1]) / R)
    gain = [np.clip((N @ c).clip(0.02, 1.2) / (M @ c).clip(0.02, 1.2), 0.6, 1.6).reshape(a.shape).astype(np.float32) for c in (blue, cream)]
    gain[0] = even(gain[0])
    if lit is not None:                                         # clips: the lower half shows little cream to judge its light by
        gain[1] = np.clip(even(gain[1]), 0.8, 1.2)
    out = out * (gain[0] * (1 - c0) + gain[1] * c0)
    if donor is not None:
        b, q, dl = donor
        dx, dy, dz = project(q, lon + dl, lat)
        dx, dy = dx.astype(np.float32), dy.astype(np.float32)
        new = cv2.remap(b.astype(np.float32), dx, dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        there = light(b.astype(np.float32), q)
        M = harmonics((dx - q[0]) / q[2], (dy - q[1]) / q[2])
        pd = pale(new)[..., None]
        g = [np.clip((N @ c).clip(0.02, 1.2) / (M @ d).clip(0.02, 1.2), 0.15, 2.0).reshape(a.shape).astype(np.float32) for c, d in zip((blue, cream), there)]
        new = new * (g[0] * (1 - pd) + g[1] * pd)
        m = ramp(u, turn + 23, turn + 18)[..., None] * (ramp(lat, -35, -33) * ramp(dz, 0.03, 0.08))[..., None]
        out = out * (1 - m) + new * m
        c0 = c0 * (1 - m) + pd * m
    if donor is None and turn > 0:                              # at the stretched edge only land that is beyond doubt counts
        edge = ramp(u, turn * 1.5, turn * 1.2)[..., None]
        sure = ramp(cv2.GaussianBlur(c0[..., 0], (0, 0), px * 1.6), 0.55, 0.85)[..., None]
        c0 = c0 * (1 - edge) + sure * edge
    # only where land was or land arrives, with its shadow line
    was, now = (pale(src, 0, dim) > 0.4).astype(np.uint8), ((pale(out, 0, dim) > 0.4) & (c0[..., 0] > 0.2)).astype(np.uint8)
    empty = np.zeros(lat.shape, np.float32)
    for w0, e0, s0, n0 in sea:
        empty[(lon > w0) & (lon < e0) & (lat > s0) & (lat < n0)] = 1
    now[empty > 0] = 0
    was[(empty > 0) & (pale(a, 1.5) < 0.85)] = 0
    was[rad > 1.03] = 0
    land = cv2.morphologyEx(cv2.max(was, now), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    size = 2 * max(2, round(px * 2.6)) + 1
    land = cv2.dilate(land, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))).astype(np.float32)
    # the sea painted over old land takes the brightness of the sea around it
    def fill(v, m, sizes):
        """v where m is set, smoothly carried on into the gaps."""
        top, tot, w = 0, 0, 1.0
        for t in sizes:
            n = cv2.GaussianBlur(m, (0, 0), t)
            top, tot, w = top + cv2.GaussianBlur(v * m[..., None], (0, 0), t) * w, tot + n * w, w * 0.02
        return top / (tot[..., None] + 1e-6)
    calm = ((land == 0) & (rad < 0.97) & (lat < -band * 1.3) & (grown == 0)).astype(np.float32)
    wet = ((now == 0) & (rad < 0.985) & (lat < -band)).astype(np.float32)
    base = fill(a, calm, (R * 0.05, R * 0.12, R * 0.3))
    c1 = np.maximum(c0, 1 - ramp(cv2.blur(1 - c0[..., 0], (2 * round(px * 1.5) + 1,) * 2), 0.0, 0.35)[..., None])   # no holes inside land
    c1 = c1 * (1 - cv2.GaussianBlur(empty, (0, 0), 1.2))[..., None]
    out = out * c1 + (1 - c1) * base * np.clip(out / (fill(out, wet, (R * 0.03, R * 0.1)) + 1e-4), *((0.75, 1.3) if lit is None else (0.95, 1.05)))      # clips: no scratches from the old coast
    if madagascar is not None:
        q = np.float32(MADAGASCAR)
        ix, iy, _ = project(p, q[:, 0] - 47 + madagascar, q[:, 1])
        isle = np.zeros((*lat.shape, 1), np.float32)
        cv2.fillPoly(isle, [np.int32(np.round(np.stack([ix, iy], 1) * 16))], 1.0, cv2.LINE_AA, 4)
        isle = isle.reshape(lat.shape)
        shade = cv2.GaussianBlur(np.roll(isle, (round(px * 0.5), round(px * 0.5)), (0, 1)), (0, 0), px * 0.5)
        isle = cv2.GaussianBlur(isle, (0, 0), max(0.6, px * 0.18))[..., None]
        lines = np.clip(a / (fill(a, calm, (R * 0.03, R * 0.1)) + 1e-4), 0.9, 1.1).mean(2, keepdims=True)
        out = out * (1 - 0.45 * shade[..., None]) * (1 - isle) + (N @ cream).reshape(a.shape).astype(np.float32) * lines * isle
        land = np.maximum(land, cv2.dilate((isle[..., 0] > 0.02).astype(np.float32), np.ones((size, size), np.uint8)))
    if chart is not None:
        c, f, b = chart
        if b > 0.3:
            c = cv2.blur(cv2.copyMakeBorder(c, 0, 0, 200, 200, cv2.BORDER_WRAP), (2 * int(b * 2) + 1, 1))[:, 200:-200]
        T = cv2.remap(c, ((lon + f - turn + 180) % 360 * 4).astype(np.float32), np.clip((-3 - lat) * 4, 0, 235).astype(np.float32), cv2.INTER_LINEAR)
        T = cv2.GaussianBlur(T, (0, 0), 0.8)[..., None]
        old = cv2.GaussianBlur(cv2.dilate(was, np.ones((size, size), np.uint8)).astype(np.float32), (0, 0), max(1.0, px * 0.8))[..., None]
        if dim:                                                 # soft, shaded sea: painted throughout, so no old edge shows
            old = np.ones_like(old)
        rim = 0.8 + 0.2 * ramp(cv2.GaussianBlur(T[..., 0], (0, 0), px * 0.6), 0.2, 0.75)[..., None]
        base = (N @ blue).clip(0, 1).reshape(a.shape).astype(np.float32)               # the same in every frame, so the sea can't flicker
        out = (a * (1 - old) + base * old) * (1 - T) + (N @ cream).clip(0, 1).reshape(a.shape).astype(np.float32) * rim * T
        land = cv2.dilate(np.maximum(was, (T[..., 0] > 0.02).astype(np.uint8)), np.ones((size, size), np.uint8)).astype(np.float32)
        if dim:
            land = np.ones_like(land)
    land = cv2.GaussianBlur(land, (0, 0), max(1.0, px * 0.8))
    top = -band * 0.35 - 4 * ramp(lon, 48, 62)                  # the band stands out further at the eastern edge
    k = ramp(lat, top, top - 1.5 / px) * ramp(rad, 1.0, 1.0 - 2.0 / R)
    free = 1 - cv2.GaussianBlur(cv2.dilate((other > 0.25).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.8)
    k = (k * free * land)[..., None]
    img = img.copy()
    img[y0:y1, x0:x1] = a * (1 - k) + out * k
    return img
