from prt_fx_lib import *
# ---------------- AIRPORT: Jun's captions + glow copies
CAP = {"KC01": "\u201cLady Berg Katse!? She's here...!?\u201d",
       "KC02": "\u201cGate G19...\u201d",
       "KC03": "\u201cThe burger shop...\u201d",
       "KC04": "\u201cCorridor...\u201d",
       "KC05": "\u201cThe ticket counter...\u201d",
       "KC06": "\u201c...!!!\u201d",
       "KC07": "\u201cWhere on earth is she...?\u201d",
       "KC08": "\u201cLooks like she isn't here...\u201d",
       "KC10": "\u201cA swan boat?\u201d"}
for k, t in CAP.items():
    b = ib("AIRPORT", k)
    ent("AIRPORT", k, "Jun's caption (dark on white)", [
        {"fill": b, "index": 0},
        T(t, b, 13, color=[52, 52, 52], minr=0.6, auto=False)])
    g = ib("AIRPORT", k + "A", (0, 0, 208, 16))
    ent("AIRPORT", k + "A", "glow copy of " + k + " (white blur on black): blur faked with 2 layered outlines", [
        {"fill": g, "index": 1},
        T(t, g, 13, color=[140, 140, 140], outline=[60, 60, 60], ow=2, auto=False),
        T(t, g, 13, color=[226, 226, 226], outline=[170, 170, 170], ow=1, auto=False)])

for k, t in {"KC3001": "BURGER SHOP", "KC3002": "GATE G19", "KC3003": "TICKET COUNTER", "KC3004": "CORRIDOR"}.items():
    b = ib("AIRPORT", k)
    ent("AIRPORT", k, "location sign (white, thick dark outline)", [
        {"fill": b, "index": 0},
        T(t, b, 38, color=[250, 250, 250], outline=[16, 16, 16], ow=3,
          align="right" if k in ("KC3002", "KC3004") else "center")])

# ---------------- KCZ7777 / KCZ7778 stage title cards
for arc, k, l1, l2 in (("AIRPORT", "KCZ7777", "AIRPORT STAGE", "Find Lady Berg Katse"),
                       ("FIRE_O", "KCZ7778", "FIRE-EATING DRAGON STAGE", "Destroy the Enemy Mecha")):
    b1 = ib(arc, k, (0, 0, 400, 45)); b2 = ib(arc, k, (0, 45, 400, 92))
    ent(arc, k, "stage title card: red line + white line on dark red-black", [
        {"fill": b1, "index": 1}, {"fill": b2, "index": 1},
        T(l1, b1, 26, color=[248, 0, 2], minr=0.62),
        T(l2, b2, 26, color=[252, 252, 252], minr=0.62)])

# ---------------- departure board zoom frames KF0001-KF0010 (all frames; 1-5 added in the leftovers re-scan:
# 出発 on 1-3 is 8-10 px, the labels on 1-5 are 3-6 px: set as TIME / GATE / DEST. so the zoom reads the same)
from prt_fx_lib import lightbb, _c
import numpy as np
PL = {1: 301, 2: 288, 3: 256, 4: 216, 5: 183, 6: 158, 7: 137, 8: 119, 9: 104, 10: 97}
GT = {1: 331, 2: 316, 3: 290, 4: 260, 5: 237, 6: 229, 7: 232, 8: 249, 9: 278, 10: 296}
DEP = {1: (309, 40, 329, 52), 2: (291, 36, 312, 50), 3: (263, 30, 287, 46), 4: (225, 25, 256, 41), 5: (196, 17, 228, 37), 6: (176, 13, 215, 35), 7: (163, 10, 212, 34),
       8: (158, 8, 221, 36), 9: (157, 5, 241, 40), 10: (160, 0, 253, 43)}
# tiny labels on 1-5: (box, word, font size)
TINY = {1: [((301, 54, 314, 60), "TIME", 5), ((329, 48, 340, 54), "GATE", 5), ((360, 43, 372, 48), "DEST.", 5)],
        2: [((282, 51, 295, 56), "TIME", 5), ((312, 46, 325, 52), "GATE", 5), ((347, 41, 358, 46), "DEST.", 5)],
        3: [((252, 47, 268, 54), "TIME", 6), ((289, 40, 303, 46), "GATE", 6), ((329, 33, 345, 40), "DEST.", 6)],
        4: [((215, 42, 233, 49), "TIME", 7), ((259, 36, 274, 43), "GATE", 7), ((308, 27, 326, 36), "DEST.", 7)],
        5: [((180, 38, 202, 46), "TIME", 8), ((233, 32, 252, 40), "GATE", 8), ((292, 23, 314, 31), "DEST.", 8)]}
