"""Kumiko Shivling pull-back reel (silent, 12 s): one continuous move from a lattice macro to the whole panel,
made from the handheld clip IMG_0886.MOV, plus the standard end card.

    python Tools/products/kumiko_shivling_pullback.py <silent.mp4>

The panel is flat, so every source frame is registered to it (homography tracking) and re-shot by a virtual
camera: a smooth, level, centred zoom-out replaces the handheld one. Per-frame white balance follows the brown
struts; the ceiling above the panel is replaced by plain wall. The panel's own pixels are only re-framed and graded.

Plane units: the panel is PW x PH with its top-left corner at (0, 0).
"""
import os, sys, tempfile
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from reel_kit import ROOT, W, H, FPS, ease, caption, render_reel

SRC = os.path.join(ROOT, "Contents", "KumikoShivling", "IMG_0886.MOV")
PW, PH = 1000.0, 985.0
CORNERS = np.float32([[198, 886], [2063, 964], [2092, 2839], [57, 2789]])   # the panel in the last source frame

SECONDS = 9.0             # footage; the end card adds 3 s
START, MOVE = 4, 6.3      # first source frame used; seconds until the wide framing is reached
W0, W1 = 76.0, 1078.0     # width of the view at the start and the end
C0 = (470.0, 590.0)       # centre of the opening macro
TOP = 500                 # output y of the panel's top edge in the wide framing
TITLE, SUB, TITLE_AT = "Devotion, in geometry.", "Kumiko-style Shivling · B3D Labs", 5.9
CEIL, FADE = -20.0, 42.0  # the wall retouch starts at this plane y and is complete FADE units higher

warp = cv2.perspectiveTransform


# ---------------------------------------------------------------- analysis (cached in the temp folder)

def frames(path):
    c = cv2.VideoCapture(path)
    while True:
        ok, f = c.read()
        if not ok:
            return
        yield f


def analyse():
    """Homography of every source frame onto the panel plane, and the colour of the brown struts in it."""
    st = os.stat(SRC)
    cache = os.path.join(tempfile.gettempdir(), f"kumiko_pullback_{st.st_size}.npz")
    if os.path.exists(cache):
        z = np.load(cache)
        return z["P"], z["brown"], z["wall"]
    S = np.diag([2, 2, 1.0])
    lk = dict(winSize=(31, 31), maxLevel=5, criteria=(3, 40, 0.003))
    steps, small, prev = [], [], None
    for f in frames(SRC):
        half = cv2.resize(f, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
        small.append(half)
        g = cv2.cvtColor(half, cv2.COLOR_BGR2GRAY)
        if prev is not None:
            a = cv2.goodFeaturesToTrack(prev, 2500, 0.005, 10)
            b, s1, _ = cv2.calcOpticalFlowPyrLK(prev, g, a, None, **lk)
            r, s2, _ = cv2.calcOpticalFlowPyrLK(g, prev, b, None, **lk)
            ok = (s1[:, 0] == 1) & (s2[:, 0] == 1) & (np.abs(a - r).max(2)[:, 0] < 0.3)
            M, _ = cv2.findHomography(a[ok], b[ok], cv2.USAC_MAGSAC, 0.7, maxIters=5000, confidence=0.9999)
            steps.append(S @ M @ np.linalg.inv(S))
        prev = g
    P = [cv2.getPerspectiveTransform(CORNERS, np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]))]
    for M in reversed(steps):
        P.append(P[-1] @ M)
    P = np.array([p / p[2, 2] for p in reversed(P)])

    # struts: the same patch of the panel in every frame, mid-tone brown pixels only
    # wall: a strip below the panel, once it is in shot
    brown, wall = [], []
    for p, half in zip(P, small):
        M = np.diag([0.2, 0.5, 1.0]) @ np.array([[1, 0, -200], [0, 1, -1070], [0, 0, 1.0]]) @ p @ S
        ok = cv2.warpPerspective(np.ones(half.shape[:2], np.uint8), M, (120, 50)) > 0
        q = cv2.warpPerspective(half, M, (120, 50), flags=cv2.INTER_AREA)
        wall.append(np.median(q[ok], 0) if ok.mean() > 0.5 else [np.nan] * 3)
        q = warp(np.float64([[[380, 480], [560, 480], [560, 700], [380, 700]]]), np.linalg.inv(p))[0] / 2
        x0, y0 = np.clip(q.min(0), 0, None).astype(int); x1, y1 = q.max(0).astype(int)
        hsv = cv2.cvtColor(half[y0:y1, x0:x1], cv2.COLOR_BGR2HSV).reshape(-1, 3)
        px = half[y0:y1, x0:x1].reshape(-1, 3)
        m = (hsv[:, 0] > 5) & (hsv[:, 0] < 28) & (hsv[:, 1] > 60) & (hsv[:, 1] < 190) & (hsv[:, 2] > 85)
        brown.append(np.median(px[m], 0) if m.sum() > 20 else [np.nan] * 3)
    brown, wall = np.array(brown), np.array(wall)
    np.savez(cache, P=P, brown=brown, wall=wall)
    return P, brown, wall


