MN, MS, DM = 'GAME_MN', 'GAME_MS', 'GAME_DM'
# ---------------- GAME_MN
ops = []
for (y0, y1), t in zip([(0, 40), (40, 80)], ["AUTOPLAY", "BONUS SKIP"]):
    ops.append(fill([10, y0, 246, y1]))
    ops += styled(t, [12, y0, 244, y1], 30, [((153, 51, 30), (49, 62, 102), 5), ((153, 51, 30), (115, 145, 245), 3),
                                              ((230, 90, 30), (110, 30, 20), 1)],
                  bands=[((254, 141, 39), 0.75), ((254, 178, 38), 0.35)], tag='AUTOPLAY_FONT')
add(MN, "AUTOPLAY_FONT.TM2", "two whole captions (not a character set): autoplay on / bonus being skipped", ops)

ext = [90, 73, 71, 75, 58, 73, 43, 38, None, None, 70, 110, 73]
tx = ["Bonus Log", "Hit Flag", "Invested", "Medals Won", "Games", "Since Bonus", "Mode", "Ctrl", None, None,
      "Win Log", "RT Games Left", "Force Flag"]
ops = []
for i, (e, t) in enumerate(zip(ext, tx)):
    if t is None: continue
    y = i * 24
    ops.append(fill([0, y, e + 1, y + 24]))
    ops += styled(t, [1, y, e + 1, y + 22], 13, PLATE, 'left', tag='OP02')
add(MN, "OP02.TM2", "data panel labels (24-px rows, cream plates, left)", ops)

ops = []
lines = [("After BIG BONUS: 500-game Replay Time", 6, (255, 255, 255)),
         ("After BIG BONUS: 150-game Replay Time", 6, (255, 255, 255)),
         ("Ends at 346+ medals paid out", 9, (255, 255, 255)),
         ("Ends after 8 wins or 12 games", 9, (255, 255, 255)),
         ("Replay Time end symbols", 25, (253, 253, 1))]
for i, (t, x, c) in enumerate(lines):
    y = i * 24
    ops.append(fill([0, y, 336, y + 24]))
    ops += styled(t, [x, y, 334, y + 24], 15, [(c, None, 0)], 'left', tag='OP0401')
add(MN, "OP0401.TM2", "bonus rules lines (24-px rows)", ops)

ops = []
for i, (e, t) in enumerate(zip([161, 161, 128, 86, 191, 111, 156, 170],
        ["Screen Display", "Strategy Display", "Data Analysis", "Setting", "Autoplay Settings", "Options",
         "Save / Load", "Quit Strategy Mode"])):
    y = i * 32
    ops.append(fill([0, y, e + 1, y + 32]))
    ops += styled(t, [1, y, e + 1, y + 32], 19, ORANGE, 'left', tag='PP0501')
add(MN, "PP0501.TM2", "strategy-mode menu (32-px rows, left)", ops)
ops = []
for i, (e, t) in enumerate(zip([147, 161, 155, 130], ["Sound", "Cabinet Display", "Vibration", "Buttons"])):
    y = i * 32
    ops.append(fill([0, y, e + 1, y + 32]))
    ops += styled(t, [1, y, e + 1, y + 32], 19, ORANGE, 'left', tag='PP0504')
add(MN, "PP0504.TM2", "options menu (32-px rows, left)", ops)

centred_list(MN, "PP0700.TM2", "screen display settings items", ["Medals Won", "Total Games", "Games Since Bonus",
             "BIG Count", "REG Count", "Bonus Log", "Small Win Log", "Invested"], 32, (8, 192), 18)
centred_list(MN, "PP0701.TM2", "strategy display settings items", ["Reel Layout", "Slide Count", "RT Games Left",
             "Hit Flag", "Internal Mode", "Control State", "Forced Flag Symbol", "Forced Flag Count", "Forced Flag"],
             32, (4, 195), 18)
centred_list(MN, "PP0702.TM2", "data analysis items", ["Play Data", "Slump Graph", "Reel Log", "Reach-me",
             "Odds Table", "Reel Chart", "Bonus Odds", "Bonus Log"], 32, (30, 168), 18)
centred_list(MN, "PP0703.TM2", "machine settings items", ["Setting", "Bonus Setting", "Reel Speed",
             "Reel Wait", "Skip Bonus Games"], 32, (8, 193), 18)
centred_list(MN, "PP0704.TM2", "autoplay settings items", ["Autoplay", "Play Style", "Autoplay Speed", "Effect Wait",
             "Stop Rules", "Stop Rule Details"], 32, (12, 189), 18)
centred_list(MN, "PP0705.TM2", "sound settings items", ["Sound Output", "BGM Volume", "SE/VOICE Volume",
             "Medal Payout Sound"], 32, (2, 197), 18)
