"""Zip each built pak and README with forward-slash paths, then verify the zips."""
import zipfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent
def make(name, pak, readme):
    z = R / "dist" / name
    F = {"LIVEALIVE/Content/Paks/~mods/zz_LALRetrans_P.pak": R / pak, "README.txt": R / readme}
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as o:
        for n, p in F.items(): o.write(p, n)
    with zipfile.ZipFile(z) as o:
        assert o.testzip() is None and chr(92) not in "".join(o.namelist()) and all(o.read(n) == p.read_bytes() for n, p in F.items())
        print(z.name, z.stat().st_size, o.namelist())
make("LAL_Faithful_Retranslation_1.0.zip", "build/zz_LALRetrans_P.pak", "dist/Nexus/README.txt")
make("LAL_Faithful_Retranslation_1.0_OfficialTerms.zip", "build/official_terms/zz_LALRetrans_P.pak", "dist/Nexus/README_OfficialTerms.txt")
