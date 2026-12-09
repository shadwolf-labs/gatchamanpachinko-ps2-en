"""Leftover Japanese found in the strict re-scan (2026-12-07): reel symbols, small boards and signs.
Writes script/pictures/leftovers.json.   python -X utf8 tools/picgen/leftovers_gen.py
Pictures already edited by another spec file are NOT here (a picture may only be in one spec file)."""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import picedit  # noqa: E402

specs = []


def ent(arc, pic, note, ops):
    specs.append({"arc": arc, "pic": pic + ".TM2", "note": note, "ops": ops})


# ---------------- リプレイ (Replay) reel symbol: blue oval, dark-blue bird silhouette, white brush katakana
# in its lower right. The oval's rim is found from its black outline; the letters (near-white) are removed
# only inside the light inner ring (ellipse limit), then Replay is written like the original brush lettering (Ink Free, light grey, slanted, rising).
# k: inside the light ring (measured on KK0039: ring at 0.78-0.82)
def replay(arc, pic, region=None, size_k=1.0, rim=None, k=0.765):
    p = picedit.Picture(arc, pic + ".TM2")
    rgba = p.pal[p.px]
    x0, y0, x1, y1 = region or (0, 0, p.w, p.h)
    sub = rgba[y0:y1, x0:x1]
    dark = (sub[..., :3].max(2) < 48) & (sub[..., 3] > 0)
    ys, xs = np.nonzero(dark)
    ox0, ox1, oy0, oy1 = x0 + xs.min(), x0 + xs.max() + 1, y0 + ys.min(), y0 + ys.max() + 1
    if rim:                                    # rim given by hand (black background around the oval)
        ox0, oy0, ox1, oy1 = rim
    cx, cy, rx, ry = (ox0 + ox1) / 2, (oy0 + oy1) / 2, (ox1 - ox0) / 2, (oy1 - oy0) / 2
    ell = [round(cx - k * rx), round(cy - k * ry), round(cx + k * rx), round(cy + k * ry)]
    # like the original brush katakana: light grey, slanted, rising to the right, lower right of the oval
    box = [round(cx - 0.62 * rx), round(cy - 0.30 * ry), round(cx + 0.74 * rx), round(cy + 0.66 * ry)]
    size = max(6, round(min(0.5 * ry, (box[2] - box[0]) / 4.3) * size_k))
    ow = 1 if size < 20 else 2
    ent(arc, pic, "リプレイ reel symbol: katakana -> REPLAY (oval rim %d,%d,%d,%d)" % (ox0, oy0, ox1, oy1), [
        {"erase": ell, "ellipse": ell, "match": [[230, 230, 230], [250, 250, 250]], "tol": 40, "grow": 1},
        {"text": "Replay", "box": box, "size": round(size * 1.6), "color": [232, 236, 240],
         "outline": [232, 236, 240], "ow": max(1, round(size * 1.6 / 18)),
         "fontfile": "Inkfree.ttf", "slant": 0.2, "rotate": 16}])


replay("P_RT/AIRPORT", "KK0039")
replay("P_RT/AIRPORT", "KK0004", k=0.8)
replay("P_RT/AIRPORT", "KK0037")
replay("P_RT/GZONE", "KK0037Z")
replay("P_RT/GZONE", "CS_NO_010", rim=(19, 50, 84, 94), k=0.82)
replay("P_RT/CHANCE", "CZ0006")
replay("P_RT/FIRE_O", "ZUGARA4")
replay("P_RT/BODY", "ZUGARA_A", rim=(35, 222, 93, 264))
# ZUGARA_A also holds the three G reel symbols (grey, blue, red) with ガッチャマン in small light brush
# katakana (8-10 px) across their lower right: that strip is painted in the symbol's own colour and
# Gatchaman written over it like the original brush lettering (Ink Free, light grey, slanted, strokes thickened).
_z = specs.pop()
for (x0, y0, x1, y1), col in [((177, 250, 219, 261), [110, 78, 99]), ((47, 303, 90, 314), [12, 30, 111]),
                              ((177, 303, 219, 314), [188, 31, 35])]:
    _z["ops"] += [{"fill": [x0, y0, x1, y1], "color": col},
                  {"text": "Gatchaman", "box": [x0 - 1, y0 - 2, x1 + 1, y1 + 1], "size": 13, "color": [210, 210, 210],
                   "outline": [210, 210, 210], "ow": 1, "fontfile": "Inkfree.ttf", "slant": 0.25, "rotate": 4}]
_z["note"] += "; G symbols x3: ガッチャマン -> GATCHAMAN"
specs.append(_z)

# ---------------- KK5001: the departure board seen far away in the hall (same board as KF0001-KF0010, which
# are done in prt_fx_gen.py): 出発 (7 px, dim) -> DEPARTURES. Its labels are 2-3 px blobs (left: English drawn
# there came out bigger and brighter than the originals).
ent("P_RT/AIRPORT", "KK5001", "far departure board: 出発 -> DEPARTURES (labels 2-3 px, left)", [
    {"erase": [315, 44, 331, 53], "match": [[200, 200, 200], [110, 110, 110]], "tol": 60, "grow": 1},
    {"text": "DEPARTURES", "box": [313, 45, 333, 52], "size": 6, "color": [190, 190, 190]}])

