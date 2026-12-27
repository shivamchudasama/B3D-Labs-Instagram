"""Extra Swirl 5-in-1 reel (silent, 20.5 s): hook, the five fidgets, a closing orbit and the standard end card.

    python Tools/products/extra_swirl_reel.py <silent.mp4>
    python Tools/products/extra_swirl_reel.py --cover        # only the cover image (from IMG_2967)

Cuts land on the beats of extra_swirl_music.py (96 BPM). The handheld clips are re-framed by a virtual camera that
follows the toy, so it stays steady on screen; the white balance is evened out from the toy's own cream body.
The clips themselves are not in the repo (they carry people's voices); they stay in Contents/Extra_Swirl_5-in-1.
"""
import glob, hashlib, inspect, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2, imageio_ffmpeg
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image
from reel_kit import ROOT, W, H, FPS, caption, ease, render_reel, view

SRC = os.path.join(ROOT, "Contents", "Extra_Swirl_5-in-1")
BEAT = 0.625
TW = 540                       # tracking is done on frames of this width; boxes below use these pixels
CREAM = (3.0, 19.5)            # Lab a, b of the cream filament in neutral light (as in the carousel)

# name: clip, first second, length in beats, box on the cream body in the first frame (x0, y0, x1, y1),
#       toy centre relative to that box's centre, view width at the start and end (both in tracking pixels),
#       toy centre on screen (fractions), cream brightness (Lab L)
SHOTS = [
    dict(clip="IMG_2976", t=1.45, beats=5, box=(30, 560, 230, 840), at=(60, -20), vw=(490, 420), pos=(0.52, 0.52), L=66),
    dict(clip="IMG_2970", t=1.60, beats=4, box=(330, 250, 430, 560), at=(-100, 0), vw=(440, 390), pos=(0.50, 0.50), L=57),
    dict(clip="IMG_2970", t=5.15, beats=3, box=(330, 250, 450, 560), at=(-35, 0), vw=(480, 440), pos=(0.54, 0.50), L=57),
    dict(clip="IMG_2970", t=7.22, beats=3, box=(330, 250, 450, 560), at=(-50, 10), vw=(470, 430), pos=(0.54, 0.50), L=57),
    dict(clip="IMG_2970", t=9.35, beats=4, box=(300, 280, 430, 560), at=(-45, 20), vw=(470, 450), pos=(0.57, 0.50), L=57),
    dict(clip="IMG_2970", t=12.25, beats=5, box=(200, 300, 330, 560), at=(-60, 0), vw=(430, 390), pos=(0.50, 0.52), L=57),
    dict(clip="IMG_2973", t=0.65, beats=4, box=(170, 330, 290, 640), at=(110, 60), vw=(470, 400), pos=(0.50, 0.56), L=48),
]
TEXT = [("One tiny machine.", "Five ways to fidget · B3D Labs"), ("1 · Turn the dial", None), ("2 · Pull the lever", None),
        ("3 · Twist the swirl", None), ("4 · Slide the tray", None), ("5 · Spin the fan", None),
        ("A little joy for your desk", "Designed & 3D printed in-house at B3D Labs")]


def frame_counts():
    """Frames per shot, rounded so that every cut stays on its beat."""
    b = np.cumsum([0] + [s["beats"] for s in SHOTS])
    return np.diff(np.round(b * BEAT * FPS).astype(int))


def frames(shot, n):
    c = cv2.VideoCapture(glob.glob(os.path.join(SRC, shot["clip"] + ".*"))[0])
    for _ in range(round(shot["t"] * c.get(cv2.CAP_PROP_FPS))):
        c.grab()
    for _ in range(n):
        ok, f = c.read()
        if not ok:
            return
        yield f


