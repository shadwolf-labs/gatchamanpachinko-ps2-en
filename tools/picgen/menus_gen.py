# Generates script/pictures/menus.json (MENU archive pictures). Run from the project folder.
import sys, json
sys.path.insert(0, 'tools')
import picedit
import numpy as np
from PIL import ImageFont

_F = {}
def font(size, kind='bold'):
    k = (size, kind)
    if k not in _F:
        _F[k] = ImageFont.truetype(picedit.FONTS[kind], size)
    return _F[k]

WARN = []

def layer_op(text, x0, x1, ry0, ry1, cap_top, size, align, color, outline, ow, dx=0, dy=0, ow_main=None):
    """One text op whose glyphs land with the top of 'H' at cap_top (+dy) and left edge/centre at the
    same place for every layer. ry0/ry1 = rows the box may use."""
    f = font(size)
    l, t, r, b = f.getbbox(text)
    tH = f.getbbox('H')[1]
    th = b - t + 2 * ow
    glyph_top = cap_top + dy + (t - tH)          # where bbox top must land
    oy = glyph_top - ow
    best = None
    for y0 in range(ry0, ry1):
        for y1 in range(y0 + 1, ry1 + 1):
            if y0 + ((y1 - y0) - th) // 2 == oy:
                if best is None or (y1 - y0) > (best[1] - best[0]):
                    best = (y0, y1)
    if best is None:
        WARN.append('no exact box for %r' % text)
        best = (ry0, ry1)
    if oy < best[0] or oy + th > best[1]:
        WARN.append('clipped vertically: %r oy=%d th=%d box=%s' % (text, oy, th, best))
    om = ow if ow_main is None else ow_main
    if align == 'left':
        bx0, bx1 = x0 + dx - (ow - om), x1 + dx - (ow - om)
    else:
        bx0, bx1 = x0 + dx, x1 + dx
    op = {"text": text, "box": [bx0, best[0], bx1, best[1]], "size": size, "color": list(color)}
    if ow:
        op["outline"] = list(outline); op["ow"] = ow
    if align != 'center':
        op["align"] = align
    return op

def width(text, size, ow):
    l, t, r, b = font(size).getbbox(text)
    return r - l + 2 * ow

def styled(text, x0, x1, ry0, ry1, cap_top, size, align, layers, minsq=0.62):
    """layers: list of (color, outline, ow, dx, dy); last = main layer."""
    main_ow = layers[-1][2]
    maxdx = max(l[3] for l in layers)
    bw = x1 - x0 - maxdx
    w = width(text, size, main_ow)
    if w > bw:
        sq = bw / w
        if sq < minsq:
            WARN.append('squeeze %.2f: %r' % (sq, text))
    ops = []
    for color, outline, ow, dx, dy in layers:
        ops.append(layer_op(text, x0, x0 + bw, ry0, ry1, cap_top, size, align, color, outline, ow, dx, dy, main_ow))
    return ops

# ---------------------------------------------------------------- styles
ME_FG, ME_OL = (145, 254, 255), (13, 22, 249)
def me(y, text, x0=7, x1=490, size=15, align='left'):
    """blue help text, 24-px rows"""
    return styled(text, x0, x1, y, y + 24, y + 6, size, align, [(ME_FG, ME_OL, 1, 0, 0)])

B_LAYERS = [((0, 0, 123), (0, 0, 90), 2, 2, 2), ((255, 255, 113), (253, 0, 0), 2, 0, 0)]
C_LAYERS = [((255, 255, 255), (255, 255, 255), 3, 0, 0), ((255, 200, 70), (79, 0, 0), 1, 0, 0)]
C_SMALL = [((255, 255, 255), (255, 255, 255), 2, 0, 0), ((255, 200, 70), (79, 0, 0), 1, 0, 0)]
D_LAYERS = [((60, 70, 110), (41, 48, 76), 5, 0, 0), ((255, 254, 127), (253, 0, 0), 2, 0, 0)]

CUR = {}
_PICS = {}
def ink_box(name, x0, y0, x1, y1):
    if name not in _PICS:
        _PICS[name] = picedit.Picture('MENU', name + '.TM2')
    px = _PICS[name].px[y0:y1, x0:x1]
    ys, xs = np.nonzero(px != 0)
    return x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1