LAB = {6: [((155, 36, 183, 44), "TIME"), ((221, 30, 246, 38), "GATE"), ((294, 21, 323, 31), "DESTINATION")],
       7: [((133, 36, 170, 48), "TIME"), ((222, 30, 253, 42), "GATE"), ((318, 24, 353, 37), "DESTINATION")],
       8: [((113, 40, 165, 54), "TIME"), ((236, 35, 278, 49), "GATE"), ((362, 30, 400, 46), "DESTINATION")],
       9: [((97, 45, 165, 62), "TIME"), ((262, 42, 315, 59), "GATE")],
       10: [((92, 50, 167, 68), "TIME"), ((279, 50, 336, 68), "GATE")]}
ER = {"match": [[216, 216, 216], [150, 150, 150]], "tol": 66, "grow": 1}
for i in range(1, 11):
    ops = []
    d = lightbb(i, DEP[i])
    if i <= 3:   # small far frames (board top edge right above 出発: no padding up there, it is white sky)
        ops.append(dict(ER, erase=[d[0] - 1, d[1], d[2] + 1, d[3] + 3], match=[[216, 216, 216], [110, 110, 110]]))
        wide = [d[0] - 4, d[1] + 1, GT[i] - 2, d[3] + 1]   # board edge slopes down to the left: start at 出発
        ops.append(T("DEPARTURES", wide, round((d[3] - d[1]) * 0.75), color=[216, 216, 216], auto=False))
    else:
        ops.append(dict(ER, erase=[d[0] - 2, d[1] - 2, d[2] + 2, d[3] + 2]))
        wide = [PL[i] + 5, d[1], GT[i] - 7, d[3]]
        ops.append(T("DEPARTURES", wide, 40, color=[216, 216, 216], minr=0.75))
    for rb, t, sz in TINY.get(i, []):
        lb = lightbb(i, rb, 90)
        fb = [lb[0] - 1, lb[1] - 1, lb[2] + 2, lb[3] + 1]
        q = _c[i].palrgb[_c[i].px[fb[1] - 2:fb[3] + 2, fb[0] - 2:fb[2] + 2]].reshape(-1, 3)
        q = q[q.max(1) < 80]                  # the dark board around the label (not the label, not the lines)
        ops.append({"fill": fb, "color": np.median(q, 0).astype(int).tolist()})
        ops.append(T(t, [lb[0] - 1, lb[1] - 1, lb[2] + 1, lb[3] + 1], sz, color=[216, 216, 216], auto=False))
    for rb, t in LAB.get(i, []):
        lb = lightbb(i, rb)
        ops.append(dict(ER, erase=[lb[0] - 1, lb[1] - 1, min(lb[2] + 1, 400), lb[3] + 1]))
        if i == 6 and t == "DESTINATION":   # room to the right of 目的地 on the board (whole board is one picture)
            ops.append(T(t, [lb[0], lb[1], 351, lb[3]], 10, color=[216, 216, 216], align="left", minr=0.8))
        elif i == 7 and t == "DESTINATION":
            ops.append(T(t, [lb[0], lb[1], 392, lb[3] + 1], 12, color=[216, 216, 216], align="left", minr=0.8))
        elif i == 8 and t == "DESTINATION":   # word cut by the frame edge, like the Japanese
            ops.append(T(t, [lb[0], lb[1], 400, lb[3] + 1], 12, color=[216, 216, 216], align="left", squeeze=False, auto=False))
        else:
            ops.append(T(t, [lb[0], lb[1], lb[2], lb[3] + 1], 20, color=[216, 216, 216], minr=0.65))
    ent("AIRPORT", "KF%04d" % i, "departure board zoom frame: 出発 / 出発時刻 / 搭乗口 / 目的地 (DEPARTURES widened into the empty board space: whole board is one picture)", ops)
