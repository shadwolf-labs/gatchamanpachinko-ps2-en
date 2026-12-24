"""Voice subtitles: English lines drawn at the bottom of the screen while a machine voice clip plays.

How it works (worked out 2026-12-07, see NOTES.md "Voice subtitles"):
- Every sound is requested through $1A1DE0 (a0 = one of the 701 0x20-byte sound entries at $2830F0; entry
  +0 points to its file name, e.g. "se/se221.adx"). Hook SND: patched to jump to our code, which looks the
  entry up in a byte table (entry number -> subtitle number) and starts that subtitle's timer.
- Once per frame the game flips buffers in $12E960, which first calls $13F250. Hook DRAW replaces that call:
  while a timer runs, our code builds a GIF packet (font upload into free video memory pages 500-510, a
  translucent box, one sprite per letter, all in drawing context 2 so the game's context 1 is untouched),
  waits for the game's drawing to finish, sends it by DMA channel 2 and waits for it, then jumps on to $13F250.
- Movie subtitle: DRAW also watches the game's record of the current machine-screen movie; when CS047R1.SFD
  (the only movie with Japanese writing) reaches its caption, "Mission failed..." starts like a voice line. The
  movie file itself is not touched.
- Our block (code, tables, font) is loaded at $E4FC00 (the old end of the program) by the ELF's second,
  empty, program header; the heap start (SetupHeap) and the game's big memory pool ($12DFB8) move up past
  it. The ELF grows on the disc into the sectors of IOP/PADMAN.IRX, which build.py moves to free sectors at
  the end of the disc (it is loaded by name, so only its directory record changes).

  python -X utf8 tools/voicesubs.py preview OUT.png     picture of every subtitle as it will look
  python -X utf8 tools/voicesubs.py check               sizes, unknown clips
Used by build.py: elf_bytes() -> new SLPS_204.87.

Lines: script/voices.tsv (clip, japanese, english; "|" breaks a line; an empty english = no subtitle).
"""
import csv
import os
import struct
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
from game import local_path, BOOT  # noqa: E402
from mipsasm import assemble  # noqa: E402

LINES = os.path.join(ROOT, "script", "voices.tsv")
FONT = os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-Bold.ttf")

BLOCK = 0xE4FC00            # our block (old end of the program's memory)
BLOCK_MAX = 0xC400           # up to $E5C000
NEW_END = BLOCK + BLOCK_MAX  # new heap start
ENTRIES, N_ENTRIES = 0x2830F0, 701
SND_FN, SND_BACK = 0x1A1DE0, 0x1A1DE8
FLIP_CALL, FLIP_TARGET = 0x12E98C, 0x13F250
SYNCPATH = 0x101310
VBLANKS = 0x25BE18          # +1 every vertical blank (the game's interrupt handler $13EFC8)
# Movie subtitle. MOVIE = the game's record of the machine-screen movie (slot 0, filled by $19F180, run by $19F330):
# +0 pointer to the file name, +0x11 state (1 = playing), +0x24 pictures shown so far (0 when a movie is started).
# SCENE = pointer to the main scene now on the machine's screen (first halfword = its number; $241AF0).
MOVIE, SCENE, SCENE_ID = 0xDE78C0, 0xE41C60, 0x4260
MOVIE_NAME = 0x4C0CC0        # "p_rt/cinema/cs047r1.sfd": its caption 任務失敗… fades in at picture 66 of 127
MOVIE_AT = 66                # subtitle starts at this picture
MOVIE_TEXT, MOVIE_SECONDS = "Mission failed...", 5      # the caption then stays until the player goes on
ENVPTR = 0x4D3900            # current draw environment (FRAME_1 at +0, ZBUF_1 at +0x10)

FPS = 60
SCREEN_W, FB_H = 640, 224    # frame buffer rows (each shown as two TV lines)
CELL_H = 13                  # glyph cell height in frame-buffer rows
LINE_H = 13
FONT_PX = 22                 # font size in TV pixels (rendered, then halved vertically)
TEX_W, TEX_H = 256, 128
TBP, CBP = 500 * 32, 510 * 32
MAX_CHARS = 120


def clip_seconds(clip):
    p = os.path.join(ROOT, "work", "audio", "SE", clip + ".wav")
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


