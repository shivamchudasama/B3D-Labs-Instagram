"""World Tour 5-in-1 reel (silent, 19.3 s): opening spin, the moves, two photos, end card.

    python Tools/products/world_tour_reel.py <silent.mp4>
    python Tools/products/world_tour_reel.py --cover               # only the cover image (from IMG_3047)
    python Tools/products/world_tour_reel.py --shots 0 3           # render only these shots, for checking

Cuts land on the beats of world_tour_music.py (96 BPM). Steadying and grading come from
extra_swirl_reel.py, but nothing is bent: the garden stays where it was filmed and the toy moves as the hand moved it
(smooth=0.05). Smoothing the toy's path or merging frames made the bench and garden behind it look watery.
Before that, the two halves of the globe are lined up in every frame (world_tour_globe.py), except in the shot that
shows them being twisted. Coordinates are on a 540x960 frame.

The clips are not in the repo (people's voices in the background); they stay in Contents/World_Tour_5-in-1.
"""
import glob, hashlib, inspect, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2, imageio_ffmpeg
from PIL import Image
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import extra_swirl_reel as er
import world_tour_carousel as car
import world_tour_globe as wg
from extra_swirl_reel import Player
from world_tour_carousel import true_reds
from reel_kit import ROOT, W, H, FPS, caption, ease, render_reel, view

SRC = os.path.join(ROOT, "Contents", "World_Tour_5-in-1")
BEAT = 60 / 96
WIDE = 1350                    # working width of the 4K clips
er.CREAM = (2.5, 16.0)

# as in extra_swirl_reel; globe: its pose in the middle frame; turn: degrees the lower half goes east;
# white: clip, second and box of the cream that sets exposure and white balance
GARDEN = ("IMG_3029", 5.6, (95, 418, 165, 470), 80)
SHOTS = [
    dict(clip="IMG_3037", t=0.0, beats=4, smooth=0.05, turn=31, dim=105, spinning=True, lost=(22, 33, 45, 46, 57, 67, 74, 75), globe=(267, 433, 142, -0.396, -0.818), toy=(50, 140, 380, 800),
         rigid=[(84, 226), (110, 152), (199, 152), (246, 236), (236, 294), (157, 310), (110, 383), (120, 498), (183, 577), (356, 582), (304, 624), (304, 718), (314, 792), (157, 771), (173, 614), (73, 519), (52, 362), (94, 310)],
         hand=[(40, 140), (420, 140), (560, 280), (560, 860), (100, 860), (40, 700)], view=((0, 0, 540), (10, 22, 516)), white=("IMG_3037", 1.25, (245, 305, 360, 350), 80)),
    dict(clip="IMG_3029", t=2.47, room=(200, 70, 540, 270), beats=3, smooth=0.05, turn=31, spinning=True, lost=(16, 22, 28, 37, 44, 45), globe=(245, 511, 104, 0.21, -0.93), toy=(130, 290, 440, 820),
         rigid=[(270, 299), (337, 299), (348, 357), (369, 375), (403, 446), (409, 540), (383, 624), (351, 687), (383, 755), (383, 813), (267, 821), (262, 739), (257, 687), (314, 666), (372, 593), (390, 519), (367, 435), (314, 404), (252, 378)],
         hand=[(120, 280), (450, 280), (460, 700), (420, 860), (280, 1000), (-20, 1000), (-20, 640), (120, 600)], view=((6, 40, 500), (14, 70, 470)), white=GARDEN),
    dict(clip="IMG_3029", t=4.35, room=(200, 70, 540, 190), beats=4, smooth=0.05, turn=31, sea=[(-90, 6, -60, -4)], globe=(158, 496, 96.5, 0.21, -0.93), toy=(50, 290, 330, 770),
         rigid=[(157, 304), (236, 304), (246, 372), (210, 404), (246, 446), (252, 561), (262, 624), (291, 703), (288, 739), (194, 762), (189, 671), (110, 614), (65, 519), (65, 477), (94, 414), (157, 399)],
         hand=[(40, 280), (340, 280), (430, 420), (420, 640), (330, 800), (240, 1000), (-20, 1000), (-20, 560)], view=((0, 70, 470), (0, 48, 492)), white=GARDEN),
    dict(clip="IMG_3029", t=0.0, room=(200, 70, 540, 280), beats=4, smooth=0.05, turn=0, globe=None, toy=(140, 290, 440, 800),
         rigid=[(246, 299), (325, 299), (337, 362), (383, 414), (407, 498), (390, 603), (356, 655), (393, 729), (388, 781), (199, 786), (194, 729), (225, 703), (314, 614), (362, 582), (383, 509), (356, 435), (283, 399), (246, 383)],
         hand=[(120, 260), (450, 280), (460, 700), (420, 860), (300, 1000), (-20, 1000), (-20, 240)], view=((14, 60, 480), (24, 90, 450)), white=GARDEN),
    dict(clip="IMG_3029", t=7.20, room=(0, 75, 180, 330), beats=3, smooth=0.05, turn=31, sea=[(-90, 6, -60, -4)], globe=(209, 358, 105, 0.28, -0.94), toy=(90, 120, 410, 660),
         rigid=[(215, 137), (299, 131), (309, 194), (356, 173), (393, 205), (367, 278), (372, 362), (335, 467), (314, 514), (162, 514), (136, 446), (103, 362), (110, 289), (157, 247), (210, 226)],
         hand=[(90, 120), (420, 120), (430, 560), (380, 720), (260, 1000), (-20, 1000), (-20, 380)], view=((8, 0, 500), (14, 8, 470)), white=GARDEN),
    dict(photo="by_the_pool", beats=4, path=((0.47, 0.50, 0.74), (0.47, 0.485, 0.64))),
    dict(photo="in_the_garden", beats=4, path=((0.46, 0.50, 0.66), (0.46, 0.50, 0.75))),
]
TEXT = [("The whole world, in your palm.", "World Tour · B3D Labs"), ("1 · Spin the globe", None), ("2 · Slide the slider", None),
        ("3 · Twist the halves", None), ("4 · Turn the ring", None), (None, None),
        ("No passport needed.", "Designed & 3D printed in-house at B3D Labs")]


