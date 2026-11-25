"""Optional variant: official English skill and item names, everything else as in the main build.
Names referenced in other text are swapped, and the rock hints fit the official skill names.
overlay() -> {table: {key: English}} to lay over final(). Run directly to list every changed row."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lal_tl import EN, JA, final, rows, texts
NAMES = ("SkillName", "ItemName")
# ordinary words, not references to the skill/item
SKIP = {("06Mirai", 215), ("07Bakuma", 366), ("TipsDesc", 11), ("TipsDesc", 12), ("TipsDesc", 14)}
DESC = {("ItemDescription", 87), ("ItemDescription", 96), ("ItemDescription", 247), ("SkillDescription", 155), ("SkillDescription", 228)}
HINT = {883: "Moving as if dancing, like a wise fox... With that technique...",
        890: "A dance, sly as a fox... With that technique...!",
        897: "Fshhh... I'll show you the fox's masterly dance, cha...!",
        888: "For this rock... Both arms at once, like tiger and dragon...",
        895: "Bring it on... Tiger and dragon, with both arms...!",
        902: "I'll bet it all on both arms... Tiger and dragon, cha...!"}
FIXED = {("00Chusei", 115): "I hope even a trifle like this will be of some use...",
         ("00Chusei", 117): "If a trifle like this will do, please take as many as you like!",
         ("UI", 124): "Use the robotic enhancement?", ("UI", 126): "No more robotic enhancements can be attached."}
EXTRA = [("Healing grass grows", "Balmgrass grows"), ("enhancement parts improve", "robotic enhancements improve"), ("Power Jack", "Powered Prybar"), ("Enhancement Parts", "Robotic Enhancements"), ("from Robotic Enhancement under", "from Robotic Enhancements under"),
         ("a Molotov cocktail", "bottled fire"), ("that Molotov cocktail", "that bottled fire"), ("One Molotov cocktail", "One bottle of fire"),
         ("Molotov cocktail", "bottled fire"), ("Piercing Strike", "Celestial Palm"), ("Joshua fruit", "Joshua tree seed"), ("Joshua Fruit", "Joshua Tree Seed"),
         ("Taeko's secret savings", "Taeko's secret stash")]
def overlay():
    F = {t: final(t) for t in JA}; E = {t: texts(EN[t]) for t in JA}; out = {}; N = {}
    for t in NAMES:
        for k, v in rows(t):
            if k in F[t] and E[t].get(k, "").strip(): N.setdefault(v, (F[t][k], E[t][k]))
    for t in NAMES:
        J = texts(JA[t])
        for k, v in F[t].items():
            o = E[t].get(k, "")
            if not o.strip():  # official blank: use the official name of the same Japanese, if any
                o = N.get(J.get(k, ""), (v, v))[1]
            if o != v: out.setdefault(t, {})[k] = o
    for t in JA:
        if t in NAMES: continue
        for i, (k, j) in enumerate(rows(t)):
            x = F[t].get(k)
            if x is None or (t, i) in SKIP or (t in ("ItemDescription", "SkillDescription") and (t, i) not in DESC and "Molotov" not in x and "Power Jack" not in x): continue
            y = FIXED.get((t, i)) or (HINT.get(i) if t == "08Last" else None)
            if y is None:
                y = x
                for ja, (ours, off) in N.items():
                    if len(ja) < 3 or ja not in j or any(ja != b and ja in b and b in j for b in N) or ours == off: continue
                    y = re.sub(r"(?<![A-Za-z])" + re.escape(ours) + r"(?![A-Za-z])", lambda m: off, y)
                    y = re.sub(r"(?<![A-Za-z])" + re.escape(ours.lower()) + r"(?![A-Za-z])", lambda m: off.lower(), y)
            if t not in ("EnemyName", "AllyName", "SpeakerName") or "Karakurimaru" in x:
                for a, b in EXTRA: y = y.replace(a, b)
            else:
                y = x
            if y != x: out.setdefault(t, {})[k] = y
    return out
if __name__ == "__main__":
    O = overlay(); n = 0
    for t, m in O.items():
        F = final(t)
        print(t, len(m))
        if t not in NAMES:
            for k, v in m.items(): print("  ", k[-14:], F[k].replace("\n", " ")[:100], "=>", v.replace("\n", " ")[:120])
