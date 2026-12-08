import json, sys
from PIL import ImageFont
import os as _os; ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
FONT = ROOT + '/tools/from_ps1/fonts/DejaVuSans-Bold.ttf'
WARN = []
sys.path.insert(0, ROOT + '/tools')
import numpy as np
import inkcheck, picedit
CUR = {}
_RGBA = {}
def cur(arc, pic):
    CUR['k'] = (arc, pic)
import os
ARC_OF = {}
for _a in ('GAME_MN', 'GAME_MS', 'GAME_DM'):
    for _f in os.listdir(ROOT + '/work/png/' + _a):
        ARC_OF.setdefault(_f[:-4], _a)
def jp_ink(box, tag):
    p = tag.replace('.TM2', '')
    k = (ARC_OF[p], p + '.TM2')
    if k not in _RGBA:
        _RGBA[k] = np.array(picedit.Picture(*k).rgba())
    return inkcheck.ink_bbox(_RGBA[k], box)

def gw(text, size):
    l, t, r, b = ImageFont.truetype(FONT, size * 4).getbbox(text)     # as picedit measures (4x)
    return -(-(r - l) // 4), -(-(b - t) // 4)

def styled(text, box, size, layers, align='center', bands=None, tag='', minsize=11, fit=True):
    if fit:
        ib = jp_ink(box, tag)
        x0, y0, x1, y1 = box
        box = [max(x0, int(ib[0])), max(y0, int(ib[1])), min(x1, int(ib[2])), min(y1, int(ib[3]))]
        if (box[3] - box[1]) % 2: box[3] -= 1
        om = max(l[2] for l in layers)
        while size > minsize:
            g, gh = gw(text, size)
            if (box[2] - box[0]) / (g + 2 * om) >= 0.62 and gh + 2 * om <= box[3] - box[1] - 2: break
            size -= 1
    return _styled(text, box, size, layers, align, bands, tag)

def _styled(text, box, size, layers, align='center', bands=None, tag=''):
    """layers: [(fill, outline|None, ow)] outer first. bands: [(fill, frac)] extra fill-only passes clipped to
    a centred band of the box (frac = band height / glyph height) - a symmetric sheen."""
    x0, y0, x1, y1 = box
    bw = x1 - x0
    g, gh = gw(text, size)
    # same baseline for every text: picedit centres the ink, so trim the box on one side
    f4 = ImageFont.truetype(FONT, size * 4)
    _, t, _, b = f4.getbbox(text); _, tr, _, br = f4.getbbox('Hg')
    d2 = 2 * round(((t + b) - (tr + br)) / 8)
    if d2 > 0: y0 += d2
    elif d2 < 0: y1 += d2
    om = max(l[2] for l in layers)
    s = min(1.0, bw / (g + 2 * om))
    if s < 0.6:
        WARN.append('%s %r squeeze %.2f' % (tag, text, s))
    if gh + 2 * om > y1 - y0 + 1:
        WARN.append('%s %r too tall %d > %d' % (tag, text, gh + 2 * om, y1 - y0))
    ops = []
    def one(fill, outline, ow, by0, by1):
        wi = round(s * (g + 2 * ow))
        d = round(s * (om - ow))
        if align == 'center':
            if s < 1: bx0 = x0 + (bw - wi) // 2; bx1 = bx0 + wi
            else: bx0, bx1 = x0, x1
        elif align == 'left':
            bx0 = x0 + d; bx1 = bx0 + wi if s < 1 else x1
        else:
            bx1 = x1 - d; bx0 = bx1 - wi if s < 1 else x0
        op = {"text": text, "box": [bx0, by0, bx1, by1], "size": size, "color": list(fill), "align": align}
        if outline is not None and ow:
            op["outline"] = list(outline); op["ow"] = ow
        ops.append(op)
    for fill, outline, ow in layers:
        one(fill, outline, ow, y0, y1)
    for fill, frac in (bands or []):
        h = int(round(gh * frac / 2))
        c2 = y0 + y1          # 2*centre (box height kept even)
        assert (y1 - y0) % 2 == 0, box
        cy = c2 // 2
        one(fill, None, 0, cy - h, cy + h)
    return ops

def fill(r, index=0):
    return {"fill": list(r), "index": index}

BLUE = [((0, 31, 228), (0, 0, 57), 3), ((246, 240, 215), (0, 31, 228), 2)]
ORANGE = [((214, 79, 0), (96, 1, 0), 4), ((254, 254, 254), (214, 79, 0), 3)]
PLATE = [((254, 252, 219), (182, 162, 104), 3), ((254, 252, 219), (254, 252, 219), 2), ((49, 33, 2), None, 0)]
BROWN = [((106, 28, 1), (249, 197, 1), 3), ((255, 255, 255), (106, 28, 1), 2)]

specs = []
def add(arc, pic, note, ops):
    if note.startswith('SIZE'): pass
    specs.append({"arc": arc, "pic": pic, "note": note, "ops": ops})

def centred_list(arc, pic, note, texts, pitch, xr, size, style=BLUE, align='center', y_off=0):
    cur(arc, pic)
    ops = []
    for i, t in enumerate(texts):
        if t is None: continue
        y0 = i * pitch + y_off; y1 = y0 + pitch
        ops.append(fill([xr[0], y0, xr[1], y1]))
        ops += styled(t, [xr[0], y0, xr[1], y1], size, style, align, tag=pic)
    add(arc, pic, note, ops)

exec(open(sys.argv[1], encoding='utf-8').read())
json.dump(specs, open(ROOT + '/script/pictures/game.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n'.join(WARN) or 'no warnings', len(specs), 'pictures')