centred_list(MN, "PP0706.TM2", "cabinet display items", ["Cabinet Brightness", "Reel Brightness",
             "Cabinet Surroundings"], 32, (8, 192), 18)
centred_list(MN, "PP0707.TM2", "vibration items", ["On Medal Payout", "On Bonus Win"], 32, (8, 192), 18)
centred_list(MN, "PP0802.TM2", "speed values", ["Normal", "Slow 1", "Slow 2"], 32, (1, 63), 16)
centred_list(MN, "PP0803.TM2", "play style values", ["No Aiming", "AI Play"], 32, (4, 124), 18)
centred_list(MN, "PP0804.TM2", "autoplay speed values", ["Normal", "Double", "Fast"], 32, (1, 63), 16)
centred_list(MN, "PP0805.TM2", "autoplay stop conditions", ["None", "Medal Target", "Budget Spent", "Game Limit",
             "BIG Hit", "BIG End", "REG Hit", "REG End", "Replay Time Start", "Replay Time End", "Miss"],
             32, (1, 127), 17)
centred_list(MN, "PP0806.TM2", "sound output values", ["Stereo", "Mono"], 32, (8, 120), 18)
centred_list(MN, "PP0807.TM2", "volume values (OFF kept)", ["Low", "Mid", "High", None], 32, (2, 62), 17)
centred_list(MN, "PP0808.TM2", "brightness values", ["Normal", "Bright", "Dark"], 32, (1, 63), 16)
centred_list(MN, "PP0809.TM2", "button assignment values (MAX BET kept)", ["None", None, "1-BET", "Start Lever",
             "Left Stop", "Middle Stop", "Right Stop", "Switch View", "Open Menu", "Move Camera", "Rotate Camera",
             "Zoom+", "Zoom-", "Left Stick", "Right Stick"], 32, (0, 128), 17)
centred_list(MN, "PP0810.TM2", "play data labels", ["Play Info", "Total Games", "Games per 1000 Yen", "BIG Count",
             "BIG Odds", "REG Count", "REG Odds", "Bonus Odds", "Payout %"], 32, (2, 199), 18)
centred_list(MN, "PP0811.TM2", "medal data labels", ["Medal Info", "Medals In", "Medals Out", "Net Medals",
             "Medals Won", "Invested", "Exch. Rate", "Exch. Value", "Balance"], 32, (2, 199), 18)
centred_list(MN, "PP0812.TM2", "bonus log column labels", ["Bonus Log", "Games Since Bonus", "Win Symbol",
             "Medals Won", "Log"], 32, (2, 199), 18)
centred_list(MN, "PP0813.TM2", "back / set", ["Back", "Set"], 32, (2, 64), 17)
centred_list(MN, "PP0814.TM2", "save menu", ["Save", "Load", "Autosave"], 32, (30, 170), 18)
centred_list(MN, "PP0815.TM2", "confirm messages", ["Going to the Options menu.", "Quitting Strategy Mode."],
             32, (4, 252), 18)
centred_list(MN, "PP0816.TM2", "continue / once", ["Continue", "Once"], 32, (1, 63), 16)
centred_list(MN, "PP0817.TM2", "none / yes", ["None", "Yes"], 32, (1, 63), 16)

ops = [fill([4, 0, 332, 48])]
ops += styled("AUTOPLAY END", [6, 0, 330, 48], 30, [((244, 5, 5), (253, 204, 12), 6), ((244, 5, 5), (254, 235, 165), 4),
              ((244, 5, 5), (75, 10, 8), 1)], tag='PP0900')
add(MN, "PP0900.TM2", "autoplay finished banner", ops)

ops = []
msg = ["Autoplay stop condition", None, "Maximum games played.", "No more play is possible.", "has been met.",
       "Press the ○ button."]
for i, t in enumerate(msg):
    y = i * 48
    ops.append(fill([6, y, 330, y + 48]))
    if t:
        ops += styled(t, [8, y + 4, 328, y + 44], 20, BROWN, tag='PP0901')
y = 48
ops += styled("The Setting was", [8, y + 4, 199, y + 44], 20, BROWN, 'right', tag='PP0901')
ops += styled("this time.", [227, y + 4, 328, y + 44], 20, BROWN, 'left', tag='PP0901')
add(MN, "PP0901.TM2", "autoplay end message lines (48-px rows); line 2 keeps the gap x 199-227 for the Setting digit", ops)

ops = [fill([27, 0, 116, 32]), fill([155, 0, 254, 32])]
ops += styled(": BIG win", [27, 2, 116, 32], 17, BLUE, 'left', tag='PP1000')
ops += styled(": REG win", [155, 2, 254, 32], 17, BLUE, 'left', tag='PP1000')
ops.append(fill([0, 32, 256, 64]))
ops += styled("Only in-order stops, bonus pending", [2, 34, 254, 64], 15, BLUE, 'left', tag='PP1000')
add(MN, "PP1000.TM2", "graph legend (coloured squares kept)", ops)

