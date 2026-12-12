"""Kumiko Shivling: cleaned, upscaled photos shared by the carousel and the reel.

All coordinates are fractions of the photo, so full-size exports of the same shots (same names) can replace
the 640 px copies and everything rebuilds sharper with no other change.
"""
import io, os, sys
import numpy as np, cv2
from PIL import Image, ImageCms, ImageOps
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from imgkit import grade

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "Contents", "KumikoShivling")
OUT = os.path.join(ROOT, "Instagram_Draft")


def load_srgb(name):
    """Upright RGB array, converted from the iPhone's Display P3 to sRGB (what Instagram expects)."""
    im = ImageOps.exif_transpose(Image.open(os.path.join(ROOT, name)))
    icc = im.info.get("icc_profile")
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                       ImageCms.createProfile("sRGB"), outputMode="RGB")
    return np.array(im.convert("RGB"))


def upscale(a, long_side, sharpen=0.3):
    """Lanczos in 1.5x steps with a little sharpening after each, which keeps the lattice edges crisp."""
    while max(a.shape[:2]) < long_side:
        s = min(1.5, long_side / max(a.shape[:2]))
        a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
        a = cv2.addWeighted(a, 1 + sharpen, cv2.GaussianBlur(a, (0, 0), 1.3), -sharpen, 0)
    return a


def px(a, pts):
    return (np.float32(pts) * [a.shape[1], a.shape[0]]).astype(np.float32)


def heal(a, line, width):
    """Paint out a thin mark on the wall. line: points along it, width: both in fractions of the photo."""
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.polylines(m, [px(a, line).astype(np.int32)], False, 255, max(2, int(width * a.shape[1])))
    return cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)


def on_wall(a, corners, top=0, bottom=0, left=0, right=0):
    """Give the straight-on panel more wall around it. The wall's own light (a smooth gradient fitted to the
    plain wall visible around the frame) is continued outwards; the panel itself is untouched."""
    h, w = a.shape[:2]
    H, W = h + top + bottom, w + left + right
    frame = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(frame, px(a, corners).astype(np.int32), 1)
    dist = cv2.distanceTransform(1 - frame, cv2.DIST_L2, 5)      # distance from the frame, in px
    near = w * 0.008                                             # frame edge + its contact shadow
    wall = dist > near
    yy, xx = np.mgrid[0:h, 0:w]
    def basis(x, y):     # plain top-to-bottom gradient, held constant beyond the photo
        return np.stack([np.ones_like(x, float), np.clip(y / h, 0, 1)], -1)
    coef = np.linalg.lstsq(basis(xx[wall], yy[wall]), a[wall].astype(float), rcond=None)[0]
    Y, X = np.mgrid[0:H, 0:W]
    out = cv2.GaussianBlur((basis(X - left, Y - top) @ coef).astype(np.float32), (0, 0), w / 25)
    out += np.random.default_rng(1).normal(0, 1.2, (H, W, 1)).astype(np.float32)
    border = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
    k = np.clip(border / np.maximum(dist + border - near, 1), 0, 1)   # 1 at the frame, 0 at the photo's edge
    k[dist <= near] = np.clip(border[dist <= near] / 3, 0, 1)
    k = (k * k * (3 - 2 * k))[..., None]
    part = out[top:top + h, left:left + w]
    out[top:top + h, left:left + w] = a * k + part * (1 - k)
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- the five shots

PANEL = [(0.0305, 0.0325), (0.974, 0.0305), (0.9745, 0.9715), (0.0185, 0.9645)]     # frame corners, IMG_0885.jpeg
IN_ROOM = [(0.3578, 0.2625), (0.6190, 0.2625), (0.6227, 0.6040), (0.3594, 0.6047)]  # same corners, IMG_0891


def front(size=1920):
    """Straight-on shot."""
    return grade(upscale(load_srgb("IMG_0885.jpeg"), size), 1.05, 1)


def detail(size=2560):
    return grade(upscale(load_srgb("IMG_0890.jpeg"), size), 1.05, 2)


def from_right(size=2560):
    return grade(upscale(load_srgb("IMG_0888.jpeg"), size), 1.05, 2)


def from_left(size=2560):
    a = upscale(load_srgb("IMG_0889.jpeg"), size)
    pencil = [(0.1105, 0.706), (0.094, 0.760), (0.079, 0.828), (0.066, 0.872), (0.058, 0.903), (0.067, 0.916)]
    a = heal(a, pencil, 0.0115)   # pencil line on the wall, beside the bottom-left corner
    return grade(a, 1.05, 2)


def in_room(size=2560):
    """Room shot. The panel is only about 170 px wide here, so the sharper straight-on photo of the same
    panel is laid over it in exactly the same position, matched to the room's light."""
    room = upscale(load_srgb("IMG_0891.jpeg"), size, 0.08).astype(np.float32)
    src = upscale(load_srgb("IMG_0885.jpeg"), 1920)
    M = cv2.getPerspectiveTransform(px(src, PANEL), px(room, IN_ROOM))
    h, w = room.shape[:2]
    over = cv2.warpPerspective(cv2.GaussianBlur(src, (0, 0), 0.8), M, (w, h), flags=cv2.INTER_AREA).astype(np.float32)
    m = np.zeros((h, w), np.float32)
    cv2.fillConvexPoly(m, px(room, IN_ROOM).astype(np.int32), 1.0)
    inside = m > 0
    for c in range(3):   # match the room's exposure on the panel
        over[..., c] = (over[..., c] - over[..., c][inside].mean()) * 0.85 + room[..., c][inside].mean() + 8
    m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
    return grade(np.clip(room * (1 - m) + over * m, 0, 255).astype(np.uint8), 1.04, 1)
