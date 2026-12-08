"""Every other copy of the title logo / brand marks in English, in the style of the title screen
(tools/titlelogo.py: red metallic "GATCHAMAN" in Impact, slanted, black rim + thick yellow outline + black edge,
blue "SCIENCE NINJA TEAM" in Arial Black above it on the right).

  P_RT/OP     OP0021   intro logo 740x282 on its flat background (hard edges, as the original)
              OP0022A  intro logo on black + copyright line: (c)タツノコプロ -> (c) TATSUNOKO PRO
              OP0023   motion-blurred frame of OP0022A: made again from the new OP0022A (horizontal blur)
  P_RT/FIRE_O G_DOORLOGO              small logo (red, black edge, no yellow outline)
              G_DOORLOGO_L/_R          silver logo on a dark splatter, split over the two doors (the halves
              G_LOGO_L_GOLD/_R_GOLD    join with R at x+160; 20-px tabs every 40 rows, see door_split)
  P_RT/BODY   T_A_03_00  cabinet top panel: old logo found by matching OP0021's outline, painted out from
                         the art around it, English logo drawn over the art
  STAFF       STF_ROGO02  (c)タツノコプロ -> (c) TATSUNOKO PRO (same as T_TITLE B_C_LOGO in title.json)

Palette pictures keep their palette: new pixels take the nearest existing colour.

  python -X utf8 tools/logos.py preview OUTDIR      before/after PNGs
  python -X utf8 tools/logos.py sizes               rebuilt archive sizes vs the originals
Used by build.py: pieces() -> {"DATA/P_RT/OP.MMA": {"OP0021.TM2": bytes, ...}, ...}.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter, ImageFont, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mma  # noqa: E402
import picedit  # noqa: E402
import tim2  # noqa: E402
from titlelogo import BIG, SMALL, FONTS, S, text_mask, fit, compose, red_metal, blue_metal  # noqa: E402

THIN = os.path.join(FONTS, "arial.ttf")


# ------------------------------------------------------------------ drawing
def growf(m, px):
    r = int(round(px * S))
    return m.filter(ImageFilter.MaxFilter(2 * r + 1)) if r > 0 else m


def place(mask, W, H, x, y):
    canvas = Image.new("L", (W * S, H * S), 0)
    canvas.paste(mask, (int(round(x * S)), int(round(y * S))))
    return canvas


def gradient(stops, y0, y1, W, H):
    ys = (np.arange(H * S) / S - y0) / max(1, y1 - y0)
    col = np.zeros((H * S, 3), np.float32)
    for i in range(3):
        col[:, i] = np.interp(ys, [s for s, _ in stops], [c[i] for _, c in stops])
    return np.broadcast_to(col[:, None, :], (H * S, W * S, 3))


SILVER = [(0.0, (70, 74, 78)), (0.30, (150, 155, 160)), (0.48, (215, 218, 220)), (0.52, (252, 252, 252)),
          (0.56, (190, 194, 197)), (0.80, (110, 118, 124)), (1.0, (40, 42, 44))]
GOLD = [(0.0, (100, 83, 19)), (0.30, (221, 173, 4)), (0.48, (252, 236, 105)), (0.52, (252, 252, 251)),
        (0.56, (249, 204, 14)), (0.80, (187, 145, 6)), (1.0, (70, 62, 12))]

STYLES = {
    # edge, outline (colour, px), rim, letters, small text (edge, rim, fill)
    "title": dict(edge=(0, 0, 0), outline=(255, 220, 0), ow=(7, 5, 2), rim=(20, 0, 0), metal="red",
                  sedge=(255, 255, 255), srim=(0, 30, 90), sfill="blue"),
    "plain": dict(edge=(0, 0, 0), outline=None, ow=(3, 0, 1.5), rim=(40, 0, 0), metal="red",
                  sedge=(0, 0, 0), srim=(0, 30, 90), sfill="blue"),
    "silver": dict(edge=(2, 2, 2), outline=(216, 218, 219), ow=(5, 3.5, 1.5), rim=(19, 19, 20), metal=SILVER,
                   sedge=(2, 2, 2), srim=(41, 42, 42), sfill=SILVER),
    "gold": dict(edge=(7, 5, 1), outline=(252, 236, 105), ow=(5, 3.5, 1.5), rim=(40, 32, 5), metal=GOLD,
                 sedge=(7, 5, 1), srim=(40, 32, 5), sfill=GOLD),
}


def logo(W, H, box, style="title"):
    """The title screen's English logo (titlelogo.logo01's 464x128 layout) scaled into box (x0,y0,x1,y1)
    of a W x H picture -> RGBA uint8 (straight alpha)."""
    st = STYLES[style]
    x0, y0, x1, y1 = box
    k = min((x1 - x0) / 464, (y1 - y0) / 128)
    ox, oy = x0 + ((x1 - x0) - 464 * k) / 2, y0 + ((y1 - y0) - 128 * k) / 2
    big = fit(text_mask("GATCHAMAN", BIG, max(12, int(90 * k)), W, H, slant=0.22, squeeze=1.0,
                        track=max(1, int(round(2 * k)))), 440 * k, 84 * k)
    bx = ox + (464 * k - big.width / S) / 2 + 2 * k
    by = oy + 128 * k - 10 * k - big.height / S
    m = place(big, W, H, bx, by)
    small = fit(text_mask("SCIENCE NINJA TEAM", SMALL, max(8, int(20 * k)), W, H, slant=0.15, squeeze=0.9),
                250 * k, 20 * k)
    sx, sy = ox + 464 * k - 14 * k - small.width / S, oy + 4 * k
    ms = place(small, W, H, sx, sy)
    gy0, gy1 = by, by + big.height / S
    e, o, r = st["ow"]
    metal = red_metal(gy0, gy1, W, H) if st["metal"] == "red" else gradient(st["metal"], gy0, gy1, W, H)
    sfill = blue_metal(sy, sy + small.height / S, W, H) if st["sfill"] == "blue" else \
        gradient(st["sfill"], sy, sy + small.height / S, W, H)
    layers = [(growf(m, e * k), st["edge"])]
    if st["outline"]:
        layers.append((growf(m, o * k), st["outline"]))
    layers += [(growf(m, r * k), st["rim"]), (m, metal),
               (growf(ms, 2 * k), st["sedge"]), (growf(ms, 1 * k), st["srim"]), (ms, sfill)]
    return compose(layers, (W, H))


def thin_text(W, H, text, box, color, size, align="right"):
    """Small light text (copyright lines) -> RGBA."""
    f = ImageFont.truetype(THIN, size * S)
    l, t, r, b = f.getbbox(text)
    im = Image.new("L", (r - l + 2 * S, b - t + 2 * S), 0)
    ImageDraw.Draw(im).text((S - l, S - t), text, font=f, fill=255)
    im = im.crop(im.getbbox())
    x0, y0, x1, y1 = box
    if im.width > (x1 - x0) * S:
        im = im.resize(((x1 - x0) * S, im.height), Image.LANCZOS)
    x = x1 - im.width / S if align == "right" else x0
    y = y0 + ((y1 - y0) - im.height / S) / 2
    return compose([(place(im, W, H, x, y), color)], (W, H))


# ------------------------------------------------------------------ palette helpers
class Pic:
    """A palette picture of an original archive (indices + palette) -> new TIM2 bytes."""

    def __init__(self, arc, name):
        self.p = picedit.Picture(arc, name)
        self.pal = self.p.pal.astype(np.int32)
        self.px = self.p.px

    def rgb(self):
        return self.pal[self.px][..., :3].astype(np.float32)

    def nearest(self, rgb, exclude=()):
        """rgb: (N,3) -> palette indices (never one of `exclude` or a colour equal to theirs)."""
        pal = self.pal[:, :3].astype(np.float32)
        ok = np.ones(len(pal), bool)
        for i in exclude:
            ok &= np.abs(pal - pal[i]).sum(1) > 0
        w = np.array([0.30, 0.59, 0.11], np.float32) * 3
        out = np.empty(len(rgb), np.int64)
        for s in range(0, len(rgb), 4096):
            d = (((rgb[s:s + 4096, None, :] - pal[None]) ** 2) * w).sum(2)
            d[:, ~ok] = 1e12
            out[s:s + 4096] = d.argmin(1)
        return out

    def put_hard(self, layer, bg_index, where=None):
        """Logo over a flat keyed background with hard edges (as the originals): alpha >= 50% -> nearest
        colour (never the background colour), else the background index."""
        a = layer[..., 3] >= 128
        if where is not None:
            a &= where
        ys, xs = np.nonzero(a)
        self.px[ys, xs] = self.nearest(layer[ys, xs, :3].astype(np.float32), exclude=(bg_index,))

    def put_soft(self, base_rgb, layer, changed):
        """layer composited over base_rgb; pixels in `changed` or under the layer take the nearest colour."""
        al = layer[..., 3:4].astype(np.float32) / 255
        out = base_rgb * (1 - al) + layer[..., :3] * al
        m = changed | (layer[..., 3] > 0)
        ys, xs = np.nonzero(m)
        self.px[ys, xs] = self.nearest(out[ys, xs])

    def packed(self):
        return self.p.packed()


def bbox(m):
    ys, xs = np.nonzero(m)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def soft(a, r):
    """Gaussian-like blur of a float plane (three box blurs, radius r, both directions)."""
    for axis in (0, 1):
        for _ in range(3):
            pad = np.pad(a, [(r, r) if i == axis else (0, 0) for i in range(2)], mode="edge")
            c = np.cumsum(pad, axis=axis)
            c = np.concatenate([np.zeros_like(c.take([0], axis=axis)), c], axis=axis)
            n = a.shape[axis]
            a = (c.take(range(2 * r + 1, 2 * r + 1 + n), axis=axis) - c.take(range(0, n), axis=axis)) / (2 * r + 1)
    return a


def fill_in(rgb, mask, rounds=6):
    """Paint the masked pixels from the colours around them (blur pyramid: coarse, smooth fill)."""
    out = rgb.copy()
    known = (~mask).astype(np.float32)
    est = np.zeros_like(rgb)
    for r in (1, 2, 4, 8, 16, 32)[:rounds][::-1]:          # coarse first, finer blurs overwrite near edges
        planes = [soft(p, r) for p in [rgb[..., i] * known for i in range(3)] + [known * 255]]
        w = planes[3] / 255
        ok = w > 0.15
        for i in range(3):
            est[..., i][ok] = planes[i][ok] / w[ok]
    out[mask] = est[mask]
    return out


# ------------------------------------------------------------------ the pictures
def op0021():
    P = Pic("P_RT/OP", "OP0021.TM2")
    bg = int(P.px[0, 0])
    box = bbox(P.px != bg)
    P.px[:] = bg
    W, H = P.px.shape[1], P.px.shape[0]
    P.put_hard(logo(W, H, box, "title"), bg)
    return P


OP22_LOGO_ROWS = 170          # the logo ends at row 168, the copyright line is rows 174-183
OP22_JP = (186, 172, 246, 186)   # (c)タツノコプロ (x 191-241); (c)BANPRESTO starts at x 249


def op0022a():
    P = Pic("P_RT/OP", "OP0022A.TM2")
    bg = int(P.px[0, 0])                    # 8,7,6; columns 400+ are white padding (kept)
    W, H = P.px.shape[1], P.px.shape[0]
    old = P.px.copy()
    box = bbox(old[:OP22_LOGO_ROWS, :400] != bg)
    P.px[:OP22_LOGO_ROWS, :400] = bg
    region = np.zeros((H, W), bool)
    region[:OP22_LOGO_ROWS, :400] = True
    P.put_hard(logo(W, H, box, "title"), bg, region)
    x0, y0, x1, y1 = OP22_JP
    P.px[y0:y1, x0:x1] = bg
    txt = thin_text(W, H, "© TATSUNOKO PRO", (140, 173, 245, 185), (232, 225, 222), 10)
    P.put_soft(P.rgb(), txt, np.zeros((H, W), bool))
    return P


def hblur(rgb, k):
    pad = np.pad(rgb, ((0, 0), (k, k), (0, 0)), mode="edge")
    c = np.cumsum(np.pad(pad, ((0, 0), (1, 0), (0, 0))), axis=1)
    return (c[:, 2 * k + 1:] - c[:, :-2 * k - 1]) / (2 * k + 1)


OP23 = dict(k1=3, w1=0.60, k2=18, w2=0.55, lift=17.0)
# (a least-squares fit of the original pair, fit23, gives k 4/16, weights 0.40/0.32, lift 22, but that comes
#  out much darker than the original frame looks; these keep its brightness: background 8 -> 26 as there)


def op0023(new22):
    """Blurred frame from the new OP0022A: short + long horizontal blur and the original's grey lift."""
    P = Pic("P_RT/OP", "OP0023.TM2")
    W = 400
    src = new22.rgb()[:, :W]
    out = hblur(src, OP23["k1"]) * OP23["w1"] + hblur(src, OP23["k2"]) * OP23["w2"] + OP23["lift"]
    full = P.rgb()
    full[:, :W] = out.clip(0, 255)
    ys, xs = np.nonzero(np.ones((P.px.shape[0], W), bool))
    P.px[ys, xs] = P.nearest(full[ys, xs])
    return P


