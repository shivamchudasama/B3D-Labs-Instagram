"""Double Shot 5-in-1 reel (silent, 21.7 s): pull-back hook, the five fidgets, a turn, the spotlight photo, end card.

    python Tools/products/double_shot_reel.py <silent.mp4>
    python Tools/products/double_shot_reel.py --cover              # only the cover image (from IMG_2987)
    python Tools/products/double_shot_reel.py --shots 0 3          # render only these shots, for checking

Cuts land on the beats of double_shot_music.py (90 BPM). The camera is hand-held but almost still, and it is the hand that
nudges the toy. So the picture is steadied on the room behind the toy, never on the toy: that would pass every nudge on to
the background. In the pull-back the whole picture is followed and its path smoothed. The 1080p clips are merged with their aligned neighbours to clear the compression
noise; the 4K clips are sharp enough to be scaled down directly.

The clips show the toy with its cream body. When double_shot_carousel.BODY is "black", the finished shots are repainted by
double_shot_black.py as a second step (kept apart, so a change there doesn't grade the clips again).

The clips are not in the repo (voices in the background, a child's hand in one); they stay in Contents/Double_Shot_5-in-1.
"""
import glob, hashlib, inspect, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2, imageio_ffmpeg
from PIL import Image
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import double_shot_black as black
import double_shot_carousel as car
import extra_swirl_reel as er
from extra_swirl_reel import TW, Player, build, corners, fit, gains, grade, gray, merge, parts, sharpen, vignette
from reel_kit import ROOT, W, H, FPS, caption, ease, render_reel, view

SRC = os.path.join(ROOT, "Contents", "Double_Shot_5-in-1")
BEAT = 60 / 90
TH = 960
er.CREAM = (2.5, 17.5)         # Lab a, b of this toy's cream in neutral light

# t: seconds of the clip that are used (first, last); view: x, y, width at the start and the end, on a 540x960 frame;
# room: box of still background that the picture is steadied on; body: cream patch that sets exposure and white balance;
# L: its brightness
SHOTS = [
    dict(kind="pull", clip="IMG_2996", t=(0.35, 3.95), beats=4, smooth=9, view=((14, 25, 512), (4, 3, 532)), body=(190, 375, 240, 440), at=2.9, L=74),
    dict(kind="room", clip="IMG_2993", t=(1.42, 3.42), beats=3, room=(330, 70, 530, 230), view=((6, 10, 526), (14, 34, 500)), body=(350, 560, 440, 630), L=80),
    dict(kind="room", clip="IMG_2993", t=(3.92, 5.92), beats=3, room=(200, 90, 530, 230), view=((14, 34, 500), (6, 12, 524)), body=(350, 560, 440, 630), L=80),
    dict(kind="room", clip="IMG_2993", t=(6.15, 8.15), beats=3, room=(200, 90, 530, 230), view=((4, 12, 522), (4, 36, 496)), body=(365, 560, 450, 630), L=80),
    dict(kind="room", clip="IMG_2994", t=(14.15, 16.82), beats=4, room=(180, 90, 530, 230), view=((4, 14, 522), (4, 34, 500)), body=(340, 530, 420, 580), L=80),
    dict(kind="room", clip="IMG_2994", t=(0.20, 2.20), beats=3, room=(0, 60, 150, 300), view=((12, 34, 500), (12, 10, 522)), body=(320, 545, 400, 595), L=80),
    dict(kind="room", clip="IMG_2996", t=(7.95, 10.62), beats=4, room=(20, 20, 520, 200), view=((14, 90, 480), (18, 100, 456)), body=None, L=74),
    dict(kind="photo", beats=4, path=((0.505, 0.49, 0.76), (0.505, 0.466, 0.66))),
]
TEXT = [("One tiny espresso machine.", "Five ways to fidget · B3D Labs"), ("1 · Turn the dial", None), ("2 · Pull the lever", None),
        ("3 · Twist the handle", None), ("4 · Slide the tray", None), ("5 · Spin the fan", None), (None, None),
        ("All the ritual. Zero caffeine.", "3D printed in-house at B3D Labs")]