# ---------------------------------------------------------------- virtual camera

def zoom_curve():
    """Cumulative zoom (0..1) per output frame: ease in, steady pull-back, long settle, then a barely visible drift."""
    t = np.arange(int(SECONDS * FPS) + 1) / FPS
    up, down = ease(np.clip(t / 1.6, 0, 1)), ease(np.clip((MOVE - t) / 2.6, 0, 1))
    speed = 0.06 * (t < MOVE) * down + up * down + 0.004
    c = np.concatenate([[0], np.cumsum((speed[1:] + speed[:-1]) / 2)])
    return c / c[-1]


ZOOM = zoom_curve()


def view_at(t):
    """(x0, y0, width) of the 9:16 view in plane units: a straight zoom-out about one fixed point."""
    w = W0 * (W1 / W0) ** np.interp(t * FPS, np.arange(len(ZOOM)), ZOOM)
    f = (W1 - w) / (W1 - W0)
    c1 = np.array([PW / 2, (H / 2 - TOP) * W1 / W])
    cx, cy = c1 + (np.array(C0) - c1) * f
    return cx - w / 2, cy - w * H / W / 2, w


def view_matrix(v):
    s = W / v[2]
    return np.float64([[s, 0, -v[0] * s], [0, s, -v[1] * s], [0, 0, 1]])


def overshoot(p, v):
    """How far (as a fraction of the source width) the view reaches outside source frame p."""
    x, y, w = v
    h = w * H / W
    q = warp(np.float64([[[x, y], [x + w, y], [x + w, y + h], [x, y + h]]]), np.linalg.inv(p))[0]
    return max(0, -q[:, 0].min(), q[:, 0].max() - 2159, -q[:, 1].min(), q[:, 1].max() - 3839) / 2160


def pick_frames(P, n):
    """Source time for each output frame: late enough to cover the view, moving forward smoothly."""
    need = []
    for i in range(n):
        v = view_at(i / FPS)
        o = np.array([overshoot(p, v) for p in P])
        need.append(next((j for j in range(START, len(P)) if o[j] <= max(0.004, o[START:].min() + 0.004)), len(P) - 1))
    need = np.maximum.accumulate(np.array(need, float))
    # once the last needed frame is reached, let the rest of the clip play out under the hold
    k = int(np.argmax(need >= need[-1]))
    need[k:] = np.linspace(need[-1], len(P) - 1, n - k)
    pos = need.copy()                                   # smallest smooth curve above `need`
    win = np.hanning(27)[1:-1] / np.hanning(27).sum()
    for _ in range(60):
        pos = np.maximum(np.convolve(np.pad(pos, 12, mode="edge"), win, "valid"), need)
    return np.clip(np.maximum.accumulate(pos), 0, len(P) - 1)


# ---------------------------------------------------------------- picture
BROWN = np.array([66.0, 102.0, 164.0])    # BGR the struts are balanced to in the close shots
WALL = np.array([205.0, 221.0, 231.0])    # BGR the wall is balanced to in the wide shots