FIT = []
def maxsize(text, ink, layers, sizes, floor=0.70):
    ix0, iy0, ix1, iy1 = ink
    lx = max(ow - dx for _, _, ow, dx, _ in layers); rx = max(ow + dx for _, _, ow, dx, _ in layers)
    ty = max(ow - dy for _, _, ow, _, dy in layers); by = max(ow + dy for _, _, ow, _, dy in layers)
    for size in sizes:
        l, t, r, b = font(size).getbbox(text)
        if (b - t) <= (iy1 - iy0) - ty - by and (ix1 - rx - ix0 - lx) / (r - l) >= floor:
            return size
    return sizes[-1]
def fit(text, ink, layers, align, sizes, good=0.72, floor=0.60):
    """English inside the Japanese ink box `ink` (all layers incl. outlines/shadow)."""
    ix0, iy0, ix1, iy1 = ink
    lx = max(ow - dx for _, _, ow, dx, _ in layers); rx = max(ow + dx for _, _, ow, dx, _ in layers)
    ty = max(ow - dy for _, _, ow, _, dy in layers); by = max(ow + dy for _, _, ow, _, dy in layers)
    G0, G1 = ix0 + lx, ix1 - rx
    Gw = G1 - G0
    best = None
    if CUR.get('size'):
        sizes = [CUR['size']]; good = floor
    for thr in (good, floor):
        for size in sizes:
            l, t, r, b = font(size).getbbox(text)
            if (b - t) > (iy1 - iy0) - ty - by:
                continue
            sq = min(1.0, Gw / (r - l))
            if sq >= thr:
                best = size; break
        if best: break
    if best is None:
        best = sizes[-1]; WARN.append('cannot fit %r in %s' % (text, ink))
    size = best
    l, t, r, b = font(size).getbbox(text)
    gw = min(r - l, Gw); gh = b - t
    gx = G0 if align == 'left' else G0 + (Gw - gw) // 2
    gy = iy0 + ty + ((iy1 - iy0) - ty - by - gh) // 2
    FIT.append((CUR.get('name'), text, size, round(min(1.0, Gw / (r - l)), 2)))
    ops = []
    for color, outline, ow, dx, dy in layers:
        op = {"text": text, "box": [int(gx - ow + dx), int(gy - ow + dy), int(gx + gw + ow + dx), int(gy + gh + ow + dy)],
              "size": size, "color": list(color), "align": "left"}
        if ow:
            op["outline"] = list(outline); op["ow"] = ow
        ops.append(op)
    return ops

def word(y, text, h=32, x0=0, x1=None, layers=B_LAYERS, align='left', sizes=range(22, 13, -1), ink=None):
    name = CUR['name']; W = CUR['w']
    box = ink or ink_box(name, x0, y, x1 or W, y + h)
    if CUR.get('probe') is not None:
        CUR['probe'].append(maxsize(text, box, layers, list(sizes)))
        return []
    return fit(text, box, layers, align, list(sizes))

def bstyle(y, text, size=22, **kw):
    return word(y, text, sizes=range(size, 13, -1), **kw)
def cstyle(y, text, x0=0, x1=None, size=18, layers=None, **kw):
    return word(y, text, x0=x0, x1=x1, layers=layers or C_LAYERS, align='center', sizes=range(size, 11, -1), **kw)
def dstyle(y, text, **kw):
    return word(y, text, h=40, layers=D_LAYERS, align='center', sizes=range(22, 13, -1), **kw)

def clear(x0, y0, x1, y1):
    return {"fill": [x0, y0, x1, y1], "index": 0}

SPEC = []
INV = []
EXTRA_INV = []
def pic(name, note, ops):
    SPEC.append({"arc": "MENU", "pic": name + ".TM2", "note": note, "ops": ops})

def rows(name, note, W, H, items, fn, **kw):
    """items: list of (jp, en or None); row i at y=i*H"""
    ops = []
    CUR.clear(); CUR['name'] = name; CUR['w'] = W
    if fn in (bstyle, cstyle, dstyle) and not kw.pop('per_row', False):   # one size for the whole list
        CUR['probe'] = []
        for i, (jp, en) in enumerate(items):
            if en is not None:
                fn(i * H, en, **kw)
        CUR['size'] = min(CUR.pop('probe'))
    for i, (jp, en) in enumerate(items):
        if en is None:
            INV.append((name, jp, '(kept)', 'left: no Japanese / English already'))
            continue
        y = i * H
        ops.append(clear(0, y, W, y + H))
        ops += fn(y, en, **kw)
        INV.append((name, jp, en, 'done'))
    pic(name, note, ops)

