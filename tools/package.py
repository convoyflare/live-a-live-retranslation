"""Zip the built pak and README with forward-slash paths, then verify the zip."""
import sys, zipfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent; z = R / "dist/LAL_Faithful_Retranslation_1.0.zip"
F = {"LIVEALIVE/Content/Paks/~mods/zz_LALRetrans_P.pak": R / "build/zz_LALRetrans_P.pak", "README.txt": R / "dist/Nexus/README.txt"}
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as o:
    for n, p in F.items(): o.write(p, n)
with zipfile.ZipFile(z) as o:
    assert o.testzip() is None and "\\" not in "".join(o.namelist()) and all(o.read(n) == p.read_bytes() for n, p in F.items())
    print(z, z.stat().st_size, o.namelist())
