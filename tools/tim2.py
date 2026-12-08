"""TIM2 pictures (*.TM2, the standard PS2 format): read to RGBA, write back (same layout), PNG export.

  python -X utf8 tools/tim2.py info FILE.TM2
  python -X utf8 tools/tim2.py png FILE.TM2 OUT.png
  python -X utf8 tools/tim2.py dir INDIR OUTDIR        (every *.TM2 under INDIR -> OUTDIR/*.png)

Needs Pillow + numpy (run without -I). Alpha: PS2 0..0x80 -> PNG 0..255.
"""
import os
import struct
import sys

import numpy as np


def _csm1(n):
    """Index order of a CSM1 256-colour palette (blocks of 8 swapped in each group of 32)."""
    idx = np.arange(n)
    if n == 256:
        g = idx.reshape(8, 4, 8).copy()
        g[:, [1, 2]] = g[:, [2, 1]]
        idx = g.reshape(-1)
    return idx


def parse(data):
    if data[:4] != b"TIM2":
        raise ValueError("not TIM2")
    ver, fmt, count = struct.unpack_from("<BBH", data, 4)
    pos = 16 if fmt == 0 else 128
    pics = []
    for _ in range(count):
        (total, clut_size, img_size, hdr_size, clut_colors, pic_fmt, mips, clut_type, img_type,
         w, h) = struct.unpack_from("<IIIHHBBBBHH", data, pos)
        p = {"pos": pos, "total": total, "clut_size": clut_size, "img_size": img_size, "hdr_size": hdr_size,
             "clut_colors": clut_colors, "clut_type": clut_type, "img_type": img_type, "w": w, "h": h,
             "mips": mips, "img_off": pos + hdr_size, "clut_off": pos + hdr_size + img_size}
        pics.append(p)
        pos += total
    return pics


def _colors(raw, kind):
    """kind 1 = 16-bit, 2 = 24-bit, 3 = 32-bit -> (N,4) uint8 RGBA (alpha 0..255)."""
    if kind == 3:
        c = np.frombuffer(raw, np.uint8).reshape(-1, 4).copy()
        c[:, 3] = np.minimum(255, c[:, 3].astype(int) * 2)
        return c
    if kind == 2:
        c = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        return np.concatenate([c, np.full((len(c), 1), 255, np.uint8)], 1)
    v = np.frombuffer(raw, "<u2").astype(np.uint32)
    r, g, b = (v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3
    a = np.where(v & 0x8000, 255, 0)
    return np.stack([r, g, b, a], 1).astype(np.uint8)


def palette(data, p):
    if not p["clut_colors"]:
        return None
    kind = p["clut_type"] & 0x3F
    bpp = {1: 2, 2: 3, 3: 4}[kind]
    raw = data[p["clut_off"]:p["clut_off"] + p["clut_colors"] * bpp]
    pal = _colors(raw, kind)
    if not (p["clut_type"] & 0x80) and p["img_type"] == 5:
        pal = pal[_csm1(len(pal))] if len(pal) == 256 else pal
    return pal


def rgba(data, p):
    w, h, t = p["w"], p["h"], p["img_type"]
    raw = data[p["img_off"]:p["img_off"] + p["img_size"]]
    if t in (1, 2, 3):
        bpp = {1: 2, 2: 3, 3: 4}[t]
        return _colors(raw[:w * h * bpp], t).reshape(h, w, 4)
    pal = palette(data, p)
    if t == 5:
        ix = np.frombuffer(raw[:w * h], np.uint8)
    elif t == 4:
        b = np.frombuffer(raw[:(w * h + 1) // 2], np.uint8)
        ix = np.stack([b & 15, b >> 4], 1).reshape(-1)[:w * h]
    else:
        raise ValueError("image type %d" % t)
    return pal[ix].reshape(h, w, 4)


def indices(data, p):
    w, h, t = p["w"], p["h"], p["img_type"]
    raw = data[p["img_off"]:p["img_off"] + p["img_size"]]
    if t == 5:
        return np.frombuffer(raw[:w * h], np.uint8).reshape(h, w).copy()
    b = np.frombuffer(raw[:(w * h + 1) // 2], np.uint8)
    return np.stack([b & 15, b >> 4], 1).reshape(-1)[:w * h].reshape(h, w)


def to_png(data, out):
    from PIL import Image
    pics = parse(data)
    imgs = [rgba(data, p) for p in pics]
    if len(imgs) == 1:
        Image.fromarray(imgs[0], "RGBA").save(out)
    else:
        for i, im in enumerate(imgs):
            Image.fromarray(im, "RGBA").save(out.replace(".png", "_%d.png" % i))


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "info":
        data = open(argv[1], "rb").read()
        for p in parse(data):
            print(p)
    elif argv[0] == "png":
        to_png(open(argv[1], "rb").read(), argv[2])
    elif argv[0] == "dir":
        n = bad = 0
        for dp, _, fs in os.walk(argv[1]):
            for f in fs:
                if not f.upper().endswith(".TM2"):
                    continue
                rel = os.path.relpath(os.path.join(dp, f), argv[1])
                out = os.path.join(argv[2], os.path.splitext(rel)[0] + ".png")
                os.makedirs(os.path.dirname(out), exist_ok=True)
                try:
                    to_png(open(os.path.join(dp, f), "rb").read(), out)
                    n += 1
                except Exception as e:  # noqa: BLE001
                    bad += 1
                    print("skip", rel, e)
        print(n, "pictures,", bad, "skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