# ================================================================ content
# ---- ME0001: main menu help lines
rows('ME0001', 'main menu help lines (blue, 24-px rows)', 512, 24, [
    ('シミュレーションを開始します。', 'Starts the simulation.'),
    ('与えられたミッションをクリアしていくモードです。', 'A mode where you clear the missions you are given.'),
    ('いろいろな資料を観賞できます。', 'Browse a variety of bonus materials.'),
    ('サウンド、筐体、コントローラの設定を行います。', 'Configure the sound, cabinet and controller.'),
    ('データのセーブ、ロードを行います。', 'Save or load your data.'),
    ('タイトルに戻ります。', 'Returns to the title screen.'),
], me)

# ---- ME0002_A: strategy mode help (row 2 has a gap 40..60 for the setting digit)
ops = []
L = [('シミュレーションをはじめから開始します。', 'Starts a new simulation from the beginning.'),
     ('シミュレーションをつづきから開始します。', 'Continues the simulation where you left off.'),
     None,
     ('ランダムで設定 1～6 を決定し、シミュレーションを開始します。', 'Picks a random Setting 1-6 and starts the simulation.'),
     ('設定 6 の 5 倍の当選確率で、シミュレーションを開始します。', 'Starts the simulation with 5x the bonus odds of Setting 6.')]
for i, it in enumerate(L):
    y = i * 24
    ops.append(clear(0, y, 512, y + 24))
    if it is None:
        ops += me(y, 'Setting', 7, 40, size=13)
        ops += me(y, ': starts the simulation at this setting.', 61)
        INV.append(('ME0002_A', '設定 [N] でシミュレーションを開始します。', 'Setting [N]: starts the simulation at this setting.', 'done (number gap x40-60 kept)'))
    else:
        ops += me(y, it[1]); INV.append(('ME0002_A',) + it + ('done',))
pic('ME0002_A', 'strategy mode help lines; row 2 keeps the digit gap x40-60', ops)

# ---- ME0003_A: mission mode descriptions (gaps: rows 5,7-10 x7-39; row 11 x40-71; row 14 x102-132)
ops = []
L = [('お題の図柄を覚えるミッションです。', 'A mission where you memorize the target symbols.'),
     ('規定のメダル枚数を稼ぐミッションです。', 'A mission where you earn a set number of medals.'),
     ('バトルでベルクカッツェの体力を奪うミッションです。', "A mission where you drain Berg Katse's health in battle."),
     ('ジュンの攻撃時にお題の目押しが成功すると体力を奪うことができます。', "When Jun attacks, hit the target symbol to drain Katse's health.", 's14'),
     ('ジュンの防御時にお題の目押しが失敗すると体力が奪われます。', "When Jun defends, missing the target symbol drains Jun's health.", 's14'),
     ('[N]カウント以内にお題の図柄を揃えてください。', 'counts to line up the target symbols.', 'gap'),
     ('1000枚のメダルを稼いでください。', 'Earn 1000 medals.'),
     ('[N]カウントまでにミッションをクリアしてください。', 'counts to clear the mission.', 'gap'),
     ('[N]カウントまでに ベル の図柄を揃えてください。', 'counts to line up the Bell symbols.', 'gap'),
     ('[N]カウントまでに REG の図柄を揃えてください。', 'counts to line up the REG symbols.', 'gap'),
     ('[N]カウントまでに BIG の図柄を揃えてください。', 'counts to line up the BIG symbols.', 'gap'),
     ('設定 [N] の台で1000枚のメダルを稼いでください。', None, 'set'),
     ('時間無制限でお題の図柄を揃えてください。', 'No time limit: line up the target symbols.'),
     ('時間無制限でミッションをクリアしてください。', 'No time limit: clear the mission.'),
     ('お題の図柄が [N] 個欠けて”?”表示されます。', None, 'miss'),
     ('記憶を頼りに覚えた図柄を揃えてください。', 'Line up the symbols you memorized.')]
