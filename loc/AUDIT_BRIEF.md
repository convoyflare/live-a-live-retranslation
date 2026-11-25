# Audit brief (second, deeper review)

Read `loc/WORKER_BRIEF.md`, `loc/glossary.md`, `loc/voice_guide.md`, `loc/terms_*.md` first; the hard rules still apply.
Do not search anything outside this project folder. The first review was too quick; assume mistakes are still there.

Work in chunks of at most 200 rows with `view <table> <first> 200` beside our current English (write yourself a small script in `work/`
that prints index, speaker, Japanese, ours). After each chunk write down what you checked before moving on. For every row ask:
1. Accuracy against the Japanese: subject, object, negation, tense, who is addressed, numbers, pronouns/gender (check the scene).
2. Player comprehension: would an English player with no Japanese and no notes understand this line in its scene? Nothing may confuse or
   mislead: unexplained Japanese words, literal idioms, broken cross-row sentences, references only a Japanese reader gets.
3. Gameplay: directions, hints, riddles, passwords, choices, item/skill/place names, item use. A hint must lead to the right action.
   Objects must be called what they are on screen and the same everywhere.
   ANSWERS THE PLAYER TYPES OR CHOOSES must keep the OFFICIAL English string exactly, and the clue lines must point to it.
4. Voice: same character, same register throughout, per the Japanese (recorded in `loc/voice_guide.md`; add a line per main character).
5. Consistency with other chapters and the name tables.
Also use the official English (`--en`) as a hint to what the scene is about when the Japanese is ambiguous, but never copy its rewrites.

Fix clear errors (TSV + `add <owning part> <table> <tsv>`). Do not fix by restyling correct lines.

## Puns, wordplay, parody references, verbal jokes: do NOT settle silently
For every one, add an entry to `loc/puns_<table>.md`:
`row | Japanese | what the joke is | current English | does it work, is it plain, or is it CONFUSING | proposed English`.
Kinds of solution, in order of preference: (a) an English equivalent with the same sense and function; (b) the plain meaning, joke lost;
(c) a few words of context inside the line. If the current line is CONFUSING, apply your proposal now and say so in the entry.

## Report (under 200 words)
Rows read, rows changed by kind (accuracy / comprehension / gameplay / voice / consistency), how many were serious (meaning wrong or
misleading), number of pun entries and how many were confusing, anything needing a decision from the user.
