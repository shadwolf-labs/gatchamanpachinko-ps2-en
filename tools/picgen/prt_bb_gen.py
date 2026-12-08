import sys, json, os
import os as _os; ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT + '/tools'); sys.path.insert(0, HERE)
os.chdir(ROOT)
import numpy as np, picedit, texts
from PIL import ImageFont
from collections import Counter
FONT = ROOT + '/tools/from_ps1/fonts/DejaVuSans-Bold.ttf'
ARC = 'P_RT/BB'
specs, tsv = [], []

def inkbox(n, region):
    p = picedit.Picture(ARC, n + '.TM2'); a = np.array(p.rgba())
    x0, y0, x1, y1 = region
    sub = a[y0:y1, x0:x1].reshape(-1, 4)
    k = [tuple(v) for v in sub]; bg = Counter(k).most_common(1)[0][0]
    m = np.array([t != bg for t in k]).reshape(y1 - y0, x1 - x0)
    ys, xs = np.nonzero(m)
    return x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1

# ---------------- profile strips: size 11 bold, hard edges, baseline at row 10
SZ, BASE = 11, 10
SMOOTH = True
FACT = 0.74
F = ImageFont.truetype(FONT, SZ * 4); ASC = F.getmetrics()[0]
groups = {"BA0058": "Dr. Nambu profile", "BA0065": "Ken profile", "BA0071": "Joe profile", "BA0078": "Jun profile",
          "BA0083": "Jinpei profile", "BA0088": "Ryu profile", "BA0095": "Berg Katse profile",
          "BA106": "Galactor Soldier profile", "BA113": "Science Ninja Team profile", "BA120": "Leader X profile",
          "BA150": "trivia", "BA152": "special moves"}