for i, it in enumerate(L):
    y = i * 24
    ops.append(clear(0, y, 512, y + 24))
    kind = it[2] if len(it) > 2 else None
    if kind == 'gap':
        ops += me(y, it[1], 42)
        INV.append(('ME0003_A', it[0], '[N] ' + it[1], 'done (number gap x7-39 kept)'))
    elif kind == 'set':
        ops += me(y, 'Setting', 7, 40, size=13)
        ops += me(y, 'machine: earn 1000 medals.', 74)
        INV.append(('ME0003_A', it[0], 'Setting [N] machine: earn 1000 medals.', 'done (number gap x40-71 kept)'))
    elif kind == 'miss':
        ops += me(y, 'Symbols:', 7, 101)
        ops += me(y, 'missing, shown as "?".', 134)
        INV.append(('ME0003_A', it[0], 'Symbols: [N] missing, shown as "?".', 'done (number gap x102-132 kept)'))
    elif kind == 's14':
        ops += me(y, it[1], size=14); INV.append(('ME0003_A', it[0], it[1], 'done'))
    else:
        ops += me(y, it[1]); INV.append(('ME0003_A', it[0], it[1], 'done'))
pic('ME0003_A', 'mission mode descriptions/rules; number gaps kept (rows 5,7-10 x7-39, row 11 x40-71, row 14 x102-132)', ops)

# ---- ME0004_A: gallery help lines
rows('ME0004_A', 'gallery mode help lines', 512, 24, [
    ('販促用のムービーを見ることができます。', 'Watch the promotional movies.'),
    ('パンフレット画像を見ることができます。', 'View the brochure images.'),
    ('各キャラクターの画像を見ることができます。', 'View images of each character.'),
    ('各液晶演出を見ることができます。', 'Watch each screen effect.'),
    ('BGM、SE、VOICEを聴くことができます。', 'Listen to the BGM, SE and VOICE.'),
    ('特典ムービーを見ることができます。', 'Watch the bonus videos.'),
    ('販促ムービーを見ることができます。', 'Watch the promo movie.'),
    ('健の画像を見ることができます。', 'View images of Ken.'),
    ('ジョーの画像を見ることができます。', 'View images of Joe.'),
    ('ジュンの画像を見ることができます。', 'View images of Jun.'),
    ('甚平の画像を見ることができます。', 'View images of Jinpei.'),
    ('竜の画像を見ることができます。', 'View images of Ryu.'),
    ('その他の画像を見ることができます。', 'View other images.'),
    ('空港ステージの液晶演出を見ることができます。', 'Watch the Airport Stage screen effect.'),
    ('ジュンVS女ベルクカッツェの液晶演出を見ることができます。', 'Watch the Jun VS Lady Berg Katse screen effect.'),
    ('機密護送の液晶演出を見ることができます。', 'Watch the Secret Escort screen effect.'),
    ('火喰い竜ステージの液晶演出を見ることができます。', 'Watch the Fire-Eating Dragon Stage screen effect.'),
    ('”隙だらけのG-3号”のムービーを見ることができます。', 'Watch the movie "G-3 Off Guard".'),
    ('”バードスタイルの秘密”のムービーを見ることができます。', 'Watch the movie "Secret of the Bird Style".'),
    ('”ジュンの待ち合わせ計画”のムービーを見ることができます。', 'Watch the movie "Jun\'s Rendezvous Plan".'),
    ('”三日月珊瑚礁の秘密”のムービーを見ることができます。', 'Watch the movie "Secret of the Crescent Coral Reef".'),
    ('”ピンチ！狙われたG-1号”のムービーを見ることができます。', 'Watch the movie "Danger! G-1 Targeted".'),
    ('”夜霧に消えたロマンス”のムービーを見ることができます。', 'Watch the movie "Romance Lost in the Night Fog".'),
    ('スタッフロールを見ることができます。', 'Watch the staff roll.'),
    ('ガッチャマンVSギャラクターの液晶演出を見ることができます。', 'Watch the Gatchaman VS Galactor screen effect.'),
    ('ガッチャマンVS火喰い竜の液晶演出を見ることができます。', 'Watch the Gatchaman VS Fire-Eating Dragon screen effect.'),
], me)