def balance(brown, wall):
    """Per-frame linear-light BGR gains: from the struts up close (where they are wide enough to sample), from
    the wall once it is in shot, blended in between and smoothed so nothing flickers."""
    g = np.full(brown.shape, np.nan)
    g[:95] = 0.75 * 2.2 * np.log(BROWN / brown[:95])
    ok = np.isfinite(wall[:, 0])
    first = int(np.argmax(ok)) + 5
    g[first:] = 2.2 * np.log(WALL / wall[first:])
    i = np.arange(len(g)); ok = np.isfinite(g[:, 0])
    win = np.hanning(43)[1:-1] / np.hanning(43).sum()
    g = np.stack([np.convolve(np.pad(np.interp(i, i[ok], g[ok, c]), 20, mode="edge"), win, "valid")
                  for c in range(3)], 1)
    return np.exp(g)


def clean_wall(fr, src, p, v):
    """Replace the ceiling and its shadow with wall, continued from the strip just above the panel."""
    k = W / v[2]
    y0, y1 = (CEIL - v[1]) * k, (CEIL - FADE - v[1]) * k          # fade starts at y0, complete at y1 (higher up)
    if y0 <= 0:
        return fr
    sw, sh = 108, 12
    a, b = CEIL - 12, CEIL + 8
    Q = np.float64([[sw / v[2], 0, -v[0] * sw / v[2]], [0, sh / (b - a), -a * sh / (b - a)], [0, 0, 1]])
    strip = cv2.warpPerspective(src, Q @ p, (sw, sh), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    row = cv2.GaussianBlur(strip.mean(0, keepdims=True), (0, 0), 16, borderType=cv2.BORDER_REPLICATE)
    y = np.arange(H, dtype=np.float32)[:, None, None]
    fall = 1 - 0.05 * ease(np.clip((y0 - y) / (460 * k), 0, 1))         # light falls off gently towards the top
    wall = cv2.resize(row, (W, 1), interpolation=cv2.INTER_CUBIC).reshape(1, W, 3) * fall
    m = ease(np.clip((y0 - y) / (y0 - y1), 0, 1))
    return fr * (1 - m) + wall * m


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIGNETTE = 1 - 0.13 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.5) / (H * 0.68)) ** 2, 0, 1)[..., None]


def true_blue(x):
    """Undo the phone's purple cast on the blue filament: pull violet-blue hues back to the blue of the macro."""
    h, s, v = cv2.split(cv2.cvtColor(x, cv2.COLOR_BGR2HSV))             # float image: hue in degrees
    w = np.clip((s - 0.25) / 0.25, 0, 1) * np.clip((h - 205) / 10, 0, 1) * np.clip((268 - h) / 14, 0, 1)
    h = h - w * 0.75 * (h - 218)
    return cv2.cvtColor(cv2.merge([h, np.clip(s * (1 + 0.08 * w), 0, 1), v]), cv2.COLOR_HSV2BGR)


def grade(fr, gain, v):
    """fr: float BGR 0..1 (sRGB). White balance, soft shoulder, contrast, clarity, colour, vignette."""
    py = v[1] + np.arange(H, dtype=np.float32)[:, None, None] * v[2] / W
    lift = 2.0 ** (0.5 * ease(np.clip((90 - py) / 150, 0, 1)))        # the wall above the panel is in shade: relight it
    x = np.clip(fr, 0, 1) ** 2.2 * gain * lift
    x = np.where(x > 0.7, 0.7 + 0.3 * np.tanh((x - 0.7) / 0.3), x).astype(np.float32)
    x = np.clip(x * VIGNETTE, 0, 1) ** (1 / 2.2)
    x = true_blue(x)
    lum = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)
    s = lum * lum * (3 - 2 * lum)
    new = lum + 0.42 * (s - lum) - 0.010 * (1 - lum)
    new = new + 0.22 * (lum - cv2.GaussianBlur(lum, (0, 0), 28)) * (1 - np.abs(2 * lum - 1))      # clarity
    x = new[..., None] + (x - lum[..., None]) * 1.10
    return np.clip(x, 0, 1)


