"""Machine-screen movie P_RT/CINEMA/CS047R1.SFD: its caption 任務失敗… becomes "MISSION FAILED...".

The clip (Sofdec: MPEG program stream, MPEG-1 video 320x192, 127 pictures, no sound) is decoded with ffmpeg;
in every picture with the caption (it fades in from about picture 66) the caption area is covered with the
same picture's film-grain noise from just below it, and the English is drawn with the same fade. The pictures
are encoded again as MPEG-1 (closed GOPs, I B B P ...), and the new video stream is poured back into the
payloads of the original video packets in order; what is left over is filled with zero bytes (allowed before
any MPEG start code). Pack headers, the CRI header packets and the packet sizes are untouched, so the file
keeps its size.

  python -X utf8 tools/moviefix.py preview OUTDIR     edited pictures as PNG
Used by build.py: files() -> {"DATA/P_RT/CINEMA.MMA": bytes} (through mma.replace).
"""
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import mma  # noqa: E402
from game import local_path  # noqa: E402

ARC = "DATA/P_RT/CINEMA.MMA"
SEQ = bytes([0, 0, 1, 0xB3])        # MPEG sequence header start code
CLIP = "CS047R1.SFD"
FONT = os.path.join(HERE, "from_ps1", "fonts", "DejaVuSans-Bold.ttf")
BOX = (56, 74, 288, 128)          # caption area (x0, y0, x1, y1) in the 320x192 picture
SRC_DY = -54                      # noise taken from this many rows above (below is the black border)
TEXT = "MISSION FAILED..."
W, H = 320, 192


def original():
    data = open(local_path(ARC), "rb").read()
    for e, blob in mma.pieces(data):
        if e["name"] == CLIP:
            return data, blob
    raise KeyError(CLIP)


def decode(sfd, tmp):
    p = os.path.join(tmp, "in.sfd")
    open(p, "wb").write(sfd)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-fps_mode", "passthrough", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).copy()


def caption_strength(frames):
    """0..1 per picture: how far the caption has faded in. Only the dark noise pictures at the end count;
    strength = brightness of the caption area above the noise next to it, relative to the last pictures."""
    x0, y0, x1, y1 = BOX
    dark = np.array([f.mean() < 40 for f in frames])
    first = len(frames)
    while first > 0 and dark[first - 1]:
        first -= 1
    s = np.array([f[y0:y1, x0:x1].astype(np.float32).mean() - f[y0 + SRC_DY:y1 + SRC_DY, x0:x1].mean()
                  for f in frames])
    full = np.median(s[-20:])
    out = np.clip(s / full, 0, 1) if full > 0 else s * 0
    out[:first] = 0
    out[out < 0.04] = 0
    return np.where(out > 0, np.maximum(out, 0.15), 0)