# ---- ME0005: options help (last row: button name drawn in x7-80)
ops = []
L = [('サウンドの設定を行います。', 'Adjust the sound settings.'),
     ('筐体表示の設定を行います。', 'Adjust the cabinet display settings.'),
     ('振動機能の設定を行います。', 'Adjust the vibration settings.'),
     ('各ボタンの設定を行います。', 'Assign a function to each button.'),
     ('サウンド出力の設定を行います。', 'Set the sound output.'),
     ('BGMの音量設定を行います。', 'Set the BGM volume.'),
     ('SE・VOICEの音量設定を行います。', 'Set the SE/VOICE volume.'),
     ('メダル払出音の音量設定を行います。', 'Set the volume of the medal payout sound.'),
     ('筐体の明るさの設定を行います。', 'Set the brightness of the cabinet.'),
     ('リールの明るさの設定を行います。', 'Set the brightness of the reels.'),
     ('筐体の環境表示の設定を行います。', "Set the cabinet's surroundings display."),
     ('メダル払出時の振動の設定を行います。', 'Set vibration when medals are paid out.'),
     ('ボーナス当選時の振動の設定を行います。', 'Set vibration when a bonus is won.')]
for i, it in enumerate(L):
    y = i * 24
    ops.append(clear(0, y, 512, y + 24)); ops += me(y, it[1]); INV.append(('ME0005',) + it + ('done',))
y = 13 * 24
ops.append(clear(80, y, 512, y + 24)); ops += me(y, ': choose its function.', 81)
INV.append(('ME0005', '[button]の設定を行います。', '[button]: choose its function.', 'done (button-name gap x7-80 kept)'))
pic('ME0005', 'options help lines; last row keeps the button-name gap x7-80 (name from ME0009)', ops)

# ---- ME0006: save/load help
rows('ME0006', 'save/load help lines', 512, 24, [
    ('データのセーブを行います。', 'Save your data.'),
    ('データのロードを行います。', 'Load your data.'),
    ('データのオートセーブを設定します。', 'Turn autosave on or off.'),
], me)

# ---- ME0009: button names (blue); symbols kept, ボタン replaced
ops = []
y = 0
ops.append(clear(0, 0, 96, 24)); ops += me(0, 'D-pad', 8, 90, size=16)
INV.append(('ME0009', '方向キー', 'D-pad', 'done'))
for i, (sym, x0) in enumerate([('○', 26), ('×', 26), ('△', 26), ('□', 26), ('L1', 30), ('L2', 30), ('R1', 30), ('R2', 30)], 1):
    y = i * 24
    ops.append(clear(x0, y, 96, y + 24)); ops += me(y, 'Button', x0 + 1, 80, size=13)
    INV.append(('ME0009', sym + 'ボタン', sym + ' Button', 'done (symbol art kept)'))
pic('ME0009', 'button names; symbol art (○×△□ L1 L2 R1 R2) kept, ボタン -> Button', ops)

# ---- MP05xx menus (yellow/red/blue shadow, 32-px rows, left at x7)
rows('MP0500', 'title menu: New Game / Continue', 256, 32,
     [('はじめから', 'New Game'), ('つづきから', 'Continue')], bstyle, size=22)
rows('MP0501', 'main menu words', 256, 32,
     [('攻略モード', 'Strategy Mode'), ('ミッションモード', 'Mission Mode'), ('ギャラリーモード', 'Gallery Mode'),
      ('環境設定', 'Options'), ('セーブ／ロード', 'Save / Load'), ('タイトルに戻る', 'Back to Title')], bstyle, size=22)
rows('MP0502', 'mission names', 256, 32,
     [('ギャラクターの挑戦状', "Galactor's Challenge"), ('シミュレーター大作戦', 'Operation Simulator'),
      ('女カッツェを追撃せよ！', 'Pursue Lady Katse!')], bstyle, size=22)
rows('MP0503', 'gallery menu words', 256, 32,
     [('販促ムービー', 'Promo Movie'), ('パンフレット画像', 'Brochure Images'), ('キャラクター画像', 'Character Images'),
      ('液晶演出', 'Screen Effects'), ('音楽鑑賞', 'Music'), ('特典映像', 'Bonus Video'), ('スタッフロール', 'Staff Roll')],
     bstyle, size=22)
