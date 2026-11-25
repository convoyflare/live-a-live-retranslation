"""Read/write LIVE A LIVE text data assets (UE 4.27 cooked, tagged properties).
A text asset is one object holding MapProperty fields Name -> (Str | struct with StrProperty fields).
texts(uasset) -> {key: text};  save(uasset, {key: new text}, out_uasset).

Usage: python lal_text.py roundtrip <dir>    rewrite every asset with its own text, must be byte-identical
       python lal_text.py stats <dir>        counts only, no text printed
"""
import re
import struct
import sys
from pathlib import Path


def read_names(d):
    ncv = struct.unpack_from("<I", d, 20)[0]
    p = 24 + ncv * 20 + 4
    n = struct.unpack_from("<i", d, p)[0]
    p += 4 + n + 4
    count, off = struct.unpack_from("<ii", d, p)
    names = []
    for _ in range(count):
        n = struct.unpack_from("<i", d, off)[0]
        off += 4
        size = n if n > 0 else -2 * n
        names.append(d[off:off + size].decode("utf-8" if n > 0 else "utf-16-le").rstrip("\0"))
        off += size + 4
    return names


def encode_fstring(s):
    if not s:
        return struct.pack("<i", 0)
    if all(ord(c) < 128 for c in s):
        return struct.pack("<i", len(s) + 1) + s.encode("ascii") + b"\0"
    b = s.encode("utf-16-le") + b"\0\0"
    return struct.pack("<i", -(len(b) // 2)) + b


class Reader:
    def __init__(self, data, names):
        self.d, self.p, self.names = data, 0, names
        self.strs = []   # (map name, key, field, start, end, [enclosing size offsets], text)
        self.ctx = []    # enclosing tag size offsets

    def i32(self):
        v = struct.unpack_from("<i", self.d, self.p)[0]
        self.p += 4
        return v

    def name(self):
        i, num = struct.unpack_from("<ii", self.d, self.p)
        self.p += 8
        return self.names[i] + (f"_{num - 1}" if num else "")

    def fstring(self):
        n = self.i32()
        if n >= 0:
            s = self.d[self.p:self.p + n].decode("ascii")
            self.p += n
        else:
            s = self.d[self.p:self.p - 2 * n].decode("utf-16-le")
            self.p += -2 * n
        return s[:-1] if s else s

    def props(self, mapname="", key=""):
        out = {}
        while True:
            name = self.name()
            if name == "None":
                return out
            typ = self.name()
            size_at = self.p
            size = self.i32()
            self.i32()
            kt = vt = None
            if typ == "StructProperty":
                self.name()
                self.p += 16
            elif typ in ("ByteProperty", "EnumProperty", "ArrayProperty", "SetProperty"):
                self.name()
            elif typ == "BoolProperty":
                out[name] = self.d[self.p]
                self.p += 1
            elif typ == "MapProperty":
                kt, vt = self.name(), self.name()
            self.p += 17 if self.d[self.p] else 1
            start = self.p
            if typ == "StrProperty":
                out[name] = self.fstring()
                self.strs.append((mapname, key, name, start, self.p, self.ctx + [size_at], out[name]))
            elif typ == "NameProperty":
                out[name] = self.name()
            elif typ == "MapProperty" and kt in ("NameProperty", "EnumProperty") and vt in ("StructProperty", "StrProperty"):
                self.ctx.append(size_at)
                if self.i32():
                    raise ValueError("map with keys to remove")
                m = {}
                for _ in range(self.i32()):
                    k = self.name()
                    if vt == "StructProperty":
                        m[k] = self.props(name, k)
                    else:
                        s = self.p
                        m[k] = self.fstring()
                        self.strs.append((name, f"{key}::{k}" if key else k, "", s, self.p, list(self.ctx), m[k]))
                self.ctx.pop()
                out[name] = m
                if self.p != start + size:
                    raise ValueError(f"map {name} size mismatch")
            self.p = start + size


def parse(uasset):
    uasset = Path(uasset)
    r = Reader(uasset.with_suffix(".uexp").read_bytes(), read_names(uasset.read_bytes()))
    r.root = r.props()
    return r


def full_key(key, field):
    return key if field in ("", "TextString") else f"{key}::{field}"


def texts(uasset):
    """{key: text} of every string in the asset's maps."""
    out = {}
    for _, key, field, _, _, _, s in parse(uasset).strs:
        k = full_key(key, field)
        if k in out:
            raise ValueError(f"duplicate key {k} in {uasset}")
        out[k] = s
    return out


def save(uasset, changes, out_uasset):
    uasset, out_uasset = Path(uasset), Path(out_uasset)
    head = bytearray(uasset.read_bytes())
    r = parse(uasset)
    body, out = r.d, bytearray(r.d)
    sizes, found, pieces = {}, set(), []
    for _, key, field, start, end, ctx, _ in r.strs:
        k = full_key(key, field)
        if k not in changes:
            continue
        found.add(k)
        v = encode_fstring(changes[k])
        pieces.append((start, end, v))
        for at in ctx:
            sizes[at] = sizes.get(at, 0) + len(v) - (end - start)
    if found != set(changes):
        raise KeyError(f"keys not in {uasset.name}: {sorted(set(changes) - found)[:5]}")
    for at, delta in sizes.items():  # sizes first: offsets are still the original ones
        struct.pack_into("<i", out, at, struct.unpack_from("<i", out, at)[0] + delta)
    for start, end, v in sorted(pieces, reverse=True):
        out[start:end] = v
    for old, new in ((struct.pack("<qq", len(body) - 4, len(head)), len(out) - 4),
                     (struct.pack("<q", len(head) + len(body) - 4), len(head) + len(out) - 4)):
        at = head.find(old)  # export SerialSize+SerialOffset, then BulkDataStartOffset
        if at < 0 or head.find(old, at + 1) >= 0:
            raise ValueError("header size field not found uniquely")
        struct.pack_into("<q", head, at, new)
    out_uasset.parent.mkdir(parents=True, exist_ok=True)
    out_uasset.write_bytes(head)
    out_uasset.with_suffix(".uexp").write_bytes(out)


def lang_files(d, lang):
    rx = re.compile(rf"_{lang}(_PC)?\.uasset$", re.I)
    return sorted(p for p in Path(d).rglob("*.uasset") if rx.search(p.name))


def main():
    cmd, d = sys.argv[1:3]
    if cmd == "roundtrip":
        import tempfile
        ok = bad = 0
        with tempfile.TemporaryDirectory() as t:
            for p in lang_files(d, "en-US"):
                try:
                    o = Path(t) / p.name
                    save(p, texts(p), o)
                    same = all(o.with_suffix(x).read_bytes() == p.with_suffix(x).read_bytes() for x in (".uasset", ".uexp"))
                    ok += same
                    bad += not same
                    if not same:
                        print("DIFF", p.name)
                except Exception as e:
                    bad += 1
                    print("ERR", p.name, repr(e)[:150])
        print(f"{ok} identical, {bad} bad")
    elif cmd == "stats":
        def clean(s):
            return len(re.sub(r"<[^>]*>|\s", "", s))
        tot = [0] * 4
        for j in lang_files(d, "ja-JP"):
            want = re.sub("ja-jp", "en-us", j.name.lower())
            e = [p for p in lang_files(j.parent, "en-US") if p.name.lower() == want]
            J, E = texts(j), texts(e[0]) if e else {}
            vals = [s for s in J.values() if s.strip()]
            v = (len(vals), len(set(vals)), sum(map(clean, vals)), sum(len(s.split()) for s in E.values()))
            tot = [a + b for a, b in zip(tot, v)]
            print(f"{j.stem:42s} rows {v[0]:5d} uniq {v[1]:5d} jpchars {v[2]:6d} enwords {v[3]:6d} "
                  f"jp-only {len(J.keys() - E.keys())} en-only {len(E.keys() - J.keys())}")
        print("TOTAL rows %d uniq(per table) %d jpchars %d enwords %d" % tuple(tot))


if __name__ == "__main__":
    main()