# ---------------- GAME_MS
GRAD_O = [((244, 244, 244), (244, 244, 244), 4), ((230, 100, 10), (32, 32, 32), 2)]
ops = []
for (y0, y1, e0, e1), t in zip([(0, 40, 24, 232), (40, 80, 22, 234)], ["SUCCESSES", "SUCCESS RATE"]):
    ops.append(fill([e0, y0, e1, y1]))
    ops += styled(t, [e0, y0, e1, y1], 28, GRAD_O, bands=[((245, 150, 20), 0.7), ((250, 210, 50), 0.3)], tag='MP1202')
add(MS, "MP1202.TM2", "mission result labels (successful games / aim success rate)", ops)

W = [((248, 248, 248), (8, 8, 8), 1)]
ops = [fill([0, 0, 256, 30]), fill([0, 30, 256, 60])]
ops += styled("games to win", [3, 1, 252, 29], 20, W, 'left', tag='MP1303')
ops += styled("medals!", [4, 31, 252, 59], 20, W, 'left', tag='MP1303')
add(MS, "MP1303.TM2", "mission text: [N] games to win / [M] medals! (numbers drawn before each line)", ops)

ops = [fill([0, 0, 256, 30]), fill([0, 30, 256, 60])]
ops += styled("Hit all the set aims", [2, 1, 254, 29], 20, W, 'left', tag='MP1304')
ops += styled("to defeat", [10, 31, 112, 59], 20, W, 'right', tag='MP1304')
ops += styled("Berg Katse!", [118, 31, 252, 59], 20, [((248, 0, 0), (56, 0, 0), 1)], 'left', tag='MP1304')
add(MS, "MP1304.TM2", "mission text; Berg Katse in red as in the original", ops)

ops = [fill([0, 0, 256, 30]), fill([0, 30, 256, 60])]
ops += styled("Memorize the set symbols", [2, 1, 252, 29], 20, W, 'left', tag='MP1306')
ops += styled("sec to line up!", [4, 31, 252, 59], 20, W, 'left', tag='MP1306')
add(MS, "MP1306.TM2", "mission text: ... / [N] sec to line up! (number drawn before line 2)", ops)

ops = []
for i, t in enumerate(["MISSION COMPLETE", "MISSION FAILED"]):
    y = i * 60
    ops.append(fill([0, y, 256, y + 60], 255))
    ops += styled(t, [2, y + 2, 254, y + 58], 34, [((254, 254, 254), (254, 254, 254), 4), ((200, 10, 2), (50, 2, 6), 2)],
                  bands=[((235, 50, 8), 0.75), ((250, 110, 15), 0.55), ((254, 160, 20), 0.35), ((254, 210, 30), 0.15)], tag='MP1600')
add(MS, "MP1600.TM2", "mission complete / mission failed banners", ops)

ops = []
for (y0, y1), t in zip([(0, 48), (48, 96)], ["RETRY", "QUIT"]):
    ops.append(fill([2, y0, 126, y1]))
    ops += styled(t, [4, y0 + 2, 124, y1 - 2], 30, [((254, 254, 254), (255, 255, 255), 4), ((4, 63, 140), (0, 0, 102), 2)],
                  bands=[((9, 126, 230), 0.7), ((18, 254, 254), 0.35)], tag='MP1602')
add(MS, "MP1602.TM2", "retry / quit", ops)

ops = []
for (y0, y1, e1), t in zip([(0, 80, 222), (80, 160, 222), (160, 240, 222), (240, 320, 222)],
                           ["SYMBOLS", "MEMORIZE!", "LINE UP!", "REMEMBER"]):
    ops.append(fill([0, y0, e1, y1]))
    ops += styled(t, [4, y0 + 4, e1, y1 - 4], 44, [((255, 255, 255), (255, 255, 255), 5), ((171, 0, 0), (54, 0, 9), 2)],
                  'left', bands=[((215, 40, 8), 0.8), ((240, 100, 15), 0.6), ((250, 150, 25), 0.4), ((254, 205, 40), 0.2)], tag='MP1604')
add(MS, "MP1604.TM2", "mission captions (symbols / memorize! / line up! / remember); uniform 80-px full-width rows", ops)

# ---------------- GAME_DM
ops = [fill([28, 0, 232, 40])]
ops += styled("DEMO PLAY", [30, 0, 230, 40], 30, [((144, 43, 0), (49, 62, 102), 5), ((144, 43, 0), (115, 146, 244), 3),
              ((210, 80, 10), (47, 14, 0), 1)], bands=[((240, 120, 20), 0.75), ((254, 180, 40), 0.35)], tag='DEMO_FONT')
