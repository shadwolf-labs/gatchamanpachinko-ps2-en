"""Title logo in English (T_TITLE TITLE_FONT00-03: full-colour 32-bit pictures, which picedit doesn't handle).

  TITLE_FONT01  科学忍者隊 / ガッチャマン  -> "SCIENCE NINJA TEAM" / "GATCHAMAN" in the logo's style: red metallic
                letters (dark red, bright band, white highlight line, dark bottom), black rim, thick yellow
                outline, black outer edge, slanted.
  TITLE_FONT00  パチスロキング!  band on the badge -> "PACHI-SLOT KING!" (yellow, black outline).
  TITLE_FONT02/03  the blurred copies used while the logo zooms in: made again from the new 00/01 with the
                same kind of horizontal blur.

  python -X utf8 tools/titlelogo.py preview OUTDIR
Used by build.py: pieces() -> {"TITLE_FONT00.TM2": bytes, ...} for DATA/T_TITLE.MMA.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import mma  # noqa: E402
import tim2  # noqa: E402
from game import local_path  # noqa: E402

ARC = "DATA/T_TITLE.MMA"
FONTS = "C:/Windows/Fonts"
BIG = os.path.join(FONTS, "impact.ttf")
SMALL = os.path.join(FONTS, "ariblk.ttf")
S = 4      # supersampling


def originals():
    data = open(local_path(ARC), "rb").read()
    return data, {e["name"]: blob for e, blob in mma.pieces(data)}


def to_rgba(blob):
    return tim2.rgba(blob, tim2.parse(blob)[0]).copy()


def put_rgba(blob, rgba):
    """Same TIM2 with new 32-bit pixels (PS2 alpha 0..0x80)."""
    p = tim2.parse(blob)[0]
    assert p["img_type"] == 3
    a = rgba.astype(np.uint16).copy()
    a[..., 3] = (a[..., 3] + 1) // 2
    out = bytearray(blob)
    raw = a.astype(np.uint8).tobytes()
    out[p["img_off"]:p["img_off"] + len(raw)] = raw
    return bytes(out)


def text_mask(text, font, size, w, h, slant=0.0, squeeze=1.0, track=0):
    """Supersampled mask (h*S x w*S) of text filling the box, slanted to the right."""
    f = ImageFont.truetype(font, size * S)
    chars = [(c, f.getbbox(c)) for c in text]
    tw = sum(f.getlength(c) for c in text) + track * S * (len(text) - 1)
    asc, desc = f.getmetrics()
    im = Image.new("L", (int(tw) + 40 * S, asc + desc + 20 * S), 0)
    d = ImageDraw.Draw(im)
    x = 20 * S
    for c, _ in chars:
        d.text((x, 10 * S), c, font=f, fill=255)
        x += f.getlength(c) + track * S
    im = im.crop(im.getbbox())
    im = im.resize((int(im.width * squeeze), im.height), Image.LANCZOS)
    if slant:
        sh = int(im.height * slant)
        im = im.transform((im.width + sh, im.height), Image.AFFINE, (1, slant, -sh, 0, 1, 0), Image.BICUBIC)
    return im


def fit(mask, box_w, box_h):
    r = min(box_w * S / mask.width, box_h * S / mask.height)
    return mask.resize((max(1, int(mask.width * r)), max(1, int(mask.height * r))), Image.LANCZOS)


def grow(m, px):
    return m.filter(ImageFilter.MaxFilter(2 * px * S + 1)) if px else m


def compose(layers, size):
    """layers: list of (mask L image at S scale, colour array HxWx3 at S scale or rgb tuple), bottom first."""
    W, H = size
    out = np.zeros((H * S, W * S, 4), np.float32)
    for m, col in layers:
        a = np.asarray(m, np.float32)[..., None] / 255
        c = np.broadcast_to(np.asarray(col, np.float32), (H * S, W * S, 3)) if np.ndim(col) == 1 or \
            isinstance(col, tuple) else col
        out[..., :3] = out[..., :3] * (1 - a) + c * a
        out[..., 3:] = out[..., 3:] * (1 - a) + 255 * a
    im = Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")
    return np.asarray(im.resize((W, H), Image.LANCZOS))


def place(mask, W, H, x, y):
    canvas = Image.new("L", (W * S, H * S), 0)
    canvas.paste(mask, (int(x * S), int(y * S)))
    return canvas


def red_metal(y0, y1, W, H):
    """Vertical gradient of the original letters: dark red top, bright orange-red band, white line, dark."""
    ys = (np.arange(H * S) / S - y0) / max(1, y1 - y0)
    stops = [(0.0, (90, 0, 0)), (0.30, (200, 20, 10)), (0.48, (255, 120, 60)), (0.52, (255, 235, 220)),
             (0.56, (255, 90, 40)), (0.80, (190, 10, 10)), (1.0, (70, 0, 0))]
    col = np.zeros((H * S, 3), np.float32)
    for i in range(3):
        col[:, i] = np.interp(ys, [s for s, _ in stops], [c[i] for _, c in stops])
    return np.broadcast_to(col[:, None, :], (H * S, W * S, 3))


def blue_metal(y0, y1, W, H):
    ys = (np.arange(H * S) / S - y0) / max(1, y1 - y0)
    stops = [(0.0, (120, 220, 255)), (0.5, (30, 130, 255)), (1.0, (10, 60, 200))]
    col = np.zeros((H * S, 3), np.float32)
    for i in range(3):
        col[:, i] = np.interp(ys, [s for s, _ in stops], [c[i] for _, c in stops])
    return np.broadcast_to(col[:, None, :], (H * S, W * S, 3))


def logo01(W=464, H=128):
    big = fit(text_mask("GATCHAMAN", BIG, 90, W, H, slant=0.22, squeeze=1.0, track=2), W - 24, 84)
    bx, by = (W - big.width / S) / 2 + 2, H - 10 - big.height / S
    m = place(big, W, H, bx, by)
    small = fit(text_mask("SCIENCE NINJA TEAM", SMALL, 20, W, H, slant=0.15, squeeze=0.9), 250, 20)
    sx, sy = W - 14 - small.width / S, 4
    ms = place(small, W, H, sx, sy)
    y0, y1 = by, by + big.height / S
    return compose([
        (grow(m, 7), (0, 0, 0)),             # black outer edge
        (grow(m, 5), (255, 220, 0)),         # thick yellow outline
        (grow(m, 2), (20, 0, 0)),            # dark rim
        (m, red_metal(y0, y1, W, H)),
        (grow(ms, 2), (255, 255, 255)),      # white edge of the blue words
        (grow(ms, 1), (0, 30, 90)),
        (ms, blue_metal(sy, sy + small.height / S, W, H)),
    ], (W, H))


def logo00(orig):
    """Badge: erase the Japanese band and write PACHI-SLOT KING! (the small English line under it stays)."""
    H, W = orig.shape[:2]
    out = orig.copy().astype(np.float32)
    # band behind the katakana: rows ~16..30 (at this picture's scale), dark brown-black bar
    y0, y1, x0, x1 = 31, 60, 10, 182
    band = np.zeros((H, W), bool)
    band[y0:y1, x0:x1] = True
    out[band, :3] = out[band, :3] * 0.0 + np.array([40, 22, 10])
    out[band, 3] = np.maximum(out[band, 3], 255)
    for yy in (y0, y1 - 1):                                    # gold rims, like the badge's edge
        out[yy, x0:x1, :3] = (230, 170, 40)
    out[y0 + 1, x0:x1, :3] = (120, 70, 10)
    out[y1 - 2, x0:x1, :3] = (120, 70, 10)
    t = fit(text_mask("PACHI-SLOT KING!", SMALL, 16, W, H, slant=0.18, squeeze=0.9), x1 - x0 - 6, y1 - y0 - 1)
    m = place(t, W, H, x0 + (x1 - x0 - t.width / S) / 2, y0 + (y1 - y0 - t.height / S) / 2)
    ys = (np.arange(H * S) / S - y0) / (y1 - y0)
    col = np.zeros((H * S, 3), np.float32)
    for i, (a, b) in enumerate(((255, 200), (250, 140), (120, 0))):
        col[:, i] = a + (b - a) * ys.clip(0, 1)
    layer = compose([(grow(m, 1), (0, 0, 0)), (m, np.broadcast_to(col[:, None, :], (H * S, W * S, 3)))], (W, H))
    a = layer[..., 3:4].astype(np.float32) / 255
    out[..., :3] = out[..., :3] * (1 - a) + layer[..., :3] * a
    out[..., 3:] = np.maximum(out[..., 3:], layer[..., 3:])
    return out.clip(0, 255).astype(np.uint8)


def blurred(sharp, like):
    """Make the zoom copy: horizontal motion blur + glow roughly like the original copy `like`."""
    im = Image.fromarray(sharp, "RGBA")
    k = 9
    arr = np.asarray(im, np.float32)
    pad = np.pad(arr, ((0, 0), (k, k), (0, 0)), mode="edge")
    acc = sum(pad[:, k + d:k + d + arr.shape[1]] for d in range(-k, k + 1)) / (2 * k + 1)
    acc[..., :3] = np.minimum(255, acc[..., :3] * 1.15)
    return acc.clip(0, 255).astype(np.uint8)


def pieces():
    data, src = originals()
    o0 = to_rgba(src["TITLE_FONT00.TM2"])
    n0 = logo00(o0)
    n1 = logo01()
    return {
        "TITLE_FONT00.TM2": put_rgba(src["TITLE_FONT00.TM2"], n0),
        "TITLE_FONT01.TM2": put_rgba(src["TITLE_FONT01.TM2"], n1),
        "TITLE_FONT02.TM2": put_rgba(src["TITLE_FONT02.TM2"], blurred(n0, to_rgba(src["TITLE_FONT02.TM2"]))),
        "TITLE_FONT03.TM2": put_rgba(src["TITLE_FONT03.TM2"], blurred(n1, to_rgba(src["TITLE_FONT03.TM2"]))),
    }


def main(argv):
    if argv and argv[0] == "preview":
        os.makedirs(argv[1], exist_ok=True)
        for name, blob in pieces().items():
            rgba = to_rgba(blob)
            bg = Image.new("RGBA", (rgba.shape[1], rgba.shape[0]), (40, 60, 150, 255))
            bg.alpha_composite(Image.fromarray(rgba, "RGBA"))
            bg.resize((bg.width * 2, bg.height * 2), Image.LANCZOS).save(os.path.join(argv[1], name + ".png"))
        print("->", argv[1])
    else:
        print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
