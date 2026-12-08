"""Which game this project is (Pachi-Slot King! Kagaku Ninja-Tai Gatchaman, SLPS-20487): the one place that
names the original disc."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN_NAME = "Pachi-Slot King! Kagaku Ninja-Tai Gatchaman (Japan) [SLPS-20487] [CRC32-b1eb9eee].bin"  # Redump, CD raw 2352
CUE_NAME = "Pachi-Slot King! Kagaku Ninja-Tai Gatchaman (Japan) [SLPS-20487] [CRC32-b1eb9eee].cue"
ORIGINAL = os.path.join(ROOT, BIN_NAME)     # PCSX2 2.x opens the .bin, not the .cue; ps2disc.py reads either
BOOT = "SLPS_204.87"     # checked against SYSTEM.CNF (see NOTES.md)
LOAD = 0x100000          # program load address (see NOTES.md)


def local_path(name, root=ROOT):
    """The extracted copy of a disc file in work/disc ("SLPS_204.87", "MOVIE/OP.PSS" ...)."""
    return os.path.join(root, "work", "disc", *name.split("/"))