def fit_op23():
    """Which blur turns the original OP0022A into the original OP0023 (for OP23)."""
    a = Pic("P_RT/OP", "OP0022A.TM2").rgb()[:, :400]
    b = Pic("P_RT/OP", "OP0023.TM2").rgb()[:, :400]
    best = None
    for k1 in (2, 4, 6):
        for k2 in (10, 16, 24, 32):
            A = np.stack([hblur(a, k1).reshape(-1), hblur(a, k2).reshape(-1), np.ones(a.size)], 1)
            sol, *_ = np.linalg.lstsq(A, b.reshape(-1), rcond=None)
            err = ((A @ sol - b.reshape(-1)) ** 2).mean()
            if best is None or err < best[0]:
                best = (err, k1, k2, sol)
    return best


def g_doorlogo():
    P = Pic("P_RT/FIRE_O", "G_DOORLOGO.TM2")
    bg = int(P.px[0, 0])
    box = bbox(P.px != bg)
    P.px[:] = bg
    W, H = P.px.shape[1], P.px.shape[0]
    P.put_hard(logo(W, H, box, "plain"), bg)
    return P


DOOR_DX = 160               # R half starts at x 160 of the joined logo
DOOR_BOX = (28, 30, 280, 116)   # the old logo (light outline) in the joined picture; the splatter is wider


