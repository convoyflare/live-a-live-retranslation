"""Build dist/zz_LALRetrans_P.pak from all translations and verify it by re-reading every string."""
import re, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lal_tl import EN, JA, ROOT, final, load_all
from lal_text import save, texts
from lal_pak import Pak
EXT = ROOT / "work/extract"; root = ROOT / f"build/stage{'_v' if '--story-only' in sys.argv else ''}"; shutil.rmtree(root, ignore_errors=True)
A = {t: final(t) for t in load_all()}
VARIANT = "--story-only" in sys.argv
if VARIANT:
    from variant_story_only import overlay
    O = overlay(); STORY = [t for t in JA if re.match(r"0\d", t) or t == "Scenario_PC"]
    A = {t: {**A[t], **O.get(t, {})} for t in STORY}
TAG_OUT = "_StoryOnly" if VARIANT else ""
# Puzzle answers the player types or picks must equal the official English (punctuation aside); abort otherwise.
LOCK = {"02Sf": ["_0080_220_0002", "_0650_090_0017", "_0540_000_0007", "_0190_040_0011", "_0340_050_0001"],
        "07Bakuma": [f"_0060_{s}" for s in ("100_0003", "100_0004", "130_0003", "130_0004", "170_0005", "170_0006")] +
                    [f"_0070_{s}" for s in ("490_0003", "490_0004", "580_0003", "580_0004", "850_0003", "850_0004")],
        "06Mirai": ["_0450_000_0004"]}
CLUE = {"02Sf": {"Warp Speed": 2, "Roundy": 2}}
for t, ends in LOCK.items():
    E = texts(EN[t]); hit = [k for k in E if any(k.endswith(e) for e in ends)]
    assert len(hit) == len(ends), (t, hit)
    for k in hit:
        x, y = (re.sub(r"[^A-Za-z0-9 ]", "", v) for v in (E[k], A[t][k]))
        assert x == y, f"LOCKED ANSWER CHANGED {k}: {E[k]!r} vs {A[t][k]!r}"
for t, c in CLUE.items():
    for w, n in c.items(): assert sum(w in v for v in A[t].values()) > n, f"clue for {w} missing"
print("puzzle locks ok")
for t, m in A.items(): save(EN[t], m, root / EN[t].relative_to(EXT))
out = ROOT / ("build/story_only/zz_LALRetrans_P.pak" if VARIANT else "build/zz_LALRetrans_P.pak"); out.parent.mkdir(exist_ok=True)
subprocess.run([sys.executable, str(ROOT / "tools/lal_pakwrite.py"), str(out), str(root)], check=True)
tmp = ROOT / f"build/verify{TAG_OUT}"; shutil.rmtree(tmp, ignore_errors=True); pak = Pak(str(out)); wrong = jp = n = 0
for f in pak.files:
    (tmp / f).parent.mkdir(parents=True, exist_ok=True); (tmp / f).write_bytes(pak.read(f))
for t, m in A.items():
    a, b = texts(EN[t]), texts(tmp / EN[t].relative_to(EXT)); wrong += a.keys() != b.keys()
    for k, v in a.items():
        n += 1; wrong += b[k] != m.get(k, v); jp += bool(re.search(r"[぀-ヿ一-鿿]", b[k]))
print(f"{len(A)} tables, {n} strings checked, {wrong} wrong, {jp} with Japanese")