add(DM, "DEMO_FONT.TM2", "one whole caption 'demo play in progress' (not a character set)", ops)

ops = []
for i, t in enumerate(["Brochure Images", "Character Images", "Music", "Screen Effects"]):
    y = i * 40
    ops.append(fill([4, y, 220, y + 40]))
    ops += styled(t, [5, y, 219, y + 40], 27, [((253, 0, 0), (60, 70, 110), 4), ((255, 230, 60), (253, 0, 0), 2)],
                  bands=[((255, 250, 200), 0.4)], tag='MP_04_A')
add(DM, "MP_04_A.TM2", "gallery item titles", ops)

# ---------------- number fonts: kanji cells the game puts after/among digits (天国 通常 特殊 円 枚 回).
# Each cell is cut out on its own, so every English piece stays inside its own cell's ink box: two-cell words
# are split (first half right-aligned, second half left-aligned so they read as one word), one size and one
# squeeze for the whole word. 円 -> ¥, 枚 -> MED (medals), 回 -> x (times: counts and games).
def cellword(chunks, size, layers, bands=None):
    """chunks: [(text, cell ink box, align)] -> ops (cells cleared first)."""
    om = max(l[2] for l in layers)
    r = min(1.0, min((b[2] - b[0]) / (gw(t, size)[0] + 2 * om) for t, b, a in chunks))
    if r < 0.43:
        WARN.append('%r squeeze %.2f' % ([c[0] for c in chunks], r))
    ops = []
    for t, b, a in chunks:
        ops.append(fill(b))
        wi = min(b[2] - b[0], -(-int(r * (gw(t, size)[0] + 2 * om) * 1000) // 1000))
        x0 = b[0] if a == 'left' else b[2] - wi if a == 'right' else b[0] + (b[2] - b[0] - wi) // 2
        bx = [x0, b[1], x0 + wi, b[3]]
        if (bx[3] - bx[1]) % 2: bx[3] -= 1
        ops += _styled(t, bx, size, layers, 'center', bands)
    return ops

def numfont(cells, size, layers, bands=None, unit_up=4):
    ops = []
    for a, b in (('天', '国'), ('通', '常'), ('特', '殊')):
        if a in cells:
            w1, w2 = {'天': ('HEA', 'VEN'), '通': ('NOR', 'MAL'), '特': ('SPE', 'CIAL')}[a]
            ops += cellword([(w1, cells[a], 'right'), (w2, cells[b], 'left')], size, layers, bands)
    ops += cellword([('¥', cells['円'], 'center')], size + unit_up, layers, bands)
    ops += cellword([('MED', cells['枚'], 'center')], size, layers, bands)
    ops += cellword([('x', cells['回'], 'center')], size + unit_up, layers, bands)
    return ops

OPC = dict(天=(61, 26, 79, 47), 国=(82, 26, 98, 47), 通=(101, 26, 119, 47), 常=(121, 25, 138, 47),
           特=(141, 25, 159, 47), 殊=(161, 25, 179, 47), 円=(182, 26, 198, 47), 枚=(201, 25, 219, 47), 回=(222, 26, 238, 47))
for arc in (MN, MS):
    add(arc, "OP03.TM2", "number font (data panel): 天国/通常/特殊 -> HEA|VEN NOR|MAL SPE|CIAL over their two cells, "
        "円 ¥, 枚 MED, 回 x; digits and symbols kept",
        numfont(OPC, 13, [((255, 255, 255), (54, 22, 97), 1)]))
PPC = dict(天=(2, 35, 18, 63), 国=(22, 35, 38, 63), 回=(161, 36, 179, 61), 円=(181, 36, 199, 61), 枚=(201, 34, 219, 63))
add(MN, "PP0800.TM2", "number font (blue glow): 天国 -> HEA|VEN over its two cells, 回 x, 円 ¥, 枚 MED; rest kept",
    [fill([0, 32, 40, 64]), fill([160, 32, 220, 64])] +    # whole cells incl. glow (text boxes are narrower)
    numfont(PPC, 15, [((0, 31, 228), (0, 0, 57), 3), ((252, 238, 213), (0, 31, 228), 1)]))
MPC = dict(天=(3, 97, 45, 143), 国=(52, 97, 92, 143), 回=(100, 145, 140, 191), 円=(148, 145, 188, 191), 枚=(194, 144, 238, 191))
add(MS, "MP1204.TM2", "big red number font: 天国 -> HEA|VEN over its two cells, 回 x, 円 ¥, 枚 MED; rest kept",
    numfont(MPC, 30, [((255, 255, 255), (255, 255, 255), 3), ((214, 0, 0), (0, 0, 0), 2)],
            bands=[((236, 40, 40), 0.7), ((246, 110, 110), 0.5), ((252, 175, 175), 0.32), ((255, 235, 235), 0.14)], unit_up=8))
