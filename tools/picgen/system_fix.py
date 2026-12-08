# usage: python fix.py ROOT  -- applies REPL text renames to system.json/system.tsv, re-pads texts
import json, sys, os
ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "tools"))
from picedit import FONTS
from PIL import ImageFont
REPL = json.load(open(os.path.join(os.path.dirname(__file__), "repl.json"), encoding="utf8"))
def pad(op):
    t = op["text"].rstrip(" "); size = op.get("size", 16); fn = FONTS[op.get("font", "bold")]
    t = REPL.get(t, t)
    f = ImageFont.truetype(fn, size); F = ImageFont.truetype(fn, size * 4)
    need = F.getbbox(t)[2] / 4 + 0.5
    op["text"] = t
p = os.path.join(ROOT, "script/pictures/system.json")
specs = json.load(open(p, encoding="utf8"))
def baseline_fix(op, row):
    fn = FONTS[op.get("font", "bold")]; size = op.get("size", 16)
    f = ImageFont.truetype(fn, size); A = f.getmetrics()[0]
    ow = op.get("ow", 1 if "outline" in op else 0)
    x0, y0, x1, y1 = op["box"]; bh = y1 - y0
    l, t, r, b = f.getbbox(op["text"]); th = b - t + 2 * ow
    base = y0 + (bh - th) // 2 + ow - t + A
    _, tH, _, bH = f.getbbox("H")
    ry0, ry1 = row[1], row[3]
    target = ry0 + (ry1 - ry0 - (bH - tH)) // 2 + (bH - tH)
    d = target - base
    d = max(ry0 - y0, min(ry1 - y1, d))
    op["box"] = [x0, y0 + d, x1, y1 + d]
for sp in specs:
    row = None
    for op in sp["ops"]:
        if "fill" in op: row = op["fill"]
        if "erase" in op: row = None
        if "text" in op:
            pad(op)
            bx = op["box"]
            if row and row[0] <= bx[0] and bx[2] <= row[2] and row[1] <= bx[1] and bx[3] <= row[3]:
                baseline_fix(op, row)
json.dump(specs, open(p, "w", encoding="utf8"), ensure_ascii=False, indent=1)
q = os.path.join(ROOT, "work/inventory/system.tsv")
lines = open(q, encoding="utf8").read().split("\n")
out = []
for l in lines:
    c = l.split("\t")
    if len(c) > 3 and c[3] in REPL: c[3] = REPL[c[3]]
    out.append("\t".join(c))
open(q, "w", encoding="utf8").write("\n".join(out))
