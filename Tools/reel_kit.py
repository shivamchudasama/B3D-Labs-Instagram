"""B3D Labs reel kit: 1080x1920 H.264 reels with the house caption style and the STANDARD end card.

The end card (last 3 s of every reel) is a brand standard, fixed on 2026-12-11 from the KeyCase reel:
light grey #F6F6F6 background, black B3D cube logo (420 px), "B3D LABS", the tagline and the red
"DM us to order yours". Don't change end_card(); reels should call it, or use Standards/reel_end_card.png.
"""
import os, subprocess
import numpy as np, cv2, imageio_ffmpeg
from PIL import Image, ImageOps, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOGO = os.path.join(ROOT, "Contents", "B3D_Labs_DP.png")
W, H, FPS, XF = 1080, 1920, 30, 0.4
END_CARD_SECONDS = 3.0
FB = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 64)
FS = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 40)


def ease(t):
    return t * t * (3 - 2 * t)


def view(a, cx, cy, vw):
    """Crop a 9:16 window of width vw centred near (cx, cy), clamped to the image, resized to W x H."""
    h, w = a.shape[:2]
    vh = vw * H / W
    x0 = min(max(cx - vw / 2, 0), w - vw)
    y0 = min(max(cy - vh / 2, 0), h - vh)
    M = np.float32([[W / vw, 0, -x0 * W / vw], [0, H / vh, -y0 * H / vh]])
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def caption(frame, title, sub, t, top=230):
    """House caption: dark rounded pill in the upper third with a red accent bar, fading/sliding in."""
    if not title:
        return frame
    k = ease(min(max((t - 0.25) / 0.45, 0), 1))
    if k <= 0:
        return frame
    im = Image.fromarray(frame).convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    tb = d.textbbox((0, 0), title, font=FB)
    sb = d.textbbox((0, 0), sub, font=FS) if sub else (0, 0, 0, 0)
    bw = max(tb[2], sb[2]) + 80
    bh = (tb[3] - tb[1]) + ((sb[3] - sb[1]) + 22 if sub else 0) + 90
    x0 = (W - bw) // 2
    y0 = int(top + 30 * (1 - k))
    a = int(255 * k)
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 28, fill=(12, 12, 14, int(150 * k)))
    d.rectangle((W // 2 - 40, y0 + 18, W // 2 + 40, y0 + 24), fill=(235, 35, 45, a))
    d.text(((W - tb[2]) // 2, y0 + 50 - tb[1]), title, font=FB, fill=(255, 255, 255, a))
    if sub:
        d.text(((W - sb[2]) // 2, y0 + 50 + (tb[3] - tb[1]) + 22 - sb[1]), sub, font=FS,
               fill=(225, 225, 230, a))
    return np.array(Image.alpha_composite(im, ov).convert("RGB"))


def end_card():
    """STANDARD end card. Identical for every reel; do not edit."""
    bg = np.full((H, W, 3), 246, np.uint8)
    im = Image.fromarray(bg)
    logo = Image.open(LOGO).convert("L").resize((420, 420), Image.LANCZOS)
    mask = ImageOps.invert(logo)
    ink = Image.new("RGB", logo.size, (20, 20, 22))
    im.paste(ink, ((W - 420) // 2, 560), mask)
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 92)
    for txt, f, y, col in [("B3D LABS", big, 1030, (20, 20, 22)),
                           ("Custom 3D-printed car accessories", FS, 1160, (90, 90, 95)),
                           ("DM us to order yours", FB, 1290, (225, 30, 40))]:
        b = d.textbbox((0, 0), txt, font=f)
        d.text(((W - b[2]) // 2, y), txt, font=f, fill=col)
    return np.array(im)


def render_reel(scenes, out, stills=(), cuts=()):
    """scenes: list of (seconds, frame_fn(p in 0..1), title, subtitle). The standard end card is appended.
    Crossfades of XF s between scenes, fade in from black. Saves JPEG stills at the frame numbers given.
    cuts: indices of scenes that end in a hard cut instead of a crossfade."""
    card = end_card()
    scenes = list(scenes) + [(END_CARD_SECONDS, lambda p: card, None, None)]
    writer = imageio_ffmpeg.write_frames(out, (W, H), fps=FPS, codec="libx264", pix_fmt_out="yuv420p",
                                         quality=8, macro_block_size=8,
                                         output_params=["-movflags", "+faststart", "-profile:v", "high"])
    writer.send(None)

    def render(i, t):
        dur, fn, title, sub = scenes[i]
        return caption(fn(min(t / dur, 1)), title, sub, t)

    n = 0
    for i, (dur, *_) in enumerate(scenes):
        for f in range(int(round(dur * FPS))):
            t = f / FPS
            fr = render(i, t)
            tail = dur - t
            if i + 1 < len(scenes) and tail < XF and i not in cuts:
                k = ease(1 - tail / XF)
                fr = (fr * (1 - k) + render(i + 1, 0.0) * k).astype(np.uint8)
            if i == 0 and t < 0.3:
                fr = (fr * (t / 0.3)).astype(np.uint8)
            writer.send(np.ascontiguousarray(fr))
            n += 1
            if n in stills:
                Image.fromarray(fr).save(out.replace(".mp4", f"_f{n:03d}.jpg"), quality=88)
    writer.close()
    return n / FPS


VIDEO_OUT = ["-c:v", "libx264", "-preset", "slow", "-crf", "19", "-profile:v", "high", "-pix_fmt", "yuv420p"]


def compress(video, out):
    """Final delivery encode of a silent reel (about 10 MB for 18 s)."""
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", video, *VIDEO_OUT, "-an", "-movflags", "+faststart", out],
                   check=True)


def mux(video, wav, out, lufs=-14):
    """Add music to a silent master: delivery encode, loudness-normalised to Instagram's -14 LUFS, AAC 192 kbps."""
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    *VIDEO_OUT, "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=7", "-ar", "44100",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)


if __name__ == "__main__":  # regenerate the standard end card PNG
    os.makedirs(os.path.join(ROOT, "Standards"), exist_ok=True)
    Image.fromarray(end_card()).save(os.path.join(ROOT, "Standards", "reel_end_card.png"))
    print("wrote Standards/reel_end_card.png")