cur = ""
for pic, jp, en in texts.STRIPS:
    cur = groups.get(pic, cur)
    a, b = map(int, texts.LIM[pic].split('-'))
    x0 = 0 if a <= 2 else a - 2
    x1 = min(180, b + 2)
    l, t, r, bt = F.getbbox(en)
    th = -(-(bt - t) // 4)
    y0 = int(round(BASE - (ASC - t) / 4))
    y1 = min(12, y0 + th)
    align = "left"
    nat = (r - l) / 4
    if pic == "BA153":   # under "Tornado Fighter" of BA152
        lw = F.getbbox("Specials: ")
        x0 = max(x0, int(round((lw[2] - lw[0]) / 4 * FACT)))
    x1 = min(x1, x0 + int(-(-nat * FACT // 1)))   # same condensing on every strip
    ops = [{"fill": [0, 0, 180, 12], "index": 0},
           {"text": en, "box": [x0, y0, x1, y1], "size": SZ, "font": "bold", "smooth": SMOOTH,
            "color": [248, 248, 248], "align": align}]
    specs.append({"arc": ARC, "pic": pic + ".TM2", "note": "%s strip (white 11px pixel text on black, one line; rows 12-15 = padding)" % cur, "ops": ops})
    tsv.append((pic, jp, en, "done (%s)" % cur))

# ---------------- name plates (100x16 area, light grey antialiased gothic on black, centred)
NAMES = [("BA0037", "ギャラクター兵", "Galactor Soldier", 13), ("BA0038", "白鳥のジュン", "Jun the Swan", 13),
         ("BA0039", "（G3号）", "(G-3)", 14), ("BA0040", "コンドルのジョー", "Joe the Condor", 13),
         ("BA0041", "（G2号）", "(G-2)", 14), ("BA0042", "ベルクカッツェ", "Berg Katse", 13),
         ("BA0044", "科学忍者隊", "Science Ninja Team", 11), ("BA0045", "大鷲の健", "Ken the Eagle", 12),
         ("BA0046", "（G1号）", "(G-1)", 14), ("BA0047", "燕の甚平", "Jinpei the Swallow", 10),
         ("BA0048", "（G4号）", "(G-4)", 14), ("BA0049", "総裁X", "Leader X", 12),
         ("BA0050", "南部博士", "Dr. Nambu", 13), ("BA0055", "みみずくの竜", "Ryu the Owl", 13),
         ("BA0056", "（G5号）", "(G-5)", 14)]
for pic, jp, en, sz in NAMES:
    H = 24 if pic == "BA0050" else 16
    ix0, iy0, ix1, iy1 = inkbox(pic, (0, 0, 100, H))
    box = [max(0, ix0 - 2), iy0, min(100, ix1 + 2), iy1]
    specs.append({"arc": ARC, "pic": pic + ".TM2", "note": "name plate (profile screen); area 100x%d, rest white padding" % H,
                  "ops": [{"fill": [0, 0, 100, H], "index": 0},
                          {"text": en, "box": box, "size": sz, "font": "bold", "color": [224, 224, 224]}]})
    tsv.append((pic, jp, en, "done (name plate)"))

# ---------------- GT medals: header 終了条件 -> ENDS AT; BA208/BA215 also 総裁X -> LEADER X
MED = {"BA205": "150 GAME", "BA206": "500 GAME", "BA207": "BONUS", "BA208": "総裁X",
       "BA212": "150 GAME", "BA213": "500 GAME", "BA214": "BONUS", "BA215": "総裁X"}
for pic, rest in MED.items():
    p = picedit.Picture(ARC, pic + '.TM2'); a = np.array(p.rgba()).astype(int)
    reg = a[28:44, 26:90, :3]
    ys, xs = np.nonzero(reg.max(2) < 90)
    hb = [26 + xs.min(), 28 + ys.min(), 26 + xs.max() + 1, 28 + ys.max() + 1]
    ops = [{"erase": [hb[0] - 2, hb[1] - 2, hb[2] + 2, hb[3] + 2], "match": [[0, 0, 0]], "tol": 100, "grow": 1},
           {"text": "ENDS AT", "box": hb, "size": 11, "font": "bold", "color": [0, 0, 0]}]
    jp = "終了条件 (+ %s)" % rest
    en = "ENDS AT (+ %s)" % rest
    if rest == "総裁X":
        x0, y0, x1, y1 = 24, 75, 92, 101
        sub = a[y0:y1, x0:x1, :3].reshape(-1, 3)
        reg = a[y0:y1, x0:x1, :3]
        ring = np.concatenate([reg[0], reg[-1], reg[:, 0], reg[:, -1]])
        ringc = np.unique(ring, axis=0).astype(int)
        cols = np.unique(reg.reshape(-1, 3), axis=0).astype(int)
        far = [list(map(int, c)) for c in cols if np.abs(ringc - c).max(1).min() > 20]
        ops += [{"erase": [x0, y0, x1, y1], "match": far, "tol": 6, "grow": 1}]
        ops.append({"text": "LEADER X", "box": [26, 77, 90, 97], "size": 16, "font": "bold",
                    "color": [16, 0, 16], "outline": [248, 248, 248], "ow": 2})
        ops.append({"text": "LEADER X", "box": [26, 77, 90, 97], "size": 16, "font": "bold",
                    "color": [136, 24, 120], "outline": [16, 0, 16], "ow": 1})
        jp, en = "終了条件 / 総裁X", "ENDS AT / LEADER X"
    specs.append({"arc": ARC, "pic": pic + ".TM2", "note": "GT medal (%s): black header on %s; numbers/GAME/BONUS already English" % (
        rest, "gold" if pic < "BA209" else "silver"), "ops": ops})
    tsv.append((pic, jp, en, "done (GT end-condition medal)"))

# ---------------- big outlined lines
for pic, jp, en, sz in [("BA216", "ガッチャマンタイム", "GATCHAMAN TIME", 42), ("BA217", "お楽しみください。", "Please enjoy!", 38)]:
    p = picedit.Picture(ARC, pic + '.TM2')
    bgi = int(np.bincount(p.px.ravel()).argmax())
    ix0, iy0, ix1, iy1 = inkbox(pic, (0, 0, 384, 48))
    specs.append({"arc": ARC, "pic": pic + ".TM2", "note": "big outlined message line shown when GT starts (grey letters, dark blue outline)",
                  "ops": [{"fill": [0, 0, 384, 48], "index": bgi},
                          {"text": en, "box": [ix0, iy0, ix1, iy1], "size": sz, "font": "bold",
                           "color": [224, 224, 224], "outline": [48, 80, 104], "ow": 2}]})
    tsv.append((pic, jp, en, "done (GT start message)"))

order = lambda s: s["pic"]
specs.sort(key=order)
json.dump(specs, open('script/pictures/prt_bb.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=int)
tsv.sort()
with open('work/inventory/prt_bb.tsv', 'w', encoding='utf-8') as f:
    f.write("archive\tpicture\tjapanese\tenglish\tstatus\n")
    for pic, jp, en, st in tsv:
        f.write("P_RT/BB\t%s\t%s\t%s\t%s\n" % (pic, jp, en, st))
print(len(specs), "specs")
