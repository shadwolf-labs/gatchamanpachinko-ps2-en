"""Build the translated test disc: test_j.bin (+ .cue) in the project folder, from the original .bin (only
read) and the extracted files in work/disc.

  python -X utf8 tools/build.py [OUT.bin]

Steps: pictures (tools/picedit.py, script/pictures/*.json) -> rebuilt, re-scrambled MMA archives;
voice subtitles (tools/voicesubs.py, script/voices.tsv) -> SLPS_204.87, which grows into the sectors of
IOP/PADMAN.IRX (moved to the free sectors at the end of the disc); machine-screen movie CS047R1
(tools/moviefix.py) -> P_RT/CINEMA.MMA.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import binpatch  # noqa: E402
import picedit  # noqa: E402
import mma  # noqa: E402
import moviefix  # noqa: E402
import logos  # noqa: E402
import titlelogo  # noqa: E402
from game import local_path  # noqa: E402
import voicesubs  # noqa: E402

MOVES = {"IOP/PADMAN.IRX": 313549}     # first free sector after the last file (volume ends at 313699)
from game import ROOT, BIN_NAME  # noqa: E402


def main(argv):
    out = argv[0] if argv else os.path.join(ROOT, "test_j.bin")
    files = {}
    files.update(picedit.apply_all())
    for arc, data in moviefix.files().items():          # CINEMA has no edited pictures yet
        if arc in files:
            raise SystemExit("moviefix: %s also has picture edits: merge them" % arc)
        files[arc] = data
    for arc, new in logos.pieces().items():               # other copies of the title logo
        files[arc] = mma.replace(files.get(arc) or open(local_path(arc), "rb").read(), new)
    files[titlelogo.ARC] = mma.replace(files[titlelogo.ARC], titlelogo.pieces())   # English title logo
    files["SLPS_204.87"] = voicesubs.elf_bytes()
    binpatch.patch(os.path.join(ROOT, BIN_NAME), out, files, moves=MOVES)
    print("built", out)


if __name__ == "__main__":
    main(sys.argv[1:])
