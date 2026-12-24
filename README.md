# Gatchaman Pachi-Slot King! (PlayStation 2) — English Translation

An English fan translation of *Gatchaman Pachi-Slot King!* (original title *Pachi-Slot King! Kagaku Ninja-Tai
Gatchaman*, パチスロキング！科学忍者隊ガッチャマン, Banpresto / MOSS, 2007, SLPS-20487) for the Sony
PlayStation 2, by **shadwolf-labs**. A pachislot (Japanese slot machine) simulator built around the 1970s
anime *Science Ninja Team Gatchaman* (known in English as *Battle of the Planets* / *G-Force*): Strategy Mode,
Mission Mode, a Gallery of characters and mecha, and the machine's own animated screen.

**Also known as:** Kagaku Ninja-Tai Gatchaman, Battle of the Planets. **Platform:** PlayStation 2 (PS2).

**Current version: 1.2** (24 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![Title screen](screenshots/title.png)
![Mode select](screenshots/mode_select.png)
![The machine's screen](screenshots/machine_screen.png)
![A subtitled machine voice](screenshots/voice_subtitle.png)
![Demo play](screenshots/demo_play.png)

## Translated

- The title screen and every copy of the *Gatchaman* logo (intro, cabinet top panel, stage doors, staff roll)
- All menus, button bars and help lines; Strategy and Mission modes; options, save/load and memory-card messages
- The rules and data screens, the play-screen panel and counters, the number fonts
- The Gallery: character and mecha profiles
- The machine's screen: character profiles, mission titles and briefings, stage captions, bonus and result
  screens, the reel symbols ("Replay", "Gatchaman", in brush lettering like the original), the cabinet's stickers and notes, signs and boards in the
  backgrounds; the "Mission Failed" movie is subtitled
- The machine's voice lines (99 of them: the team, Dr. Nambu, Berg Katse...), subtitled at the bottom of the
  screen while they play
- "Translation by shadwolf-labs" on the title screen

Names follow the original Japanese version (Ken, Joe, Jun, Jinpei, Ryu, Berg Katse, Galactor).
Pachislot terms (BIG / REG bonus, Replay, Reach-me) are kept where English-speaking players use them.

## Patching

The patch applies to the Redump image of the game (a CD image, `.bin` + `.cue`):

| Your copy (Redump) | Patch |
|---|---|
| `Pachi-Slot King! Kagaku Ninja-Tai Gatchaman (Japan).bin` | `Gatchaman.Pachi-Slot.King.English.v1.2.xdelta` |

Apply it to the `.bin` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta
patcher, and keep the `.cue` (if you rename the `.bin`, change the file name inside the `.cue` too). The patch
refuses a file that is not the right image.

Checksums of the `.bin` before patching (Redump):

| Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|
| 737,820,048 | B1EB9EEE | 8ee684fd01d329e00311561f4a5e5b0c | c43b982940d61b9a5728deac4eda907c73470491 |

After patching: see the release's `README.txt` for the checksums of the patched `.bin`.

The patched game is meant to run on a real PlayStation 2 (burned disc or the usual loaders); it was tested in
PCSX2. Every changed sector carries its correct error-correction data, so the image burns like the original.

## Known limitations

- Text only a few pixels tall in distant backgrounds (far-away departure boards, the writing on a flying jet,
  the reel strips in tiny overview pictures) stays as it is: it is unreadable in either language.
- Shouts, laughs and songs are not subtitled.
- A few short machine voice clips were transcribed by several speech-recognition models rather than by
  ear; one Berg Katse line ("You won't get away!") is the best reading of an unclear clip.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow,
numpy, ffmpeg). No game data is included in this repository. Put the Redump `.bin` + `.cue` in the project
folder under the name given in [`tools/game.py`](tools/game.py), extract the disc files to `work/disc`
(`python tools/ps2/disc_extract.py IMAGE.bin work/disc`), then `python -X utf8 tools/release.py v1.2`
builds the translated disc and makes the patch in `work/release/`. [`NOTES.md`](NOTES.md) lists this game's
formats and addresses.

## Credits

Translation and hacking: shadwolf-labs.
Fonts: DejaVu (see `tools/from_ps1/fonts/LICENSE_DEJAVU`).
*Pachi-Slot King! Kagaku Ninja-Tai Gatchaman* © 2007 Banpresto / Taiyo; *Science Ninja Team Gatchaman* ©
Tatsunoko Production. This is an unofficial fan project, not affiliated with the rights holders. Please own
the original game.

## Version history

- **1.2** (2026-12-24): the "Mission Failed" movie is the game's original again, with an English subtitle drawn by
  the game instead of a re-encoded movie; the patch no longer carries any movie data and is much smaller (3.3 MB, was
  29 MB). Replaces 1.0 and 1.1.
- **1.1** (2026-12-08): two more voice lines subtitled and four unclear ones settled (re-checked with six
  speech-recognition models); the cabinet panel's Replay Time corrected to 150 games (was 1500); the Replay and
  Gatchaman reel lettering redrawn in brush style like the original.
- **1.0** (2026-12-07): first release.