# ---------------- KC7002: airliner livery "TATSUNOKO AIR LINE [logo] タツノコエアライン" (katakana 8 px, legible):
# the katakana half (= Tatsunoko Airline) becomes TATSUNOKO in the same navy (AIR LINE is already on the left).
ent("P_RT/AIRPORT", "KC7002", "airline name on the fuselage: タツノコエアライン -> TATSUNOKO", [
    {"erase": [227, 112, 283, 124], "match": [[7, 41, 79], [41, 55, 115], [67, 72, 97], [95, 118, 151]],
     "tol": 50, "grow": 1},
    {"text": "TATSUNOKO", "box": [228, 114, 282, 123], "size": 9, "color": [7, 41, 79], "align": "left"}])

# ---------------- KC09 family: Jun's caption 「CHANCE!!」 (the game's own English word in Japanese corner
# brackets) -> “CHANCE!!” as her other captions (KC01-KC10 in prt_fx_gen.py use curly quotes).
# Each bracket's box is cleared to the background and the quote mark is set in the top half (“) or, like the
# closing bracket's corner, also in the top half (”), in the word's colour.
def quotes(pic, b1, b2, bg, ink, size, glow=False):
    ops = []
    for (x0, y0, x1, y1), q in ((b1, "“"), (b2, "”")):
        ops.append({"fill": [x0, y0, x1, y1], "color": bg})
        box = [x0, y0, x1, y0 + max(4, (y1 - y0) * 3 // 5)]
        if glow:     # blurred copy (white glow on black): blur faked with 2 layered outlines, as KC01A-KC10A
            ops.append({"text": q, "box": box, "size": size, "color": [140, 140, 140], "outline": [60, 60, 60], "ow": 2})
            ops.append({"text": q, "box": box, "size": size, "color": [226, 226, 226], "outline": [170, 170, 170], "ow": 1})
        else:
            ops.append({"text": q, "box": box, "size": size, "color": ink})
    ent("P_RT/AIRPORT", pic, "「CHANCE!!」 -> “CHANCE!!” (Japanese corner brackets -> English quotes)", ops)


quotes("KC09", (48, 1, 57, 15), (149, 1, 157, 15), [255, 255, 255], [52, 52, 52], 16)
quotes("KC09A", (44, 0, 54, 16), (152, 0, 161, 16), [15, 15, 15], None, 16, glow=True)
quotes("KC09Z", (0, 0, 6, 12), (99, 0, 106, 12), [255, 255, 255], [246, 246, 246], 12)
quotes("KC09Z2", (0, 0, 22, 42), (367, 0, 390, 42), [255, 255, 255], [246, 246, 246], 44)

# ---------------- COMMON BB0012: the 枚 cell of the machine screen's grey digit set BB0002-BB0011 (cell 20x28,
# black; shown after a medal count) -> MED, as 枚 in the other number fonts (DECISIONS 6).
ent("P_RT/COMMON", "BB0012", "digit-set cell 枚 (medals) -> MED", [
    {"fill": [1, 2, 20, 27], "color": [0, 0, 0]},
    {"text": "MED", "box": [2, 9, 19, 22], "size": 10, "color": [200, 200, 200]}])

# ---------------- BODY T_A_03_01_L / _R: the cabinet's lower panel (a texture on the 3D cabinet, whole picture;
# the two halves meet at x=512). Warning sticker (4 lines, 6 px) and pay-table notes (5-7 px). English set at
# the same size, squeezed a little; same wording as the in-game rules page GAME_MN OP0401 where it fits.
GREY, DARK, STK = [138, 138, 138], [10, 10, 10], [191, 191, 191]
lines = ["Replay Time ends", "after its games, a", "bonus or a 1-medal", "win lines up."]
ops = [{"fill": [59, 444, 131, 474], "color": STK},
       {"fill": [506, 427, 512, 437], "color": DARK}, {"fill": [506, 460, 512, 470], "color": DARK}]  # 後 starts here
for k, t in enumerate(lines):
    ops.append({"text": t, "box": [60, 444 + 7 * k, 130, 451 + 7 * k], "size": 7, "color": [1, 1, 1],
                "align": "left", "smooth": True})
ent("P_RT/BODY", "T_A_03_01_L", "cabinet warning sticker: リプレイタイムは、規定ゲーム数を消化するか、ボーナスまたは1枚役を"
    "揃えると終了します。 -> Replay Time ends after its games, a bonus or a 1-medal win lines up. "
    "(BONUS at the right edge is English already; the start of 後 after it is cleared, the lines go on in _R: BONUS then 500G / 150G Replay Time)", ops)
ops = []
for (x0, y0, x1, y1), t, col, sz in [((3, 428, 80, 437), "then 500G Replay Time", GREY, 7),
                                     ((3, 461, 80, 470), "then 150G Replay Time", GREY, 7),
                                     ((68, 389, 139, 398), "Ends at 346+ medals", GREY, 7),
                                     ((290, 390, 370, 399), "Ends: 8 wins or 12 games", GREY, 7),
                                     ((220, 450, 309, 462), "Replay Time end symbols", [184, 154, 2], 9)]:
    ops += [{"fill": [x0, y0, x1, y1], "color": DARK},
            {"text": t, "box": [x0, y0, x1, y1], "size": sz, "color": col, "align": "left"}]
ent("P_RT/BODY", "T_A_03_01_R", "cabinet pay-table notes: (BONUS)後、500G/150Gのリプレイタイムに突入 / 346枚以上の払い出しで終了 / "
    "8回の入賞または12回の遊技で終了 / リプレイタイム終了図柄 (the 4 px リプレイ on the three tiny Replay icons "
    "next to the English REPLAY: left, unreadable at that size)", ops)

if __name__ == "__main__":
    json.dump(specs, open(os.path.join(ROOT, "script", "pictures", "leftovers.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=int)
    print(len(specs), "pictures")
