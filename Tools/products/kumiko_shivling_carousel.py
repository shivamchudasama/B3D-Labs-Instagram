"""Kumiko Shivling carousel: four 4:5 (1080x1350) slides into Contents/KumikoShivling/Instagram_Draft."""
import os
import kumiko_shivling_photos as k
from imgkit import to_size, finish

W, H = 1080, 1350


def crop45(a, cx, cy, w):
    """4:5 crop, w wide, centred on (cx, cy); everything in fractions of the photo."""
    ih, iw = a.shape[:2]
    cw = int(min(w * iw, ih * W / H)); ch = int(cw * H / W)
    x0 = int(min(max(cx * iw - cw / 2, 0), iw - cw)); y0 = int(min(max(cy * ih - ch / 2, 0), ih - ch))
    return a[y0:y0 + ch, x0:x0 + cw]


def save(a, name):
    finish(to_size(a, W, H), 30).save(os.path.join(k.OUT, name), quality=95)


def main():
    os.makedirs(k.OUT, exist_ok=True)
    for f in os.listdir(k.OUT):  # drop slides from earlier versions
        if f[:2].isdigit() and f.endswith(".jpg"):
            os.remove(os.path.join(k.OUT, f))
    a = k.front()
    side = int(a.shape[1] * 0.03)
    tall = int((a.shape[1] + 2 * side) * H / W) - a.shape[0]
    save(k.on_wall(a, k.PANEL, tall // 2, tall - tall // 2, side, side), "01_front.jpg")
    save(crop45(k.from_right(), 0.5, 0.5, 1), "02_from_the_right.jpg")
    save(crop45(k.from_left(), 0.5, 0.5, 1), "03_from_the_left.jpg")
    save(crop45(k.in_room(), 0.489, 0.60, 0.478), "04_in_the_room.jpg")
    print("ok")


if __name__ == "__main__":
    main()
