"""Build the translated test disc: test_j.bin (+ .cue) in the project folder, from the original .bin (only
read) and the extracted files in work/disc.

  python -X utf8 tools/build.py [OUT.bin]

Steps: pictures (tools/picedit.py, script/pictures/*.json) -> rebuilt, re-scrambled MMA archives;
voice subtitles (tools/voicesubs.py, script/voices.tsv) -> SLPS_204.87, which grows into the sectors of
IOP/PADMAN.IRX (moved to the free sectors at the end of the disc). Movies are never changed: the one with a Japanese caption
(P_RT/CINEMA/CS047R1.SFD) gets a subtitle drawn by the program (voicesubs.py).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import binpatch  # noqa: E402
import picedit  # noqa: E402
import mma  # noqa: E402
import logos  # noqa: E402
import titlelogo  # noqa: E402
from game import local_path  # noqa: E402
import voicesubs  # noqa: E402

MOVES = {"IOP/PADMAN.IRX": 313549}     # first free sector after the last file (volume ends at 313699)
from game import ROOT, BIN_NAME  # noqa: E402


def drawn(what):
    """New pictures {arc: {name: bytes}}: what = "logos", "title" or an archive name of script/pictures. Kept in
    work/cache/pics under a key made of everything they depend on (drawing tools, fonts, the picture scripts)."""
    import glob
    import hashlib
    import pickle
    h = hashlib.sha256(what.encode())
    deps = [os.path.join(HERE, n + ".py") for n in ("picedit", "tim2", "mma", "logos", "titlelogo", "game")]
    deps += glob.glob(os.path.join(HERE, "from_ps1", "fonts", "*"))
    deps += glob.glob(os.path.join(picedit.SPEC_DIR, "*.json"))
    for p in sorted(deps):
        if os.path.isfile(p):
            h.update(open(p, "rb").read())
    cache = os.path.join(ROOT, "work", "cache", "pics", what.replace("/", "_") + "_" + h.hexdigest()[:24])
    if os.path.exists(cache):
        with open(cache, "rb") as f:
            return pickle.load(f)
    out = (logos.pieces() if what == "logos" else {titlelogo.ARC: titlelogo.pieces()} if what == "title"
           else picedit.edited(what))
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    with open(cache + ".tmp", "wb") as f:
        pickle.dump(out, f)
    os.replace(cache + ".tmp", cache)
    return out


def rebuild(job):
    arc, new = job
    return arc, mma.replace(open(local_path(arc), "rb").read(), new)


def archives(log=print):
    """Every archive with new pictures. All changes of one archive go in together, so that everything we do not
    change keeps its place on the disc (see mma.replace)."""
    from concurrent.futures import ProcessPoolExecutor
    pool = ProcessPoolExecutor(max_workers=max(1, min(6, (os.cpu_count() or 2) // 2)))
    arcs = sorted({s["arc"] for s in picedit.specs()})
    new = {}
    for source in pool.map(drawn, ["logos", "title"] + arcs):     # the logo copies and the title logo go on top
        for arc, pics in source.items():
            for name, data in pics.items():
                new.setdefault(arc, {}).setdefault(name, data)
    for arc, pics in new.items():
        movies = [n for n in pics if n.upper().endswith(".SFD")]
        if movies:
            raise SystemExit("movies are never changed: %s %s" % (arc, movies))
        log("pictures: %s, %d new" % (arc, len(pics)))
    with pool:
        return dict(pool.map(rebuild, sorted(new.items())))


def main(argv):
    out = argv[0] if argv else os.path.join(ROOT, "test_j.bin")
    files = archives()
    files["SLPS_204.87"] = voicesubs.elf_bytes()
    binpatch.patch(os.path.join(ROOT, BIN_NAME), out, files, moves=MOVES)
    print("built", out)


if __name__ == "__main__":
    main(sys.argv[1:])
