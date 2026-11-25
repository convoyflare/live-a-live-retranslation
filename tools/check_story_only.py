"""Checker for the Story Only variant (tools/variant_story_only.py). Exit code 0 only if nothing is unexplained.
1. Every Japanese term in a story row whose official form differs from ours must have its official form in the variant
   line (any case, apostrophes ignored), or be in EXCEPTIONS with a reason. 2. None of our own forms (FORBIDDEN) may be left.
3. Tags as in our main line. 4. No Japanese characters. 5. Width <= 1.15x the main line, or <= the official line.
6. Locked answers (build.py LOCK) unchanged. -v prints the GENERIC terms with their reasons and counts.
"""
import ast, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lal_tl import EN, TAG, final, rows, tags, texts
from variant_story_only import GENERIC, STORY, flat, overlay, terms
W = "'First/Second/... ninja!': the official line also says 'Ninja the first!', and the group is Go-Nin-Ja"
# (table, row index, official form) -> reason
EXCEPTIONS = {
    **{("07Bakuma", i, "shinobi"): W for i in (274, 275, 276, 277)},
    ("07Bakuma", 157, "commander"): "'our chief' here is the Ode side's leader in a password pun, not Hayate the Enma commander",
    ("00Chusei", 292, "Lord of Dark"): "the Demon King is named in the other half of this sentence, in row 293",
    ("03Kunfu", 865, "Shifu|Shi... fu"): "our line does not name the master ('your aspirations')",
    ("08Last", 187, "shinobi"): "Masaru, who does not know the word, says ninja; the official line says ninja too",
}
SHORT = "a short line alone in the window, two or three letters over; cannot overflow"
WIDE_OK = {("07Bakuma", 88): SHORT, ("08Last", 328): SHORT, ("08Last", 329): SHORT, ("08Last", 330): SHORT}
FORBIDDEN = [("00Chusei", r"Demon King|Hero's Mountain|woodcutter|Joshua fruit"), ("02Sf", r"(?i)cockpit|refreshment|container area|treatment room|cold sleep|terminal room|wave station|alien life|living module|work module|medical module|transport ship|power jack"),
             ("03Kunfu", r"Wong Town|Whirling Fang|\bdojo\b|Body-Guarding"), ("04Seibu", r"Molotov|horse dung|Success Town"), ("05Gendai", r"Piercing Strike|Rolling Kick|Panchama|Demon Fudo"),
             ("06Mirai", r"Chibikko|Kotobuki|junk|Great Inko Statue|secret savings|(?i:research center)"), ("07Bakuma", r"Karakurimaru|ninja army|Honmaru|Chief|Art of Concealment|mechanisms"),
             ("08Last", r"Demon King|(?i:dungeon)|ninja army|\brock\b")]
norm = lambda s: re.sub(r"['’]", "", s).lower().replace("\n", " ")
vis = lambda s: max(len(TAG.sub("", x)) for x in s.split("\n"))
def main():
    O, T, bad, used, gen, n = overlay(), terms(), 0, set(), {}, 0
    def err(*a):
        nonlocal bad
        bad += 1; print(*a)
    tree = ast.parse((Path(__file__).parent / "build.py").read_text(encoding="utf-8"))
    LOCK = next(eval(compile(ast.Expression(x.value), "", "eval")) for x in tree.body if isinstance(x, ast.Assign) and x.targets[0].id == "LOCK")
    for t in STORY:
        F, E = final(t), texts(EN[t]); R = rows(t); m = O.get(t, {})
        assert set(m) <= set(F), t
        for i, (k, j) in enumerate(R):
            if k not in F: continue
            x, y, jj = F[k], m.get(k, F[k]), flat(j); n += 1
            hits = []
            for tt, r, off, _ in T:
                if tt and t not in tt: continue
                g = r.search(jj)
                if g: hits.append((g.group(0), off))
            for g, off in hits:
                if any(g != h and g in h and jj.count(g) == jj.count(h) for h, _ in hits): continue  # inside a longer term
                if any(norm(p) in norm(y) for h, o in hits if h == g for p in o.split("|")): continue
                if (t, i, off) in EXCEPTIONS: used.add((t, i, off)); continue
                err("TERM", t, i, g, "official:", off, "| line:", y.replace("\n", " / "))
            for g in GENERIC:
                if GENERIC[g] != "handled in CURATED" and g in jj: gen[g] = gen.get(g, 0) + 1
            for tt, r in FORBIDDEN:
                if tt == t and re.search(r, y): err("OURS LEFT", t, i, y.replace("\n", " / "))
            if tags(x) != tags(y): err("TAGS", t, i, tags(x), tags(y))
            if re.search(r"[぀-ヿ一-鿿]", y): err("JAPANESE", t, i)
            if y != x:
                a, b, c = vis(x), vis(y), max(vis(E[k]), len(TAG.sub("", E[k])) if chr(10) not in y else 0)
                if b > 1.15 * a and b > c and (t, i) not in WIDE_OK: err("WIDTH", t, i, a, b, c, y.replace("\n", " / "))
                if any(k.endswith(e) for e in LOCK.get(t, [])): err("LOCKED ANSWER", t, i)
    for k in EXCEPTIONS:
        if k not in used: err("UNUSED EXCEPTION", k)
    if "-v" in sys.argv:
        for g, c in gen.items(): print("generic", g, c, GENERIC[g])
    print(f"{n} story rows, {sum(map(len, O.values()))} changed, {len(used)} exceptions, {len(gen)} generic terms ({sum(gen.values())} uses), {bad} unexplained")
    return bad
if __name__ == "__main__": sys.exit(bool(main()))
