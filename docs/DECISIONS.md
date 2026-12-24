# Decisions taken while working unattended (Gatchaman)

The Yamato games' decisions (..\Yamato PS2\Game 1-4\docs\DECISIONS.md) carry over unless listed here. Each says
how to reverse it.

1. **PCSX2 copy on PINE port 28129, hidden desktop "gatchaman_capture"**, program files and BIOS copied from Yamato
   game 4's copy (no saves, states or settings); software renderer as game 4. Reverse: PORT in
   tools/ps2/pcsx2_setup.py, NAME in tools/capture/hidden_desktop.py, rerun pcsx2_setup.py.
2. **Only the game-independent tools copied** from Yamato game 4 (tools/ps2, capture, re, from_ps1, run.py, vag*,
   sjscan, contact, swz, movie_audio). Reverse: copy more.
3. **Redump match checked against the libretro copy** of the Redump database (as the Yamato games).
4. **Pictures: English fitted inside the original Japanese word's size** (the game cuts each word with that
   rectangle; seen in PCSX2), checked by tools/inkcheck.py. Consequences: 初級/中級/上級 = Easy/Normal/Hard,
   天国 in the number font = "Heaven" squeezed over two cells, some menu words condensed. Reverse: none (needed).
5. **Machine voices**: decided after speech recognition; one-word shouts vs lines (see progress).
6. **Number-font kanji cells** (GAME_MN/MS OP03, GAME_MN PP0800, GAME_MS MP1204): each cell redrawn inside its own
   ink box (the game builds values from single cells). 天国/通常/特殊 = HEA|VEN, NOR|MAL, SPE|CIAL split over
   their two cells (capitals, condensed), 円 = ¥, 枚 = MED (medals), 回 = x ("times": used both for counts and
   game totals; "G" would be wrong for counts). Reverse: numfont() calls at the end of tools/picgen/game_items.py
   (change the words or delete the four add() lines), rerun game_gen.py.
7. **Split tile words** (MIS|SION, FAIL|ED, COMP|LETE, DE|FEAT, ESCA|PED, CON|FIRMED): first half set to the right
   edge of its kanji's ink, second half to the left edge, so the word reads on across the join (THE|END stays
   centred: two words). Not yet seen in the game. Reverse: drop the aligns=... arguments in
   tools/picgen/prt_fx_gen.py, rerun it.
8. **In-game menu wording matched to the main menu** where it fits: SE/VOICE Volume, Medal Payout Sound, Cabinet
   Surroundings, Low/Mid/High, Brochure Images. Reverse: the word lists in tools/picgen/game_items.py.
9. **Reel symbols get English lettering** (strict re-scan): the リプレイ symbol (blue oval, bird silhouette) keeps its
   shape and colours, the katakana become REPLAY (white, dark-blue edge, upright: our font has no brush style) in
   KK0004/KK0037/KK0039, GZONE KK0037Z/CS_NO_010, CHANCE CZ0006, FIRE_O ZUGARA4, BODY ZUGARA_A; the G symbols'
   ガッチャマン script = GATCHAMAN on a strip of the symbol's colour. Not done where the lettering is 1-4 px and
   unreadable (reel strips GAME_MN OP0000-0005, the tiny pay-table icons on T_A_03_01_R). Reverse: delete the
   replay(...) calls / the G-symbol block in tools/picgen/leftovers_gen.py, rerun it.
10. **Small text translated down to ~5 px** (strict re-scan): departure-board labels on KF0001-KF0005 = TIME / GATE
    / DEST. (DEST. because DESTINATION does not fit), 出発 on KF0001-3 and KK5001 = DEPARTURES condensed; cabinet
    sticker and pay-table notes on BODY T_A_03_01_L/_R; BB0012 枚 = MED. Left: text of 2-4 px that is a blur
    (KC5003/5013/5014/5021, KK5006-8, BATTLE KK5008, KK5001 labels, KK8001, KT4002): English drawn there came out
    bigger and brighter than the original and is no more readable. Reverse: TINY / i <= 3 branch in
    tools/picgen/prt_fx_gen.py, the entries in tools/picgen/leftovers_gen.py.
11. **Livery タツノコエアライン = TATSUNOKO** (KC7002; "AIR LINE" is already in English on the other side of the
    logo, so the plane does not say the whole name twice); **「CHANCE!!」 = “CHANCE!!”** (KC09 family) like Jun's
    other captions. Reverse: their entries in tools/picgen/leftovers_gen.py.
12. **Every copy of the title logo in English** (tools/logos.py, after the user asked for the title screen):
    same design as the title screen everywhere; the door logos in silver/gold keep their dark splatter, the old
    katakana area becomes a dark grimy plate under the English letters; OP0023's blur is a short + long
    horizontal blur kept as bright as the original (the exact least-squares fit came out much darker). Left: the
    2-3 px copyright under/over the Banpresto box on T_A_03_00. Reverse: drop logos.pieces() from build.py.
13. **No movie data in the patch** (user, 2026-12-24): movies are never re-encoded; CS047R1's caption gets a subtitle
    drawn by the program (voice-subtitle style, bottom of the screen, the Japanese stays visible in the movie).
    release.py refuses to make a patch if any .SFD differs from the original. Reverse: tools/moviefix.py in the
    git history before this change.
14. **Untouched archive pieces stay where they were** (mma.replace), so the patch holds only what we changed.
    111 small untouched pictures still move, to make room. Reverse: the old replace() in the git history.
