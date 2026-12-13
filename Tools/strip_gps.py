"""Blank the location in photos and videos before committing them (the repo is public).

    python Tools/strip_gps.py Contents/SomeProduct        # fix files in place
    python Tools/strip_gps.py --check Contents            # only list files that still carry a location

Works on JPEG and HEIC: the GPS entries inside the EXIF block are overwritten with zeros, so the file
size, the pixels, and all other metadata (date, camera, orientation) stay byte-for-byte the same.
Works on MOV and MP4 too: the coordinates in the file's metadata (moov) are overwritten with spaces.
"""
import os, re, struct, sys

EXTS = (".jpg", ".jpeg", ".heic")
VIDEO = (".mov", ".mp4", ".m4v")
ISO6709 = re.compile(rb"[+-]\d{2}\.\d{2,}[+-]\d{3}\.\d{2,}(?:[+-]\d+(?:\.\d+)?)?/?")     # +DD.DDDD+DDD.DDDD+alt/
SIZES = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8, 11: 4, 12: 8}


def blank_gps(buf):
    """Zero every GPS IFD in buf (a bytearray). Returns the number of GPS tags removed."""
    removed, pos = 0, 0
    while (pos := buf.find(b"Exif\0\0", pos)) >= 0:
        base = pos + 6
        pos = base
        order = {b"II*\0": "<", b"MM\0*": ">"}.get(bytes(buf[base:base + 4]))
        if not order:
            continue
        u16 = lambda o: struct.unpack_from(order + "H", buf, base + o)[0]
        u32 = lambda o: struct.unpack_from(order + "I", buf, base + o)[0]
        ifd0 = u32(4)
        for i in range(u16(ifd0)):
            e = ifd0 + 2 + 12 * i
            if u16(e) != 0x8825:
                continue
            gps = u32(e + 8)
            n = u16(gps)
            for j in range(n):
                g = gps + 2 + 12 * j
                size = SIZES.get(u16(g + 2), 1) * u32(g + 4)
                if size > 4:
                    o = base + u32(g + 8)
                    buf[o:o + size] = bytes(size)
            buf[base + gps:base + gps + 2 + 12 * n] = bytes(2 + 12 * n)
            removed += n
    return removed


def blank_video(buf):
    """Blank ISO 6709 coordinates in every top-level box of a video except the media data. Returns the count."""
    removed, pos = 0, 0
    while pos + 8 <= len(buf):
        size, kind = struct.unpack_from(">I4s", buf, pos)
        if size == 1:
            size = struct.unpack_from(">Q", buf, pos + 8)[0]
        end = pos + size if size >= 8 else len(buf)
        if kind != b"mdat":
            for m in list(ISO6709.finditer(bytes(buf[pos:end]))):
                buf[pos + m.start():pos + m.end()] = b" " * len(m.group())
                removed += 1
        pos = end
    return removed


def main(args):
    check = "--check" in args
    found = 0
    for root in [a for a in args if a != "--check"]:
        files = [root] if os.path.isfile(root) else [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs]
        for path in sorted(files):
            if not path.lower().endswith(EXTS + VIDEO):
                continue
            with open(path, "rb") as fh:
                buf = bytearray(fh.read())
            if (blank_video if path.lower().endswith(VIDEO) else blank_gps)(buf):
                found += 1
                print("has GPS" if check else "cleaned", path)
                if not check:
                    with open(path, "wb") as fh:
                        fh.write(buf)
    print(f"{found} file(s) {'with a location' if check else 'cleaned'}")
    return found if check else 0


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:]) else 0)