def door_tab(y):
    """Rows where the left door's tab reaches x 160-179 (and the right half has its notch)."""
    return (y - 2) % 40 < 20


def door_pair(lname, rname, style, plate):
    L, R = Pic("P_RT/FIRE_O", lname), Pic("P_RT/FIRE_O", rname)
    H, w = L.px.shape
    WJ = DOOR_DX + w
    own_l = np.zeros((H, WJ), bool)
    own_r = np.zeros((H, WJ), bool)
    for y in range(H):
        e = DOOR_DX + 20 if door_tab(y) else DOOR_DX
        own_l[y, :e] = True
        own_r[y, e:] = True
    rgb = np.zeros((H, WJ, 3), np.float32)
    idxL = np.zeros((H, WJ), np.int64)
    rgb[:, :w][own_l[:, :w]] = L.rgb()[own_l[:, :w]]
    rgb[:, DOOR_DX:][own_r[:, DOOR_DX:]] = R.rgb()[own_r[:, DOOR_DX:]]
    idxL[:, :w] = L.px
    sub = idxL[:, DOOR_DX:]
    sub[own_r[:, DOOR_DX:]] = R.px[own_r[:, DOOR_DX:]]
    solid = idxL != 0
    mimg = Image.fromarray((solid * 255).astype(np.uint8))
    inner = np.asarray(mimg.filter(ImageFilter.MinFilter(11))) > 0            # 5 px in from the edge
    # dark grimy plate where the old logo was
    rng = np.random.default_rng(7)
    n = rng.random((H, WJ)).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)),
                   np.float32) / 255
    n = (n - n.min()) / (n.max() - n.min())
    lo, hi = np.array(plate[0], np.float32), np.array(plate[1], np.float32)
    tex = lo + (hi - lo) * n[..., None]
    base = rgb.copy()
    base[inner] = tex[inner]
    box = DOOR_BOX
    lay = logo(WJ, H, box, style).copy()
    lay[~inner] = 0                                   # never outside the old plate
    al = lay[..., 3:4].astype(np.float32) / 255
    out = base * (1 - al) + lay[..., :3] * al
    for P, own, x0 in ((L, own_l, 0), (R, own_r, DOOR_DX)):
        part = out[:, x0:x0 + w]
        o = own[:, x0:x0 + w] & solid[:, x0:x0 + w]
        ch = o & inner[:, x0:x0 + w]
        ys, xs = np.nonzero(ch)
        P.px[ys, xs] = P.nearest(part[ys, xs], exclude=(0,))
    return L, R


