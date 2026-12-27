"""Extra Swirl 5-in-1 reel (silent, 23 s): photo hook, the five fidgets, two photo close-ups, end card.

    python Tools/products/extra_swirl_reel.py <silent.mp4>
    python Tools/products/extra_swirl_reel.py --cover        # only the cover image (from IMG_2967)

Cuts land on the beat of the song it is posted with, "Christmas Hip Hop 5" by tinimcmvp (72 BPM, counted here in half
beats). Library songs start on the reel's first frame: the melody comes in on the first cut, the drums on the photo
close-up, and the drop (0:20) on the end card. The cut for the original track (extra_swirl_music.py, 94 BPM) is in
commit 653823b.

Steadiness: in the action clips the camera hardly moves; it is the hand holding the toy that wobbles. So the background
stays where it was filmed, and only the toy and the hand under it are moved onto a smooth path (the correction fades
out in the blurred background around them). Nothing follows the toy with the camera: that makes the background shake.
Sharpness: the clips are used at about their own size, each frame is merged with its aligned neighbours to clear the
compression noise, then sharpened. The opening and the last two shots are 12 MP photos with computed camera moves.

The clips are not in the repo (they carry people's voices); they stay in Contents/Extra_Swirl_5-in-1.
"""
import glob, hashlib, inspect, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2, imageio_ffmpeg
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image
from reel_kit import ROOT, W, H, FPS, caption, ease, render_reel, view

SRC = os.path.join(ROOT, "Contents", "Extra_Swirl_5-in-1")
BEAT = 60 / 144                # half a beat at 72 BPM
TW = 540                       # tracking is done on frames of this width; all coordinates below use it
CREAM = (3.0, 19.5)            # Lab a, b of the cream filament in neutral light (as in the carousel)

# kind "hold": action clip. t: first second; speed: below 1 is slow motion; toy: box around the toy in the middle frame;
#   rigid: the part of it that fingers never cover, for tracking; body: box on its cream side; hand: rough outline of
#   toy + holding hand; smooth: how slowly the toy may drift (frames); view: x, y, width at the start and the end
# kind "photo": a still from the carousel. path: centre x, y and width of the view at the start and the end, as fractions
#   of the photo; headroom: background added above it; depth: how much faster than its background the subject comes closer
SHOTS = [
    dict(kind="photo", photo="in_hand", beats=8, path=((0.455, 0.50, 0.82), (0.455, 0.545, 0.765)), headroom=0.10, depth=0.045),
    dict(kind="hold", clip="IMG_2969", t=0.55, beats=4, smooth=18, toy=(120, 230, 450, 700),
         rigid=[(155, 360), (310, 350), (320, 255), (448, 255), (455, 620), (300, 690), (130, 690), (200, 500), (155, 480)], body=(310, 270, 395, 560),
         hand=[(120, 230), (450, 230), (560, 540), (430, 780), (250, 1000), (-20, 1000), (-20, 640), (90, 600)],
         view=((0, 0, 520), (6, 24, 500)), L=57),
    dict(kind="hold", clip="IMG_2970", t=5.30, beats=4, smooth=18, toy=(170, 230, 540, 700),
         rigid=[(212, 235), (505, 235), (505, 610), (330, 645), (205, 645), (255, 470), (212, 445)], body=(340, 270, 440, 560),
         hand=[(160, 220), (545, 220), (580, 560), (560, 760), (330, 1000), (-20, 1000), (-20, 640), (140, 560)],
         view=((14, 10, 526), (28, 34, 505)), L=57),
    dict(kind="hold", clip="IMG_2969", t=6.47, beats=6, speed=0.5, smooth=18, toy=(80, 290, 420, 760),
         rigid=[(118, 320), (365, 305), (390, 660), (230, 690), (210, 560), (75, 550), (75, 440), (118, 430)], body=(290, 330, 385, 600),
         hand=[(70, 290), (430, 290), (520, 620), (400, 800), (240, 1000), (-20, 1000), (-20, 700), (60, 640)],
         view=((0, 20, 520), (0, 44, 500)), L=57),
    dict(kind="hold", clip="IMG_2969", t=9.62, beats=4, smooth=11, toy=(120, 310, 500, 780),
         rigid=[(285, 350), (530, 350), (530, 715), (300, 715), (300, 580), (245, 570), (245, 440), (285, 430)], body=(370, 350, 455, 640),
         hand=[(120, 310), (510, 310), (560, 640), (480, 820), (300, 1000), (-20, 1000), (-20, 700), (90, 640)],
         view=((0, 14, 508), (4, 32, 494)), L=57),
    dict(kind="hold", clip="IMG_2969", t=11.42, beats=6, smooth=20, toy=(40, 320, 400, 790),
         rigid=[(85, 350), (200, 350), (235, 560), (350, 575), (350, 775), (80, 775), (85, 560)], body=(250, 360, 345, 660),
         hand=[(20, 320), (410, 320), (500, 640), (420, 830), (260, 1000), (-20, 1000), (-20, 700), (20, 640)],
         view=((0, 20, 520), (0, 52, 492)), L=57),
    dict(kind="photo", photo="on_wood", beats=8, path=((0.60, 0.63, 0.56), (0.575, 0.385, 0.60))),
    dict(kind="photo", photo="spotlight", beats=8, path=((0.525, 0.44, 0.66), (0.525, 0.40, 0.58))),
]
TEXT = [("One tiny machine.", "Five ways to fidget · B3D Labs"), ("1 · Turn the dial", None), ("2 · Pull the lever", None),
        ("3 · Twist the swirl", None), ("4 · Slide the tray", None), ("5 · Spin the fan", None),
        (None, None), ("A little joy for your desk", "Designed & 3D printed in-house at B3D Labs")]