def frame_counts():
    """Frames per shot, rounded so that every cut stays on its beat."""
    b = np.cumsum([0] + [s["beats"] for s in SHOTS])
    return np.diff(np.round(b * BEAT * FPS).astype(int))


def read(clip, t0, t1):
    """Frames from t0 to t1 (seconds), at most 1.25 times the output size. Returns them and the frame rate."""
    c = cv2.VideoCapture(glob.glob(os.path.join(SRC, clip + ".*"))[0])
    fps = c.get(cv2.CAP_PROP_FPS)
    for _ in range(round(t0 * fps)):
        c.grab()
    out = []
    for _ in range(int(np.ceil((t1 - t0) * fps)) + 2):
        ok, f = c.read()
        if not ok:
            break
        out.append(cv2.resize(f, (1350, 2400), interpolation=cv2.INTER_AREA) if f.shape[1] > 1350 else f)
    return out, fps


def true_hues(f):
    """The phone shows red as pink, maroon as purple and green as teal; turn those hues back. f: BGR, 0..255 float."""
    lab = cv2.cvtColor((f / 255).clip(0, 1).astype(np.float32), cv2.COLOR_BGR2LAB)
    L, A, B = cv2.split(lab)
    C, hue = cv2.cartToPolar(A, B)                                            # 0..2 pi
    h = np.where(hue > np.pi, hue - 2 * np.pi, hue)
    ramp = lambda x, lo, hi: np.clip((x - lo) / (hi - lo), 0, 1)
    red = ramp(C, 30, 42) * ramp(h, -1.2, -0.9) * ramp(h, 0.6, 0.45)
    aim = 0.32 + 0.18 * ramp(C, 52, 64)
    h2 = h + np.maximum(aim - h, 0) * red * 0.85
    green = ramp(C, 14, 22) * ramp(hue, 2.6, 2.75) * ramp(hue, 3.7, 3.5)
    h2 = np.where(green > 0, hue + np.minimum(2.68 - hue, 0) * green * 0.85, h2)
    A, B = cv2.polarToCart(C, h2.astype(np.float32))
    return cv2.cvtColor(cv2.merge([L, A, B]), cv2.COLOR_LAB2BGR) * 255


def still(G, box):
    """Where the room is in every frame, as shifts from the middle frame. Only a shift: the camera hardly turns, and an
    angle measured on a small blurred patch would shake the rest of the picture."""
    r, m = len(G) // 2, np.zeros((TH, TW), np.uint8)
    m[box[1]:box[3], box[0]:box[2]] = 255
    p = corners(G[r], m, 400)
    M = []
    for g in G:
        q, ok, _ = cv2.calcOpticalFlowPyrLK(G[r], g, p, None, winSize=(31, 31), maxLevel=3)
        x, y = np.median((q - p)[ok[:, 0] == 1][:, 0], 0)
        M.append(np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float))
    return np.array(M)


def chain(G):
    """Camera movement as similarities from the first frame, added up from frame to frame."""
    m = np.zeros((TH, TW), np.uint8); m[20:-20, 20:-20] = 255
    M = [np.eye(3)]
    for a, b in zip(G, G[1:]):
        M.append(fit(a, b, corners(a, m, 900))[0] @ M[-1])
    return np.array(M)


