"""Width and glyph check. Pixel widths use the game's own font (extracted locally). Limits come from the official English:
a line may not be wider than the widest official line in the same class (table + key family; for story: has speaker or not)."""
import re, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from miniotf import load
from lal_tl import EN, JA, ROOT, final, load_all
from lal_text import parse, texts
W = cmap = load(next((ROOT / "work/fonts").rglob("FOT-SkipPro-B.ufont")))
NAME = "Masaru T."
def plain(s):
    s = re.sub(r"<name=[^>]*>|<[a-z]+-[a-z-]*name=[^>]*>|｛[^｝]*｝", NAME, s)
    return re.sub(r"<[^>]*>", "", s)
def w(s): return sum(W.get(ord(c), .5) for c in s)
A = {t: final(t) for t in load_all()}; flagged = 0; missing = collections.Counter()
for t in EN:
    if t not in A: continue
    E = texts(EN[t]); st = parse(EN[t]).root.get("ScenarioTexts", {})
    def cls(k):
        if st:
            s = st.get(k, {}).get("SpeakerName", "None"); return "talk" if s not in ("", "None") else "card"
        return re.sub(r"[_\d]+$", "", k.split("::")[0]) + k.partition("::")[2] if t != "UI" else k.rsplit("_", 1)[0]
    lim, tot, nl = collections.defaultdict(float), collections.defaultdict(float), collections.defaultdict(int)
    for k, v in E.items():
        L = plain(v).split("\n"); c = cls(k)
        lim[c] = max(lim[c], *(w(x) for x in L)); tot[c] = max(tot[c], w(" ".join(L))); nl[c] = max(nl[c], len(L))
    for k, v in A[t].items():
        for ch in plain(v):
            if ch not in "\n\r" and ord(ch) not in cmap: missing[ch] += 1
        L = plain(v).split("\n"); c = cls(k); m = max(w(x) for x in L); own = max(w(x) for x in plain(E.get(k, "")).split("\n"))
        why = []
        if m > lim[c] * 1.001: why.append(f"line {m:.1f}>{lim[c]:.1f}")
        if w(" ".join(L)) > tot[c] * 1.001: why.append("total")
        if len(L) > nl[c]: why.append(f"{len(L)} lines>{nl[c]}")
        if t in ("UI", "UI_PC") and own and m > own * 1.25 and m > 4: why.append(f"vs own {m:.1f}>{own:.1f}")
        if why: flagged += 1; print(t, k[-24:], c[-14:], "; ".join(why), "|", v.replace("\n", "⏎")[:110], "|| off:", E.get(k, "").replace("\n", "⏎")[:60])
print("flagged", flagged, "missing glyphs", {f"{c} U+{ord(c):04X}": n for c, n in missing.items()})
