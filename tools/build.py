"""Build dist/zz_LALRetrans_P.pak from all translations and verify it by re-reading every string."""
import re, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lal_tl import EN, JA, ROOT, final, load_all
from lal_text import save, texts
from lal_pak import Pak
EXT = ROOT / "work/extract"; root = ROOT / "build/stage"; shutil.rmtree(root, ignore_errors=True)
A = {t: final(t) for t in load_all()}
for t, m in A.items(): save(EN[t], m, root / EN[t].relative_to(EXT))
out = ROOT / "build/zz_LALRetrans_P.pak"
subprocess.run([sys.executable, str(ROOT / "tools/lal_pakwrite.py"), str(out), str(root)], check=True)
tmp = ROOT / "build/verify"; shutil.rmtree(tmp, ignore_errors=True); pak = Pak(str(out)); wrong = jp = n = 0
for f in pak.files:
    (tmp / f).parent.mkdir(parents=True, exist_ok=True); (tmp / f).write_bytes(pak.read(f))
for t, m in A.items():
    a, b = texts(EN[t]), texts(tmp / EN[t].relative_to(EXT)); wrong += a.keys() != b.keys()
    for k, v in a.items():
        n += 1; wrong += b[k] != m.get(k, v); jp += bool(re.search(r"[぀-ヿ一-鿿]", b[k]))
print(f"{len(A)} tables, {n} strings checked, {wrong} wrong, {jp} with Japanese")
