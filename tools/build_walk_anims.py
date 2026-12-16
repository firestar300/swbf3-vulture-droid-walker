"""Walk-mode clips of the droid fighter (new files, registered by build_animreg.py, keys added to am_droidfighter):
  droidfighter_walk  (AN_VulWalk,  key vwalk):  trot, 0.42 s a cycle (0.6 s until test 32, 0.5 s in tests 33; shortened with each walk speed increase). The two blades of a side are the front and back leg and
      swing about the wing's span axis (the same axis as the splay); diagonal legs move together; the body rises twice a cycle.
  droidfighter_turn  (AN_VulTurn,  key vturn):  short quick steps for turning on the spot, 0.45 s a cycle.
  droidfighter_side  (AN_VulSide,  key vside):  side steps: the legs tilt sideways (about the droid's long axis), diagonals together.
  droidfighter_stand (AN_VulStand, key vstand): the standing pose (blades 20 degrees apart).
The game's play call has no loop, so the moving clips hold several cycles (LOOPS) and the script starts them again.
Wings stay in the standing rotation in all of them."""
import struct, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from animfmt import Anim, pack
import animwrite
SRC = sys.argv[1]; OUT = sys.argv[2]
TAKEOFF = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mod', 'assets/bf/anim_wi_v21/vehicles/cis/droidfighter/droidfighter_new_take_off')
ROOT = 0x00222c55
L_WING, L_LOW, L_UP, R_WING, R_LOW, R_UP = 0x429e5f65, 0x5cedff02, 0x27518e3c, 0x37a46e67, 0x17117f9f, 0xe0731e91
SIGN = {L_LOW: 1, L_UP: -1, R_LOW: -1, R_UP: 1}        # local splay direction; LOW is the same end of the droid on both sides
SWING = {L_LOW: 1, L_UP: 1, R_LOW: -1, R_UP: -1}       # sign of the opening while the left LOW leg goes one way
DIAG = {L_LOW: 1, R_UP: 1, R_LOW: -1, L_UP: -1}        # diagonal pairs
PARENT = {L_LOW: 'L', L_UP: 'L', R_LOW: 'R', R_UP: 'R'}
S = math.radians(20.0)
# quaternions (x, y, z, w)
def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz)
def qconj(a): return (-a[0], -a[1], -a[2], a[3])
def axis(ax, th): s = math.sin(th / 2); return (ax[0]*s, ax[1]*s, ax[2]*s, math.cos(th / 2))
def key(q):
    x, y, z, w = q
    if w < 0: x, y, z = -x, -y, -z
    return pack(z, y, x)
def key0(q):
    """key of a rotation whose w is 0 (the right wing: half turn about z, then pitch). The game rebuilds w = sqrt(1 - x2 - y2 - z2)
    (clamped at 0, decoder 0x804204bc) and z has only 10 bits, so a plain pack() left w up to 0.045 = a wing jumping by up to
    5 degrees from one pitch level to the next (Mitori 21:16: the two right wings tremble while aiming). Here z is rounded UP to
    its grid and x, y scaled with it and rounded away from 0: the sum of squares is never under 1, w is exactly 0, and the
    direction (the angle) is right to 0.06 degrees; the quaternion is at most 0.4 % too long."""
    x, y, z, w = q
    assert abs(w) < 1e-9 and z > 0.5
    # the game decodes raw / 511.5 - 1 (10 bits) and raw / 1023.5 - 1 (11 bits)
    A = min(1023, math.ceil((z + 1) * 511.5 - 1e-9)); zq = A / 511.5 - 1; f = zq / z
    def raw(v):
        if abs(v) < 1e-12: return 1024
        return math.ceil((v * f + 1) * 1023.5 - 1e-9) if v > 0 else math.floor((v * f + 1) * 1023.5 + 1e-9)
    B, C = raw(y), raw(x)
    yq, xq = B / 1023.5 - 1, C / 1023.5 - 1
    assert zq * zq + yq * yq >= 1 - 1e-12 and zq * zq + yq * yq + xq * xq < 1.006, (zq, yq, xq)
    assert abs(math.atan2(-yq, zq) - math.atan2(-y, z)) < 0.001
    return (A << 22) | (B << 11) | C
X, Z = (1, 0, 0), (0, 0, 1)
# standing wings = the LAST keys of droidfighter_new_landing (L no rotation, R the bind's half turn about z).
# (Test 31 used the landing clip's FIRST keys by mistake: that is the flight rotation, wings level, so the legs hung in the air.)
QWING = {'L': (0.0, 0.0, 0.0, 1.0), 'R': (0.0, 0.0, 1.0, 0.0)}
assert key(QWING['L']) == pack(0, 0, 0) and key(QWING['R']) == pack(1, 0, 0)
def blade(h, th, side=0.0):
    """local rotation of a blade: splay th about the span axis, then tilted sideways (about the droid's long axis) by side"""
    q = axis(X, SIGN[h] * th)
    if side:
        p = QWING[PARENT[h]]; q = qmul(qmul(qmul(qconj(p), axis(Z, side)), p), q)
    return key(q)
