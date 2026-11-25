"""Translation worktool. Units are (table, key); translations live in loc/translations_<part>.json as {table: {key: English}}.
  lal_tl.py view <table> [first count] [--en]   rows: index, key tail, speaker, Japanese (line break shown as ⏎)
  lal_tl.py add <part> <table> <tsv>            tsv lines: index<TAB>English (⏎ for a line break)
  lal_tl.py check                               coverage and markup check over all parts
Table = file stem without language, e.g. 05Gendai, SkillName, UI, UI_PC. Credits are out of scope.
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lal_text import lang_files, parse, texts
ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "work/extract/LIVEALIVE/Content/RIC/Data"
LOC = ROOT / "loc"
def stem(p):
    return re.sub(r"^DA_(ScenarioText|LTD|LND)_", "", re.sub(r"_(ja-JP|en-US)(?=(_PC)?$)", "", p.stem, flags=re.I))
def tables(lang):
    out = {}
    for p in lang_files(D, lang):
        if "Credit" in p.name or "Development" in str(p): continue
        assert stem(p) not in out, p
        out[stem(p)] = p
    return out
JA, EN = tables("ja-JP"), tables("en-US")
ITEM_EN = texts(EN["ItemName"])
def speakers():
    t = texts(JA["SpeakerName"]); e = texts(EN["SpeakerName"]); return t, e
def load_all():
    out = {}
    for f in sorted(LOC.glob("translations_*.json")):
        for t, m in json.loads(f.read_text(encoding="utf-8")).items(): out.setdefault(t, {}).update(m)
    return out
def rows(table): return [(k, v) for k, v in texts(JA[table]).items() if v.strip()]
def view(table, first=0, n=100000, en=False):
    sp, _ = speakers(); root = parse(JA[table]).root.get("ScenarioTexts", {}); E = texts(EN[table]) if en else {}
    for i, (k, v) in enumerate(rows(table)):
        if first <= i < first + n:
            s = root.get(k, {}).get("SpeakerName", "") if root else ""
            s = sp.get(s, "") if s not in ("", "None") else ""
            print(f"{i}\t{k.split('MSG_')[-1][-22:]}\t{s}\t{v.replace(chr(13),'').replace(chr(10),'⏎').replace(chr(92)+'n','⏎')}" + (f"\t|| {E.get(k,'').replace(chr(10),'⏎')}" if en else ""))
def add(part, table, tsv):
    f = LOC / f"translations_{part}.json"
    data = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    R = rows(table); m = data.setdefault(table, {}); n = 0
    for line in Path(tsv).read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        i, t = line.split("\t", 1); k = R[int(i)][0]; t = t.replace("⏎", "\n"); n += 1
        if table == "ItemName":
            d, sg, pl, art = [x.strip() for x in t.split("|")]
            for form, v in (("Default", d), ("Titlecase", d), ("Singular", sg), ("Plural", pl), ("Art_s", art)):
                kk = k[:-len("Default")] + form
                if kk in ITEM_EN: m[kk] = v
        else: m[k] = t
    f.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); print("added", n)
def final(table):
    """Translations as built: developer-unused rows follow the official file (blank stays blank, no //unused label)."""
    J, E, out = texts(JA[table]), texts(EN[table]), {}
    for k, v in load_all().get(table, {}).items():
        if k not in E: continue  # no slot in the English asset
        if J.get(k, "").startswith("//unused"):
            if not E.get(k, "").strip(): continue
            if not E[k].startswith("//unused"): v = re.sub(r"^//unused\s*", "", v) or E[k]
        if not E[k].startswith(chr(10)): v = v.lstrip(chr(10))  # Japanese vertical padding the English file does not use
        out[k] = v
    return out
TAG = re.compile(r"<[^>]*>|\{[^}]*\}")
SOFT = re.compile(r"</?i>|<nbsp>|<cap>")
def norm(s): return re.sub(r"｛(\w+)｝", lambda m: f"<name={m[1]}>", s)
def tags(s): return sorted(x.lower() for x in TAG.findall(SOFT.sub("", norm(s))))
def check():
    bad = done = total = 0
    for t, m in load_all().items():
        J, E = texts(JA[t]), texts(EN[t])
        for k, v in m.items():
            a, b = tags(J.get(k, E.get(k, ""))), tags(v)
            if a != b and b != tags(E.get(k, "")): bad += 1; print("TAGS", t, k, a, b)
            if re.search(r"[぀-ヿ一-鿿]", v): bad += 1; print("JAPANESE", t, k)
            if not v.strip(): bad += 1; print("EMPTY", t, k)
    A = load_all()
    for t in JA:
        n = len(rows(t)); g = sum(k in A.get(t, {}) for k, _ in rows(t)); total += n; done += g
        if g and g < n: print("partial", t, g, n)
    print(f"{done}/{total} rows, {bad} problem(s)")
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--en"]
    if a[0] == "view": view(a[1], *(int(x) for x in a[2:]), en="--en" in sys.argv)
    elif a[0] == "add": add(*a[1:])
    else: check()
