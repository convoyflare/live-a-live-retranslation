# LIVE A LIVE: Faithful English Retranslation

A new English translation of LIVE A LIVE (HD-2D), made directly from the Japanese script.

| | |
|---|---|
| **Game** | LIVE A LIVE (Steam, app 2014380, build 10717762) |
| **Mod version** | 1.0 |
| **Status** | Finished: no new features planned |
| **Author** | convoyflare |
| **Download** | [Nexus Mods page](https://www.nexusmods.com/livealive/mods/6) |

> **Unofficial fan project.** This repository contains no original game files or executables. You need your own legitimate copy of the game.

## Overview

This mod replaces the game's English text with a new translation of the Japanese script. It aims to say what the Japanese says, without the added slang, dialect and rewrites of the official localization.

- Character names stay official.
- Descriptive names are literal, for example "Demon King" instead of "Lord of Dark".
- Puzzle passwords and answers match the official English, so existing guides still work for them.

## Versions and features

| Version | What's retranslated | Names |
|---|---|---|
| **Main** (default) | Everything: story, menus, skills, items, enemies, places, tips and tutorials | Skill, item and some place names differ from English guides |
| **Story Only** | Story and dialogue only. Everything else stays official | The story uses the official names, so guides match |

Install only one version.

## Requirements

- LIVE A LIVE on Steam (build 10717762), with the text language set to English.
- Windows, or Steam Deck / Linux through Proton.

## Installation

1. In Steam, right-click LIVE A LIVE > **Manage > Browse local files**.
2. Extract the release zip into that folder (the one with `LIVEALIVE.exe`). It adds one file:
   `LIVEALIVE/Content/Paks/~mods/zz_LALRetrans_P.pak`
3. In Steam, right-click LIVE A LIVE > **Properties > General > Launch Options**, and enter `-fileopenlog`.
   - This is an option of the game's own engine that turns off its pak signature check.
   - Without it, the game ignores the mod and shows the normal English.
   - If you already use `%command%`, put `-fileopenlog` after it.
4. Start the game from Steam.

**Steam Deck / Linux:** the same steps, in Desktop Mode. No DLL override is needed. Not tested.

To switch versions, extract the other zip over the installed one.

## Uninstallation

Delete `LIVEALIVE/Content/Paks/~mods/zz_LALRetrans_P.pak` and remove `-fileopenlog` from the launch options.

## Compatibility and known limitations

- **Tested on:** Windows, Steam version, title screen and opening chapters checked in game. It hasn't been played through from start to finish. Anything not listed is untested.
- **Conflicts with:** other mods that change the game's text.
- **Game updates:** an update that changes the game's text files may undo or break the translation.
- The English voices follow the official script, so they won't match this text. Japanese voices fit better.
- Text inside images and videos is unchanged, and so are the staff credits.
- Some puns don't carry over.
- Text widths were checked against the official English using one of the game's fonts, not on every screen.

## Support

This mod is provided as is. It is finished, and no new features are planned. Updates for future game patches are not guaranteed.

Report clearly wrong lines or text that runs past its box on the [Nexus Mods page](https://www.nexusmods.com/livealive/mods/6), with a screenshot. GitHub issues are not monitored.

## How this was made

**AI-assisted.** The translation, review and checks were produced with Claude (Anthropic), working from the Japanese script. It was directed, reviewed and tested by convoyflare. Every table was read twice against the Japanese, every story chapter was cold-read in English, and puzzle answers were checked against walkthroughs.

## Building from source

The tools read your own installed copy of the game and never ship any of it. Extracted files, the key file and build output are git-ignored. You need Python 3.

1. Put the game's pak key (64 hex characters) in `tools/aes_key.txt`, which is git-ignored. This repository doesn't include a way to obtain it.
2. Extract the text assets with `tools/lal_pak.py`. `tools/lal_text.py` reads and writes them.
3. Run the checkers:
   - `tools/check_terms.py`: consistency
   - `tools/check_width.py`: line widths
   - `tools/check_story_only.py`: the Story Only variant
4. Run `tools/build.py` to build and verify `dist/zz_LALRetrans_P.pak`.
5. Run `tools/variant_story_only.py` to build the Story Only variant.
6. Run `tools/package.py` to make the release zips.

See `NOTES.md` for details.

## Repository layout

| Path | Contents |
|---|---|
| `loc/translations*.json` | The translation, keyed by the game's text IDs |
| `loc/*.md` | Glossaries, pun notes and the briefs used for translating and reviewing |
| `tools/` | Python tools: pak reader and writer, text asset reader and writer, checkers, build and packaging |
| `dist/Nexus/` | Release README files and the mod page text |
| `NOTES.md` | Working notes on the game's formats and the pipeline |

## License

© 2026 convoyflare. The translation and tools are released under the [MIT License](LICENSE): you may use, change and share them, **as long as the copyright notice and credit to convoyflare are kept**.

The license covers only convoyflare's own work in this repository (the translation text and the tools). LIVE A LIVE, its Japanese script and all other game content belong to Square Enix and its licensors and are not covered by this license.

## Credits

- Japanese joke and reference notes: livealive.client.jp
- Puzzle checks: RPG Site, Samurai Gamers, Gamer Journalist
- Translation produced with Claude (Anthropic)

## Legal notice

LIVE A LIVE and all related content belong to Square Enix and its licensors. This is an unofficial, non-commercial fan project. It is not affiliated with, endorsed by or sponsored by Square Enix or Anthropic.

- It contains no original game files or executables, only the modified text tables needed for the translation.
- This mod is free. convoyflare does not sell it or accept payment for it.
- It is provided as is, without warranty of any kind, and convoyflare is not liable for any claim or damage arising from its use. Use it at your own risk.
- If a rights holder asks for its removal, it will be taken down. Rights holders can make contact through the [Nexus Mods page](https://www.nexusmods.com/livealive/mods/6).

**Official sources:** this GitHub repository and the [Nexus Mods page](https://www.nexusmods.com/livealive/mods/6) are the only official sources. Copies published anywhere else are not by convoyflare.
