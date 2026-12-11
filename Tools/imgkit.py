"""Shared photo helpers for B3D Labs Instagram drafts (carousel 4:5 and reel 9:16)."""
import numpy as np, cv2
from PIL import Image, ImageOps, ImageFilter

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:  # HEIC sources need: python -m pip install pillow-heif
    pass


def load(path, spark=None):
    """Load any photo (HEIC/PNG/JPG) upright as an RGB array; optionally inpaint a Gemini ✦ mark."""
    a = np.array(ImageOps.exif_transpose(Image.open(path)).convert("RGB"))
    if spark:
        a = inpaint_circle(a, *spark)
    return a


def inpaint_circle(a, cx, cy, r):
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.circle(m, (cx, cy), r, 255, -1)
    return cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)


def grade(a, contrast=1.06, warm=3, lift=0.0, gamma=1.0, sat=1.0):
    f = a.astype(np.float32) / 255
    if gamma != 1.0:
        f = f ** (1 / gamma)
    f = f * 255
    f = (f - 128) * contrast + 128 + lift
    if sat != 1.0:
        g = f.mean(-1, keepdims=True)
        f = g + (f - g) * sat
    f[..., 0] += warm
    f[..., 2] -= warm
    return np.clip(f, 0, 255).astype(np.uint8)


def soft_extend(a, W, H):
    """Extend an image to aspect W:H with its own edge colour, feathered with a blur (no stretching)."""
    h, w = a.shape[:2]
    if w / h > W / H:
        nh = int(round(w * H / W)); top = (nh - h) // 2
        c = np.zeros((nh, w, 3), np.float32)
        c[:top] = a[:8].reshape(-1, 3).mean(0); c[top + h:] = a[-8:].reshape(-1, 3).mean(0)
        c[top:top + h] = a
        m = np.zeros((nh, w), np.float32); m[top:top + h] = 1
    else:
        nw = int(round(h * W / H)); left = (nw - w) // 2
        c = np.zeros((h, nw, 3), np.float32)
        c[:, :left] = a[:, :8].reshape(-1, 3).mean(0); c[:, left + w:] = a[:, -8:].reshape(-1, 3).mean(0)
        c[:, left:left + w] = a
        m = np.zeros((h, nw), np.float32); m[:, left:left + w] = 1
    out = np.clip(c, 0, 255).astype(np.uint8)
    blur = cv2.GaussianBlur(out, (0, 0), 25)
    m = np.minimum(cv2.GaussianBlur(m, (0, 0), 30) * 1.6, 1)[..., None]
    return (out * m + blur * (1 - m)).astype(np.uint8)


def to_size(a, W, H):
    return Image.fromarray(a).resize((W, H), Image.LANCZOS)


def finish(im, amount=40):
    return im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=amount, threshold=2))


STUDIO = (246, 245, 243)


def studio_white(a, lo=165, hi=228, sat_max=0.12, colour=STUDIO):
    """Push the bright, near-neutral backdrop to an even studio white; product and shadows are kept."""
    f = a.astype(np.float32)
    L = f.mean(-1)
    sat = (f.max(-1) - f.min(-1)) / np.maximum(f.max(-1), 1)
    k = np.clip((L - lo) / (hi - lo), 0, 1)
    k = k * k * (3 - 2 * k) * (sat < sat_max * 2) * np.clip((sat_max * 2 - sat) / sat_max, 0, 1)
    k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 6)[..., None]
    return np.clip(f * (1 - k) + np.array(colour, np.float32) * k, 0, 255).astype(np.uint8)


def studio_extend(a, W, H, colour=STUDIO):
    """Extend a studio-white image to W:H with the flat studio colour (seamless after studio_white)."""
    h, w = a.shape[:2]
    if w / h > W / H:
        nh = int(round(w * H / W)); top = (nh - h) // 2
        c = np.empty((nh, w, 3), np.uint8); c[:] = colour; c[top:top + h] = a
    else:
        nw = int(round(h * W / H)); left = (nw - w) // 2
        c = np.empty((h, nw, 3), np.uint8); c[:] = colour; c[:, left:left + w] = a
    return c