# ---------------- big kanji, one per tile -> English split over the same tiles
import numpy as np, picedit
def bgi(a, p):
    px = picedit.Picture("P_RT/" + a, p + ".TM2").px
    return int(np.bincount(px.ravel()).argmax())
def tileset(items, size, style, minr=0.6, note="", aligns=None):
    """items: (arc, pic, chunk, box or None, maskof). same font size for the whole set.
    aligns: per item 'left'/'right'/'center' inside the Japanese ink box. The halves of one word go to the
    inner edges (first 'right', second 'left') so the word reads on across the join, as the kanji sit."""
    aligns = aligns or ["center"] * len(items)
    boxes = [b if b else ib(a, p) for a, p, c, b, m in items]
    ow = max(st.get("ow", 0) for st in style)
    s = min(fit(c, b, size, ow, minr) for (a, p, c, _, m), b in zip(items, boxes))
    r = min(min(1, (b[2] - b[0]) / tw(c, s, ow)[0]) for (a, p, c, _, m), b in zip(items, boxes))
    nb = []
    for (a, p, c, _, m), b, al in zip(items, boxes, aligns):   # same squeeze ratio on every tile of the set
        w = min(b[2] - b[0], -(-int(tw(c, s, ow)[0] * r * 1000) // 1000))
        x0 = b[0] if al == "left" else b[2] - w if al == "right" else b[0] + (b[2] - b[0] - w) // 2
        nb.append([x0, b[1], x0 + w, b[3]])
    for (a, p, c, _, m), b, bx in zip(items, boxes, nb):
        ops = [{"fill": b, "index": m[0]}] if m else [{"fill": b, "index": bgi(a, p)}]
        sty = [m[1]] if m else style
        for st in sty:
            ops.append(T(c, bx, s, auto=False, **st))
        ent(a, p, note + " -> %r" % c, ops)
BLUE = [dict(color=[16, 73, 152], outline=[215, 215, 215], ow=4),
        dict(color=[16, 90, 170], outline=[6, 6, 6], ow=2)]
tileset([("BATTLE", "KT01", "MIS", None, None), ("BATTLE", "KT02", "SION", None, None),
         ("BATTLE", "KT03", "FAIL", None, None), ("BATTLE", "KT04", "ED", None, None)], 30, BLUE,
        note="任務失敗 (MISSION FAILED) one kanji per tile, blue art kanji", aligns=["right", "left", "right", "left"])
tileset([("FIRE_T", "KT04", "DE", None, None), ("FIRE_T", "KT05T", "FEAT", None, None)], 30, BLUE,
        note="敗北 (DEFEAT) one kanji per tile", aligns=["right", "left"])
tileset([("FIRE_I", "KT05R", "ESCA", None, None), ("FIRE_I", "KT05S", "PED", None, None)], 30, BLUE,
        note="逃走 (ESCAPED) one kanji per tile", aligns=["right", "left"])
tileset([("GZONE", "CSZ8000", "THE", None, None), ("GZONE", "CSZ8001", "END", None, None)], 40, BLUE,
        note="終了 (END) one kanji per tile")
BLK = [dict(color=[0, 0, 0], smooth=False)]   # 2-colour tiles: hard edges (smoothing left 1-px nicks)
W8 = {"KT8003": "MIS", "KT8002": "SION", "KT8001": "COMP", "KT8004": "LETE"}
tileset([("BATTLE", k, c, None, None) for k, c in W8.items()], 60, BLK,
        note="任務完了 (MISSION COMPLETE) black brush kanji per tile (8001=完 8002=務 8003=任 8004=了)", aligns=["right", "left", "right", "left"])
tileset([("BATTLE", k + "A", c, ib("BATTLE", k), (1, dict(color=[255, 255, 255], smooth=False))) for k, c in W8.items()], 60, BLK,
        note="mask copy (white on black) of 任務完了 tile", aligns=["right", "left", "right", "left"])
tileset([("BATTLE", k, c, None, None) for k, c in {"KTZ8002": "MIS", "KTZ8003": "SION", "KTZ8001": "COMP", "KTZ8004": "LETE"}.items()],
        110, BLK, note="任務完了 large tiles (Z8001=完 Z8002=任 Z8003=務 Z8004=了)", aligns=["right", "left", "right", "left"])
GOLD = [dict(color=[224, 176, 56], outline=[224, 0, 0], ow=4), dict(color=[224, 176, 56], outline=[0, 0, 0], ow=2)]
for arc in ("MISSION", "COMMON"):
    tileset([(arc, "GA0017", "CON", None, None), (arc, "GA0018", "FIRMED", None, None)], 40, GOLD,
            note="確定 (CONFIRMED) gold art kanji one per tile", aligns=["right", "left"])
# ---------------- GZONE cards: label on the dark strip (style of CS_NO_003 "SAFE")
def brightbb(arc, pic, box, thr=52):
    p = picedit.Picture("P_RT/" + arc, pic + ".TM2"); x0, y0, x1, y1 = box
    v = p.palrgb[p.px[y0:y1, x0:x1]].max(2); ys, xs = np.nonzero(v >= thr)
    return [x0 + int(xs.min()), y0 + int(ys.min()), x0 + int(xs.max()) + 1, y0 + int(ys.max()) + 1]
for k, t, fg, ol in (("CS_NO_001", "END", [40, 150, 200], [4, 34, 128]),
                     ("CS_NO_002", "TOO BAD", [90, 190, 60], [1, 70, 1]),
                     ("CS_NO_004", "CHANCE", [240, 200, 70], [199, 49, 0])):
    b = brightbb("GZONE", k, (16, 104, 84, 120))
    ent("GZONE", k, "card label on dark strip", [
        {"fill": b, "index": 1},
        T(t, b, 16, color=fg, outline=ol, ow=1, minr=0.62)])
# ---------------- episode title captions (yellow brush lettering + orange drop shadow, ruby above)
EP = {"KK3002": [([10, 40, 251, 100], "Airport Manhunt"), ([7, 134, 398, 187], "Stop Lady Berg Katse!")],
      "KK3004": [([9, 33, 103, 91], "Crisis"), ([5, 119, 390, 182], "Shadow in the Secret Convoy")],
      "KK3016": [([84, 22, 322, 82], "Firebird"), ([163, 90, 230, 147], "vs."), ([47, 151, 361, 212], "Fire-Eating Dragon")],
      "KK3018": [([24, 52, 373, 101], "Berg Katse"), ([52, 129, 350, 187], "The Devil's Whisper")]}
for arcs, k in ((("GZONE", "COMMON"), "KK3002"), (("GZONE", "COMMON"), "KK3004"), (("COMMON",), "KK3016"), (("COMMON",), "KK3018")):
    for arc in arcs:
        bi = bgi(arc, k)
        ops = []
        for b, t in EP[k]:
            ops.append({"fill": b, "index": bi})
        for b, t in EP[k]:
            sh = 3
            main = [b[0], b[1], b[2] - sh, b[3] - sh]
            shad = [b[0] + sh, b[1] + sh, b[2], b[3]]
            s_ = fit(t, main, 56, 1, 0.65)
            al = "left" if k in ("KK3002", "KK3004") else "center"
            ops.append(T(t, shad, s_, auto=False, color=[240, 144, 24], outline=[240, 144, 24], ow=1, align=al))
            ops.append(T(t, main, s_, auto=False, color=[248, 240, 0], outline=[248, 200, 8], ow=1, align=al))
        ent(arc, k, "episode title caption, ruby removed with the Japanese", ops)
# ---------------- COMMON small things
ent("COMMON", "KC7001", "promo banner line (white on green)", [
    {"erase": [54, 6, 248, 18], "match": [[216, 216, 200], [152, 200, 160], [112, 176, 120], [255, 255, 255]], "tol": 36, "grow": 0},
    T("A gift from Santa!? A lovely gift!!", [55, 6, 247, 18], 12, color=[216, 216, 200], minr=0.7)])
b = ib("COMMON", "BA136")
ent("COMMON", "BA136", "medal unit after the big digits BA126-BA135: 枚 -> MEDALS, small, on the digits' baseline", [
    {"fill": b, "index": 0},
    T("MEDALS", [b[0], b[3] - 20, b[2], b[3]], 20, color=[16, 16, 16], minr=0.62)])

# ---------------- MISSION
GR = [(1.0, [208, 8, 0]), (0.75, [216, 48, 0]), (0.5, [224, 104, 0]), (0.25, [224, 160, 0])]
b = ib("MISSION", "GA0002")
t = "Find Gatchaman!"
s_ = fit(t, b, 30, 1, 1.0)
w_ = tw(t, s_, 1)[0]
ops = [{"fill": b, "index": bgi("MISSION", "GA0002")}]
x0 = b[0] + (b[2] - b[0] - w_) // 2
for f, col in GR:   # left-to-right orange -> red: same text clipped at the right
    ops.append(T(t, [x0, b[1], x0 + max(1, int(w_ * f)), b[3]], s_, auto=False, align="left", squeeze=False,
                 color=col, outline=[224, 216, 208], ow=1))
ent("MISSION", "GA0002", "banner art lettering, orange->red gradient (stepped)", ops)
b = [151, 72, 210, 93]
ent("MISSION", "GA0014", "small caption (1枚役) under the GT-X logo (black, yellow outline); OR / BONUS English kept", [
    {"fill": b, "index": bgi("MISSION", "GA0014")},
    T("(1-medal win)", b, 13, color=[0, 0, 0], outline=[224, 184, 0], ow=2, minr=0.6)])
L1 = [19, 149, 269, 176]; L2 = [17, 182, 255, 209]
ent("MISSION", "GA0015", "2-line warning (black, yellow outline)", [
    {"fill": L1, "index": 254}, {"fill": L2, "index": 254},
    T("Lining up a 1-medal win", L1, 22, color=[0, 0, 0], outline=[224, 184, 0], ow=2, align="left"),
    T("will force GT to end.", L2, 22, color=[0, 0, 0], outline=[224, 184, 0], ow=2, align="left")])
# ---------------- FIRE_O cards with art lettering over the picture
M20 = [[10, 33, 99], [24, 47, 111], [44, 70, 127], [15, 52, 114], [14, 52, 96], [64, 87, 138], [37, 57, 119],
       [185, 212, 230], [212, 239, 246], [202, 227, 241], [160, 188, 215], [194, 219, 238], [150, 178, 209],
       [138, 167, 207], [167, 197, 218], [177, 203, 225], [196, 240, 248], [189, 228, 243], [183, 243, 252]]
ent("FIRE_O", "CS_NO_020", "card art: 終 | 了 either side of the dragon -> THE | END", [
    {"erase": [5, 55, 51, 104], "match": M20, "tol": 16, "grow": 1},
    {"erase": [93, 55, 135, 104], "match": M20, "tol": 16, "grow": 1},
    T("THE", [7, 58, 50, 102], 34, color=[196, 228, 246], outline=[10, 33, 99], ow=2, minr=0.6),
    T("END", [94, 58, 134, 102], 34, color=[196, 228, 246], outline=[10, 33, 99], ow=2, minr=0.6)])
M17 = [[233, 0, 0], [184, 0, 0], [121, 2, 0], [97, 48, 28], [102, 70, 51], [148, 63, 60], [98, 61, 42], [122, 91, 77],
       [74, 29, 9], [117, 31, 15], [248, 172, 171], [248, 205, 203], [236, 199, 197], [248, 120, 120], [247, 72, 71],
       [140, 120, 107], [171, 164, 143], [217, 88, 84]]
ent("FIRE_O", "CS_NO_017", "card art: チャンス under Ken -> CHANCE", [
    {"erase": [7, 66, 131, 107], "match": M17, "tol": 28, "grow": 1},
    T("CHANCE", [10, 66, 128, 104], 40, color=[233, 0, 0], outline=[97, 48, 28], ow=2, minr=0.6)])
# ---------------- AIRPORT swan boat: 3号 painted on the hull -> No.3 (the 3 kept, faint 号 erased, "No." added before it)
ent("AIRPORT", "SWANBOAT", "hull number 3号 -> No.3 (original 3 kept; 号 erased from the neck colours; No. drawn left of the 3)", [
    {"erase": [183, 103, 196, 114], "match": [[184, 187, 185], [224, 218, 197]], "tol": 36, "grow": 1},
    T("No.", [163, 103, 176, 112], 9, color=[136, 145, 141], align="right", auto=False)])
save()