def find_logo(target_rgb, region):
    """Where OP0021's logo sits (scaled) in a picture: match the gold outline pixels."""
    src = Pic("P_RT/OP", "OP0021.TM2")
    bgi = int(src.px[0, 0])
    sm = src.px != bgi
    srgb = src.rgb()

    def gold(rgb):
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        return (r > 140) & (g > 100) & (b < 90) & (r - b > 90) & (g > 0.55 * r)

    sg = gold(srgb) & sm
    x0, y0, x1, y1 = region
    tg = gold(target_rgb[y0:y1, x0:x1]).astype(np.float32)
    sb = bbox(sm)
    best = None
    for s in np.arange(0.34, 0.44, 0.004):
        w, h = int(round((sb[2] - sb[0]) * s)), int(round((sb[3] - sb[1]) * s))
        g = np.asarray(Image.fromarray((sg[sb[1]:sb[3], sb[0]:sb[2]] * 255).astype(np.uint8))
                       .resize((w, h), Image.BILINEAR), np.float32) / 255
        if w > tg.shape[1] or h > tg.shape[0]:
            continue
        for dy in range(0, tg.shape[0] - h + 1):
            for dx in range(0, tg.shape[1] - w + 1):
                sc = (g * tg[dy:dy + h, dx:dx + w]).sum() / (np.sqrt((g * g).sum() * tg[dy:dy + h, dx:dx + w].sum()) + 1e-6)
                if best is None or sc > best[0]:
                    best = (sc, s, x0 + dx, y0 + dy, w, h)
    sc, s, X, Y, w, h = best
    mask = np.asarray(Image.fromarray((sm[sb[1]:sb[3], sb[0]:sb[2]] * 255).astype(np.uint8))
                      .resize((w, h), Image.BILINEAR)) > 40
    full = np.zeros(target_rgb.shape[:2], bool)
    full[Y:Y + h, X:X + w] = mask
    return full, (X, Y, X + w, Y + h), best


