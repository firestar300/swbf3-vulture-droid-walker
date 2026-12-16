"""Reader for the droid fighter's model (ob.war = description, rdata.war = vertex data and GX display lists).
ob.war: 27 bones at 0x10ec (0x44 bytes: hash, flags, 14 floats, name ptr), a second 0x74-byte record per bone at 0x1818
whose word 28 points to the bone's mesh group record; group record (0x24 bytes): flags, 3, runtime ptr, size of the
position array, 0, 0, number of chunks, pointer to the chunk records; chunk record (0x34 bytes): 0, vertex count of the
display list, lod, material << 16 | 0xffff, display list offset in the group's buffer, display list size, bbox (6 floats), float.
rdata.war: one buffer per group in bone order: positions (s16 x 3, 1/1024 m), uvs (s16 x 2), display lists (32-byte aligned)."""
import struct
class Ob:
    def __init__(s, ob, rd):
        s.d = bytearray(open(ob, 'rb').read()); s.r = bytearray(open(rd, 'rb').read())
        d = s.d; u = s.u
        s.bones = []
        names = bytes(d[0x2454:0x2630]).split(b'\0')
        off = 0
        for i in range(27):
            o = 0x10ec + 0x44 * i; o2 = 0x1818 + 0x74 * i
            g = u(o2 + 28 * 4)
            b = dict(i=i, name=names[i].decode(), hash=u(o), o=o, o2=o2, group=g, chunks=[], buf=None)
            if g:
                flags, three, ptr, psize, z0, z1, n, cp = struct.unpack('>8I', d[g:g + 32])
                b.update(flags=flags, psize=psize, buf=off)
                end = 0
                for k in range(n):
                    c = cp + 0x34 * k
                    w0, cnt, lod, mat, A, Bz = struct.unpack('>6I', d[c:c + 24]); bb = struct.unpack('>7f', d[c + 24:c + 52])
                    b['chunks'].append(dict(o=c, cnt=cnt, lod=lod, mat=mat >> 16, A=A, B=Bz, bbox=bb)); end = max(end, A + Bz)
                b['size'] = end; off += end
            s.bones.append(b)
        s.total = off
    def u(s, o): return struct.unpack('>I', s.d[o:o + 4])[0]
    def positions(s, b): return [struct.unpack('>3h', s.r[b['buf'] + 6 * i:b['buf'] + 6 * i + 6]) for i in range(b['psize'] // 6)]
    def uvs(s, b):
        a = b['buf'] + b['psize']; e = b['buf'] + min(c['A'] for c in b['chunks'])
        return [struct.unpack('>2h', s.r[a + 4 * i:a + 4 * i + 4]) for i in range((e - a) // 4)]
    def prims(s, b, c):
        dl = s.r[b['buf'] + c['A']:b['buf'] + c['A'] + c['B']]; i = 0; out = []
        while i < len(dl):
            op = dl[i]
            if op == 0: i += 1; continue
            cnt = struct.unpack('>H', dl[i + 1:i + 3])[0]
            out.append((op, [struct.unpack('>HBBH', dl[i + 3 + 6 * k:i + 9 + 6 * k]) for k in range(cnt)])); i += 3 + 6 * cnt
        return out
if __name__ == '__main__':
    import sys
    m = Ob(sys.argv[1] + 'ob.war', sys.argv[1] + 'rdata.war')
    print('buffers end at', hex(m.total), 'rdata', hex(len(m.r)))
    for b in m.bones:
        if not b['group']: continue
        pos = m.positions(b); uv = m.uvs(b)
        print(b['i'], b['name'], 'group %x flags %x buf %x size %x; %d positions, %d uvs' % (b['group'], b['flags'], b['buf'], b['size'], len(pos), len(uv)))
        for c in b['chunks']:
            pr = m.prims(b, c); nv = sum(len(v) for op, v in pr)
            print('   chunk lod %d mat %d cnt %x: %d prims %s, %d verts, %d tris, max pos %d uv %d, bytes2-3: %s' % (c['lod'], c['mat'], c['cnt'], len(pr), sorted({hex(op) for op, v in pr}), nv,
                  sum(len(v) - 2 for op, v in pr), max(p for op, v in pr for p, a, b_, t in v), max(t for op, v in pr for p, a, b_, t in v), sorted({a for op, v in pr for p, a, b_, t in v})[:12]))