def frame_counts():
    """Frames per shot, rounded so that every cut stays on its beat."""
    b = np.cumsum([0] + [s["beats"] for s in SHOTS])
    return np.diff(np.round(b * BEAT * FPS).astype(int))


# ---------------------------------------------------------------- tracking

def read(shot, n):
    c = cv2.VideoCapture(glob.glob(os.path.join(SRC, shot["clip"] + ".*"))[0])
    for _ in range(round(shot["t"] * c.get(cv2.CAP_PROP_FPS))):
        c.grab()
    out = []
    while len(out) < n:
        ok, f = c.read()
        if not ok:
            break
        out.append(f)
    return out


def gray(f):
    g = cv2.cvtColor(cv2.resize(f, (TW, round(f.shape[0] * TW / f.shape[1])), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    return cv2.createCLAHE(2.5, (8, 8)).apply(g)


def fit(a, b, p, guess=None):
    """Similarity (3x3) taking image a to image b, from those of the points p that agree with each other."""
    lk = dict(winSize=(25, 25), maxLevel=3, criteria=(3, 40, 0.003))
    init = p.copy() if guess is None else cv2.perspectiveTransform(p, guess).astype(np.float32)
    u, s, _ = cv2.calcOpticalFlowPyrLK(a, b, p, init, flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk)
    v, s2, _ = cv2.calcOpticalFlowPyrLK(b, a, u, p.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk)
    ok = (s[:, 0] == 1) & (s2[:, 0] == 1) & (np.abs(p - v).max(2)[:, 0] < 0.4)
    M, inl = cv2.estimateAffinePartial2D(p[ok], u[ok], ransacReprojThreshold=0.8, maxIters=5000, confidence=0.999)
    return np.vstack([M, [0, 0, 1]]), int(inl.sum())


def corners(g, mask, n=500):
    return cv2.goodFeaturesToTrack(g, n, 0.002, 5, mask=mask)


def track(G, r, mask_of):
    """Similarity from the reference frame r to every frame: chained from frame to frame, then matched directly to r so
    it can't drift."""
    M, count, ref = [None] * len(G), [0] * len(G), corners(G[r], mask_of(r))
    M[r] = np.eye(3)
    for d in (1, -1):
        k = r
        while 0 <= k + d < len(G):
            step, _ = fit(G[k], G[k + d], corners(G[k], mask_of(k)))
            M[k + d], count[k + d] = fit(G[r], G[k + d], ref, step @ M[k])
            k += d
    return np.array(M), [c for i, c in enumerate(count) if i != r]


def track_body(G, r, rigid, box, c):
    """The same for the toy in the hand, where fingers come and go: several matches are tried for every frame, the one
    that lines the toy's body up best with the reference picture wins, and it is then polished on the picture itself."""
    core = cv2.erode(rigid, np.ones((5, 5), np.uint8)) > 0
    soft = [cv2.GaussianBlur(g, (0, 0), 1.0).astype(np.float32) for g in G]
    refs = [corners(G[r], rigid), corners(G[r], box)]

    def error(m, k):
        w = cv2.warpAffine(soft[k], m[:2], (TW, 960), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        return float(np.minimum(np.abs(w - soft[r])[core], 30).mean())

    M = [None] * len(G)
    M[r] = np.eye(3)
    for d in (1, -1):
        k = r
        while 0 <= k + d < len(G):
            n, last = k + d, M[k]
            tries = [fit(G[k], G[n], corners(G[k], cv2.warpAffine(rigid, last[:2], (TW, 960))))[0] @ last]
            for p in refs:
                for guess in (tries[0], last):
                    try:
                        tries.append(fit(G[r], G[n], p, guess)[0])
                    except (cv2.error, ValueError):           # too few points agree
                        pass
            m = min(tries, key=lambda q: error(q, n))
            e = error(m, n)
            for size in (1.0, 0.5, 0.25, 0.12):               # polish: small steps in x, y, angle and scale
                better = True
                while better:
                    better, now = False, parts(m[None], c)[0]
                    for step in np.vstack([np.eye(4), -np.eye(4)]) * np.array([1, 1, 0.004, 0.004]) * size:
                        q = build([now + step], c)[0]
                        eq = error(q, n)
                        if eq < e - 1e-4:
                            e, m, better = eq, q, True
            M[n] = m
            k += d
    return np.array(M)


def parts(M, c):
    """Similarities as (x, y of the point c, angle, log scale)."""
    p = (M @ np.array([c[0], c[1], 1.0]))[:, :2]
    return np.column_stack([p, np.arctan2(M[:, 1, 0], M[:, 0, 0]), np.log(np.hypot(M[:, 0, 0], M[:, 1, 0]))])


def build(q, c):
    out = []
    for x, y, a, s in q:
        k = np.exp(s) * np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        t = np.array([x, y]) - k @ np.array(c)
        out.append(np.array([[k[0, 0], k[0, 1], t[0]], [k[1, 0], k[1, 1], t[1]], [0, 0, 1]]))
    return np.array(out)


def steady(M, c, sigma):
    """The same movement with the shake removed."""
    return build(gaussian_filter1d(parts(M, c), sigma, axis=0, mode="nearest"), c)


# ---------------------------------------------------------------- picture

def gains(shot, F, M, r):
    """White balance and exposure (linear BGR gains) that bring the toy's cream side to its reference colour."""
    x0, y0, x1, y1 = shot["body"]
    f = cv2.resize(F[r], (TW, 960), interpolation=cv2.INTER_AREA)[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32)
    lab = cv2.cvtColor(f[None] / 255, cv2.COLOR_BGR2LAB)[0]
    keep = (np.hypot(lab[:, 1] - 8, lab[:, 2] - 14) < 22) & (lab[:, 0] > np.percentile(lab[:, 0], 35))
    cream = np.median((f[keep] / 255) ** 2.2, 0)
    g = cv2.cvtColor(np.float32([[[shot["L"], *CREAM]]]), cv2.COLOR_LAB2BGR)[0, 0] ** 2.2 / cream
    ev = g @ np.float32([0.114, 0.587, 0.299])
    return ev * (g / ev) ** 0.6              # only part of the colour change, so the garden light still looks natural


LUMA = np.float32([[0.114, 0.587, 0.299]])


def grade(f, gain, contrast=0.16, sat=1.06):
    """White balance and exposure (linear gains), soft highlight roll-off, S-curve, saturation. f: float 0..255."""
    y = (np.arange(4096, dtype=np.float32) / 4080)[:, None] ** 2.2 * gain.astype(np.float32)
    y = np.where(y > 0.45, 0.45 + 0.47 * np.tanh((y - 0.45) / 0.47), y) ** (1 / 2.2)
    y = ((y + contrast * (y - 0.5) * (1 - np.abs(2 * y - 1))) * 255).astype(np.float32)
    q = (f.clip(0, 255) * 16).astype(np.uint16)              # 12-bit table lookup, so the merged frames keep their finer steps
    out = cv2.merge([y[:, c][q[..., c]] for c in range(3)])
    return cv2.transform(out, np.eye(3, dtype=np.float32) * sat + (1 - sat) * LUMA)


def sharpen(f, fine=1.1, wide=0.55):
    """Two-scale sharpening of the brightness only, kept within the local range so edges get no halo."""
    y = cv2.transform(f, LUMA)
    d = fine * (y - cv2.GaussianBlur(y, (0, 0), 1.1)) + wide * (y - cv2.GaussianBlur(y, (0, 0), 2.6))
    k = np.ones((5, 5), np.uint8)
    z = np.clip(y + d, cv2.erode(y, k) - 5, cv2.dilate(y, k) + 5)
    return f + (z - y)[..., None]


def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((xx / W - 0.5) * 0.9, yy / H - 0.52) / 0.75
    return (1 - 0.28 * np.clip(d - 0.30, 0, 1) ** 1.4)[..., None]


def apply(M, x, y):
    a, b, c, d, e, f = (float(v) for v in M[:2].ravel())           # plain floats keep the maps in float32
    return a * x + b * y + c, d * x + e * y + f


def merge(center, others, noise=7.0):
    """Average aligned frames wherever they agree with the centre frame; moving fingers keep the centre frame only."""
    half = lambda a: cv2.GaussianBlur(cv2.resize(a, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), (0, 0), 1.0)
    table = np.exp(-(np.arange(256) / noise) ** 2).astype(np.float32)
    acc, tot, base = center.astype(np.float32), np.ones(center.shape[:2], np.float32), half(center)
    for o in others:
        d = cv2.split(cv2.absdiff(half(o), base))
        k = cv2.LUT(cv2.GaussianBlur(cv2.max(cv2.max(d[0], d[1]), d[2]), (0, 0), 1.2), table)
        k = cv2.resize(k, (center.shape[1], center.shape[0]), interpolation=cv2.INTER_LINEAR)
        acc += o * k[..., None]
        tot += k
    return acc / tot[..., None]


def render_video(shot, n, send):
    """Steady one clip and send n finished frames."""
    F = read(shot, int(np.ceil(n * shot.get("speed", 1.0))) + 1)
    G = [gray(f) for f in F]
    r = len(F) // 2
    x0, y0, x1, y1 = shot["toy"]
    box = np.zeros_like(G[0]); box[max(y0, 0):y1, max(x0, 0):x1] = 255
    c = ((x0 + x1) / 2, (y0 + y1) / 2)
    rigid = np.zeros_like(box)
    cv2.fillPoly(rigid, [np.int32(shot["rigid"])], 255)
    M = track_body(G, r, rigid, box, c)

    def behind(k):                                            # background only: away from the toy, not skin or toy colours
        s = cv2.resize(F[k], (TW, 960), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        lab = cv2.cvtColor(s, cv2.COLOR_BGR2LAB)
        fg = ((lab[..., 1] > 7) | (lab[..., 2] > 32)).astype(np.uint8)
        fg[y0:, max(x0 - 20, 0):x1 + 30] = 1; fg[640:] = 1
        return (cv2.dilate(fg, np.ones((21, 21), np.uint8)) == 0).astype(np.uint8) * 255
    P, seen = track(G, r, behind)
    path = steady(np.linalg.inv(P) @ M, c, shot["smooth"])    # the toy's movement seen from a still camera, smoothed
    near = np.zeros((960, TW), np.uint8)
    cv2.fillPoly(near, [np.int32(shot["hand"])], 1)
    near = np.clip(1 - cv2.distanceTransform(1 - near, cv2.DIST_L2, 5) / 110, 0, 1)
    near = (near * near * (3 - 2 * near)).astype(np.float32)
    z = F[0].shape[1] / TW

    gain, vig = gains(shot, F, M, r), vignette()
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    qy, qx = np.mgrid[0:H // 4 + 1, 0:W // 4 + 1].astype(np.float32) * 4      # the maps are smooth: worked out on a coarse grid
    fine = np.float32([[0.25, 0, 0], [0, 0.25, 0]])

    def frame(k, v):
        """Frame k, steadied, seen through the view v = (x, y, width), merged with its neighbours."""
        v = [float(q) for q in v]
        s = v[2] / W
        x, y = v[0] + (qx + 0.5) * s - 0.5, v[1] + (qy + 0.5) * s - 0.5
        back = np.linalg.inv(path[k])
        ux, uy = apply(back, x, y)
        w = cv2.remap(near, ux, uy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        got = []
        for j in [k] + [i for i in range(k - 3, k + 4) if i != k and 0 <= i < len(F)]:
            tx, ty = apply(M[j], ux, uy)
            bx, by = apply(P[j], x, y)
            tx, ty = bx + (tx - bx) * w, by + (ty - by) * w
            tx, ty = (cv2.warpAffine((t + 0.5) * float(z) - 0.5, fine, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) for t in (tx, ty))
            got.append(cv2.remap(F[j], tx, ty, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
        return merge(got[0], got[1:])

    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    v0, v1 = (np.array(v, float) for v in shot["view"])
    for i in range(n):
        v = v0 + (v1 - v0) * ease(i / max(n - 1, 1))
        t = min(i * shot.get("speed", 1.0), len(F) - 1.001)
        k, f = int(t), t - int(t)
        out = frame(k, v)
        if f > 0.02:                                          # slow motion: blend the two neighbours along their motion
            nxt = frame(k + 1, v)
            a, b = (cv2.cvtColor(q.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) for q in (out, nxt))
            fw, bw = flow.calc(a, b, None), flow.calc(b, a, None)
            A = cv2.remap(out, gx - fw[..., 0] * float(f), gy - fw[..., 1] * float(f), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            B = cv2.remap(nxt, gx - bw[..., 0] * float(1 - f), gy - bw[..., 1] * float(1 - f), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            out = A * (1 - f) + B * f
        send((sharpen(grade(out, gain)) * vig).clip(0, 255).astype(np.uint8))
    return f"background {min(seen)}+ points"


def render_photo(shot, n, send):
    """A smooth camera move over a carousel photo; with depth, the subject comes closer faster than its background."""
    import extra_swirl_carousel as car
    full = getattr(car, shot["photo"])()[..., ::-1].astype(np.float32)
    h, w = full.shape[:2]
    layers = [full]
    if "depth" in shot:
        m = car.matte("IMG_2966.HEIC")
        layers = [full, car.backdrop(full, m, 7).astype(np.float32), np.clip((m - 0.35) / 0.5, 0, 1).astype(np.float32)]
        top = round(shot["headroom"] * h)                     # the blurred background carries on upwards
        back = cv2.copyMakeBorder(layers[1], top, 0, 0, 0, cv2.BORDER_REFLECT_101)
        k = ease(np.clip((1.9 * top - np.arange(h + top)) / (1.2 * top), 0, 1))[:, None, None].astype(np.float32)
        for sigma, reach in ((25, 1.0), (90, 0.75)):          # and melts away, so the mirrored leaves can't be seen
            a = np.clip((k - (1 - reach)) / reach, 0, 1)
            back = back * (1 - a) + cv2.GaussianBlur(back, (0, 0), sigma) * a
        layers = [cv2.copyMakeBorder(full, top, 0, 0, 0, cv2.BORDER_REFLECT_101), back, cv2.copyMakeBorder(layers[2], top, 0, 0, 0, cv2.BORDER_CONSTANT)]
        h += top
    (ax, ay, aw), (bx, by, bw) = shot["path"]
    s = W / ((aw + bw) / 2 * w)
    if s < 0.8:                                               # soften once to the output size, so fine lines don't shimmer
        layers = [cv2.GaussianBlur(a, (0, 0), 0.42 / s) for a in layers]

    def look(a, cx, cy, vw):
        vh = vw * H / W
        x0, y0, s = min(max(cx * w - vw / 2, 0), w - vw), min(max(cy * h - vh / 2, 0), h - vh), W / vw
        return cv2.warpAffine(a, np.float64([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    for i in range(n):
        e = ease(0.08 + 0.84 * i / max(n - 1, 1))
        cx, cy, vw = ax + (bx - ax) * e, ay + (by - ay) * e, (aw + (bw - aw) * e) * w
        out = look(layers[0], cx, cy, vw)
        if len(layers) > 1:
            k = look(layers[2], cx, cy, vw)[..., None].clip(0, 1)
            out = look(layers[1], cx, cy, vw * (1 + shot["depth"] * e)) * (1 - k) + out * k
        y = out * 255
        send((y + 0.45 * (y - cv2.GaussianBlur(y, (0, 0), 1.2))).clip(0, 255).astype(np.uint8))
    return "photo"


def render_shot(i, out):
    shot, n = SHOTS[i], int(frame_counts()[i])
    cv2.setNumThreads(3)
    writer = imageio_ffmpeg.write_frames(out, (W, H), fps=FPS, codec="libx264", pix_fmt_in="bgr24", pix_fmt_out="yuv420p",
                                         macro_block_size=8, output_params=["-crf", "9", "-preset", "veryfast"])
    writer.send(None)
    info = (render_photo if shot["kind"] == "photo" else render_video)(shot, n, lambda f: writer.send(np.ascontiguousarray(f)))
    writer.close()
    return f"{i} {shot.get('clip', shot.get('photo'))} {n} frames, {info}"


# ---------------------------------------------------------------- the reel

class Player:
    """Plays a rendered shot in order; frame 0 can be asked for first."""
    def __init__(self, path, n):
        self.cap, self.n, self.k, self.fr = cv2.VideoCapture(path), n, -1, None

    def __call__(self, p):
        want = min(int(p * self.n + 0.5), self.n - 1)
        while self.k < want:
            ok, f = self.cap.read()
            self.k += 1
            if ok:
                self.fr = f[..., ::-1]
        return self.fr


def part(i):
    """Where shot i is kept between runs. The name changes with its settings and the code that renders it, so a text
    edit reuses the footage and any other change renders it again."""
    used = (render_photo, render_shot) if SHOTS[i]["kind"] == "photo" else (
        read, gray, fit, corners, track, track_body, parts, build, steady, gains, grade, sharpen, vignette, apply, merge, render_video, render_shot)
    code = "".join(inspect.getsource(f) for f in used)
    key = hashlib.md5(f"{SHOTS[i]}{frame_counts()[i]}{CREAM}{code}".encode()).hexdigest()[:12]
    return os.path.join(tempfile.gettempdir(), "extra_swirl_shots", key + ".mp4")


def render_shots(which):
    files = [part(i) for i in which]
    os.makedirs(os.path.dirname(files[0]), exist_ok=True)
    todo = [(i, p) for i, p in zip(which, files) if not os.path.exists(p)]
    with ProcessPoolExecutor(6) as ex:
        for (i, p), line in zip(todo, ex.map(render_shot, [i for i, _ in todo], [p + ".new.mp4" for _, p in todo])):
            os.replace(p + ".new.mp4", p)
            print(line, flush=True)
    return files


def main(out):
    files, counts = render_shots(range(len(SHOTS))), frame_counts()
    scenes = [(n / FPS, Player(p, n), *t) for p, n, t in zip(files, counts, TEXT)]
    last = len(SHOTS) - 1
    print("seconds", render_reel(scenes, out, cuts=set(range(last))), "cuts at", (np.cumsum(counts) / FPS).round(2))


def cover():
    from extra_swirl_carousel import OUT, five_in_one
    a = (five_in_one() * 255).astype(np.uint8)
    a = view(a, a.shape[1] * 0.49, a.shape[0] * 0.5, a.shape[0] * W / H)
    Image.fromarray(caption(a, *TEXT[0], 9)).save(os.path.join(OUT, "ExtraSwirl_reel_cover.jpg"), quality=93)


if __name__ == "__main__":
    if sys.argv[1] == "--cover":
        cover()
    elif sys.argv[1] == "--shots":                            # render only these shots, for checking
        print(*render_shots([int(v) for v in sys.argv[2:]]), sep="\n")
    else:
        main(sys.argv[1])
