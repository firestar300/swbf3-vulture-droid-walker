"""LOD models of the droid fighter: give the four blade bones the main model's bind pose.
In the game's files the LOD skeletons bind the blades with no splay while the main model binds them 6 degrees open,
so far away droids (the AI's) kept their blades open in flight. Only the 14 bind floats of 4 bones change."""
import struct, sys, os
B = sys.argv[1]; OUT = sys.argv[2]
BLADES = {0x5cedff02: 'L_LOW', 0x27518e3c: 'L_UP', 0x17117f9f: 'R_LOW', 0xe0731e91: 'R_UP'}
def find(d, h):
    hits = []
    o = d.find(struct.pack('>I', h))
    while o >= 0:
        f = struct.unpack('>14f', d[o + 8:o + 64])
        if o % 4 == 0 and all(abs(x) < 50 for x in f) and abs(sum(x * x for x in f[:4]) - 1) < 0.01: hits.append(o)
        o = d.find(struct.pack('>I', h), o + 1)
    assert len(hits) == 1, (hex(h), hits); return hits[0]
main = open(B + 'cis_droidfighter/ob.war', 'rb').read()
for n in ('cis_droidfighter_lod1', 'cis_droidfighter_lod2'):
    d = bytearray(open(B + n + '/ob.war', 'rb').read())
    for h, nm in BLADES.items():
        om = find(main, h); ol = find(d, h)
        print(n, nm, 'was', [round(x, 3) for x in struct.unpack('>14f', d[ol + 8:ol + 64])])
        d[ol + 8:ol + 64] = main[om + 8:om + 64]
        print(' ' * len(n), nm, 'now', [round(x, 3) for x in struct.unpack('>14f', d[ol + 8:ol + 64])])
    p = os.path.join(OUT, n, 'ob.war'); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(d)
