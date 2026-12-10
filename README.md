# LIVE A LIVE: Faithful English Retranslation

A new English translation of **LIVE A LIVE** (HD-2D, Steam), made directly from the Japanese script. It aims to say what the Japanese says, without the added slang, dialect and rewrites of the official localization.

This repository holds the translation and the tools that build it. **It contains no game files.** To play, download a release zip (see [Install](#install)). To build it yourself, you need your own copy of the game.

## Two versions

| Version | What's retranslated | Names |
|---|---|---|
| **Main** | Everything: story, menus, skills, items, enemies, places, tips and tutorials | Descriptive names are literal (e.g. "Demon King" instead of "Lord of Dark"), so they often differ from English guides |
| **Story Only** | Story and dialogue only. Everything else stays official | The story uses the official names, so guides match |

In both versions:
- Character names stay official.
- Puzzle passwords and answers match the official English.

## Install

Requires the Steam version (app 2014380, build 10717762) with the text language set to English.

1. In Steam, right-click LIVE A LIVE > **Manage > Browse local files**.
2. Extract the release zip into that folder (the one with `LIVEALIVE.exe`). It adds one file:
   `LIVEALIVE/Content/Paks/~mods/zz_LALRetrans_P.pak`
3. In Steam, right-click LIVE A LIVE > **Properties > General > Launch Options**, and enter `-fileopenlog`.
   - This is an option of the game's own engine that turns off the pak signature check.
   - Without it, the game ignores the mod and shows the normal English.
   - If you already use `%command%`, put `-fileopenlog` after it.
4. Start the game from Steam.

**Steam Deck / Linux (Proton):** same steps, in Desktop Mode. No DLL override is needed. Not tested.

**Uninstall:** delete `zz_LALRetrans_P.pak` and clear the launch option. Install only one version at a time. To switch, overwrite the file.

## Good to know

- The English voices follow the official script, so they won't match this text. Japanese voices fit better.
- Text inside images and videos is unchanged, and so are the staff credits.
- **AI-assisted.** The translation, review and checks were done with Claude (Anthropic), working from the Japanese. It hasn't been played through from start to finish, and some puns don't carry over.
- Text widths were checked against the official English using one of the game's fonts, not on every screen.

## Repository layout

| Path | Contents |
|---|---|
| `loc/translations*.json` | The translation, keyed by the game's text IDs |
| `loc/*.md` | Glossaries, pun notes and the briefs used for translating and reviewing |
| `tools/` | Python tools: pak reader and writer, text asset reader and writer, checkers, build and packaging |
| `dist/Nexus/` | Release README files and the mod page text |
| `NOTES.md` | Working notes on the game's formats and the pipeline |

## Building

The tools read your own installed copy of the game and never ship any of it. Extracted files, keys and build output are git-ignored.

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

## License and credits

- The translation and tools are © 2026 convoyflare, released under the [MIT License](LICENSE).
- LIVE A LIVE and its Japanese script belong to Square Enix and its licensors. This is an unofficial, non-commercial fan project, not affiliated with or endorsed by Square Enix.
- Japanese joke and reference notes: livealive.client.jp.
- Puzzle checks: RPG Site, Samurai Gamers, Gamer Journalist.
