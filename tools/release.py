#!/usr/bin/env python3
"""Release: build the translated disc, make the xdelta (VCDIFF) patch against the Redump image, check it by
applying it to the original, and write work/release/ (patch + README.txt with checksums).

  python -X utf8 tools/release.py VERSION [--disc FILE.bin]     (Pillow + numpy: no -I)
      default: builds work/release/disc.bin; --disc uses an already built disc instead

Our build writes every changed file in place (tools/ps2/binpatch.py: same sectors, raw 2352-byte CD sectors with
their EDC/ECC rebuilt), so the plain tools/vcdiff.py windows (same range of the original as source) are enough;
each window carries xdelta3's Adler-32, so a wrong source file is refused by xdelta3 / Delta Patcher.
"""
import hashlib
import os
import subprocess
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import game  # noqa: E402
import vcdiff  # noqa: E402

NAME = "Gatchaman Pachi-Slot King!"                      # public name (user decision)
SRC_MD5 = "8ee684fd01d329e00311561f4a5e5b0c"           # Redump, NOTES.md


def sums(b):
    return "%d bytes, CRC32 %08X, MD5 %s, SHA-1 %s" % (len(b), zlib.crc32(b), hashlib.md5(b).hexdigest(),
                                                        hashlib.sha1(b).hexdigest())


def changed_movies(src, tgt):
    """Names of the movies (.SFD files and .SFD pieces inside archives) that differ from the original disc."""
    sys.path.insert(0, os.path.join(HERE, "ps2"))
    import binpatch
    import mma
    import ps2disc
    disc = ps2disc.DiscImage(game.ORIGINAL)
    recs = binpatch._dir_records(disc)
    disc.close()
    out, seen = [], 0
    for path, lba, size, _, _ in recs:
        if not path.upper().endswith((".SFD", ".MMA")):
            continue
        n = (size + 2047) // 2048
        a, b = (b"".join(d[(lba + k) * 2352 + 24:(lba + k) * 2352 + 2072] for k in range(n)) for d in (src, tgt))
        parts = [(path, 0, size)] if path.upper().endswith(".SFD") else [
            (path + "/" + e["name"], e["abs"], e["size2"]) for e in mma.read(a) if e["name"].upper().endswith(".SFD")]
        for name, at, ln in parts:
            seen += 1
            if a[at:at + ln] != b[at:at + ln]:
                out.append(name)
    print("movies checked: %d, changed: %d" % (seen, len(out)))
    return out


def main(argv):
    version = argv[0]
    out = os.path.join(ROOT, "work", "release")
    os.makedirs(out, exist_ok=True)
    if "--disc" in argv:
        disc = argv[argv.index("--disc") + 1]
    else:
        disc = os.path.join(out, "disc.bin")
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(HERE, "build.py"), disc],
                           capture_output=True, text=True, errors="replace")
        if r.returncode:
            raise SystemExit(r.stdout[-3000:] + r.stderr[-3000:])
        print("release disc built:", disc, flush=True)
    src = open(game.ORIGINAL, "rb").read()
    assert hashlib.md5(src).hexdigest() == SRC_MD5, "not the Redump image: " + game.ORIGINAL
    tgt = open(disc, "rb").read()
    assert len(tgt) == len(src)
    print("translated disc:", sums(tgt), flush=True)
    movies = changed_movies(src, tgt)
    if movies:                                             # user decision 2026-12-24: no movie data in the patch
        raise SystemExit("the patch would carry movie data: %s" % movies)
    patch = vcdiff.make(src, tgt)
    assert vcdiff.apply(src, patch) == tgt, "patch does not reproduce the disc"
    pname = "Gatchaman.Pachi-Slot.King.English.%s.xdelta" % version     # the name GitHub shows
    open(os.path.join(out, pname), "wb").write(patch)
    print("patch %s: %.2f MB; applied to the Redump image it gives the translated disc" % (pname, len(patch) / 1e6))
    open(os.path.join(out, "README.txt"), "w", encoding="utf-8", newline="\r\n").write(
        "%s (PS2) - English translation %s by shadwolf-labs\n"
        "(original title: Pachi-Slot King! Kagaku Ninja-Tai Gatchaman, SLPS-20487)\n"
        "\n"
        "Apply \"%s\" with Delta Patcher or another xdelta patcher to the Redump image:\n"
        "  %s\n  %s\n\n"
        "Keep the .cue that came with it (if you rename the .bin, change the file name inside the .cue too).\n\n"
        "Patched image:\n  %s\n" % (NAME, version, pname, game.BIN_NAME, sums(src), sums(tgt)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
