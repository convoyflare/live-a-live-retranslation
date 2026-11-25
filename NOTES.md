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
