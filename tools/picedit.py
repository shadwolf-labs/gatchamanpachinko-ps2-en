"""Picture words: English drawn into the game's TIM2 pictures (script/pictures/*.json), repacked into the
MMA archives (tools/mma.py). Adapted from Yamato game 4's picedit.

A spec file is a JSON list of edits, one per picture:
  {"arc": "SYSTEM", "pic": "MC0003.TM2", "note": "...", "ops": [OP, ...]}
  (arc = archive path under DATA without .MMA: "MENU", "GALLARY/SG_C_ETC", "P_RT/LOGO" ...)
OPs (coordinates in the picture, x0,y0,x1,y1 with x1/y1 exclusive):
  {"fill": [x0,y0,x1,y1], "color": [r,g,b] | "index": N | "from": [sx,sy]}   paint over (from = copy the block
        whose top-left is sx,sy; color = nearest palette colour; default: the picture's colour at x0-1,y0)
  {"erase": [x0,y0,x1,y1], "match": [[r,g,b], ...], "tol": 60, "grow": 1}   remove old letters by
        refilling them (and grow px around them) from the colours around (for gradients and pictures);
        optional "ellipse": [x0,y0,x1,y1] = only pixels inside that ellipse are removed
  {"text": "English", "box": [x0,y0,x1,y1], "size": 16, "color": [r,g,b], "outline": [r,g,b], "ow": 1,
   "align": "center"|"left"|"right", "font": "bold"|"mono", "squeeze": true,
   "fontfile": "Inkfree.ttf" (a Windows font instead of font), "slant": 0.2, "rotate": 10 (degrees, anticlockwise)}
        squeeze: narrow the text to the box width when it is wider (never wider than drawn)
        smooth (default true): soft edges blended into what is behind (nearest palette colours); false = hard
        Nothing is ever drawn outside the box.
Colours are matched to the picture's own palette (16 or 256 colours; nearest colour, alpha from that entry;
fully transparent entries are never chosen for drawing unless they are the background already).

  python -X utf8 tools/picedit.py preview SPEC.json OUTDIR     before/after PNGs to look at
Used by tools/build.py (apply_all).
"""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mma  # noqa: E402
import tim2  # noqa: E402
from game import ROOT, local_path  # noqa: E402

FONTS = {"bold": os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-Bold.ttf"),
         "mono": os.path.join(HERE, "from_ps1", "fonts", "DejaVuSansMono-Bold.ttf")}
SPEC_DIR = os.path.join(ROOT, "script", "pictures")
_CACHE = {}


def archive_path(arc):
    return local_path("DATA/" + arc + ".MMA")


def archive_pieces(arc):
    """{name: plain bytes} of an original archive (cached)."""
    if arc not in _CACHE:
        _CACHE[arc] = {e["name"]: b for e, b in mma.pieces(open(archive_path(arc), "rb").read())}
    return _CACHE[arc]


