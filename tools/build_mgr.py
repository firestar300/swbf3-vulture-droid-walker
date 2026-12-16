"""test 74: our own gun info (vultureWalkGun: Vulture bolts, no deliberate AI miss, no lulls) in guninfomgr.war and our own
fast gun movement (vulture_walk_mv) in remote_descriptions.war. Everything else in both files stays as it is (records added)."""
import sys, os, struct
sys.path.insert(0, os.environ.get('RES_MOD_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib')))
import res_mod as R
B = sys.argv[1]; out = sys.argv[2]
R.set_templates(R.War(B + '/templates.war'))
N = R.Node
def F(k, v): return N('F', key=k, val=v)
def dump(g):
    def walk(n): return (n[1], [(k, t & ~2, walk(v) if isinstance(v, tuple) and v[0] == 'rec' else v) for k, t, v in n[2]])
    return walk(g.root())
def find(g, path):
    roff = 0
    for name in path:
        for h, v, p in g.fields(roff)[1]:
            if g.keyname(h) == name: roff = v; break
        else: raise KeyError(name)
    return roff
def clsof(g, path):
    roff = find(g, path); c = g.fields(roff)[0]
    nm = [n for n, i in R.GLOB.tp.items() if i + 1 == c]
    return nm[0] if nm else None
def build(name, path, newrec):
    src = open(B + '/mgrsetup/' + name, 'rb').read()
    g = R.GWar(src, name); roff = find(g, path)
    m = R.Merger(g)
    m.diff = lambda r, items, p, edits: edits.append(('add', roff, [newrec], '/'.join(path), set()))
    m.run([])
    b = g.bytes()
    a0 = dump(R.GWar(src, name)); a1 = dump(R.GWar(b, name))
    def strip(n):
        return (n[0], [(k, t, strip(v) if isinstance(v, tuple) and len(v) == 2 and isinstance(v[1], list) else v) for k, t, v in n[1] if k != newrec.name])
    assert strip(a1) == strip(a0) and a1 != a0, 'other records changed'
    os.makedirs(out + '/mgrsetup', exist_ok=True); open(out + '/mgrsetup/' + name, 'wb').write(b)
    print('written', name, len(src), '->', len(b))
    return a0, a1
gi = R.GWar(open(B + '/mgrsetup/guninfomgr.war', 'rb').read())
P = ('gunInfoManager', 'gunInfos')
# test 75: the class of the Vulture's own gun (gunInfo_scoutfighter: 0.2 s, 800 m/s bolts); test 74 (gunInfo_turret) gave no fire at all
gc, fc, ac = 'gunInfo_scoutfighter', 'gunInfo_scoutfighter.fireInfo', 'gunInfo_scoutfighter.aiFireInfo'
print('classes', gc, fc, ac)
rec = N('B', name='vultureWalkGun', typ=gc, items=[
    N('B', name='fireInfo', typ=fc, items=[F('colour', 'orange'), F('muzzleFlash', 'fly_orange'), F('bulletStartInaccuracy', '0.0'), F('bulletEndInaccuracy', '0.0'), F('bulletType', 'k_bultypeLaser')]),
    N('B', name='aiFireInfo', typ=ac, items=[F('inaccuracy', '0.0'), F('inaccuracy-unawareAlwaysMissTime', '0.0'),
        F('maxBurstFireTime', '1000.0'), F('minBurstFireTime', '1000.0'), F('maxLullFireTime', '0.0'), F('minLullFireTime', '0.0')])])
a0, a1 = build('guninfomgr.war', P, rec)
gi1 = [v for k, t, v in a1[1] if k == 'gunInfoManager'][0][1]; inf = [v for k, t, v in gi1 if k == 'gunInfos'][0][1]
print(inf[-1])
rd = R.GWar(open(B + '/mgrsetup/remote_descriptions.war', 'rb').read())
P2 = ('RemoteDescriptions', 'movement_remote')
mc = clsof(rd, P2 + ('bf_mhvAutoTurret',))
rec2 = N('B', name='vulture_walk_mv', typ=mc, items=[F('turnSpeed', '40.0'), F('turnSpeedUpDown', '40.0'), F('targetLockSpeed', '40.0'),
    F('minXAxisAngle', '-90.0'), F('maxXAxisAngle', '90.0'), F('minYAxisAngle', '-360.0'), F('maxYAxisAngle', '360.0')])
a0, a1 = build('remote_descriptions.war', P2, rec2)
rdm = [v for k, t, v in a1[1] if k == 'RemoteDescriptions'][0][1]; mv = [v for k, t, v in rdm if k == 'movement_remote'][0][1]; print(mv[-1])