assert blade(L_LOW, S) == pack(0, 0, math.sin(S / 2)) and blade(R_LOW, S) == pack(0, 0, -math.sin(S / 2))
tpl = Anim(os.path.join(SRC, 'droidfighter_new_landing/anim.war'))
for h, (pf, pk), (rf, rk), A_, B_ in tpl.bones:            # the game's own standing pose agrees
    if h == L_WING: assert rk[-1][1] == key(QWING['L'])
    if h == R_WING: assert rk[-1][1] == key(QWING['R'])
ENGLOW = 0xb39a4f82          # the head's bone once build_head.py has cut the head out of the hull (bind z = -43 units, no rotation)
HEAD_UP = 21                 # walk mode: head lifted on its arm, in units of 800/32768 m (0.51 m)
def save(name, tr, T, head=None):
    """head: [(time in 1/1024 s, height in units)] for the head bone; default = up all along"""
    hk = [(t, 0x7fff, 0x7fff + round(y), 0x7fff - 43) for t, y in (head or [(0, HEAD_UP)])]
    data = animwrite.build(tpl, tr, 0.0, T, [(ENGLOW, hk, [(0, pack(0, 0, 0))])])
    p = os.path.join(OUT, name); os.makedirs(p, exist_ok=True); open(os.path.join(p, 'anim.war'), 'wb').write(data)
    return len(data)
def clip(name, cycle, loops, per, fn, bob, sinp=0.0, head=None):
    """fn(h, phase) -> packed blade key; bob = body rise in units of about 2.5 cm at the two far points of a cycle;
    sinp = sine of the droid's pitch (nose up positive) this clip is made for: the wings turn back by that angle about their
    span axis and their roots move back to where they are on a level droid, so the legs stay upright and planted"""
    n = loops * per; T = cycle * loops; th = math.asin(sinp)
    times = [round(1024 * cycle * i / per) for i in range(n + 1)]
    qx = axis(X, th); py, pz = 0x7fff + round(6 * math.sin(th)), 0x7fff + round(-6 * math.cos(th))
    tr = {L_WING: ([(0, 0x7fff + 68, py, pz)], [(t, key(qmul(qx, QWING['L']))) for t in (0, times[-1])]),
          R_WING: ([(0, 0x7fff - 68, py, pz)], [(t, key0(qmul(qx, QWING['R']))) for t in (0, times[-1])])}
    for h in SIGN: tr[h] = (None, [(t, fn(h, 2 * math.pi * i / per)) for i, t in enumerate(times)])
    tr[ROOT] = ([(t, 0x7fff, 0x7fff + round(bob * (1 - math.cos(4 * math.pi * i / per)) / 2), 0x7fff) for i, t in enumerate(times)], None)
    return save(name, tr, T, head)
for h, (pf, pk), (rf, rk), A_, B_ in tpl.bones:            # the level clip keeps the game's own wing root position
    if h == L_WING: assert [tuple(k) for k in pk] == [(0, 0x7fff + 68, 0x7fff, 0x7fff - 6)], pk
    if h == R_WING: assert [tuple(k) for k in pk] == [(0, 0x7fff - 68, 0x7fff, 0x7fff - 6)], pk
ph = -math.pi / 2                                           # the game's flight rotation follows the same rule: a quarter turn about x
assert key(qmul(axis(X, ph), QWING['L'])) == pack(0, 0, math.sin(ph / 2)) and key(qmul(axis(X, ph), QWING['R'])) == pack(math.cos(ph / 2), -math.sin(ph / 2), 0)
A = math.radians(float(sys.argv[3]) if len(sys.argv) > 3 else 13.0)
from vclips import clips
KIND = {'walk': (0.42, 12, 12, lambda h, ph: blade(h, S + SWING[h] * A * math.sin(ph)), 4),
        'turn': (0.45, 12, 12, lambda h, ph: blade(h, S + SWING[h] * math.radians(7) * math.sin(ph)), 1),
        'side': (0.42, 12, 12, lambda h, ph: blade(h, S, DIAG[h] * math.radians(9) * math.sin(ph)), 2),
        'stand': (0.1, 1, 2, lambda h, ph: blade(h, S), 0),
        'rise': (0.4, 1, 8, lambda h, ph: blade(h, S), 0), 'fold': (0.3, 1, 8, lambda h, ph: blade(h, S), 0)}
smooth = lambda u: u * u * (3 - 2 * u)
total = 0; LEN = {}
for kind, idx, sinp, folder, info, mapkey in clips():
    if kind == 'flight':
        # the flight pose held still: every track = the last key of the mod's take-off clip, head at rest. The script replays it
        # all through the player's flight (test 46) so that the game never starts its own take-off clip late.
        to = Anim(os.path.join(TAKEOFF, 'anim.war')); tr = {}
        for h, (pf, pk), (rf, rk), A_, B_ in to.bones:
            tr[h] = ([(0,) + tuple(pk[-1][1:])] if pk else None, [(0, rk[-1][1]), (102, rk[-1][1])])
        total += save(folder, tr, 0.1, [(0, 0)]); LEN[kind] = 0.1; continue
    cyc, loops, per, fn, bob = KIND[kind]; head = None
    if kind in ('rise', 'fold'):
        head = [(round(1024 * cyc * i / per), HEAD_UP * (smooth(i / per) if kind == 'rise' else 1 - smooth(i / per))) for i in range(per + 1)]
    total += clip(folder, cyc, loops, per, fn, bob, sinp, head); LEN[kind] = cyc * loops
print('%d clips, %d bytes in all; lengths %s' % (len(clips()), total, LEN))
