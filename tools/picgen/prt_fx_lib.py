"""Helpers for prt_fx_gen.py (were in a scratch folder; kept here so the generator runs from the repo)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import picedit, inkcheck
import numpy as np
from PIL import ImageFont
OUT = os.path.join(ROOT, "script", "pictures", "prt_fx.json")
FONT = picedit.FONTS["bold"]

def bbox(arc, pic, box=None):
    p = picedit.Picture(arc, pic + ".TM2"); a = np.array(p.rgba())
    if box is None: box = (0, 0, p.w, p.h)
    return inkcheck.ink_bbox(a, box)
specs = []
SQ = []
def ent(arc, pic, note, ops):
    specs.append({"arc": "P_RT/" + arc, "pic": pic + ".TM2", "note": note, "ops": ops})
def ib(arc, pic, box=None, pad=0):
    b = bbox("P_RT/" + arc, pic, box)
    return [int(b[0]) - pad, int(b[1]) - pad, int(b[2]) + pad, int(b[3]) + pad]
def tw(text, size, ow=0):
    f = ImageFont.truetype(FONT, size * 4); l, t, r, b = f.getbbox(text, stroke_width=ow * 4)
    return -(-(r - l) // 4), -(-(b - t) // 4)
def fit(text, box, size, ow=0, minr=0.72, minsize=8):
    bw, bh = box[2] - box[0], box[3] - box[1]
    while size > minsize:
        w, h = tw(text, size, ow)
        if bw / w >= minr and h <= bh + 1:
            break
        size -= 1
    return size
def T(text, box, size, **kw):
    ow = kw.get("ow", 1 if "outline" in kw else 0)
    s = fit(text, box, size, ow, kw.pop("minr", 0.72)) if kw.pop("auto", True) else size
    w, h = tw(text, s, ow)
    SQ.append((text, s, h, round(min(1, (box[2] - box[0]) / w), 2)))
    d = {"text": text, "box": list(box), "size": s}; d.update(kw); return d
def save():
    json.dump(specs, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(specs), "entries")
    for q in SQ: print(q)

# departure board helpers (KF0004-KF0010)
_c = {}
def lightbb(i, box, thr=110):
    if i not in _c: _c[i] = picedit.Picture("P_RT/AIRPORT", "KF%04d.TM2" % i)
    p = _c[i]; x0, y0, x1, y1 = box
    rgb = p.palrgb[p.px[y0:y1, x0:x1]]
    m = (rgb.min(2) > thr) & (np.ptp(rgb, 2) < 30)
    ys, xs = np.nonzero(m)
    return [x0 + int(xs.min()), y0 + int(ys.min()), x0 + int(xs.max()) + 1, y0 + int(ys.max()) + 1]
def maxcol(i, box):
    p = _c[i]; x0, y0, x1, y1 = box
    rgb = p.palrgb[p.px[y0:y1, x0:x1]].reshape(-1, 3)
    return rgb[rgb.sum(1).argmax()].tolist()
