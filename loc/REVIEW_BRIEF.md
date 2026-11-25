# Review brief
Read `loc/WORKER_BRIEF.md`, `loc/glossary.md`, `loc/voice_guide.md` and the `loc/terms_*.md` files; same hard rules.
For every row of your tables, compare our English with the JAPANESE (not with the official English). Read all rows, in order, with context.
Fix: wrong meaning, wrong speaker/subject/addressee, missing or added content, wrong tone or strength, slang or dialect not in the Japanese,
lost speech quirks the voice guide keeps (e.g. the dine-and-dasher's ッチ ending), unnatural or stilted English, inconsistent terms,
broken sentences across rows, line breaks where the game should wrap. Do not restyle lines that are already right.
Write fixes to `loc/batches/review_<table>.tsv` (index<TAB>full corrected English) and apply them with
`python tools/lal_tl.py add <owning part> <table> <tsv>`, where the owning part is the one whose translations_<part>.json holds the table.
Finish with `check` = 0 problems. Report under 150 words: rows read, rows changed, the kinds of fixes, anything still doubtful.