def frame_counts():
    """Frames per shot, rounded so that every cut stays on its beat."""
    b = np.cumsum([0] + [s["beats"] for s in SHOTS])
    return np.diff(np.round(b * BEAT * FPS).astype(int))


def read(clip, t, n):
    c = cv2.VideoCapture(glob.glob(os.path.join(SRC, clip + ".*"))[0])
    for _ in range(round(t * c.get(cv2.CAP_PROP_FPS))):
        c.grab()
    out = []
    while len(out) < n:
        ok, f = c.read()
        if not ok:
            break
        out.append(cv2.resize(f, (WIDE, WIDE * f.shape[0] // f.shape[1]), interpolation=cv2.INTER_AREA) if f.shape[1] > WIDE else f)
    return out


def track_toy(shot, F):
    """The toy's movement: similarities from the middle frame (as in extra_swirl_reel)."""
    G, r = [er.gray(f) for f in F], len(F) // 2
    x0, y0, x1, y1 = shot["toy"]
    box, rigid = np.zeros_like(G[0]), np.zeros_like(G[0])
    box[y0:y1, x0:x1] = 255
    cv2.fillPoly(rigid, [np.int32(shot["rigid"])], 255)
    return er.track_body(G, r, rigid, box, ((x0 + x1) / 2, (y0 + y1) / 2))


def globe_path(shot, M):
    """The globe's pose in every frame, carried along with the toy."""
    x, y, R, ax, ay = shot["globe"]
    out = []
    for m in M:
        k = np.hypot(m[0, 0], m[1, 0])
        c, s = m[0, 0] / k, m[1, 0] / k
        out.append((*(m @ [x, y, 1])[:2], R * k, c * ax - s * ay, s * ax + c * ay))
    return np.array(out)


def fit_globe(F, P):
    """Correct the globe's pose in every frame, so that it also follows the toy tipping towards the camera, which the flat
    tracking can't see. The globe as filmed is one rigid ball: its picture, unrolled, has to match that of the middle
    frame. Fingers and the slider in front of it are outvoted. F: frames; P: poses on the 540 wide frame."""
    r = len(F) // 2
    lon, lat = np.meshgrid(np.arange(-60, 61, 2.5), np.arange(-55, 66, 2.5))
    lab = [cv2.cvtColor(cv2.GaussianBlur(cv2.resize(f, (er.TW, 960), interpolation=cv2.INTER_AREA), (0, 0), 1.2).astype(np.float32) / 255, cv2.COLOR_BGR2LAB) for f in F]

    def angles(p):
        """Pose as x, y, radius, lean to the side and tip towards the camera (degrees)."""
        return np.array([*p[:3], np.degrees(np.arctan2(p[3], -p[4])), np.degrees(np.arccos(min(np.hypot(p[3], p[4]), 1)))])

    def pose(q):
        a, b = np.radians(q[3]), np.radians(q[4])
        return *q[:3], np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), 1 if b >= 0 else -1

    def look(k, q):
        """Colours of the globe's grid points for q = (*angles, turn about the axis), and which of them are in sight."""
        u, v, d = wg.project(pose(q), lon + q[5], lat)
        return cv2.remap(lab[k], u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR) * np.float32([0.7, 1, 1]), d

    flat = [np.append(angles(p), 0) for p in P]
    ref, seen = look(r, flat[r])
    use = np.clip(seen, 0, 1) * (seen > 0.12)
    out = [None] * len(F)
    out[r] = flat[r]
    for d in (1, -1):
        k = r
        while 0 <= k + d < len(F):
            n = k + d
            q = flat[n] + out[k] - flat[k]                      # expected: the same correction as in the frame before
            for i in range(14):                                 # least squares in steps of about a pixel; outliers count less
                step = 0.5 if i < 9 else 0.25
                e = look(n, q)[0] - ref
                J = np.stack([(look(n, q + s)[0] - look(n, q - s)[0]).ravel() / (2 * step) for s in np.eye(6) * step], 1)
                w = np.repeat((use / (1 + ((e ** 2).sum(-1) / 64)))[..., None], 3, 2).ravel()
                q = q - np.clip(np.linalg.solve((J * w[:, None]).T @ J + np.eye(6) * 1e-2 * w.sum() * np.diag([0, 0, 1, 0, 0, 0]), (J * w[:, None]).T @ e.ravel()), -3, 3)
            out[n] = q
            k = n
    return [pose(q) for q in er.gaussian_filter1d(np.array(out), 0.6, axis=0, mode="nearest")]


def align_globe(shot, F, M):
    P, z = globe_path(shot, M), F[0].shape[1] / er.TW
    if not shot.get("spinning"):
        P = fit_globe(F, P)
    pose = lambda k: (P[k][0] * z, P[k][1] * z, P[k][2] * z, *P[k][3:])
    r, chart = len(F) // 2, None
    lit = wg.light(F[r].astype(np.float32) / 255, pose(r))
    if shot.get("spinning"):
        some = range(0, len(F), max(len(F) // 8, 1))
        lit = wg.light([F[k].astype(np.float32) / 255 for k in some], [pose(k) for k in some])
        f, speed = spin(F, pose, shot)
        chart = lambda k: (wg.south(), f[k], abs(speed[k]) * 0.5)               # the shutter is open for about half a frame
    return [(wg.realign(f.astype(np.float32) / 255, pose(k), shot["turn"], lit=lit, sea=shot.get("sea", ()), dim=shot.get("dim", 0),
                        chart=chart and chart(k)).clip(0, 1) * 255 + 0.5).astype(np.uint8) for k, f in enumerate(F)]


def spin(F, pose, shot):
    """The longitude that faces the camera in every frame, and its speed in degrees per frame. Frames where the land is
    too blurred or out of sight to tell (shot["lost"]) are filled in from their neighbours."""
    c = wg.south()
    m = np.array([wg.phase(f.astype(np.float32) / 255, pose(k), c, shot.get("dim", 0))[0] for k, f in enumerate(F)])
    return follow(m, shot["lost"])


def follow(m, lost):
    """The measured longitudes, unwrapped past 180 degrees and without the lost frames."""
    t = np.arange(len(m))
    good = ~np.isin(t, lost)
    f = np.degrees(np.unwrap(np.radians(m[good])))
    f = np.interp(t, t[good], f) if t[good][-1] == t[-1] else np.interp(t, np.append(t[good], t[-1]), np.append(f, 2 * f[-1] - f[-1 - (t[-1] - t[good][-1])]))
    f = er.gaussian_filter1d(f, 0.6, mode="nearest")
    return f, np.gradient(f)


def still(G, r, box):
    """Where the garden is in every frame, as shifts from frame r, from a box that hands and toy stay out of."""
    m = np.zeros_like(G[0])
    m[box[1]:box[3], box[0]:box[2]] = 255
    p, M, n = er.corners(G[r], m, 400), [], []
    for g in G:
        q, ok, _ = cv2.calcOpticalFlowPyrLK(G[r], g, p, None, winSize=(31, 31), maxLevel=4)
        d = (q - p)[ok[:, 0] == 1][:, 0]
        x, y = np.median(d, 0)
        M.append(np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float))
        n.append(len(d))
    return np.array(M), n


def render_video(shot, n, send):
    clip, t, box, L = shot["white"]
    gain = er.gains(dict(body=box, L=L), read(clip, t, 1), None, 0)
    grade = er.grade
    er.gains = lambda *a: gain
    er.grade = lambda f, g: true_reds(grade(f, g, 0.15, 1.02))

    def frames(shot, n):
        F = read(shot["clip"], shot["t"], n)
        M = track_toy(shot, F)
        er.track_body = lambda *a: M                            # tracked once is enough
        return align_globe(shot, F, M) if shot["turn"] else F
    er.read = frames
    er.merge = lambda center, others: center.astype(np.float32)         # merging lines the frames up on the toy: the wood behind it turns watery
    if "room" in shot:
        er.track = lambda G, r, _: still(G, r, shot["room"])
    return er.render_video(shot, n, send)


def render_photo(shot, n, send):
    a = getattr(car, shot["photo"])()[..., ::-1].astype(np.float32)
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
    cv2.setNumThreads(4)
    writer = imageio_ffmpeg.write_frames(out, (W, H), fps=FPS, codec="libx264", pix_fmt_in="bgr24", pix_fmt_out="yuv420p",
                                         macro_block_size=8, output_params=["-crf", "9", "-preset", "veryfast"])
    writer.send(None)
    info = (render_photo if "photo" in shot else render_video)(shot, n, lambda f: writer.send(np.ascontiguousarray(f)))
    writer.close()
    return f"{i} {shot.get('clip', shot.get('photo'))} {n} frames, {info}"


def part(i):
    """Where shot i is kept between runs; the name changes with its settings and with the code that renders it."""
    code = inspect.getsource(wg) + (inspect.getsource(car) + inspect.getsource(render_photo) if "photo" in SHOTS[i] else
                                    "".join(inspect.getsource(f) for f in (read, track_toy, globe_path, fit_globe, align_globe, spin, follow, still, true_reds, render_video)))
    key = hashlib.md5(f"{SHOTS[i]}{frame_counts()[i]}{code}".encode()).hexdigest()[:12]
    return os.path.join(tempfile.gettempdir(), "world_tour_shots", f"{i}_{key}.mp4")


def render_shots(which):
    files = [part(i) for i in which]
    os.makedirs(os.path.dirname(files[0]), exist_ok=True)
    todo = [(i, p) for i, p in zip(which, files) if not os.path.exists(p)]
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex:       # each shot sets up extra_swirl_reel for itself
        for (i, p), line in zip(todo, ex.map(render_shot, [i for i, _ in todo], [p + ".new.mp4" for _, p in todo])):
            os.replace(p + ".new.mp4", p)
            print(line, flush=True)
    return files


def titled(shot, play, seconds, title, sub):
    """A finished shot with its caption, set higher than usual (the toy reaches far up); clips a little brighter, like the photos."""
    lift = np.arange(256) if "photo" in shot else 255 * (np.arange(256) / 255) ** (1 / 1.14)
    lift = (lift + 0.5).astype(np.uint8)
    return lambda p: caption(cv2.LUT(play(p), lift), title, sub, p * seconds, 80)


def main(out):
    files, counts = render_shots(range(len(SHOTS))), frame_counts()
    scenes = [(n / FPS, titled(s, Player(p, n), n / FPS, *t), None, None) for s, p, n, t in zip(SHOTS, files, counts, TEXT)]
    print("seconds", render_reel(scenes, out, cuts=set(range(len(SHOTS) - 1))), "cuts at", (np.cumsum(counts) / FPS).round(2))


def cover():
    a = (car.in_the_garden() * 255).astype(np.uint8)
    a = view(a, a.shape[1] * 0.46, a.shape[0] * 0.5, a.shape[0] * W / H)
    Image.fromarray(caption(a, *TEXT[0], 9)).save(os.path.join(car.OUT, "WorldTour_reel_cover.jpg"), quality=93)


if __name__ == "__main__":
    if sys.argv[1] == "--cover":
        cover()
    elif sys.argv[1] == "--shots":
        print(*render_shots([int(v) for v in sys.argv[2:]]), sep="\n")
    else:
        main(sys.argv[1])