rows('MP0504', 'options menu words', 256, 32,
     [('サウンド設定', 'Sound'), ('筐体表示設定', 'Cabinet Display'), ('振動機能設定', 'Vibration'), ('ボタン設定', 'Buttons')],
     bstyle, size=22)
rows('MP0505', 'Back', 256, 32, [('戻る', 'Back')], bstyle, size=22)
rows('MP0506', 'save/load menu words', 256, 32, [('セーブ', 'Save'), ('ロード', 'Load'), ('オートセーブ', 'Autosave')],
     bstyle, size=22)

# ---- MP07xx/MP08xx settings words (orange, white outer outline), centred like the original
rows('MP0705', 'sound settings words (centred at x99)', 256, 32,
     [('サウンド出力', 'Sound Output'), ('BGM音量設定', 'BGM Volume'), ('SE・VOICE音量設定', 'SE/VOICE Volume'),
      ('メダル払い出し音設定', 'Medal Payout Sound')], cstyle, x0=0, x1=198)
rows('MP0706', 'cabinet display settings words (centred at x99)', 256, 32,
     [('筐体の明るさ', 'Cabinet Brightness'), ('リールの明るさ', 'Reel Brightness'), ('筐体の環境表示', 'Cabinet Surroundings')],
     cstyle, x0=0, x1=198)
rows('MP0707', 'vibration settings words (centred at x99)', 256, 32,
     [('メダル払出時', 'On Medal Payout'), ('ボーナス当選時', 'On Bonus Win')], cstyle, x0=0, x1=198)
# MP0800: digit/symbol font; 天 and 国 are two 20-px glyph cells (x0-20, 20-40, y32-64)
ops = [clear(0, 32, 40, 64)]
CUR.clear(); CUR['name'] = 'MP0800'; CUR['w'] = 256
ops += cstyle(32, 'Heaven', 0, 40, layers=C_SMALL)
pic('MP0800', 'number font; glyph cells 天/国 (x0-20/20-40) -> Heaven across both cells', ops)
INV.append(('MP0800', '天国 (two glyph cells)', 'Heaven', 'done (one word across both cells; digits/arrows/+-×/ kept)'))
rows('MP0806', 'Stereo / Mono', 128, 32, [('ステレオ', 'Stereo'), ('モノラル', 'Mono')], cstyle, x0=0, x1=128)
rows('MP0807', 'volume levels; OFF kept', 64, 32, [('小', 'Low'), ('中', 'Mid'), ('大', 'High'), ('OFF', None)],
     cstyle, x0=0, x1=64, layers=C_SMALL)
rows('MP0808A', 'brightness levels (centred at x32)', 128, 32, [('標準', 'Normal'), ('明るい', 'Bright'), ('暗い', 'Dark')],
     cstyle, x0=0, x1=64)
rows('MP0809', 'button functions (centred, 128 wide)', 128, 32,
     [('無し', 'None'), ('MAX BET', None), ('1枚 BET', '1-BET'), ('スタートレバー', 'Start Lever'),
      ('左停止ボタン', 'Left Stop'), ('中停止ボタン', 'Middle Stop'), ('右停止ボタン', 'Right Stop'),
      ('視点切替', 'Switch View'), ('メニュー呼出', 'Open Menu'), ('カメラ移動', 'Move Camera'),
      ('カメラ回転', 'Rotate Camera'), ('拡大', 'Zoom In'), ('縮小', 'Zoom Out'),
      ('左スティック', 'Left Stick'), ('右スティック', 'Right Stick')], cstyle, x0=0, x1=128, layers=C_SMALL, per_row=True)
rows('MP0810', 'Back', 128, 32, [('戻る', 'Back')], cstyle, x0=0, x1=64)

