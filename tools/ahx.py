"""CRI AHX voice clips (ADX header type 0x11; MPEG-2 Layer II frames packed without padding) -> WAV.

Each frame starts with the sync FF F5 E0 C0; we cut there, pad every frame to its standard MPEG size so ffmpeg
accepts it, decode with ffmpeg, and label the result with the clip's real sample rate (ADX header, e.g. 12000).

  python -X utf8 -I tools/ahx.py IN.ADX OUT.wav
  python -X utf8 -I tools/ahx.py dir INDIR OUTDIR        (every AHX *.ADX; normal ADX go through ffmpeg directly)
"""
import os
import struct
import subprocess
import sys
import tempfile

SYNC = b"\xff\xf5\xe0\xc0"
FRAME = 1044           # MPEG-2 Layer II, 160 kbit/s, 22050 Hz: 144 * 160000 / 22050


def to_mp2(data):
    start = struct.unpack(">H", data[2:4])[0] + 4
    body = data[start:]
    cuts = []
    i = body.find(SYNC)
    while i >= 0:
        cuts.append(i)
        i = body.find(SYNC, i + 4)
    out = bytearray()
    for a, b in zip(cuts, cuts[1:] + [len(body)]):
        fr = body[a:b][:FRAME]
        out += fr + bytes(FRAME - len(fr))
    return bytes(out)


def convert(src, dst):
    data = open(src, "rb").read()
    if data[4] != 0x11:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, dst], check=True)
        return
    rate = struct.unpack(">I", data[8:12])[0]
    with tempfile.NamedTemporaryFile(suffix=".mp2", delete=False) as t:
        t.write(to_mp2(data))
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "mp3", "-i", t.name,
                        "-af", "asetrate=%d" % rate, dst], check=True)
    finally:
        os.unlink(t.name)


def main(argv):
    if argv and argv[0] == "dir":
        os.makedirs(argv[2], exist_ok=True)
        for f in sorted(os.listdir(argv[1])):
            if f.upper().endswith(".ADX"):
                try:
                    convert(os.path.join(argv[1], f), os.path.join(argv[2], os.path.splitext(f)[0] + ".wav"))
                except subprocess.CalledProcessError:
                    print("failed:", f)
        return 0
    if len(argv) != 2:
        print(__doc__)
        return 2
    convert(argv[0], argv[1])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
