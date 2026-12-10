# LIVE A LIVE retranslation: worker brief

Faithful English translation of the Japanese script. Root: this project folder (`Documents\Live A Live Retranslation`). Run from there with
`python tools/lal_tl.py ...` and `PYTHONIOENCODING=utf-8`. Read `loc/glossary.md`, `loc/voice_guide.md` and, as the approved model of tone,
`python tools/lal_tl.py view 05Gendai --en` next to `loc/batches/05Gendai.tsv`.

## Hard rules
- Never touch the game, its folder, or `Documents\FF Pixel Remaster Fix` / `Documents\FF Resonance Retranslation`. No git commands, no installs, no tool edits.
- Write only: `loc/batches/<table>_NNN.tsv`, `loc/translations_<your part>.json` (through the tool), `loc/terms_<your part>.md`.
- Translate every line yourself by reading it. No scripted/bulk substitution, and never copy the official English as a shortcut.
  View with `--en` only to settle names, menu wording and how tags are used; the meaning always comes from the Japanese.

## Workflow
`view <table> <first> <count> [--en]` -> write a TSV (`index<TAB>English`, ⏎ = line break, UTF-8) of about 150-200 rows with the Write tool ->
`add <part> <table> loc/batches/<table>_NNN.tsv` -> `check` must report 0 problems for your tables. Repeat to 100% of your tables.
`view` prints index, key, speaker, Japanese. Read neighbouring lines for context; sentences often run across several rows, and each row
must keep its own piece of the Japanese, in order.

## Style
- Same meaning, tone and speaker personality. Nothing added, removed, softened or embellished. No phonetic dialect.
- The Japanese line breaks mostly become spaces (the game wraps English). Keep real breaks only for lists, title cards, narration cards.
  Keep lines near the official length or shorter where possible; dialogue over about 150 characters is likely too long.
- …… -> "......", … -> "...", ！？ -> "!?", 「」『』 -> double quotes, － dashes -> ─ , ～ drawn out -> repeated letters.
- No honorifics; titles rendered (Lord, Lady, Master). Generic speaker labels literal. Title cards (現代編 etc.): official chapter names.
- `｛heroNN｝` -> `<name=heroNN>`, with `<cap>` directly before it at the start of a sentence. In SpeakerName keep `｛heroNN｝` as it is.
  Other tags exactly as in the Japanese; where the official English needs grammar tags (`<art-s-name=item>`, `<p-name=item>`,
  `<t-name=item>`, ...) use the official tag set of that row. Drop `<sigh>`, `<chuckle>` etc. `//unused` rows: translate plainly, keep `//unused`.
- ItemName: TSV value is `Display Name|singular in running text|plural|article` e.g. `Healing Grass|healing grass|bunches of healing grass|a`.
- Enemies: katakana as the English/foreign word or a faithful romanisation; literal names for Japanese words; characters official.
- Identical Japanese gets identical English unless context requires otherwise. Skill and item names used in dialogue match the name tables.
- Put each new term you settle in `loc/terms_<part>.md`: `japanese -> English`. Check the other part's terms file before coining one.
- Names and lines you are not sure of: list them in the terms file under "Unsure".

## Final report
Under 120 words: rows done per table, check result, number of unsure lines, anything blocked. No story text.
