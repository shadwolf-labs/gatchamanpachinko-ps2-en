# Progress (Gatchaman)

## 2026-12-07 - project set up, formats cracked
**Finished**
- Disc checked: exact Redump match (CRC32 B1EB9EEE).
- Project set up as the Yamato games: CLAUDE.md, NOTES.md, docs/, REVIEW_LOG.md, git (remote = the user's
  repo, nothing pushed). Game-independent tools copied; own PCSX2 copy (port 28129, hidden desktop
  "gatchaman_capture").
- Program analysed in Ghidra (no symbols). Almost no text in the program: the Japanese is in pictures.
- Archives (MMArchiver2): directory read, **scramble cracked** (XOR with the developer's key table) and **BPE
  compression decoded** (tools/mma.py). All 2,678 pictures converted to PNG (tools/tim2.py -> work/png),
  contact sheets in work/sheets.

**Learned**
- Menus, buttons, settings, mode names and several pages of rules/help text are pictures (MENU.MMA etc.).
- 7 Sofdec movies (SCENE1-7.SFD, 15-90 s) and ~350 ADX sound clips: speech still to be checked.

**Next**
- Boot the game in our PCSX2 (invisible) and map screens to pictures.
- Picture inventory: which pictures have Japanese (all archives, incl. P_RT machine screens and gallery).
- Speech recognition on movies and voice clips.
- Archive rebuild + test-disc builder, first English picture on screen.

**Only the user can decide** (docs/PLAN.md "Still open")

## 2026-12-07 (2) - pictures, first in-game checks
**Finished**
- User decisions: whole game, Japanese names, public name "Gatchaman Pachi-Slot King!", title credit.
- Archive rebuild byte-identical on all 31 archives; BPE compressor; picture editor for TIM2; builder.
- Pictures by helpers: menus (33), memory card/warning/staff roll (9), in-game screens (41), gallery profiles
  (10); title screen credit. Seen in PCSX2 from the built disc: memory-card windows, warning, title with
  "Translation by shadwolf-labs", Mode Select, Strategy Mode menus (captures/m2-m16).
- Machine-screen survey: ~180 pictures with Japanese (work/inventory/p_rt.tsv); two helpers translating.
- Voices: 315 AHX clips decoded (tools/ahx.py); speech recognition running. Movies: silent, no text.

**Learned / didn't work**
- The game cuts atlas words with the Japanese word's size: "New Gam", "Setting" (digit cut). tools/inkcheck.py
  added; menus and game-screen helpers are refitting their words.
- A save state loaded during a memory-card write corrupted the save: start from boot after each rebuild.
- Running a downloaded audio tool (vgmstream) was refused by the permission check: wrote our own AHX decoder.

**Next**
- Refitted menus/game pictures, machine-screen pictures, rebuild, check each screen in PCSX2.
- Speech results -> subtitles for machine voices if any speak lines not shown on screen.
- Font sets (OP03, PP0800, MP1204): kanji 天国 通常 特殊 円 枚 回 数 built into numbers: redraw cells.

**For the user (first review)**
- Gallery: "BG Island" (Joe's birthplace, maybe BC Island), "the planet Selecto". Staff-roll name readings
  (list in work/inventory/system.tsv). Episode/movie title translations are our own (menus, machine screens).

## 2026-12-07 (3) - all pictures in, first gameplay
**Finished**
- Every picture group translated: menus, memory card/warning/staff, in-game screens, gallery, machine-screen
  profiles (87) and effects/captions/titles/result tiles (73). Archives rebuilt (compressed ones recompressed);
  all still fit their place on the disc.
- Seen in PCSX2 from the built disc: memory-card windows (create/format/autosave/corrupted), warning, title
  with credit, Mode Select, Strategy Mode, setting list, DEMO PLAY banner, gameplay starts (captures/m18-m27).
- run.py `ready:` step (waits until the screen settles). Controller settings for the user's review:
  captures/pcsx2/inis/PCSX2.ini.controller (sound on, pad on, window shown); PCSX2.ini.keyboard_only = automation.

**Didn't work**
- Opening the in-game menu from a save state: no button tried opened it (presses right after a state load seem
  ignored, or the menu opens only between spins). Left for the user's controller review.
- Speech recognition hung on SE252 (13 min); our job stopped and restarted from SE253 (the other Whisper job
  belongs to another session and was left alone).

**Next**
- Voice list -> which machine voices need subtitles; hook to draw them.
- Number-font kanji (天国 通常 特殊 円 枚 回 数 in OP03/PP0800/MP1204): redraw cells after seeing where they show.
- First user review with a controller.

**For the user** (helpers' doubtful words)
- Menus: Easy/Normal/Hard for 初級/中級/上級; movie/mission titles are our translations.
- Game screens: "Reach-me" for リーチ目, "Stop Rules", "Zoom+/Zoom-", "Lo/Mid/Hi" (narrow pieces).
- Profiles: "Real name:" dropped where only the name fits; ギャラ joke about Galactor's name; "planet Selecto".
- Machine screens: split tile words MIS|SION COMP|LETE, CON|FIRMED, ESCA|PED, DE|FEAT, THE|END.

## 2026-12-07 (4) - picture fixes from the second scan
**Finished**
- Number-font kanji cells redrawn (GAME_MN/MS OP03, GAME_MN PP0800, GAME_MS MP1204): HEA|VEN, NOR|MAL, SPE|CIAL,
  ¥, MED, x, each inside its own cell (DECISIONS 6).
- KF0006 board labels TIME / GATE / DESTINATION (as KF0007-10). "Female (Berg) Katse" -> "Lady (Berg) Katse"
  (MENU MP0502, MP0903, ME0004_A). In-game menu wording = main menu (DECISIONS 8). LETE nicks gone (hard edges
  on the 2-colour tiles). Swan boat 3号 -> No.3. Split tile words set to the inner tile edges (DECISIONS 7).
- prt_fx_gen.py's helpers (were only in a scratch folder) now in tools/picgen/prt_fx_lib.py; all three
  generators reproduce the specs. Before/after pictures: work/picprev/fixes (split_words_*.png = tile rows).

**Learned / didn't work**
- picedit erase refills only from pixels inside its box: a tight box round grey-on-grey letters left ghosts or
  pulled in sky colours; for the swan boat the original 3 was kept and only 号 erased.

**Next**
- In PCSX2: data panel / mission result numbers (cells), split tile words, KF0006 board.

**For the user**
- 回 shown as "x" after numbers ("1234x", "BIG Count 3x"); 枚 as "MED"; 円 as "¥" after the number.

## 2026-12-07 (4) - full picture scan, voice subtitles, the Mission Failed movie
**Finished**
- Full scan of all 2,678 pictures (work/inventory/scan2.tsv) + fixes: number-font kanji (天国 通常 特殊 円 枚 回),
  KF0006 board labels, "Lady" Katse, in-game menu wording matched to the main menu, split tile words aligned,
  SWANBOAT "No.3". 46 machine-screen movies checked: only CS047R1 has Japanese -> tools/moviefix.py.
- Second speech-recognition pass with the show's names as hints; script/voices.tsv: 90 subtitled lines,
  19 unclear clips listed with an empty English column.
- Voice subtitles in the game (tools/voicesubs.py), checked in PCSX2 on the demo (captures/m42, m43).
- binpatch can move files (PADMAN.IRX) so the program can grow; mipsasm has syscall.

**Didn't work / open**
- CS047R1 (Mission Failed movie) not yet seen playing in PCSX2; if the game's player rejected it, that
  scene could freeze: check before release (needs reaching a failed mission, or luck in the demo).
- Unclear voice clips (SE028, SE051, SE112, SE150, SE156, SE171, SE201, SE224, SE250, SE258, SE265, SE269,
  SE328, SE334, SE433, SE483, SE490, SE495, SE503): need someone to listen (work/audio/SE/*.wav).
- SE310 ("Th-the Science Ninja Team!") is not in the sound table: never played, skipped.

**Next**
- See CS047R1 play; first user review with a controller (subtitles, in-game menus, data screens).

## 2026-12-07 (5) - re-hearing the unclear voices, music check, title logo
- Title screen logo in English (tools/titlelogo.py): user saw it in PCSX2: "Looks great!".
- 19 unclear clips through large-v2, large-v3, large-v3-turbo, medium (work/asr/rehear; padded 1 s) + slowed with
  name hints (out2): 7 subtitled (SE258, 269, 334, 433, 483, 503, 112 - the last two are guesses to check by ear),
  10 are not speech (spectrograms work/asr/rehear/spec: chime, beeps, noise bursts; every model wrote filler),
  SE224 a laugh, SE250 still unclear (all hear ニュースか). 97 voice lines in total.
- 30 BGM tracks through large-v2/v3 with voice detection (work/asr/bgm): only stock hallucinations that the two
  models don't share -> no speech to subtitle.
- Running: every other copy of the title logo (tools/logos.py) and a strict picture re-scan (leftovers.json).

## 2026-12-07 (5) - strict picture re-scan (leftovers)
**Finished**
- All 2,678 pictures re-viewed in their current (edited) state at 1:1, with zoomed close-ups of anything small
  (render script + 1:1 sheets in the session scratch folder; four parallel viewers + own close-ups).
- New tools/picgen/leftovers_gen.py -> script/pictures/leftovers.json (17 pictures): リプレイ reel symbol -> REPLAY
  (8 pictures), G symbols ガッチャマン -> GATCHAMAN, cabinet sticker + pay-table notes (BODY T_A_03_01_L/_R),
  BB0012 枚 -> MED, KC7002 livery -> TATSUNOKO, 「CHANCE!!」 -> “CHANCE!!” (KC09, KC09A, KC09Z, KC09Z2), KK5001
  board 出発 -> DEPARTURES. prt_fx_gen.py: board frames KF0001-KF0005 now fully English (DEPARTURES / TIME /
  GATE / DEST.). Before/after pictures: work/picprev/leftovers. Inventory: work/inventory/leftovers.tsv.
- tools/picedit.py erase: optional "ellipse" limit (letters inside a ring of the same colour).

**Left (unreadable, 1-4 px):** background boards KC5003/5013/5014/5021, KK5006-8, BATTLE KK5008, KK5001 labels,
  KK8001 fuselage, KT4002 sign small print, reel strips OP0000-0005, the 3 tiny Replay icons on T_A_03_01_R.

**Next**
- See in PCSX2: Replay symbol (reels, GZONE card, CHANCE), cabinet lower panel close-up, departure board zoom.

**For the user**
- Words: REPLAY on the symbol (upright letters, the original is brush script); "TATSUNOKO" on the plane; cabinet
  sticker wording "Replay Time ends after its games, a bonus or a 1-medal win lines up."; "BONUS then 500G
  Replay Time"; "DEST." on the far boards.

## 2026-12-07 (5) - every other copy of the title logo (tools/logos.py)
**Finished**
- New tools/logos.py: pieces() -> {"DATA/<ARC>.MMA": {"PIC.TM2": bytes}} (same TIM2 layout and palette, only
  pixels change), `preview OUTDIR`, `sizes` (rebuilt archives vs originals: all four still fit). Draws the title
  screen's English logo (titlelogo.py's layout and colours, scaled) into each copy; titlelogo.py not changed.
  - P_RT/OP OP0021 (intro logo), OP0022A (logo + "(c) TATSUNOKO PRO" in the copyright line), OP0023 (its blurred
    frame, made from the new OP0022A).
  - P_RT/FIRE_O G_DOORLOGO (small red logo, no yellow outline, as the original), G_DOORLOGO_L/_R (silver) and
    G_LOGO_L_GOLD/_R_GOLD (gold): logo halves on the two doors, drawn as one picture and split again.
  - P_RT/BODY T_A_03_00 (cabinet top panel): old logo located with OP0021's outline, painted out from the art
    around it, English logo drawn over the art.
  - STAFF STF_ROGO02: (c)タツノコプロ -> (c) TATSUNOKO PRO (same as T_TITLE B_C_LOGO).
- Before/after: work/picprev/logos (incl. the door halves joined: P_RT_FIRE_O_doors_joined_*.png).
- Checked: P_RT/LOGO's 45 pictures are already English (letters, GATCHAMAN logos, characters, effects).

**Learned**
- The door logos are halves of one picture: right half starts at x+160 of the left one, the left door has
  20-px tabs (x 160-179) every 40 rows (rows 2-21, 42-61, 82-101, 122-141).
- OP0021 / G_DOORLOGO / door halves have hard edges against a flat background colour (no blending): kept so.

**Left**
- BODY T_A_03_00: the tiny "(c)タツノコプロ (c)BANPRESTO" above the Banpresto box (2-3 px, unreadable).

**Next**
- build.py: apply logos.pieces() on top of the picedit archives (OP, FIRE_O, BODY, STAFF), then look in PCSX2:
  intro logo (OP0021-23), fire stage doors, cabinet top panel, staff roll end.
- Logo copies (tools/logos.py: OP0021/22A/23, FIRE_O door logos, BODY T_A_03_00, STAFF STF_ROGO02) and the strict
  re-scan (script/pictures/leftovers.json: REPLAY reel symbol, GATCHAMAN on G symbols, cabinet sticker/notes,
  departure boards, BB0012 MED, TATSUNOKO plane, CHANCE quotes) are in build.py. GZONE grew 1 sector over its
  slot: mma.bpe_encode now tries 2/4/8 KB blocks and keeps the smallest (fits again: 765 of 765).
- Checked in PCSX2 (captures/m46): boots, title + © TATSUNOKO PRO, demo with subtitles, REPLAY on the reels.
  Not yet seen: intro logo OP0021, cabinet top panel close up, door logos (Fire stage), G-Zone pictures.

## 2026-12-07 (6) - release v1.0
- User: "if you've done complete pass ... let's call it 1.0 and release".
- Movie method proven in PCSX2 before release: a TEST-marked re-encode of COMMON/777BGR.SFD (same pour-into-
  packets method as CS047R1) played on the machine screen and the demo went on (captures/m49 s_195).
- tools/release.py + tools/vcdiff.py copied from Yamato game 4 (name, Redump MD5, title adapted). Release disc
  work/release/disc.bin = test_j.bin (MD5 64859f041dbd929da648649256b85b35, CRC32 BB5715FC); patch
  Gatchaman.Pachi-Slot.King.English.v1.0.xdelta 29.13 MB (MD5 65c60ba02ad1642bbeba4f74fbca219f), our applier
  rebuilds the disc from the Redump .bin. Delta Patcher not run (window program on the user's desktop).
- README.md + screenshots/ (PCSX2 captures). Personal paths removed from tracked files; GitHub gets one fresh
  commit on main (as the Yamato games: decision 19 there).
- **Published**: github.com/shadwolf-labs/gatchamanpachinko-ps2-en, branch main (one commit c6cf67f), release v1.0
  with Gatchaman.Pachi-Slot.King.English.v1.0.xdelta (MD5 65c60ba02ad1642bbeba4f74fbca219f) + README.txt;
  downloaded back: identical, rebuilds the tested disc. Local branch master = full history; work continues on main.
- Open for the user: SE250 (unclear), SE112 "Roger!" and SE503 "Attention, please." (guesses), Replay Time (done 12-08)
  1500G (cabinet) vs 150 (rules page), REPLAY in upright capitals.

## 2026-12-08 - Replay Time 150, Replay lettering, ear-review page
- Replay Time: the code ($2035A0, at bonus end = 346 medals / 0x15A) sets the RT counter $4CB380 to 500 or 150
  (0x96); no 1500 anywhere. The original cabinet panel also says 150G (the re-scan helper misread it):
  our panel text fixed to "then 150G Replay Time". The rules page (150) was right.
- Replay reel symbol: now written like the original brush katakana (Ink Free, light grey, slanted, rising,
  lower right of the oval, no outline); picedit text ops take "fontfile", "slant", "rotate". Seen on the
  reels in PCSX2 (captures/m50 s_94).
- tools/earreview.py -> work/review/index.html: 19 clips (3 unsure, 5 new lines to confirm, 11 thought not
  speech), what each model heard, answer buttons, "Copy my answers".
- Not pushed: will be v1.1 when the user says so (with their ear-review answers).
- Two more speech models (user: "download multiple whisper models"): anime-whisper (trained on anime voice
  acting) and kotoba-whisper v2.0, via transformers on the CPU in a separate environment work/asr/venv
  (models in work/asr/hf, 4.3 GB; tools/asr_hf.py). Plus tools/asr_score.py: each model scores candidate
  sentences against the audio (work/asr/rehear/scores.txt). Results: the 10 "not speech" clips are effects
  (anime-whisper writes noises: ブゥゥッ, キュウウゥゥッ); SE250 -> 逃がすか! "You won't get away!" (ties with
  ニュースか in anime-whisper, the only reading that fits Katse); SE224 -> "Hurry...!" (all 6 models start with
  早く, then a laugh); SE112 ラジャー, SE503 アテンションプリーズ, SE433 ひくりゅう (火喰い竜) confirmed. 99 lines.
- G reel symbols: Gatchaman in the same brush style as Replay (seen on the reels in PCSX2, captures/m51).
- Disk C: only 5.8 GB free: work/asr/venv + hf (5.5 GB) can be deleted when the voices are settled (ask).
- v1.1 release: disc MD5 7dc679ed7dc4079249e72deb7e279788 (= tested test_j.bin), patch Gatchaman.Pachi-Slot.King.English.v1.1.xdelta.
- **Published v1.1** (2026-12-08): github main dfab1a8, release v1.1 (patch MD5 bbc548483d7576e490223a2509c9b728),
  downloaded back: rebuilds the tested disc (MD5 7dc679ed7dc4079249e72deb7e279788).
- Cleaned up (user: "delete anything that's not needed after publishing"): test_j.bin/.cue, work/release,
  work/asr/venv + hf (models), work/review, sheets, picprev, movie/test frames, decoded BGM, every captures
  folder except pcsx2, scratch files. Kept: original .bin/.cue, work/disc, mma, png, audio, inventory, asr
  transcripts, captures/pcsx2, out/ (Ghidra). Rebuild: python -X utf8 tools/build.py test_j.bin.

## 2026-12-24 - no movie data in the patch any more (user's request)
**Finished**
- CS047R1 (Mission Failed) is the original movie again; the program draws "Mission failed..." under it, voice-subtitle
  style (tools/voicesubs.py; moviefix.py removed). The other 52 movies never had Japanese.
- Found on the way: v1.0/v1.1's patch also carried 18 original movies and ~21 MB of untouched game data, because
  recompressed pictures shifted everything after them. mma.replace now leaves untouched pieces where they are.
- **Patch 29.13 MB -> 4.65 MB** (4,650,518 bytes; test disc MD5 9754f6a20a52ec999dbe4f33d5f6bb92). 53 movies on the disc,
  0 with a changed byte (release.py now checks this and refuses otherwise; it finds 19 in v1.1). Every
  picture identical to v1.1; all changed sectors have right EDC/ECC; the patch rebuilds the disc.
- PCSX2: Mission Failed scene started through the game's own scene queue in Strategy Mode: subtitle from picture 66,
  5 s, ends when the scene changes, never shown if cut short, voice lines take over (tools/scenetest/moviesub_cases.py:
  all pass; captures/m52). All 589 main machine-screen scenes run without a freeze (sweep.py).
- Builds take ~35 s (was 4 min): finished pictures and compression cached in work/cache.

**Learned**
- The demo cuts scenes off when its next spin starts. Scene 217A's mirrored title card is mirrored in the original too.

**Not checked**: a real PS2; the scene reached by actually failing a mission (it was started by writing its number).

- **Published v1.2** (2026-12-24, user: "yes release 1.2 and delete the old ones"): patch MD5 fe1f96362f4c82a9fc21369fa52cdb01,
  downloaded back: rebuilds the tested disc. The v1.0 and v1.1 patch files (they held movie data) were deleted from
  GitHub; their release pages, README.txt and tags are still there.

**Next**
- The user's controller review; a real PS2 test.
