# LIVE A LIVE retranslation (Steam 2014380, build 10717762)
- Install `F:\SteamLibrary\steamapps\common\LIVEALIVE`; UE 4.27; one legacy pak v11, Zlib, AES-encrypted index, with a
  `.sig` (60,146 chunk hashes), so the game may check pak signatures. Key: kept locally in `tools/aes_key.txt` (git-ignored).
- Text: `LIVEALIVE/Content/RIC/Data/{Scenario,Text,Platform/PC/Text}/**/DA_*_<lang>` data assets (`<lang>` = ja-JP, en-US + 7 more).
  Maps Name -> Str, Name -> {SpeakerName, VoiceID, TextString}, or Name -> {Nouns: enum -> Str}. No locres/StringTables.
  Some story lines carry a VoiceID. `<delay=N>`, `<name=..>`, `<image>` etc. are markup.
- `tools/lal_text.py roundtrip`: 32/32 English assets byte-identical.
- Japanese: 12,295 rows, ~149.8k characters; of these the credits are 2,814 rows / 37.8k characters.
- Delivery (NOT yet tested in game): `Content/Paks/~mods/zz_LALRetrans_P.pak` + a same-named copy of the game's `.sig`.
  If it works, also test without the `.sig`, since shipping one means shipping a game file.
- Pilot: `tools/build_pilot.py`.

## Pilot installed, Nexus survey (2026-11-25)
- Pilot pak + copied .sig installed in `Content\Paks\~mods` (hashes match). In-game result pending.
- Nexus has 5 Live A Live mods; none is an English retranslation. Reported by authors, not tested by us:
  mod 5 (Ukrainian): pak signatures ARE checked; without UniversalSigBypasser an unsigned patch is silently ignored.
  mod 4 (Thai): replaces files and has the user delete the game's `.sig`. Mods 2 and 3 pages not opened.

## Pilot 1 result: user reports no change (2026-11-25)
- Pak itself is well formed: path hashes and path-hash-index SHA-1 check out by the same test that passes 223,507/223,507 on the game pak.
- The game skips its pak signature check when started with `-fileopenlog`. Otherwise a pak with a missing or
  mismatched `.sig` is ignored.
  A copied `.sig` gives chunk hashes of another pak, so a mismatch is the likely cause (inferred, not traced).
- Next test: remove our `.sig`, launch option `-fileopenlog`. No third-party DLL, no original file touched. Untested in game.

## Pilot 2 result: DELIVERED (2026-11-25, user screenshot of the title screen)
- `~mods\zz_LALRetrans_P.pak` with no `.sig` + Steam launch option `-fileopenlog`: title menu shows `NEW GAME [PILOT]`.
  UI table confirmed on screen; the scenario table (present-day chapter lines) is not yet confirmed on screen.
- Scenario table also confirmed on screen (Present Day opening lines; chapter select help line). Still untested: pak with no `.sig` and NO
  `-fileopenlog` (test 1 had a mismatched `.sig`, so it does not isolate the flag).

## Release 1.0 candidate (2026-11-25)
- 9,481 rows translated and reviewed against the Japanese; 311 developer-unused/no-slot rows not built. Zip verified: 31 tables, 62 files,
  10,697 strings, 0 wrong, 0 Japanese. 14 width flags left (small; vs official maxima). Not played in game. 8 SkillDescription rows
  (557-564) are //unused in Japanese but have official English; left official. Zip: dist/LAL_Faithful_Retranslation_1.0.zip (git-ignored).

## Integration to-do
- 02Sf xeno life-form -> alien life-form (4 rows) to match TipsDesc 2060.
- Single decisions pending user: see loc/puns_*.md; あいぃ (01Genshi/08Last).

## Audit round (2026-11-25), replaces the first 1.0 zip
- Second read of every table against the Japanese, English-only cold reads (twice for every story chapter), walkthrough check of puzzles.
- Last cold reads: 0 misleading lines; remaining confusing ones fixed or listed in loc/puns_*.md. build.py locks puzzle answers.
- Width: only 1 row exceeds the widest of 5 European languages for its class (01Genshi cry). Full build not yet run in game.

## Puzzles confirmed from the game's own scripts (2026-11-25)
- Rocks: `ScriptData/08Last/MAIN_08_2030_*` pair each of 29 rock scripts with one SKILL_ID and three hint rows (Yun/Lei/Hong). Our hints match:
  148 Whirling Fang Peaks Fist (0000), 146 Old Fox's Dance (0001), 145 Chipmunk Kick (0002), 144 Mountain Monkey Fist (0003),
  143 Lion's Hand (0004), 142 Hundred-Mile Step Kick (0005), 141 Dragon-Tiger Twin Breaker (0006).
- Airlock: `MAIN_02_0080_300` switch 1 toggles door_02 (AirlockSlide, inner), switch 2 door_01 (SpaceSlide, outer), with a Label_Wind death branch;
  labels read, jump offsets not decoded. Guide: 1 then 2 = game over. No line of ours states an order.
- `MAIN_02_0340_050` passes row 0340_050_0001 to the password input: that text row is the accepted answer.
- Jokes checked against livealive.client.jp/neta (all 9 chapter pages, fan-documented origins, some marked as guesses): ~300 items, ~255 right.
  Wrong ones fixed (07 454 monk, 04 207-208, Boyce Hart, Whirl Dark, Helios Haunt). Kept official: Euraokos (Square reversed), Wan Tan Na Bei.
- Full build installed in ~mods 2026-11-25 (hash match, replaces the pilot). In-game load not yet confirmed.
- 2026-11-25: full build confirmed loading in game by user screenshots (three skill lists: new names, all inside their rows). Nothing else checked on screen.

## Optional variant (2026-11-25)
- tools/variant_official_terms.py + build.py --official-terms: official skill and item names (1,806/1,806), references swapped, rock hints adapted
  (tiger and dragon, wise fox). Zip _OfficialTerms, 0 wrong. Not run in game. Main build: Pogo sound names made readable.

## Two versions (2026-11-25)
- Main (purists) and Story Only (guide users; tools/variant_story_only.py, loc/variant_story_only.json, check_story_only.py, build.py --story-only).
  Story Only: cold-read beside stock text, findings fixed. Not run in game. Official Terms variant removed.
