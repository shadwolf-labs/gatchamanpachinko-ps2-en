# Technical notes - Gatchaman (Pachi-Slot King! Kagaku Ninja-Tai Gatchaman, SLPS-20487)

A pachislot simulator by MOSS (2006), CRI middleware (ADX sound, Sofdec movies). Nothing of the Yamato games'
formats applies; their PS2 tools (tools/ps2, capture, run.py) and methods do.

## Disc (checked 2026-12-07)
- `Pachi-Slot King! Kagaku Ninja-Tai Gatchaman (Japan) [SLPS-20487] [CRC32-b1eb9eee].bin` + `.cue`: a CD
  (Mode 2/2352, one data track), 737,820,048 bytes. Matches Redump "Pachi-Slot King! Kagaku Ninja-tai
  Gatchaman (Japan)" exactly: CRC32 B1EB9EEE, MD5 8ee684fd01d329e00311561f4a5e5b0c, SHA-1
  c43b982940d61b9a5728deac4eda907c73470491 (libretro copy of the Redump database). Patch is made against it.
- SYSTEM.CNF: BOOT2 = cdrom0:\SLPS_204.87;1, VER 1.02, NTSC.
- Files: SLPS_204.87 (program, 3.9 MB), \IOP (modules), \DATA\*.MMA (archives: pictures + sounds),
  \DATA\GALLARY\SG_C_*.MMA (gallery), \DATA\P_RT\*.MMA (the slot machine's screen animations, compressed),
  \MEDIA\BGM\*.ADX (music), \MEDIA\MOVIE\SCENE1-7.SFD (Sofdec MPEG-1 320x240, 15-90 s), \MEDIA\MLIST.DIR.

## Program (SLPS_204.87)
- Loads at $100000 (file offset 0x80), one block 0x3C1380 bytes, bss up to $E4FC00. gp = $4C9370. No symbols
  (stripped). Ghidra project out/ghidra/gatchaman.gpr, text export out/ghidra/export/decomp.c
  (tools/re/ghidra_analyze.bat, ghidra_export.bat).
- Almost no Japanese text in the program (only its title string at file 0x3B3520): the visible Japanese is in
  pictures. Archive names at $4A7020 ("\DATA\GAME_DM.MMA;1" ...).

## Archives (MMArchiver2.000, tools/mma.py)
- Header: "MMArchiver2.000\0", u32 count, 12 zero bytes; count entries of 0x110: name[0x100], u32 size,
  u32 stored size, u32 flag (0 plain, 1 compressed), u32 offset from data start (0x20 + count*0x110).
  Plain pieces start on 64-byte boundaries, stored size = size rounded to 32. **Names are looked up by binary
  search** ($208930, uppercase strcmp): keep them sorted.
- **Scramble** ($208BB0, "(C)2006MOSSLTD. MMArch Scramble System. Created By Osamu Chadani..." string at $4B6450
  = the 256-byte key table): every plain piece is XORed with ((size>>8)+5)&0xFF (5 if 0) OR table[counter & 255];
  the counter runs on across all plain pieces of the archive over their stored sizes. Applied in place when the
  archive is loaded with its last argument 1 (all archives checked so far are scrambled).
- **Compression** (flag 1, $208500): Philip Gage's byte pair encoding (blocks: pair table, u16 BE length, data).
- tools/mma.py all work/mma extracts everything (unscrambled, decompressed); 2,678 TIM2 pictures, 348 SE sounds.

## Pictures
- Standard TIM2 (tools/tim2.py; 8-bit pictures use the CSM1 palette order). tools/tim2.py dir work/mma work/png.
- Japanese seen so far (work/sheets/MENU.png): menu words, mode names, button names, settings, long rules/help
  pages (MENU ME0002_A..ME0005 etc.), gallery and mission names.

## Sound and movies
- SE.MMA: 348 clips, most in CRI **AHX** (ADX header type 0x11: MPEG-2 Layer II frames, 12 kHz mono, packed
  without padding; tools/ahx.py pads frames and decodes with ffmpeg). MOVIE.MMA 000-006.ADX = the same music
  as \MEDIA\BGM\BGMM000-006. BGM: 30 ADX music tracks.
- SCENE1-7.SFD: Sofdec MPEG-1 320x240 with **no sound track** (only video packets), 15-90 s: bonus pin-up clips
  of Jun and Lady Katse (Extras), no Japanese text seen in frames every 2 s (work/sheets/movies.png).

## In the game (PCSX2, built disc)
- **Atlas pieces are cut with rectangles about the size of the original Japanese ink**: English drawn across a
  whole row is cut ("New Game" -> "New Gam", "Setting 1" -> "Setting"). tools/inkcheck.py flags text ops wider
  than the Japanese ink. Memory-card lines, the scrolling help bar, gallery profiles show whole rows (fine).
- Route from power-on (empty card): "No save data / Create?" (Circle = Yes) -> autosave? -> (format) -> warning
  -> Banpresto/CRI logos -> intro -> title (~95 s) -> Start -> Mode Select. Buttons: Circle = OK, Cross = back.
  Hold buttons ~0.3 s (run.py hold:), wait >= 30 s before the first press. **Don't load a save state while
  the game writes the memory card** (it left a corrupted save once); after a rebuild always start from boot.

## Voice subtitles (tools/voicesubs.py, 2026-12-07)
- Sound requests: $1A1DE0 (a0 = sound entry; 701 entries of 0x20 bytes at $2830F0, +0 = name pointer
  "se/seNNN.adx" / "body/..." / "system/..." / "BGM/..." / "movie/..."; +0x12 = channel kind) queues the entry
  (queue $DE7990, count $DE7A90, max 32); the sound task plays them. Voices are se/ entries (SE archive);
  313 of BODY's 332 clips are byte-identical copies of SE clips, the other 19 are machine noises.
- Frame flip $12E960 (sceGsSwapDBuff-like; counter $4D3980, current draw env pointer $4D3900: FRAME_1 at +0,
  ZBUF_1 at +0x10; FBP 0 / 0x46, Z at 0x8C, 640x224 field buffers, XYOFFSET (1728,1936)). It first calls
  $13F250 (call at $12E98C) - our DRAW hook. Vertical-blank counter $25BE18 (+1 per vblank, handler $13EFC8).
- The renderer is VU1/VIF1 ($19E7C0 kicks chains of up to 36 objects); sceGsSyncPath = $101310.
- Free video memory: pages 500-510 never used in any saved state (title, menus, play, demo); our font
  (256x128 4-bit) at page 500, palette at 510. Our drawing uses context 2 only (the game uses context 1).
- Free main memory: program image ends at $E4FC00 (bss); the heap (SetupHeap at $1001D0/$1001D8) and newlib's
  sbrk start ($253754) and the game's big pool (size computed at $12DFB8: 32 MB - 1 MB stack - 8 KB - end)
  all move to $E5C000; our block lives in between, loaded through the ELF's second (empty) program header.
  Section headers dropped. On the disc the ELF grows into IOP/PADMAN.IRX's sectors; PADMAN.IRX is moved to
  LBA 313549 (150 free sectors at the end of the volume; loaded by name via cdrom0:\IOP\, checked: boots).
- Checked in PCSX2 2026-12-07: captures/m38, m42, m43 (demo: "Jun, come back!", "Bonus confirmed!",
  "Deliver the secret documents to Point 777." appear while the voice plays).
- Clip names for machine-screen movies: table of 32-byte strings "p_rt/cinema/csNNN.sfd" around $4C0B20.

## Machine-screen movie CS047R1 (subtitle in tools/voicesubs.py; the movie file is original)
- P_RT/CINEMA/CS047R1.SFD (320x192, 30 fps, 127 pictures, no sound) is the only movie with Japanese writing:
  任務失敗… fades in from picture 66 and then stays on the machine's screen until the player goes on.
- Movie record $DE78C0 (slot 0, 0x2C bytes; started by $19F180, run by $19F330): +0 file name pointer, +0x10 mode,
  +0x11 state (2 loading, 1 playing, 3/4 end, 0 idle), +0x24 pictures shown. Name/size table at $49E340 (8 bytes each).
- Main scene: pointer $E41C60 -> node (u16 scene number, u8 layer, u8 flags, u8 state: 0 = start it). $241AF0
  starts scenes through $221930 (number >> 8 = list in the table $2F90E0, low byte = entry -> script). The Mission
  Failed scene is **0x4260**. Writing number + state 0 into the node starts any scene at will (used for the tests).
- DRAW hook: scene 0x4260 + this movie + playing + picture >= 66 -> "Mission failed..." for 5 s, ended early when the
  scene changes. The demo cancels a scene when its next spin starts: test in Strategy Mode, standing still.

## Archives: untouched pieces keep their place (tools/mma.py replace)
- The game finds pieces only by the directory's offsets ($208930), so gaps and another order are fine. New pieces
  go into their own old place or into space freed by others. Before (v1.0/v1.1) a changed size moved every later
  piece, and the patch carried ~21 MB of untouched game data incl. 18 original movies. Now: 4.65 MB, no movie.
- PCSX2: load a save state only ~12 s after the start (earlier gives a black screen).