def english_layer():
    """RGBA float layer: blue gradient letters (dark blue top -> cyan bottom), white rim, dark edge."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    S = 4
    f = ImageFont.truetype(FONT, 21 * S)
    x0, y0, x1, y1 = BOX
    big = (W * S, H * S)
    mask = Image.new("L", big, 0)
    d = ImageDraw.Draw(mask)
    bb = d.textbbox((0, 0), TEXT, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    sx = min(1.0, (x1 - x0 - 8) * S / tw)
    tx = (x0 + x1) * S // 2 - int(tw * sx) // 2
    ty = (y0 + y1) * S // 2 - th // 2 - bb[1]
    tmp = Image.new("L", (tw + 40 * S, th + bb[1] + 40 * S), 0)
    ImageDraw.Draw(tmp).text((20 * S, 20 * S), TEXT, font=f, fill=255)
    tmp = tmp.resize((int(tmp.width * sx), tmp.height), Image.LANCZOS)
    mask.paste(tmp, (tx - int(20 * S * sx), ty - 20 * S))
    rim = mask.filter(ImageFilter.MaxFilter(2 * S + 1))
    edge = rim.filter(ImageFilter.MaxFilter(S + 1))
    m = np.asarray(mask.resize((W, H), Image.LANCZOS), np.float32) / 255
    r = np.asarray(rim.resize((W, H), Image.LANCZOS), np.float32) / 255
    e = np.asarray(edge.resize((W, H), Image.LANCZOS), np.float32) / 255
    ys = np.nonzero(m.max(1) > 0.3)[0]
    t = np.zeros(H, np.float32)
    if len(ys):
        t = np.clip((np.arange(H) - ys[0]) / max(1, ys[-1] - ys[0]), 0, 1)
    top, bot = np.array([20, 40, 150], np.float32), np.array([90, 200, 255], np.float32)
    fill = top[None, :] * (1 - t[:, None]) + bot[None, :] * t[:, None]
    rgb = np.zeros((H, W, 3), np.float32)
    rgb[:] = (10, 10, 30)                                   # dark edge
    rgb = rgb * (1 - r[..., None]) + np.array([235, 240, 255], np.float32) * r[..., None]   # white rim
    rgb = rgb * (1 - m[..., None]) + fill[:, None, :] * m[..., None]
    alpha = np.maximum(e * 0.8, np.maximum(r, m))
    return rgb, alpha


def edit(frames):
    s = caption_strength(frames)
    rgb, alpha = english_layer()
    x0, y0, x1, y1 = BOX
    out = frames.astype(np.float32)
    for i, k in enumerate(s):
        if k <= 0.01:
            continue
        out[i, y0:y1, x0:x1] = frames[i, y0 + SRC_DY:y1 + SRC_DY, x0:x1]
        a = alpha[..., None] * k
        out[i] = out[i] * (1 - a) + rgb * a
    return out.clip(0, 255).astype(np.uint8), s


def encode(frames, tmp, kbps):
    p = os.path.join(tmp, "out.m1v")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                    "-r", "30", "-i", "-", "-c:v", "mpeg1video", "-b:v", "%dk" % kbps, "-maxrate", "%dk" % (kbps * 2),
                    "-bufsize", "320k", "-g", "15", "-bf", "2", "-flags", "+cgop", "-sc_threshold", "1000000000", "-pix_fmt", "yuv420p",
                    "-f", "mpeg1video", p], input=frames.tobytes(), check=True)
    return open(p, "rb").read()


def video_packets(sfd):
    """(payload start, payload end) of every video (0xE0) packet, in order."""
    out = []
    i = 0
    while True:
        i = sfd.find(b"\x00\x00\x01", i)
        if i < 0 or i + 6 > len(sfd):
            break
        sid = sfd[i + 3]
        if sid == 0xBA:
            i += 12 if (sfd[i + 4] >> 4) == 2 else 14 + (sfd[i + 13] & 7)
            continue
        if sid < 0xBB:
            i += 3
            continue
        ln = int.from_bytes(sfd[i + 4:i + 6], "big")
        if sid == 0xE0:
            j = i + 6
            while sfd[j] == 0xFF:
                j += 1
            if sfd[j] >> 6 == 1:
                j += 2
            if sfd[j] >> 4 == 2:
                j += 5
            elif sfd[j] >> 4 == 3:
                j += 10
            else:
                j += 1
            out.append((j, i + 6 + ln))
        i += 6 + ln
    return out


def rebuild(sfd, es):
    packets = video_packets(sfd)
    room = sum(b - a for a, b in packets)
    if len(es) > room:
        raise ValueError("new video %d bytes, room %d" % (len(es), room))
    # same aspect / frame-rate code as the original sequence header
    o = sfd.find(SEQ)
    es = bytearray(es)
    i = es.find(SEQ)
    while i >= 0:
        es[i + 7] = sfd[o + 7]
        i = es.find(SEQ, i + 4)
    es = bytes(es) + bytes(room - len(es))
    out = bytearray(sfd)
    k = 0
    for a, b in packets:
        out[a:b] = es[k:k + b - a]
        k += b - a
    return bytes(out)


def new_clip():
    data, sfd = original()
    with tempfile.TemporaryDirectory() as tmp:
        frames = decode(sfd, tmp)
        edited, _ = edit(frames)
        room = sum(b - a for a, b in video_packets(sfd))
        for kbps in (600, 540, 480, 430, 380, 340, 300):
            es = encode(edited, tmp, kbps)
            if len(es) <= room:
                break
        new = rebuild(sfd, es)
        # check: decodes to the same number of pictures
        n = len(decode(new, tmp))
        if n != len(frames):
            raise AssertionError("re-encoded clip has %d pictures, original %d" % (n, len(frames)))
    return data, new, kbps


def files(log=print):
    data, new, kbps = new_clip()
    log("moviefix: %s re-encoded at %d kbit/s" % (CLIP, kbps))
    return {ARC: mma.replace(data, {CLIP: new})}


def main(argv):
    if argv and argv[0] == "preview":
        from PIL import Image
        os.makedirs(argv[1], exist_ok=True)
        data, new, kbps = new_clip()
        with tempfile.TemporaryDirectory() as tmp:
            fr = decode(new, tmp)
        for i in range(0, len(fr), 6):
            Image.fromarray(fr[i]).save(os.path.join(argv[1], "f%03d.png" % i))
        print(len(fr), "pictures at", kbps, "kbit/s ->", argv[1])
    else:
        print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
