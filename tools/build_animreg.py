"""make_all_anims.war (the animation register: infoname -> file): adds the walk-mode clips of the droid fighter.
Layout of the data section: a root record listing every clip record (unnamed fields), the clip records, and last a
second record that maps each infoname to its clip record's offset (integer fields; its offset is the header word 0x40).
New clip records go between the old ones and that name record; both lists grow by one entry per clip."""
import sys, struct, os
sys.path.insert(0, os.environ.get('RES_MOD_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib')))
import res_mod as R
src, tpl, out = sys.argv[1:4]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vclips import clips
NEW = [('vehicles/cis/droidfighter/' + folder, info) for kind, idx, sinp, folder, info, mapkey in clips()]      # one per pitch level
R.set_templates(R.War(tpl))
def load(b):
    g = R.GWar(b, 'make_all_anims.war'); ok = g.keyname
    g.keyname = lambda h: '#' if h & 0xffffff == 0xffffff else ok(h)
    return g
def children(g): return [g.node(v) for h, v, p in g.fields(0)[1]]
def names(g):
    """{infoname: clip record} from the name record"""
    return {g.keyname(h): g.node(v) for h, v, p in g.fields(g.u(0x40))[1]}
raw = open(src, 'rb').read()
g = load(raw); before = children(g); nbefore = names(g)
assert all(h >> 24 == 4 for h, v, p in g.fields(g.u(0x40))[1])
# the droid's own record gives the class and the key words
cls = keys = None
for h, v, p in g.fields(0)[1]:
    n = g.node(v)
    if ('infoname', 16, 'AN_DroNewTakOff') in n[2]:
        cls, fl = g.fields(v); keys = {g.keyname(hh): hh for hh, vv, pp in fl}
assert cls and {'outputfile', 'infoname', 'metatags'} <= set(keys)
lstr = lambda txt: g.grow(2, txt.encode('latin1') + b'\0')      # a string in the file's own string section
recs = []; nameoff = []
for path, name in NEW:
    assert len(name) < 16 and name not in nbefore
    nameoff.append(g.grow(1, name.encode('latin1') + b'\0'))
    vals = [(keys['outputfile'], lstr(path)), (keys['infoname'], lstr(name)), (keys['metatags'], lstr('flyingVehicle'))]
    recs.append(struct.pack('>III', 8, cls, (len(vals) << 16) | 0xffff) + b''.join(struct.pack('>II', k, v) for k, v in vals))
if len(g.d) % 4: g.grow(2, b'\0' * (-len(g.d) % 4))          # the fix table that follows stays on a 4-byte boundary
d0, dsz = g.sec(0); X = g.u(0x40); k = len(recs); D = 8 * k; RB = sum(map(len, recs))
n0 = g.u(d0 + 8) >> 16; n1 = g.u(d0 + X + 8) >> 16
assert X + 12 + 8 * n1 == dsz                              # the name record ends the data section
# every record / array offset in the data section (all point behind the root's list)
ptrs = []
def walk(roff):
    c, fl = g.fields(roff)
    for h, v, p in fl:
        t = (h >> 24) & ~3
        if t == 0x20: ptrs.append(p); walk(v)
        elif t == 0x40:
            ptrs.append(p); a = d0 + v; w = g.u(a + 4)
            if w >> 24 == 8:
                for i in range(w & 0xffff): ptrs.append(a + 8 + 4 * i); walk(g.u(a + 8 + 4 * i))
walk(0)
ptrs += [p for h, v, p in g.fields(X)[1]]
end0 = 12 + 8 * n0
assert all(end0 <= g.u(p) < X for p in ptrs) and len(set(ptrs)) == len(ptrs)
for p in ptrs: g.w(p, g.u(p) + D)
offs = []; o = X + D
for r in recs: offs.append(o); o += len(r)
def insert(pos, data):
    g.d[pos:pos] = data
    g.fix = [p + len(data) if p >= pos else p for p in g.fix]
    for p in g.fix:
        if g.u(p) >= pos: g.w(p, g.u(p) + len(data))
    g.w(0x14, g.sec(0)[1] + len(data))
insert(d0 + dsz, b''.join(struct.pack('>II', 0x04000000 | no, of) for no, of in zip(nameoff, offs)))   # name record, at its end
insert(d0 + X, b''.join(recs))
insert(d0 + end0, b''.join(struct.pack('>II', 0x23ffffff, of) for of in offs))
g.w(d0 + 8, ((n0 + k) << 16) | 0xffff)
X2 = X + D + RB; g.w(0x40, X2); g.w(d0 + X2 + 8, ((n1 + k) << 16) | 0xffff)
g.w(0, len(g.d))
b = g.bytes()
g2 = load(b); after = children(g2); nafter = names(g2)
assert after[:len(before)] == before and len(after) == len(before) + k
assert all(nafter[n] == nbefore[n] for n in nbefore) and len(nafter) == len(nbefore) + k
d2, s2 = g2.sec(0); assert g2.u(0x40) + 12 + 8 * (n1 + k) == s2
for (path, name), a in zip(NEW, after[len(before):]):
    assert nafter[name] == a and ('outputfile', 18, path) in a[2]
print('new: %d clips, last' % k, after[-1])
os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'wb').write(b); print('written', out, len(raw), '->', len(b))
