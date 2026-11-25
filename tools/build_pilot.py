"""Pilot: two marked UI strings plus a [PILOT] prefix on every present-day chapter line. Verifies by re-reading the pak."""
import shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lal_text import save, texts
from lal_pak import Pak
D = Path("work/extract/LIVEALIVE/Content/RIC/Data")
root = Path("build/pilot"); shutil.rmtree(root, ignore_errors=True)
ui, sc = D / "Text/UI/DA_LTD_UI_EN-US.uasset", D / "Scenario/05Gendai/DA_ScenarioText_05Gendai_en-US.uasset"
changes = {ui: {"MSG_SYSTEM_UI_Title_01": "NEW GAME [PILOT]",
                "MSG_SYSTEM_UI_ScenarioSelect_44": "Choose a protagonist. [PILOT]"},
           sc: {k: "[PILOT] " + v for k, v in texts(sc).items() if v.strip()}}
for p, ch in changes.items():
    save(p, ch, root / p.relative_to("work/extract"))
out = "build/zz_LALRetrans_P.pak"
subprocess.run([sys.executable, "tools/lal_pakwrite.py", out, str(root)], check=True)
pak, bad, tmp = Pak(out), 0, Path("build/verify"); shutil.rmtree(tmp, ignore_errors=True)
for n in pak.files:
    (tmp / n).parent.mkdir(parents=True, exist_ok=True); (tmp / n).write_bytes(pak.read(n))
for p, ch in changes.items():
    a, b = texts(p), texts(tmp / p.relative_to("work/extract"))
    bad += sum(b.get(k) != ch.get(k, v) for k, v in a.items()) + (a.keys() != b.keys())
    print(p.name, "changed", len(ch), "of", len(a))
print("wrong:", bad)