# ---- MP09xx / MP11xx / MP12xx (yellow/red/blue shadow)
rows('MP0900', 'machine types', 256, 32, [('Aタイプ', 'A Type'), ('RTタイプ', 'RT Type')], bstyle, size=22)
rows('MP0902', 'character image list (text starts at x63)', 336, 32,
     [('大鷲の健(G1号)', 'Ken the Eagle (G-1)'), ('コンドルのジョー(G2号)', 'Joe the Condor (G-2)'),
      ('白鳥のジュン(G3号)', 'Jun the Swan (G-3)'), ('燕の甚平(G4号)', 'Jinpei the Swallow (G-4)'),
      ('みみずくの竜(G5号)', 'Ryu the Owl (G-5)'), ('その他', 'Others')], bstyle, x0=63, x1=334, size=22)
rows('MP0903', 'screen effect list', 256, 32,
     [('空港ステージ', 'Airport Stage'), ('ジュンVS女ベルクカッツェ', 'Jun VS Lady Berg Katse'),
      ('機密護送', 'Secret Escort'), ('火喰い竜ステージ', 'Fire-Eating Dragon Stage'),
      ('ガッチャマンVSギャラクター', 'Gatchaman VS Galactor'), ('ガッチャマンVS火喰い竜', 'Gatchaman VS Fire-Eating Dragon')],
     bstyle, size=22)
rows('MP0904', 'bonus movie titles', 256, 32,
     [('夜霧に消えたロマンス', 'Romance Lost in the Night Fog'), ('隙だらけのG-3号', 'G-3 Off Guard'),
      ('バードスタイルの秘密', 'Secret of the Bird Style'), ('ジュンの待ち合わせ計画', "Jun's Rendezvous Plan"),
      ('三日月珊瑚礁の秘密', 'Secret of the Crescent Coral Reef'), ('ピンチ！狙われたG-1号', 'Danger! G-1 Targeted')],
     bstyle, size=22)
rows('MP1100', 'mission difficulty; Beginner/Intermediate/Expert do not fit the 51-px pieces -> Easy/Normal/Hard', 256, 32,
     [('初級', 'Easy'), ('中級', 'Normal'), ('上級', 'Hard')], bstyle, x1=128, size=22)
rows('MP1102', 'machine settings (kept within x7-128)', 256, 32,
     [('設定1', 'Setting 1'), ('設定2', 'Setting 2'), ('設定3', 'Setting 3'), ('設定4', 'Setting 4'),
      ('設定5', 'Setting 5'), ('設定6', 'Setting 6'), ('設定？', 'Setting ?'), ('天国', 'Heaven')], bstyle, x1=128, size=22)
rows('MP1200', 'unlock message pieces: [In Mission Mode,] NAME [is now selectable!] / [In Gallery Mode,] NAME [has been added!]',
     336, 32,
     [('ミッションモードの', 'In Mission Mode,'), ('ギャラリーモードに', 'In Gallery Mode,'),
      ('が追加されました', 'has been added!'), ('が選択可能になりました', 'is now selectable!')], bstyle, x1=334, size=22)
rows('MP1201', 'gallery unlock labels (kept within x7-128)', 256, 32,
     [('公開率', 'Unlocked %'), ('公開数', 'Unlocked')], bstyle, x1=128, size=22)

# ---- MP_04 / MP_04_A: big title words (glow), centred at x112, 40-px rows
rows('MP_04', 'mode select title words (centred at x112)', 256, 40,
     [('モード選択', 'Mode Select'), ('攻略モード', 'Strategy Mode'), ('ミッションモード', 'Mission Mode'),
      ('ギャラリーモード', 'Gallery Mode'), ('環境設定', 'Options'), ('セーブ／ロード', 'Save / Load')], dstyle)
rows('MP_04_A', 'gallery title words (centred at x112)', 256, 40,
     [('パンフレット画像', 'Brochure Images'), ('キャラクター画像', 'Character Images'), ('音楽鑑賞', 'Music'),
      ('液晶演出', 'Screen Effects')], dstyle)

# ================================================================ write
json.dump(SPEC, open('script/pictures/menus.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
with open('work/inventory/menus.tsv', 'w', encoding='utf-8') as f:
    f.write('archive\tpicture\tjapanese\tenglish\tstatus\n')
    for name, jp, en, st in INV:
        f.write('MENU\t%s.TM2\t%s\t%s\t%s\n' % (name, jp, en, st))
    for line in EXTRA_INV:
        f.write(line + '\n')
for w in WARN:
    print('WARN', w)
print(len(SPEC), 'pictures,', len(INV), 'inventory lines')
