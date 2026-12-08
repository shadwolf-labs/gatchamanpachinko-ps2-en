# Picture brief - for helpers translating the words drawn in the game's pictures

Game: *Pachi-Slot King! Kagaku Ninja-Tai Gatchaman* (PS2 pachislot simulator based on the 1972 anime Science
Ninja Team Gatchaman; public name Gatchaman Pachi-Slot King!). Folder: the project folder.
**All the game's Japanese is in pictures** (even the memory-card messages). Read docs/GLOSSARY.md and use its
words (characters: original Japanese names - Ken the Eagle, Joe the Condor, Jun the Swan, Jinpei the Swallow,
Ryu the Owl, Dr. Nambu, Berg Katse, Leader X, Galactor, God Phoenix).

**Only write your own `script\pictures\<group>.json`, `work\inventory\<group>.tsv` and files under
`work\picprev\<group>\`.** No git, no emulator, no disc builds, don't edit tools or other files, don't touch
other folders.

## The pictures
- `work\png\<ARCHIVE>\<NAME>.png` = picture NAME.TM2 of archive DATA\<ARCHIVE>.MMA (e.g. work\png\SYSTEM\MC0003.png
  = arc "SYSTEM", pic "MC0003.TM2"; work\png\P_RT\LOGO\CS0003.png = arc "P_RT/LOGO", pic "CS0003.TM2").
  Contact sheets: work\sheets\*.png. Look at pictures zoomed (crop + resize with Pillow, then Read the PNG).
- Many are **atlases**: separate pieces (words, buttons, lines of a message) packed into one picture; the game cuts
  out rectangles. Text strips are often one line per fixed-height row (e.g. MC0003: 24-px rows). Transparent /
  black areas around a word belong to it only as far as its own row/rectangle.
- Many pictures are 16- or 256-colour with a grey ramp or alpha: keep text inside its row, same colours.
- Some message strips have a gap where the game draws a number (e.g. "...には　KB以上" gets "40" drawn in
  the gap). Keep such a gap at the same x position, write the English around it, and list it in your report.

## How to edit: `tools\picedit.py` (read its docstring)
A spec file is a JSON list, one entry per picture: `{"arc": "SYSTEM", "pic": "MC0003.TM2", "note": "...",
"ops": [...]}`. Usual recipe per Japanese word: `fill` its plain background (transparent/black: `"index": N` of
that colour) or `erase` it on a gradient/picture (match = its letter and outline colours); then `text` with the
English in a `box` = the original word's area, same text colour and outline colour (pick them from the pixels).
`squeeze: true` (default) narrows long text to the box. Example: script\pictures\system.json (first line of MC0003).
Preview: `python -X utf8 tools\picedit.py preview script\pictures\<group>.json work\picprev\<group>` writes
before/after PNGs (before on top). Zoom in on every edit and check it.

## Rules
- **Never draw outside the original word's rectangle** (its row / plate / button). Don't move or resize anything.
- One spec entry per picture, each picture in only one group (your list below). Never edit pictures not in it.
- Readable first: no letters under ~8 px tall; squeeze at most to about 60% width - if tighter, use a shorter
  word ("OK" for 決定, "Info", ...).
- Keep the look: same colours, outline and boldness; centred where the Japanese was centred.
- Leave alone: logos and art (the ガッチャマン / 科学忍者隊 logo drawn as art, Tatsunoko / company logos),
  digits, English already there, button symbols (○×△□, arrows, L1/R1...), anime frames with no words.
- Big sound-effect lettering drawn as art inside anime scenes (ドーン etc.): leave it, but list it.
- Long paragraphs drawn in pictures (rules, help, mission descriptions): translate fully, same box, smaller font
  if needed (size >= 10), break lines yourself (text op draws one line: one op per line).

## Inventory (always, even for pictures you leave alone)
`work\inventory\<group>.tsv`: one line per picture in your list that has Japanese: archive, picture, what the
Japanese says (transcribed), English used, done/left (+ why). Pictures with no Japanese: not listed.

## Report back
Counts (pictures looked at / with Japanese / edited), anything skipped and why, words you were unsure of
(readings of names, slot terms), number gaps, and anything picedit can't do that you needed.