TA_FOUND = None          # (cached) logo position in T_A_03_00


def t_a_03_00():
    global TA_FOUND
    P = Pic("P_RT/BODY", "T_A_03_00.TM2")
    rgb = P.rgb()
    H, W = P.px.shape
    if TA_FOUND is None:
        TA_FOUND = find_logo(rgb, (90, 130, 400, 236))
    mask, box, _ = TA_FOUND
    m = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    base = fill_in(rgb, m)
    lay = logo(W, H, box, "title")
    P.put_soft(base, lay, m)
    return P


def stf_rogo02():
    p = picedit.Picture("STAFF", "STF_ROGO02.TM2")
    p.apply([{"fill": [28, 4, 228, 42], "color": [0, 0, 0]},
             {"text": "© TATSUNOKO PRO", "box": [36, 8, 220, 40], "size": 24, "color": [255, 255, 255],
              "align": "center", "squeeze": True}])
    return p


def pieces():
    out = {}
    o22 = op0022a()
    out["DATA/P_RT/OP.MMA"] = {"OP0021.TM2": op0021().packed(), "OP0022A.TM2": o22.packed(),
                               "OP0023.TM2": op0023(o22).packed()}
    sl, sr = door_pair("G_DOORLOGO_L.TM2", "G_DOORLOGO_R.TM2", "silver", ((19, 19, 20), (77, 82, 86)))
    gl, gr = door_pair("G_LOGO_L_GOLD.TM2", "G_LOGO_R_GOLD.TM2", "gold", ((7, 5, 1), (100, 83, 19)))
    out["DATA/P_RT/FIRE_O.MMA"] = {"G_DOORLOGO.TM2": g_doorlogo().packed(),
                                   "G_DOORLOGO_L.TM2": sl.packed(), "G_DOORLOGO_R.TM2": sr.packed(),
                                   "G_LOGO_L_GOLD.TM2": gl.packed(), "G_LOGO_R_GOLD.TM2": gr.packed()}
    out["DATA/P_RT/BODY.MMA"] = {"T_A_03_00.TM2": t_a_03_00().packed()}
    out["DATA/STAFF.MMA"] = {"STF_ROGO02.TM2": stf_rogo02().packed()}
    return out