def load_lines():
    out = []
    with open(LINES, encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row.get("english", "").strip():
                out.append((row["clip"].strip().upper(), row["english"].strip()))
    return out


# ---------------------------------------------------------------- font
def render_glyphs(chars):
    """-> {char: (4-bit index array HxW, advance)}; palette index 0 transparent, 1-7 outline->white ramp."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(FONT, FONT_PX * 2)
    asc, desc = f.getmetrics()
    out = {}
    for ch in chars:
        if ch == " ":
            out[ch] = (np.zeros((CELL_H, 1), np.uint8), int(f.getlength(" ") / 2) + 1)
            continue
        w = int(f.getlength(ch)) + 8
        h = asc + desc + 8
        fill = Image.new("L", (w, h), 0)
        line = Image.new("L", (w, h), 0)
        ImageDraw.Draw(fill).text((4, 4), ch, font=f, fill=255)
        ImageDraw.Draw(line).text((4, 4), ch, font=f, fill=255, stroke_width=4, stroke_fill=255)
        # to TV size: halve horizontally (font is 2x) and to frame-buffer rows (quarter vertically)
        size = (max(1, w // 2), max(1, (h + 3) // 4))
        fa = np.asarray(fill.resize(size, Image.LANCZOS), np.float32) / 255
        la = np.asarray(line.resize(size, Image.LANCZOS), np.float32) / 255
        # indices: 0 none; 1..3 outline (alpha steps); 4..15 fill on outline (brightness steps)
        idx = np.zeros(fa.shape, np.uint8)
        idx[la > 0.15] = 1
        idx[la > 0.4] = 2
        idx[la > 0.7] = 3
        fi = np.clip(np.round(fa * 12), 0, 12).astype(np.uint8)
        idx[fi > 0] = 3 + fi[fi > 0]
        cols = np.nonzero(idx.any(0))[0]
        x0, x1 = (cols[0], cols[-1] + 1) if len(cols) else (0, 1)
        cell = np.zeros((CELL_H, x1 - x0), np.uint8)
        rows = min(CELL_H, idx.shape[0])
        cell[:rows] = idx[:rows, x0:x1]
        adv = int(round(f.getlength(ch) / 2)) - 1
        out[ch] = (cell, max(adv, cell.shape[1] - 2))
    return out


def palette():
    """16 CT32 colours (PS2 alpha 0..0x80)."""
    pal = [(0, 0, 0, 0), (0, 0, 0, 0x30), (0, 0, 0, 0x60), (0, 0, 0, 0x80)]
    for i in range(1, 13):
        v = int(255 * i / 12)
        pal.append((v, v, v, 0x80))
    return pal


def build_atlas(glyphs):
    """-> (atlas indices TEX_H x TEX_W, {char: (u, v, w, adv)})."""
    atlas = np.zeros((TEX_H, TEX_W), np.uint8)
    place = {}
    x = y = 0
    for ch in sorted(glyphs):
        cell, adv = glyphs[ch]
        w = cell.shape[1]
        if x + w + 1 > TEX_W:
            x, y = 0, y + CELL_H + 1
        if y + CELL_H > TEX_H:
            raise SystemExit("font atlas full")
        atlas[y:y + CELL_H, x:x + w] = cell
        place[ch] = (x, y, w, adv)
        x += w + 1
    return atlas, place


# ---------------------------------------------------------------- layout
def wrap(text, place, maxw=600):
    lines = []
    for part in text.split("|"):
        words, cur = part.split(" "), ""
        for wd in words:
            t = (cur + " " + wd).strip()
            if cur and width(t, place) > maxw:
                lines.append(cur)
                cur = wd
            else:
                cur = t
        lines.append(cur)
    return lines


def width(s, place):
    return sum(place[c][3] for c in s) + 2


def layout(text, place):
    """-> (box x0,y0,x1,y1, [(x, y, chars)]) in pixels (frame-buffer rows for y)."""
    lines = wrap(text, place)
    n = len(lines)
    top = FB_H - 10 - n * LINE_H
    out = []
    bw = 0
    for i, s in enumerate(lines):
        w = width(s, place)
        bw = max(bw, w)
        out.append(((SCREEN_W - w) // 2, top + i * LINE_H, s))
    bx0 = (SCREEN_W - bw) // 2 - 8
    return (bx0, top - 2, SCREEN_W - bx0, top + n * LINE_H + 1), out


# ---------------------------------------------------------------- GS packet pieces
def giftag(nloop, eop=0, pre=0, prim=0, flg=0, nreg=1, regs=0xE):
    lo = nloop | eop << 15 | pre << 46 | prim << 47 | flg << 58 | nreg << 60
    return struct.pack("<QQ", lo, regs)


def ad(*pairs):
    return giftag(len(pairs)) + b"".join(struct.pack("<QQ", v, r) for r, v in pairs)


def image(data):
    q = len(data) // 16
    return giftag(q, flg=2) + data


PRIM_BOX = 6 | 1 << 6 | 1 << 9                      # sprite, alpha blend, context 2
PRIM_TXT = 6 | 1 << 4 | 1 << 6 | 1 << 8 | 1 << 9    # + texture, UV coordinates


def static_packet(atlas):
    """Header (FRAME_2/ZBUF_2 filled in each frame), font + palette upload, texture setup."""
    tex = bytearray()
    flat = atlas.reshape(-1)
    for i in range(0, len(flat), 2):
        tex.append(int(flat[i]) | int(flat[i + 1]) << 4)
    pal = b"".join(struct.pack("<4B", *c) for c in palette())
    head = ad((0x4D, 0), (0x4F, 0),                                   # FRAME_2, ZBUF_2 (patched)
              (0x19, 0),                                              # XYOFFSET_2 = 0
              (0x41, 0 | 639 << 16 | 0 << 32 | (FB_H - 1) << 48),     # SCISSOR_2
              (0x48, 1 << 16 | 1 << 17),                              # TEST_2: ZTE on, ZTST always
              (0x43, 0x44 | 0 << 32),                                 # ALPHA_2: (Cs-Cd)*As+Cd
              (0x15, 0),                                              # TEX1_2: nearest
              (0x09, 0),                                              # CLAMP_2 repeat
              (0x4B, 0),                                              # FBA_2
              (0x50, (TBP << 32) | (TEX_W // 64) << 48 | 0x14 << 56),  # BITBLTBUF: PSMT4
              (0x51, 0), (0x52, TEX_W | TEX_H << 32), (0x53, 0))
    clut = ad((0x50, (CBP << 32) | 1 << 48 | 0 << 56), (0x51, 0), (0x52, 8 | 2 << 32), (0x53, 0))
    tw, th = TEX_W.bit_length() - 1, TEX_H.bit_length() - 1
    tex0 = TBP | (TEX_W // 64) << 14 | 0x14 << 20 | tw << 26 | th << 30 | 1 << 34 | 1 << 35 | CBP << 37 | 1 << 61
    setup = ad((0x3F, 0), (0x07, tex0))                               # TEXFLUSH, TEX0_2 (loads CLUT)
    pkt = head + image(bytes(tex)) + clut + image(pal) + setup
    return pkt, 16 + 0                                                # FRAME_2 data at offset 16


# ---------------------------------------------------------------- program
def code(L):
    """Our MIPS code. L: addresses of data (dict)."""
    return """
snd:                                # a0 = sound entry; t-registers only
    la    t0, %(ENTRIES)d
    subu  t1, a0, t0
    bltz  t1, snd_out
    sltiu t2, t1, %(NBYTES)d
    beq   t2, zero, snd_out
    andi  t2, t1, 31
    bne   t2, zero, snd_out
    srl   t1, t1, 5
    la    t3, MAP
    addu  t3, t3, t1
    lbu   t3, 0(t3)
    beq   t3, zero, snd_out
    sll   t4, t3, 2
    la    t5, SUBTAB
    addu  t5, t5, t4
    lw    t5, 0(t5)                 # record
    la    t0, STATE
    sw    t5, 0(t0)                 # current record
    lhu   t6, 0(t5)                 # duration in frames (vertical blanks)
    lui   t7, %(VBLHI)d
    lw    t7, %(VBLLO)d(t7)
    addu  t6, t6, t7
    sw    t6, 4(t0)                 # ends at this vertical-blank count
snd_out:
    lui   v1, 0xde
    j     %(SND_BACK)d
    lw    a1, 0x7a90(v1)

draw:
    la    t0, STATE
    # movie subtitle: starts once, when the movie reaches its caption; ends early if the scene changes
    lui   t2, %(MOVHI)d
    addiu t2, t2, %(MOVLO)d
    lw    t5, 8(t0)                 # 1 = subtitle already started for this showing
    la    t6, MREC
    lui   t3, %(SCNHI)d
    lw    t3, %(SCNLO)d(t3)
    beq   t3, zero, mv_other        # no scene
    nop
    lhu   t3, 0(t3)
    addiu t4, zero, %(SCENE_ID)d
    bne   t3, t4, mv_other          # another scene
    lw    t3, 0(t2)                 # name of the movie
    la    t4, %(MOVIE_NAME)d
    bne   t3, t4, mv_other
    lw    t3, 36(t2)                # pictures shown
    sltiu t3, t3, %(MOVIE_AT)d
    bne   t3, zero, mv_other        # not there yet (or started again)
    nop
    bne   t5, zero, mv_done
    lbu   t3, 17(t2)
    addiu t5, zero, 1
    bne   t3, t5, mv_done           # only while it is playing
    nop
    sw    t5, 8(t0)
    sw    t6, 0(t0)
    lhu   t6, 0(t6)
    lui   t7, %(VBLHI)d
    lw    t7, %(VBLLO)d(t7)
    addu  t6, t6, t7
    b     mv_done
    sw    t6, 4(t0)
mv_other:
    beq   t5, zero, mv_done
    lw    t3, 0(t0)
    bne   t3, t6, mv_done           # a voice line has taken over: leave it
    sw    zero, 8(t0)
    sw    zero, 0(t0)
mv_done:
    lw    t1, 0(t0)
    beq   t1, zero, draw_out
    lw    t1, 4(t0)
    lui   t2, %(VBLHI)d
    lw    t2, %(VBLLO)d(t2)
    subu  t1, t1, t2
    blez  t1, draw_end
    nop
    addiu sp, sp, -64
    sd    ra, 0(sp)
    sd    a0, 8(sp)
    sd    a1, 16(sp)
    sd    a2, 24(sp)
    sd    a3, 32(sp)
    sd    s0, 40(sp)
    sd    s1, 48(sp)
    lw    s0, 0(t0)                 # record: dur, bx0,by0,bx1,by1, nlines, {x,y,n,chars}
    # frame + z buffer of the frame being drawn
    lui   t2, %(ENVHI)d
    lw    t2, %(ENVLO)d(t2)
    la    t3, PKT
    lw    t4, 0(t2)
    sw    t4, 16(t3)                # FRAME_2 low
    lw    t4, 4(t2)
    sw    t4, 20(t3)                # FRAME_2 high (FBMSK)
    lw    t4, 16(t2)
    sw    t4, 32(t3)                # ZBUF_2 low
    addiu t4, zero, 1
    sw    t4, 36(t3)                # ZMSK: never write z
    # dynamic part at DYN: box, then letters
    la    s1, DYN
    lhu   t4, 2(s0)
    sll   t4, t4, 4
    lhu   t5, 4(s0)
    sll   t5, t5, 4
    sll   t5, t5, 16
    or    t4, t4, t5
    sw    t4, 48(s1)                # XYZ2 box top-left
    lhu   t4, 6(s0)
    sll   t4, t4, 4
    lhu   t5, 8(s0)
    sll   t5, t5, 4
    sll   t5, t5, 16
    or    t4, t4, t5
    sw    t4, 64(s1)                # XYZ2 box bottom-right
    addiu t9, s1, %(LETTERS)d        # first letter qword
    move  t8, zero                  # letter count
    lhu   t7, 10(s0)                # lines
    addiu s0, s0, 12
line:
    beq   t7, zero, lines_done
    lhu   t4, 0(s0)                 # x
    lhu   t5, 2(s0)                 # y
    lhu   t6, 4(s0)                 # n
    addiu s0, s0, 6
chr:
    beq   t6, zero, chr_done
    lhu   t1, 0(s0)                 # glyph index
    sll   t1, t1, 3
    la    t2, GLYPHS
    addu  t2, t2, t1
    lhu   a0, 0(t2)                 # u
    lhu   a1, 2(t2)                 # v
    lhu   a2, 4(t2)                 # w
    lhu   a3, 6(t2)                 # advance
    beq   a2, zero, chr_next
    sll   t1, a0, 4
    sll   t2, a1, 4
    sll   t2, t2, 16
    or    t1, t1, t2
    sw    t1, 0(t9)                 # UV0
    sw    zero, 4(t9)
    sll   t1, t4, 4
    sll   t2, t5, 4
    sll   t2, t2, 16
    or    t1, t1, t2
    sw    t1, 8(t9)                 # XYZ0
    sw    zero, 12(t9)
    addu  t1, a0, a2
    sll   t1, t1, 4
    addiu t2, a1, %(CELL_H)d
    sll   t2, t2, 4
    sll   t2, t2, 16
    or    t1, t1, t2
    sw    t1, 16(t9)                # UV1
    sw    zero, 20(t9)
    addu  t1, t4, a2
    sll   t1, t1, 4
    addiu t2, t5, %(CELL_H)d
    sll   t2, t2, 4
    sll   t2, t2, 16
    or    t1, t1, t2
    sw    t1, 24(t9)                # XYZ1
    sw    zero, 28(t9)
    addiu t9, t9, 32
    addiu t8, t8, 1
chr_next:
    addu  t4, t4, a3
    addiu s0, s0, 2
    b     chr
    addiu t6, t6, -1
chr_done:
    b     line
    addiu t7, t7, -1
lines_done:
    # REGLIST tag: NLOOP = letters, EOP, NREG 4, regs UV XYZ2 UV XYZ2
    lui   t1, 0x4400
    sw    t1, %(TAGHI)d(s1)
    ori   t1, t8, 0x8000
    sw    t1, %(TAGLO)d(s1)
    move  s1, t9                    # end of the packet (survives the calls below)
    # flush cache, wait for the game's drawing, send, wait
    move  a0, zero
    addiu v1, zero, 0x64
    syscall
    move  a0, zero
    jal   %(SYNCPATH)d
    move  a1, zero
    la    t0, PKT
    subu  t1, s1, t0
    srl   t1, t1, 4                 # quadwords
    lui   t2, 0x1001
    sw    t0, -0x5ff0(t2)           # D2_MADR  ($1000A010)
    sw    t1, -0x5fe0(t2)           # D2_QWC   ($1000A020)
    addiu t3, zero, 0x101
    sw    t3, -0x6000(t2)           # D2_CHCR: normal, from memory, start
wait:
    lw    t3, -0x6000(t2)
    andi  t3, t3, 0x100
    bne   t3, zero, wait
    nop
    ld    ra, 0(sp)
    ld    a0, 8(sp)
    ld    a1, 16(sp)
    ld    a2, 24(sp)
    ld    a3, 32(sp)
    ld    s0, 40(sp)
    ld    s1, 48(sp)
    addiu sp, sp, 64
draw_out:
    j     %(FLIP_TARGET)d
    nop
draw_end:
    b     draw_out
    sw    zero, 0(t0)               # finished: no current subtitle
    nop
""" % dict(L, ENTRIES=ENTRIES, NBYTES=N_ENTRIES * 0x20, SND_BACK=SND_BACK, SYNCPATH=SYNCPATH,
           MOVHI=(MOVIE + 0x8000) >> 16, MOVLO=((MOVIE & 0xFFFF) ^ 0x8000) - 0x8000,
           SCNHI=(SCENE + 0x8000) >> 16, SCNLO=((SCENE & 0xFFFF) ^ 0x8000) - 0x8000, SCENE_ID=SCENE_ID,
           MOVIE_NAME=MOVIE_NAME, MOVIE_AT=MOVIE_AT, FLIP_TARGET=FLIP_TARGET, ENVHI=(ENVPTR + 0x8000) >> 16, ENVLO=((ENVPTR & 0xFFFF) ^ 0x8000) - 0x8000,
           CELL_H=CELL_H, VBLHI=(VBLANKS + 0x8000) >> 16, VBLLO=((VBLANKS & 0xFFFF) ^ 0x8000) - 0x8000)


def entry_clips(elf):
    """entry number -> clip name ('SE221') for se/ entries, and body/ entries whose file is the same."""
    import hashlib
    out = {}
    for i in range(N_ENTRIES):
        o = ENTRIES + i * 0x20 - 0x100000 + 0x80
        p = struct.unpack_from("<I", elf, o)[0] - 0x100000 + 0x80
        name = elf[p:elf.index(b"\0", p)].decode()
        folder, f = name.split("/")
        clip = f.split(".")[0].upper()
        if folder == "se":
            out[i] = clip
        elif folder == "body":
            a = os.path.join(ROOT, "work", "mma", "P_RT", "BODY", clip + ".ADX")
            b = os.path.join(ROOT, "work", "mma", "SE", clip + ".ADX")
            if os.path.exists(a) and os.path.exists(b) and \
                    hashlib.md5(open(a, "rb").read()).digest() == hashlib.md5(open(b, "rb").read()).digest():
                out[i] = clip
    return out


def build_block(elf, log=print):
    lines = load_lines()
    chars = sorted({c for _, t in lines for c in t if c != "|"} | set(MOVIE_TEXT) | {" "})
    bad = [c for c in chars if not (" " <= c <= "~")]
    if bad:
        raise SystemExit("voicesubs: letters outside ASCII: %r" % bad)
    glyphs = render_glyphs(chars)
    atlas, place = build_atlas(glyphs)
    gindex = {c: i for i, c in enumerate(chars)}
    clips = entry_clips(elf)
    by_clip = {}
    for i, c in clips.items():
        by_clip.setdefault(c, []).append(i)

    # data
    def record(text, frames):
        box, ls = layout(text, place)
        r = struct.pack("<5H", frames, *box) + struct.pack("<H", len(ls))
        for x, y, s in ls:
            r += struct.pack("<3H", x, y, len(s)) + b"".join(struct.pack("<H", gindex[c]) for c in s)
        return r

    recs, mapping = [], bytearray(N_ENTRIES)
    for n, (clip, text) in enumerate(lines, 1):
        if clip not in by_clip:
            log("voicesubs: %s is not played through the sound table, skipped" % clip)
            continue
        r = record(text, int((max(clip_seconds(clip) + 0.7, 1.6 + 0.03 * len(text))) * FPS))
        recs.append(r)
        for e in by_clip[clip]:
            mapping[e] = len(recs)
    voices = len(recs)
    p = elf.index(b"p_rt/cinema/cs047r1.sfd\0")
    assert p - 0x80 + 0x100000 == MOVIE_NAME
    recs.append(record(MOVIE_TEXT, int(MOVIE_SECONDS * FPS)))         # last record: the movie subtitle
    if len(recs) > 255:
        raise SystemExit("too many subtitles")
    gl = b"".join(struct.pack("<4H", *place[c]) for c in chars)
    pkt, _ = static_packet(atlas)

    # dynamic part: box (A+D x4), letters setup (A+D x2), REGLIST tag, letters
    dyn = ad((0x00, PRIM_BOX), (0x01, 0 | 0 << 8 | 0 << 16 | 0x70 << 24), (0x05, 0), (0x05, 0))
    dyn += ad((0x00, PRIM_TXT), (0x01, 0x80 | 0x80 << 8 | 0x80 << 16 | 0x80 << 24))
    tag_off = len(dyn)
    dyn += giftag(0, eop=1, flg=1, nreg=4, regs=0x5353)
    letters = len(dyn)
    dyn_size = letters + 32 * MAX_CHARS

    # place: code first, then data (16-aligned packet)
    def addrs(code_len):
        a = BLOCK + ((code_len + 15) & ~15)
        L = {"STATE": a}
        a += 16
        L["MAP"] = a
        a += (N_ENTRIES + 15) & ~15
        L["SUBTAB"] = a
        a += 4 * (len(recs) + 1)
        L["RECS"] = a
        a += sum((len(r) + 3) & ~3 for r in recs)
        L["MREC"] = a - ((len(recs[-1]) + 3) & ~3)
        L["GLYPHS"] = a
        a += len(gl)
        a = (a + 15) & ~15
        L["PKT"] = a
        a += len(pkt)
        L["DYN"] = a
        L["END"] = a + dyn_size
        L["LETTERS"] = letters
        L["TAGLO"] = tag_off
        L["TAGHI"] = tag_off + 4
        return L

    L = addrs(0)
    c, _ = assemble(code(L), origin=BLOCK, extern=L, ee=True)
    L = addrs(len(c))
    c, sym = assemble(code(L), origin=BLOCK, extern=L, ee=True)
    if L["END"] - BLOCK > BLOCK_MAX:
        raise SystemExit("voicesubs: block too big (%d bytes)" % (L["END"] - BLOCK))
    blob = bytearray(c + bytes((L["STATE"] - BLOCK) - len(c)))
    blob += bytes(16)
    blob += mapping + bytes(L["SUBTAB"] - L["MAP"] - N_ENTRIES)
    a = L["RECS"]
    tab = [0]
    body = bytearray()
    for r in recs:
        tab.append(a + len(body))
        body += r + bytes(((len(r) + 3) & ~3) - len(r))
    blob += b"".join(struct.pack("<I", t) for t in tab) + body + gl
    blob += bytes(L["PKT"] - BLOCK - len(blob))
    blob += pkt + dyn
    assert len(blob) == L["DYN"] - BLOCK + letters
    info = {"subs": voices, "block": L["END"] - BLOCK, "code": len(c), "snd": sym["snd"],
            "draw": sym["draw"], "labels": L, "chars": len(chars)}
    return bytes(blob), info


def elf_bytes(log=print):
    elf = bytearray(open(local_path(BOOT), "rb").read())
    blob, info = build_block(bytes(elf), log)
    log("voicesubs: %(subs)d voice subtitles + 1 movie subtitle, %(chars)d letters, block %(block)d bytes" % info)

    def put(addr, w):
        struct.pack_into("<I", elf, addr - 0x100000 + 0x80, w)

    def j(op, target):
        return op << 26 | (target >> 2) & 0x3FFFFFF

    # hooks
    test = os.environ.get("VS_TEST", "")              # experiments: nosnd, nodraw
    if "nosnd" not in test:
        put(SND_FN, j(2, info["snd"]))
        put(SND_FN + 4, 0)
    if "nodraw" not in test:
        put(FLIP_CALL, j(3, info["draw"]))
    # heap start and the game's memory pool move past our block
    hi, lo = (NEW_END + 0x8000) >> 16, NEW_END & 0xFFFF
    put(0x1001D0, 0x0F << 26 | 4 << 16 | hi)                  # lui a0, hi   (SetupHeap)
    put(0x1001D8, 0x09 << 26 | 4 << 21 | 4 << 16 | lo)        # addiu a0, a0, lo
    put(0x12DFB8, 0x0F << 26 | 2 << 16 | hi)                  # lui v0, hi   (pool size)
    put(0x12DFBC, 0x09 << 26 | 2 << 21 | 2 << 16 | lo)        # addiu v0, v0, lo
    put(0x253754, NEW_END)                                    # newlib sbrk start
    # second program header: our block, from the end of the loaded part of the file
    phoff = struct.unpack_from("<I", elf, 0x1C)[0]
    ph = phoff + 32
    typ, off, va, pa, fsz, msz, flg, al = struct.unpack_from("<8I", elf, ph)
    assert typ == 1 and va == BLOCK and fsz == 0, "unexpected second program header"
    foff = (len(elf) + 15) & ~15
    struct.pack_into("<8I", elf, ph, 1, foff, BLOCK, BLOCK, len(blob), BLOCK_MAX, 7, 16)
    # section headers are not needed to run: drop them (they sit where nothing is loaded)
    struct.pack_into("<I", elf, 0x20, 0)                     # e_shoff
    struct.pack_into("<3H", elf, 0x2E, 0, 0, 0)               # e_shentsize, e_shnum, e_shstrndx
    elf += bytes(foff - len(elf)) + blob
    return bytes(elf)


def preview(out):
    from PIL import Image
    lines = load_lines()
    chars = sorted({c for _, t in lines for c in t if c != "|"} | {" "})
    atlas, place = build_atlas(render_glyphs(chars))
    pal = np.array([(r, g, b, min(255, a * 2)) for r, g, b, a in palette()], np.uint8)
    rows = []
    for clip, text in lines:
        img = np.zeros((FB_H, SCREEN_W, 3), np.float32) + (40, 70, 110)
        box, ls = layout(text, place)
        x0, y0, x1, y1 = box
        img[y0:y1, x0:x1] *= 1 - 0x70 / 128
        for x, y, s in ls:
            for ch in s:
                u, v, w, adv = place[ch]
                t = pal[atlas[v:v + CELL_H, u:u + w]].astype(np.float32)
                a = t[..., 3:] / 255
                img[y:y + CELL_H, x:x + w] = img[y:y + CELL_H, x:x + w] * (1 - a) + t[..., :3] * a
                x += adv
        crop = img[box[1] - 4:FB_H]
        rows.append(np.repeat(crop, 2, axis=0))      # as on a TV (each row twice)
    sheet = np.concatenate(rows[:60], 0) if rows else np.zeros((10, 10, 3))
    Image.fromarray(sheet.clip(0, 255).astype(np.uint8)).save(out)
    print(len(rows), "subtitles ->", out)


def main(argv):
    if argv and argv[0] == "preview":
        preview(argv[1])
    elif argv and argv[0] == "check":
        elf = open(local_path(BOOT), "rb").read()
        blob, info = build_block(elf)
        print({k: v for k, v in info.items() if k != "labels"})
    else:
        print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
