"""Minimal OpenType reader: character -> advance width (em)."""
import struct
def load(path):
    d = open(path, "rb").read(); n = struct.unpack_from(">H", d, 4)[0]
    T = {d[12+16*i:16+16*i]: struct.unpack_from(">II", d, 20+16*i) for i in range(n)}
    upm = struct.unpack_from(">H", d, T[b"head"][0] + 18)[0]
    nh = struct.unpack_from(">H", d, T[b"hhea"][0] + 34)[0]; hm = T[b"hmtx"][0]
    adv = lambda g: struct.unpack_from(">H", d, hm + 4 * min(g, nh - 1))[0] / upm
    c = T[b"cmap"][0]; out = {}
    subs = {struct.unpack_from(">HHI", d, c + 4 + 8*i)[2] for i in range(struct.unpack_from(">H", d, c + 2)[0])}
    for o in sorted(subs):
        s = c + o; fmt = struct.unpack_from(">H", d, s)[0]
        if fmt == 12:
            for i in range(struct.unpack_from(">I", d, s + 12)[0]):
                a, b, g = struct.unpack_from(">III", d, s + 16 + 12*i)
                for ch in range(a, b + 1): out[ch] = g + ch - a
        elif fmt == 4:
            x2 = struct.unpack_from(">H", d, s + 6)[0]
            for i in range(x2 // 2):
                e = struct.unpack_from(">H", d, s + 14 + 2*i)[0]; st = struct.unpack_from(">H", d, s + 16 + x2 + 2*i)[0]
                dl = struct.unpack_from(">H", d, s + 16 + 2*x2 + 2*i)[0]; ra = s + 16 + 3*x2 + 2*i; ro = struct.unpack_from(">H", d, ra)[0]
                for ch in range(st, e + 1):
                    if ch == 0xFFFF: continue
                    g = (ch + dl) & 0xFFFF if ro == 0 else struct.unpack_from(">H", d, ra + ro + 2*(ch - st))[0]
                    if ro and g: g = (g + dl) & 0xFFFF
                    if g: out[ch] = g
    return {ch: adv(g) for ch, g in out.items()}