def analyse(shot, n):
    """Per frame: centre of the box on the toy, its scale, and the colour of the cream body inside it."""
    x0, y0, x1, y1 = shot["box"]
    q = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    lk = dict(winSize=(25, 25), maxLevel=4)
    prev, size, pos, scale, cream = None, 1.0, [], [], []
    for f in frames(shot, n):
        s = cv2.resize(f, (TW, round(f.shape[0] * TW / f.shape[1])), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
        if prev is not None:
            m = np.zeros_like(prev)
            cv2.fillConvexPoly(m, q.astype(np.int32), 255)
            a = cv2.goodFeaturesToTrack(prev, 300, 0.01, 6, mask=m)
            b, s1, _ = cv2.calcOpticalFlowPyrLK(prev, g, a, None, **lk)
            r, s2, _ = cv2.calcOpticalFlowPyrLK(g, prev, b, None, **lk)
            ok = (s1[:, 0] == 1) & (s2[:, 0] == 1) & (np.abs(a - r).max(2)[:, 0] < 0.6)
            M, _ = cv2.estimateAffinePartial2D(a[ok], b[ok], ransacReprojThreshold=1.0)
            q = cv2.transform(q[None], M)[0]
            size *= np.hypot(M[0, 0], M[1, 0])
        m = np.zeros_like(g)
        cv2.fillConvexPoly(m, q.astype(np.int32), 255)
        px = s[m > 0].astype(np.float32)
        lab = cv2.cvtColor(px[None] / 255, cv2.COLOR_BGR2LAB)[0]
        keep = (np.hypot(lab[:, 1] - 8, lab[:, 2] - 14) < 22) & (lab[:, 0] > np.percentile(lab[:, 0], 35))
        cream.append(np.median((px[keep] / 255) ** 2.2, 0) if keep.sum() > 200 else [np.nan] * 3)
        pos.append(q.mean(0)); scale.append(size); prev = g
    cream = np.array(cream)
    for c in range(3):         # bridge frames where the hand hides the body
        ok = ~np.isnan(cream[:, c])
        cream[:, c] = np.interp(np.arange(len(cream)), np.flatnonzero(ok), cream[ok, c])
    return np.array(pos), np.array(scale), cream


def balance(gain, strength=0.6):
    """Keep the exposure change but only part of the colour change, so the garden light still looks natural."""
    ev = gain @ np.float32([0.114, 0.587, 0.299])
    return ev[:, None] * (gain / ev[:, None]) ** strength


def grade(f, gain, contrast=0.16, sat=1.06):
    """White balance and exposure (linear gains, per frame), soft highlight roll-off, S-curve, saturation."""
    x = (np.arange(256) / 255) ** 2.2
    lut = np.empty((1, 256, 3), np.uint8)
    for c in range(3):
        y = x * gain[c]
        y = np.where(y > 0.45, 0.45 + 0.47 * np.tanh((y - 0.45) / 0.47), y) ** (1 / 2.2)
        y = y + contrast * (y - 0.5) * (1 - np.abs(2 * y - 1))
        lut[0, :, c] = np.clip(y * 255 + 0.5, 0, 255)
    f = cv2.LUT(f, lut)
    b = np.float32([0.114, 0.587, 0.299])
    return cv2.transform(f, np.eye(3, dtype=np.float32) * sat + (1 - sat) * b[None])


def follow(c, size, total, want, smooth):
    """Start of a view of the given size that holds the toy (at c) steady near the wanted place on screen. Where the
    source frame has no room for that, the place itself drifts slowly, so the hand shake never comes through."""
    room = 6
    place = smooth(np.clip(want, (c - total + size + room) / size, (c - room) / size), 14)
    return np.clip(c - place * size, 0, total - size)


def render_shot(i, out):
    """Stabilise, re-frame and grade one shot into a near-lossless 1080x1920 clip."""
    shot, n = SHOTS[i], int(frame_counts()[i])
    pos, scale, cream = analyse(shot, n)
    n = len(pos)
    smooth = lambda v, s: gaussian_filter1d(v, s, axis=0, mode="nearest")
    target = cv2.cvtColor(np.float32([[[shot["L"], *CREAM]]]), cv2.COLOR_LAB2BGR)[0, 0] ** 2.2
    gain = balance(smooth(target / cream, 12))
    c = smooth(pos + np.array(shot["at"]) * scale[:, None], 0.8)
    vw = shot["vw"][0] + (shot["vw"][1] - shot["vw"][0]) * ease(np.arange(n) / max(n - 1, 1))
    x0, y0 = follow(c[:, 0], vw, TW, shot["pos"][0], smooth), follow(c[:, 1], vw * H / W, TW * H / W, shot["pos"][1], smooth)
    writer = imageio_ffmpeg.write_frames(out, (W, H), fps=FPS, codec="libx264", pix_fmt_in="bgr24", pix_fmt_out="yuv420p",
                                         macro_block_size=8, output_params=["-crf", "9", "-preset", "veryfast"])
    writer.send(None)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((xx / W - 0.5) * 0.9, yy / H - 0.52) / 0.75
    vig = (1 - 0.30 * np.clip(d - 0.30, 0, 1) ** 1.4)[..., None]
    for k, f in enumerate(frames(shot, n)):
        z = f.shape[1] / TW
        s = W / (vw[k] * z)
        if s < 0.75:
            f = cv2.GaussianBlur(f, (0, 0), 0.45 / s)
        v = cv2.warpAffine(grade(f, gain[k]), np.float64([[s, 0, -x0[k] * z * s], [0, s, -y0[k] * z * s]]), (W, H),
                           flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        v = cv2.addWeighted(v, 1.35, cv2.GaussianBlur(v, (0, 0), 1.6), -0.35, 0)
        writer.send(np.ascontiguousarray((v * vig).astype(np.uint8)))
    writer.close()
    stuck = np.mean((x0 <= 0) | (x0 >= TW - vw) | (y0 <= 0) | (y0 >= (TW - vw) * H / W))
    return f"{i} {shot['clip']} {n} frames, {stuck:.0%} of them at the edge of the source"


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
    code = "".join(inspect.getsource(f) for f in (frames, analyse, balance, grade, follow, render_shot))
    key = hashlib.md5(f"{SHOTS[i]}{frame_counts()[i]}{CREAM}{code}".encode()).hexdigest()[:12]
    return os.path.join(tempfile.gettempdir(), "extra_swirl_shots", key + ".mp4")


def main(out):
    parts = [part(i) for i in range(len(SHOTS))]
    todo = [i for i, p in enumerate(parts) if not os.path.exists(p)]
    os.makedirs(os.path.dirname(parts[0]), exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for i, line in zip(todo, ex.map(render_shot, todo, [parts[i] + ".new.mp4" for i in todo])):
            os.replace(parts[i] + ".new.mp4", parts[i])
            print(line, flush=True)
    counts = frame_counts()
    scenes = [(n / FPS, Player(p, n), *t) for p, n, t in zip(parts, counts, TEXT)]
    last = len(SHOTS) - 1
    print("seconds", render_reel(scenes, out, cuts=set(range(last))), "cuts at", (np.cumsum(counts) / FPS).round(2))


def cover():
    from extra_swirl_carousel import OUT, five_in_one
    a = (five_in_one() * 255).astype(np.uint8)
    a = view(a, a.shape[1] * 0.49, a.shape[0] * 0.5, a.shape[0] * W / H)
    Image.fromarray(caption(a, *TEXT[0], 9)).save(os.path.join(OUT, "ExtraSwirl_reel_cover.jpg"), quality=93)


if __name__ == "__main__":
    cover() if sys.argv[1] == "--cover" else main(sys.argv[1])
