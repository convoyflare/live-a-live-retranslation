"""Consistency: (1) name-table terms used in running Japanese text must appear in our English; (2) identical Japanese with different English."""
import re, sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lal_tl import *
N = {}
F = {t: final(t) for t in JA}
for t in ("ItemName", "SkillName", "EnemyName", "MapName", "AllyName", "SpeakerName"):
    for k, v in rows(t):
        v = v.strip()
        if len(v) >= 3 and re.search(r"[゠-ヿ一-鿿]", v) and k in F[t] and "｛" not in v and "//" not in v:
            N.setdefault(v, set()).add(F[t][k])
n = 0
for t in JA:
    if t in ("ItemName", "SkillName", "EnemyName", "AllyName", "SpeakerName"): continue
    for k, v in rows(t):
        e = F[t].get(k, "").replace("\n", " ").lower()
        if not e: continue
        for j, ens in N.items():
            if j in v and not any(j != j2 and j in j2 and j2 in v for j2 in N) and not any(x.lower() in e for x in ens):
                n += 1; print("TERM", t, k[-20:], j, "/".join(ens), "|", F[t][k].replace("\n", " ")[:90])
print("term flags", n)
D2 = collections.defaultdict(lambda: collections.defaultdict(list))
for t in JA:
    for k, v in rows(t):
        if k in F[t] and len(v) >= 5: D2[v][F[t][k]].append(t)
m = 0
for v, d in D2.items():
    if len(d) > 1: m += 1; print("MULTI", v[:40].replace("\n", " "), "=>", " ## ".join(f"{e[:50]!r}x{len(x)}" for e, x in d.items()))
print("multi", m)