class Picture:
    def __init__(self, arc, name, data=None):
        self.arc, self.name = arc, name
        self.data = data if data is not None else archive_pieces(arc)[name]
        self.p = tim2.parse(self.data)[0]
        self.w, self.h = self.p["w"], self.p["h"]
        self.pal = tim2.palette(self.data, self.p)
        self.px = tim2.indices(self.data, self.p).astype(np.uint8)
        self.palrgb = self.pal[:, :3].astype(np.int32)
        self.opaque = self.pal[:, 3] > 0

    def nearest(self, rgb, alpha=255):
        """Nearest palette entry, compared premultiplied by alpha (so soft edges over a transparent
        background pick the palette's own semi-transparent entries)."""
        pa = self.pal[:, 3].astype(np.int64)
        pm = self.palrgb * pa[:, None] // 255
        want = np.array(rgb[:3], np.int64) * int(alpha) // 255
        d = ((pm - want) ** 2).sum(1) + (pa - int(alpha)) ** 2
        return int(d.argmin())

    def rgba(self):
        return Image.fromarray(self.pal[self.px], "RGBA")

    def packed(self):
        """The TIM2 file with the edited pixels (same size, same palette)."""
        d = bytearray(self.data)
        o = self.p["img_off"]
        if self.p["img_type"] == 5:
            raw = self.px.astype(np.uint8).tobytes()
        else:
            f = self.px.reshape(-1).astype(np.uint8)
            raw = (f[0::2] | (f[1::2] << 4)).astype(np.uint8).tobytes()
        d[o:o + len(raw)] = raw
        return bytes(d)

    # ------------------------------------------------------------ edits
    def fill(self, op):
        x0, y0, x1, y1 = op["fill"]
        if "from" in op:
            sx, sy = op["from"]
            self.px[y0:y1, x0:x1] = self.px[sy:sy + y1 - y0, sx:sx + x1 - x0].copy()
        else:
            if "index" in op:
                i = op["index"]
            elif "color" in op:
                i = self.nearest(op["color"])
            else:
                i = int(self.px[y0, max(0, x0 - 1)])
            self.px[y0:y1, x0:x1] = i

    def erase(self, op):
        """Remove old letters: pixels within tol of `match` (and `grow` px around them) in the box are
        refilled from the surrounding colours (repeated averaging), then matched to the palette."""
        x0, y0, x1, y1 = op["erase"]
        rgb = self.palrgb[self.px[y0:y1, x0:x1]].astype(float)
        m = np.zeros(rgb.shape[:2], bool)
        for c in op.get("match", [[0, 0, 0]]):
            m |= np.abs(rgb - np.array(c)).max(2) <= op.get("tol", 60)
        for _ in range(op.get("grow", 1)):
            g = m.copy()
            g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
            m = g
        if "ellipse" in op:           # only inside this ellipse (e.g. letters inside a ring of the same colour)
            ex0, ey0, ex1, ey1 = op["ellipse"]
            yy, xx = np.mgrid[y0:y1, x0:x1] + 0.5
            m &= ((xx - (ex0 + ex1) / 2) / ((ex1 - ex0) / 2)) ** 2 + ((yy - (ey0 + ey1) / 2) / ((ey1 - ey0) / 2)) ** 2 <= 1
        known = ~m
        for _ in range(200):
            if known.all():
                break
            acc = np.zeros_like(rgb); n = np.zeros(m.shape)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                sk = np.roll(known, (dy, dx), (0, 1)); sr = np.roll(rgb, (dy, dx), (0, 1))
                acc += sr * sk[..., None]; n += sk
            new = (~known) & (n > 0)
            rgb[new] = acc[new] / n[new][:, None]
            known |= new
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            self.px[y0 + y, x0 + x] = self.nearest(rgb[y, x])

    def text(self, op):
        x0, y0, x1, y1 = op["box"]
        bw, bh = x1 - x0, y1 - y0
        ow = op.get("ow", 1 if "outline" in op else 0)
        scale = 4
        font = op.get("fontfile") or FONTS[op.get("font", "bold")]
        if not os.path.isabs(font):
            font = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", font)
        fbig = ImageFont.truetype(font, op.get("size", 16) * scale)
        l, t, r, b = fbig.getbbox(op["text"], stroke_width=ow * scale)   # measured at 4x: nothing cut off
        W4, H4 = r - l, b - t
        tw, th = -(-W4 // scale), -(-H4 // scale)
        big = Image.new("L", (tw * scale, th * scale), 0)
        bigo = Image.new("L", (tw * scale, th * scale), 0)
        ImageDraw.Draw(big).text((-l, -t), op["text"], font=fbig, fill=255)
        if ow:
            ImageDraw.Draw(bigo).text((-l, -t), op["text"], font=fbig, fill=255,
                                      stroke_width=ow * scale, stroke_fill=255)
        if op.get("slant") or op.get("rotate"):                # brush/italic look: shear, then turn
            pad = th * scale
            for im_name in ("big", "bigo"):
                im = locals()[im_name]
                im2 = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
                im2.paste(im, (pad, pad))
                sl = op.get("slant", 0)
                im2 = im2.transform(im2.size, Image.AFFINE, (1, sl, -sl * im2.height / 2, 0, 1, 0), Image.BICUBIC)
                im2 = im2.rotate(op.get("rotate", 0), Image.BICUBIC)
                if im_name == "big":
                    big = im2
                else:
                    bigo = im2
            bb = (bigo if ow else big).getbbox() or (0, 0, 1, 1)
            big, bigo = big.crop(bb), bigo.crop(bb)
            tw, th = -(-big.width // scale), -(-big.height // scale)
            big = big.resize((tw * scale, th * scale))
            bigo = bigo.resize((tw * scale, th * scale))
        w = tw if not (op.get("squeeze", True) and tw > bw) else bw
        cov = np.array(big.resize((w, th), Image.LANCZOS)).astype(float) / 255
        ocov = np.array(bigo.resize((w, th), Image.LANCZOS)).astype(float) / 255 if ow else None
        al = op.get("align", "center")
        ox = x0 if al == "left" else x1 - w if al == "right" else x0 + (bw - w) // 2
        oy = y0 + (bh - th) // 2
        fg = np.array(op.get("color", (255, 255, 255)), float)
        smooth = op.get("smooth", True)
        layers = [(ocov, np.array(op["outline"], float))] if ow else []
        layers.append((cov, fg))
        cache = {}
        for c, col in layers:
            ys, xs = np.nonzero(c > (0.2 if smooth else 0.43))
            for y, x in zip(ys, xs):
                X, Y = x + ox, y + oy
                if not (x0 <= X < x1 and y0 <= Y < y1 and 0 <= X < self.w and 0 <= Y < self.h):
                    continue          # never outside the box
                a = 1.0 if (not smooth or c[y, x] > 0.8) else c[y, x]
                bg = self.pal[self.px[Y, X]].astype(float)
                ba = bg[3] / 255
                al = a + (1 - a) * ba                       # "over" in straight alpha
                rgb = (a * col + (1 - a) * ba * bg[:3]) / max(al, 1e-6)
                key = tuple(np.round(rgb).astype(int)) + (int(round(al * 255)),)
                if key not in cache:
                    cache[key] = self.nearest(key[:3], key[3])
                self.px[Y, X] = cache[key]

    def apply(self, ops):
        for op in ops:
            if "fill" in op:
                self.fill(op)
            elif "erase" in op:
                self.erase(op)
            elif "text" in op:
                self.text(op)


def specs():
    out = []
    for p in sorted(glob.glob(os.path.join(SPEC_DIR, "*.json"))):
        out += json.load(open(p, encoding="utf-8"))
    return out


def apply_all(log=print):
    """-> {disc path "DATA/X.MMA": new archive bytes} for every archive with edited pictures."""
    by_arc = {}
    for s in specs():
        by_arc.setdefault(s["arc"], []).append(s)
    out = {}
    for arc, items in by_arc.items():
        new = {}
        for s in items:
            pic = Picture(arc, s["pic"])
            pic.apply(s["ops"])
            new[s["pic"]] = pic.packed()
        out["DATA/" + arc + ".MMA"] = mma.replace(open(archive_path(arc), "rb").read(), new)
        log("pictures: %s, %d edited" % (arc, len(items)))
    return out


def main(argv):
    if len(argv) < 3 or argv[0] != "preview":
        print(__doc__)
        return 2
    os.makedirs(argv[2], exist_ok=True)
    for s in json.load(open(argv[1], encoding="utf-8")):
        pic = Picture(s["arc"], s["pic"])
        before = pic.rgba()
        pic.apply(s["ops"])
        after = pic.rgba()
        both = Image.new("RGBA", (pic.w, pic.h * 2 + 4), (0, 255, 0, 255))
        both.paste(before, (0, 0))
        both.paste(after, (0, pic.h + 4))
        both.save(os.path.join(argv[2], "%s_%s.png" % (s["arc"].replace("/", "_"), os.path.splitext(s["pic"])[0])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