def render_video(shot, n, send):
    F, fps = read(shot["clip"], *shot["t"])
    G = [gray(f) for f in F]
    c, r, sigma = (TW / 2, TH / 2), len(F) // 2, shot.get("smooth", 25)
    if shot["kind"] == "pull":
        M = chain(G)
        r = round((shot["at"] - shot["t"][0]) * fps)
    else:
        M = still(G, shot["room"])
    pad = 3 * sigma                                             # smooth, continuing the movement at both ends
    path = er.gaussian_filter1d(np.pad(parts(M, c), ((pad, pad), (0, 0)), mode="reflect", reflect_type="odd"), sigma, axis=0)[pad:-pad]
    z = F[0].shape[1] / TW
    gain = gains(shot, F, M, r) if shot["body"] else fixed_gain()
    vig = vignette()
    qy, qx = np.mgrid[0:H // 4 + 1, 0:W // 4 + 1].astype(np.float32) * 4
    fine = np.float32([[0.25, 0, 0], [0, 0.25, 0]])
    big = shot["clip"] == "IMG_2996"                           # filmed in 4K
    v0, v1 = (np.array(v, float) for v in shot["view"])
    span = min((shot["t"][1] - shot["t"][0]) * fps, len(F) - 1.001)
    for i in range(n):
        p = i / max(n - 1, 1)
        t = p * span
        k, e = min(int(round(t)), len(F) - 1), v0 + (v1 - v0) * ease(p)
        want = build([np.array([np.interp(t, np.arange(len(path)), path[:, j]) for j in range(4)])], c)[0]
        s = e[2] / W
        x, y = np.float32(e[0] + (qx + 0.5) * s - 0.5), np.float32(e[1] + (qy + 0.5) * s - 0.5)
        ux, uy = er.apply(np.linalg.inv(want), x, y)
        got = []
        near = [k] if big else [k] + [j for j in range(k - 2, k + 3) if j != k and 0 <= j < len(F)]
        for j in near:
            tx, ty = er.apply(M[j], ux, uy)
            tx, ty = (cv2.warpAffine((a + 0.5) * float(z) - 0.5, fine, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) for a in (tx, ty))
            src = F[j]
            got.append(cv2.remap(src, tx, ty, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
        out = merge(got[0], got[1:]) if len(got) > 1 else got[0].astype(np.float32)
        out = true_hues(grade(out, gain, 0.16, 0.97).clip(0, 255))
        out = sharpen(out, 0.6, 0.3) if big else sharpen(out, 1.0, 0.5)
        send((out * vig).clip(0, 255).astype(np.uint8))
    return "steadied on " + dict(pull="the whole picture", room="the room")[shot["kind"]]


def fixed_gain():
    """The turn comes from the same clip as the pull-back, so it gets the same exposure and white balance."""
    s = SHOTS[0]
    F, _ = read(s["clip"], s["at"], s["at"])
    return gains(dict(body=s["body"], L=s["L"]), F, None, 0)


def render_photo(shot, n, send):
    """A slow push-in on the spotlight photo, with black added above it for the caption."""
    a = car.spotlight()[..., ::-1].astype(np.float32)
    top = round(0.16 * a.shape[0])
    a = cv2.copyMakeBorder(a, top, 0, 0, 0, cv2.BORDER_REPLICATE)
    h, w = a.shape[:2]
    (ax, ay, aw), (bx, by, bw) = shot["path"]
    a = cv2.GaussianBlur(a, (0, 0), max(0.42 * (aw + bw) / 2 * w / W, 0.3))
    for i in range(n):
        e = ease(0.08 + 0.84 * i / max(n - 1, 1))
        cx, cy, vw = ax + (bx - ax) * e, ay + (by - ay) * e, (aw + (bw - aw) * e) * w
        s, vh = W / vw, vw * H / W
        x0, y0 = min(max(cx * w - vw / 2, 0), w - vw), min(max(cy * h - vh / 2, 0), h - vh)
        y = cv2.warpAffine(a, np.float64([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * 255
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
    return f"{i} {shot.get('clip', 'IMG_3001')} {n} frames, {info}"


def part(i):
    """Where shot i is kept between runs; the name changes with its settings and with the code that renders it."""
    used = (render_photo, render_shot) if SHOTS[i]["kind"] == "photo" else (
        read, true_hues, still, chain, render_video, fixed_gain, render_shot, gray, fit, corners, parts, build, gains, grade, sharpen, vignette, merge)
    code = "".join(inspect.getsource(f) for f in used)
    if SHOTS[i]["kind"] == "photo" and car.BODY != "cream":     # the photo is already in the chosen colour
        code += car.BODY + inspect.getsource(black) + inspect.getsource(car)
    key = hashlib.md5(f"{SHOTS[i]}{frame_counts()[i]}{er.CREAM}{code}".encode()).hexdigest()[:12]
    return os.path.join(tempfile.gettempdir(), "double_shot_shots", key + ".mp4")


def frames_of(path):
    c, out = cv2.VideoCapture(path), []
    while True:
        ok, f = c.read()
        if not ok:
            return out
        out.append(f)


def mask_part(i):
    """Where the body masks of shot i are kept."""
    key = hashlib.md5((os.path.basename(part(i)) + black.mask_code(i)).encode()).hexdigest()[:12]
    return part(i).replace(".mp4", f"_mask_{key}.npz")


def make_masks(i):
    """Find the body in every frame of a finished shot: 1 is body, 2 the dark dial plate."""
    out = mask_part(i)
    if os.path.exists(out):
        return None
    cv2.setNumThreads(3)
    ref = None
    if i in black.RIGID:
        r = black.traced()["rigid"][black.RIGID[i]]
        c = cv2.VideoCapture(part(r["shot"])); c.set(cv2.CAP_PROP_POS_FRAMES, r["frame"])
        ref = c.read()[1]
    masks, info = black.clip_masks(i, frames_of(part(i)), ref)
    at, masks = masks if i in black.RIGID else ((0, 0), masks)
    np.savez_compressed(out + ".new.npz", masks=np.array(masks, np.uint8), at=np.array(at))
    os.replace(out + ".new.npz", out)
    return f"{i} masks, {info}"


def black_part(i):
    """Where the black version of shot i is kept."""
    if SHOTS[i]["kind"] == "photo" or car.BODY == "cream":
        return part(i)
    key = hashlib.md5((os.path.basename(mask_part(i)) + inspect.getsource(black) + inspect.getsource(blacken_shot)).encode()).hexdigest()[:12]
    return part(i).replace(".mp4", f"_black_{key}.mp4")


def blacken_shot(i):
    """Repaint the body in every frame of a finished shot."""
    out = black_part(i)
    if os.path.exists(out):
        return None
    cv2.setNumThreads(3)
    c, masks = cv2.VideoCapture(part(i)), np.load(mask_part(i))
    at, masks = masks["at"], masks["masks"]
    writer = imageio_ffmpeg.write_frames(out + ".new.mp4", (W, H), fps=FPS, codec="libx264", pix_fmt_in="bgr24", pix_fmt_out="yuv420p",
                                         macro_block_size=8, output_params=["-crf", "9", "-preset", "veryfast"])
    writer.send(None)
    for m in masks:
        f = c.read()[1]
        f = black.paint_soft(f, at, m) if i in black.RIGID else black.paint_clip(f, m, 2.2)
        writer.send(np.ascontiguousarray(f))
    writer.close()
    os.replace(out + ".new.mp4", out)
    return f"{i} black"


def render_shots(which):
    os.makedirs(os.path.dirname(part(0)), exist_ok=True)
    needed = set(which) | ({1, 2, 4, 5} if car.BODY != "cream" else set())      # those hold the reference pictures
    todo = [i for i in sorted(needed) if not os.path.exists(part(i))]
    with ProcessPoolExecutor(5) as ex:
        for i, line in zip(todo, ex.map(render_shot, todo, [part(i) + ".new.mp4" for i in todo])):
            os.replace(part(i) + ".new.mp4", part(i))
            print(line, flush=True)
        if car.BODY != "cream":
            for step in (make_masks, blacken_shot):
                for line in ex.map(step, [i for i in which if SHOTS[i]["kind"] != "photo"]):
                    if line:
                        print(line, flush=True)
    return [black_part(i) for i in which]


def main(out):
    files, counts = render_shots(range(len(SHOTS))), frame_counts()
    scenes = [(n / FPS, Player(p, n), *t) for p, n, t in zip(files, counts, TEXT)]
    print("seconds", render_reel(scenes, out, cuts=set(range(len(SHOTS) - 1))), "cuts at", (np.cumsum(counts) / FPS).round(2))


def cover():
    from double_shot_carousel import OUT, front
    a = (front() * 255).astype(np.uint8)
    a = view(a, a.shape[1] * 0.46, a.shape[0] * 0.5, a.shape[0] * W / H)
    Image.fromarray(caption(a, *TEXT[0], 9)).save(os.path.join(OUT, "DoubleShot_reel_cover.jpg"), quality=93)


if __name__ == "__main__":
    if sys.argv[1] == "--cover":
        cover()
    elif sys.argv[1] == "--shots":
        print(*render_shots([int(v) for v in sys.argv[2:]]), sep="\n")
    else:
        main(sys.argv[1])