def _rgba(blob):
    return tim2.rgba(blob, tim2.parse(blob)[0])


def main(argv):
    if argv and argv[0] == "preview":
        os.makedirs(argv[1], exist_ok=True)
        for arc, new in pieces().items():
            old = picedit.archive_pieces(arc[5:-4])
            for name, blob in new.items():
                a, b = _rgba(old[name]), _rgba(blob)
                h, w = a.shape[:2]
                sc = 2 if w <= 400 else 1
                im = Image.new("RGBA", (w, h * 2 + 4), (255, 0, 255, 255))
                im.paste(Image.fromarray(a, "RGBA"), (0, 0))
                im.paste(Image.fromarray(b, "RGBA"), (0, h + 4))
                im = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
                im.save(os.path.join(argv[1], "%s_%s.png" % (arc[5:-4].replace("/", "_"), name[:-4])))
        # the door halves joined as they meet in the game (before above, after below)
        fo, old = pieces()["DATA/P_RT/FIRE_O.MMA"], picedit.archive_pieces("P_RT/FIRE_O")
        for l, r, tag in (("G_DOORLOGO_L", "G_DOORLOGO_R", "silver"), ("G_LOGO_L_GOLD", "G_LOGO_R_GOLD", "gold")):
            rows = []
            for src in (old, fo):
                a, b = _rgba(src[l + ".TM2"]), _rgba(src[r + ".TM2"])
                h, w = a.shape[:2]
                j = np.zeros((h, DOOR_DX + w, 4), np.uint8)
                for y in range(h):
                    e = DOOR_DX + 20 if door_tab(y) else DOOR_DX
                    j[y, :e] = a[y, :e]
                    j[y, e:] = b[y, e - DOOR_DX:]
                rows.append(j)
            im = Image.fromarray(np.concatenate([rows[0], np.full((4, rows[0].shape[1], 4), (255, 0, 255, 255),
                                                                  np.uint8), rows[1]]), "RGBA")
            im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(
                os.path.join(argv[1], "P_RT_FIRE_O_doors_joined_%s.png" % tag))
        print("->", argv[1])
    elif argv and argv[0] == "sizes":
        edited = picedit.apply_all(log=lambda *a: None)
        for arc, new in pieces().items():
            orig = open(picedit.archive_path(arc[5:-4]), "rb").read()
            src = edited.get(arc, orig)
            data = mma.replace(src, new)
            print(arc, "original", len(orig), "picedit", len(src), "with logos", len(data),
                  "OK" if len(data) <= len(orig) else "TOO BIG")
    elif argv and argv[0] == "fit23":
        print(fit_op23())
    else:
        print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
