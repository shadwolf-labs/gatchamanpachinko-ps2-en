"""Check that English drawn into pictures stays inside the original Japanese word's ink.

The game cuts each word out of its atlas with a rectangle about the size of the Japanese word (seen in PCSX2:
"New Game" drawn across the whole row showed as "New Gam"). So for every `text` op in script/pictures/*.json
this compares, inside the op's box, the bounding box of the original ink with the bounding box of the new ink.
"Ink" = pixels whose colour differs from the box's most common colour (its background).

  python -X utf8 tools/inkcheck.py [GROUP ...]      (GROUP = spec file name without .json; default all)
Prints every op whose new ink goes more than TOL px beyond the original ink (left/right/top/bottom).
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import picedit  # noqa: E402

TOL = 2


def ink_bbox(rgba, box):
    x0, y0, x1, y1 = box
    a = rgba[y0:y1, x0:x1].reshape(-1, 4)
    if not len(a):
        return None
    keys = a[:, 0].astype(np.int64) << 24 | a[:, 1].astype(np.int64) << 16 | a[:, 2].astype(np.int64) << 8 | a[:, 3]
    vals, counts = np.unique(keys, return_counts=True)
    bg = vals[counts.argmax()]
    m = (keys != bg).reshape(y1 - y0, x1 - x0)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return None
    return (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)


def check(spec, out=print):
    pic = picedit.Picture(spec["arc"], spec["pic"])
    before = np.array(pic.rgba())
    pic.apply(spec["ops"])
    after = np.array(pic.rgba())
    bad = 0
    for op in spec["ops"]:
        if "text" not in op:
            continue
        b0 = ink_bbox(before, op["box"])
        b1 = ink_bbox(after, op["box"])
        if b0 is None or b1 is None:
            continue
        over = (b0[0] - b1[0], b0[1] - b1[1], b1[2] - b0[2], b1[3] - b0[3])
        if max(over) > TOL:
            bad += 1
            out("%s %s %-34r JP ink x%d-%d y%d-%d (%dpx wide), EN x%d-%d y%d-%d (%dpx): over by L%d T%d R%d B%d" % (
                spec["arc"], spec["pic"], op["text"][:34], b0[0], b0[2], b0[1], b0[3], b0[2] - b0[0],
                b1[0], b1[2], b1[1], b1[3], b1[2] - b1[0], *over))
    return bad


def main(argv):
    files = sorted(glob.glob(os.path.join(picedit.SPEC_DIR, "*.json")))
    if argv:
        files = [f for f in files if os.path.splitext(os.path.basename(f))[0] in argv]
    total = 0
    for f in files:
        for s in json.load(open(f, encoding="utf-8")):
            total += check(s)
    print(total, "text ops wider/taller than the Japanese they replace")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