GRAIN = np.random.default_rng(7).normal(0, 1.3 / 255, (6, H, W, 1)).astype(np.float32)


class Camera:
    """Renders output frames in order, decoding the source once."""

    def __init__(self):
        self.P, brown, wall = analyse()
        self.pos = pick_frames(self.P, int(SECONDS * FPS))
        self.gain = balance(brown, wall)
        self.reset()
        self.plate = self.wall_plate()

    def reset(self):
        self.it, self.j, self.buf = frames(SRC), -1, {}

    def wall_plate(self):
        """The widest framing assembled from the last seconds, to fill slivers the handheld frame cut off."""
        v = view_at(SECONDS); M = view_matrix(v)
        acc, wt = np.zeros((H, W, 3), np.float32), np.full((H, W, 1), 1e-6, np.float32)
        for j, f in enumerate(frames(SRC)):
            if j < 240 or j % 6:
                continue
            m = cv2.erode(cv2.warpPerspective(np.ones(f.shape[:2], np.uint8), M @ self.P[j], (W, H)), np.ones((5, 5)))
            f = cv2.warpPerspective(f, M @ self.P[j], (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
            acc += f * np.maximum(m[..., None], 1e-3); wt += np.maximum(m[..., None], 1e-3)
        return acc / wt, M

    def source(self, j):
        if j < self.j - 1:
            self.reset()
        while self.j < j:
            self.j += 1
            self.buf[self.j] = next(self.it)
            self.buf.pop(self.j - 2, None)
        return self.buf[j]

    def one(self, j, v):
        src = self.source(j)
        M = view_matrix(v) @ self.P[j]
        scale = 2160 / W * 1.0 if v[2] > 900 else 1.5
        S = np.diag([scale, scale, 1.0])                # supersample, then area-average: no lattice shimmer
        big = cv2.warpPerspective(src, S @ M, (int(W * scale), int(H * scale)), flags=cv2.INTER_CUBIC,
                                  borderMode=cv2.BORDER_REPLICATE)
        fr = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
        if overshoot(self.P[j], v) > 0:
            m = cv2.warpPerspective(np.full(src.shape[:2], 255, np.uint8), M, (W, H), flags=cv2.INTER_AREA)
            m = cv2.copyMakeBorder(m, 40, 40, 40, 40, cv2.BORDER_REPLICATE)
            m = cv2.GaussianBlur(cv2.erode(m, np.ones((15, 15))), (0, 0), 3)[40:-40, 40:-40, None] / 255.0
            img, A = self.plate
            fill = cv2.warpPerspective(img, view_matrix(v) @ np.linalg.inv(A), (W, H), borderMode=cv2.BORDER_REPLICATE)
            fr = fr * m + fill * (1 - m)
        return clean_wall(fr, src, self.P[j], v) / 255

    def frame(self, i):
        i = min(i, len(self.pos) - 1)
        v, q = view_at(i / FPS), self.pos[i]
        j = min(int(q), len(self.P) - 2); f = q - j
        fr = self.one(j, v)
        if f > 0.02:
            fr = fr * (1 - f) + self.one(j + 1, v) * f
        fr = grade(fr, self.gain[j] * (1 - f) + self.gain[j + 1] * f, v)
        fr = fr + 0.45 * (fr - cv2.GaussianBlur(fr, (0, 0), 1.1))
        fr = fr + GRAIN[i % len(GRAIN)]                  # fine grain: keeps the smooth wall from banding
        out = np.clip(fr * 255 + 0.5, 0, 255).astype(np.uint8)[..., ::-1]
        return caption(np.ascontiguousarray(out), TITLE, SUB, i / FPS - TITLE_AT)


def main(out, test=()):
    cam = Camera()
    if test:
        for i in test:
            cv2.imwrite(out.replace(".mp4", f"_t{i:03d}.png"), cam.frame(i)[..., ::-1])
        return
    n = len(cam.pos)
    print("seconds", render_reel([(SECONDS, lambda p: cam.frame(int(round(p * n))), None, None)], out))


if __name__ == "__main__":
    main(sys.argv[1], [int(a) for a in sys.argv[2:]])
