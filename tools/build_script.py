"""Test script 37 = test 36 plus the head (cut out of the hull by build_head.py, on the bone B_englow): walk mode starts with the
clip vrise00 (head comes out on its arm, 0.4 s) before the stand clips, Cross plays vfold00 (head back into the hull) before
the game's own flight, and walk mode after a landing or a second Cross starts with vrise00 again.
Test script 36 = test 35 with: right stick up / down the other way round, pitch limit 40 degrees (sin 0.64), and the LEGS KEPT UPRIGHT
while the droid pitches: every clip exists once per pitch level (vclips.py: stand 65 fine levels, walk / turn / side 17 coarse
levels) with the wings turned back at their roots; the script measures sin(pitch) (height of the point 1 m ahead) and plays the
clip of that level: the stand clip changes with every fine level, a moving clip only when the coarse level moved by more than
3/4 of a step (so a wobble does not restart the walk cycle). No clip is played on Cross any more.
Test script 35 = test 34 without the Square phases and the L1 / Circle probes (clips always on), plus TURNING AND AIMING BY SCRIPT:
the game ignores look input on the pinned droid (vehicleCameraLR is seen pressed but nothing turns), RotateProp does turn it.
  right stick X (rules vultureTurnAny / vultureTurnR / vultureTurnFast): RotateProp(veh, (0, +-rate * dt, 0)), 45 deg/s, 100 deg/s past 0.85
  right stick Y (rules vultureLookAny / vultureLookU): pitch about the droid's level side axis, 30 deg/s: RotateProp works about WORLD axes,
     so the vector is angle * (side.x, 0, side.z); past sin(pitch) = 0.4 the direction that led there is refused
  only the script instance whose tick ship is at the player's droid turns it (several droid scripts would multiply the turn).
Test script 34 = test 33 with walk speed +20 % (push 2.16 / 1.73, cap 8.64, clips 0.42 s a cycle) and a three-phase diagnosis of
the dead right stick (turning on the spot), stepped by Square (raw faceSquare, new press) in walk mode:
  phase 0 (at entry): no clip is ever played, vehicleCameraLR is not read      phase 1: vehicleCameraLR is read (as tests 25-30 did)
  phase 2: clips on as in test 33.   Traces say in which phase / with which clip the heading changed.
  probes (any phase): L1 held = RotateProp(veh, (0, 1, 0)) every tick (degrees, added to the prop's rotation), Circle held =
  RotateProp(veh, (-0.5, 0, 0)); traces tell whether heading / nose height followed. Also traces whether the tick's ship
  argument is at the player's droid position (would identify the player's own script instance).
Test script 33 = test 31 with: walk and side steps 20 % faster (push 1.8 / 1.44 per tick, cap 7.2 m/s; clips 0.5 s a cycle),
side steps the other way round, no raw stick / Square reads any more, the turn clip started from the droid's own change of
heading (not from the right stick), and Cross in walk mode plays vstand so no long clip delays the game's take-off clip.
Test script 31 = test 30 plus walk-mode clips and side steps.
  clips (keys of am_droidfighter, played with BFShipPlayAnim(veh, key, hold=1); the play call has no loop, so a moving clip is
  started again when its length has passed on getGameTime): vwalk while walking (ahead or back), vside while side-stepping,
  vturn while only the right stick is held sideways (raw rightStickX), vstand otherwise. Started on every change.
  side steps: rules vultureRight / vultureSide (left stick X, no condition) push towards propGetPointAheadBF(veh, 0, +-1).
  (test 31 only) probe: Square in walk mode played the game's own "takeoff" clip once.
Test script 30 = test 28 without the vultureIV probe (rules vultureIV / vultureLookUD removed from templates.war: a rule
with a true condition overrides unconditional rules on the same source, which broke reverse walk).
Test script 28 = test 25 again (pinned to the ground, hold 1.5; Mitori rejected the low-hover test 27).
Test script 25: fixedGun rules dropped; traces rule vultureIV (condition inVehicle) and the game inputs vehicleCameraLR / vehicleShoot in walk mode.
Test script 24: also reads rules vultureFwd / vultureAny (no condition) next to the fixedGun ones, traced separately.
Test script 23: rules renamed to existing action names (fixedGunLookUpDown-2 = forward, fixedGunLookLeftRight-2 = any,
fixedGunDetonate-2 = S key); Cross pressed again after the lift while slower than 10 m/s = back to walk mode.
Test script 22 (= 21, rules now first in the mapper with blockKey FALSE): as 18 plus reverse walk. New mapper rules in templates.war: vultureFwd (stick over 0.3 / W),
vultureAny (stick abs over 0.3), vultureBack (S). fwd rule -> push ahead; back or any -> push backwards;
raw leftStickY alone -> ahead only while no rule has ever fired (fallback).
Test 18: as 17, with a stronger walk push (1.5 per tick under 6 m/s, hold-down only 0.3 while the stick is pressed)
and walk mode again after a landing (Triangle in flight, then HasFlyingVehicleLanded).
  in a droid, before Cross (walk mode): allowInput(vehicleSteerUD / vehicleShootSec, false) so the game cannot
     accelerate out of hover; propAddVelocity (0,-1.5,0) every tick pins it down; raw "leftStickY" pressed ->
     push ahead (level) while speed < 4 m/s
  Cross (faceCross): inputs allowed again, push up 0.5 m/s per tick for 90 ticks, then the game's own flight
  not in a droid: inputs allowed again every tick
Traces "V75 ..." in log.txt."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from omvasm import Asm, FIDX
a = Asm()
_label = a.label
def label(n): assert n not in a.labels, 'label twice: ' + n; _label(n)
a.label = label
_nflags = None
G_LIFT, G_FLY, G_PLAYER, G_VEH, G_A, G_P = 0, 1, 2, 7, 12, 15
DROID = 'STR_VEHICLE_NAME_CIS_DROIDFIGHTER'
flags = {}
def flag(n):
    assert n in flags or _nflags is None, 'flag made after GLOBALS: ' + n
    return flags.setdefault(n, 18 + len(flags))
def store(g, n): [a.op('GSTORE', g + i) for i in range(n)]
def load(g, n): [a.op('GLOAD', g + i) for i in reversed(range(n))]
def trace(t): a.string(t); a.native('IsPlayerInVehicleType'); a.op('POPN', 1)
def once(n, t):
    a.op('GLOAD', flag(n)); a.jump('JNZ', 'done_' + n)
    a.pushi(1); a.op('GSTORE', flag(n)); trace(t)
    a.label('done_' + n)
def bail(exit_on):
    """BFEnableShipBail(player, bail, exit, landing, takeoff): test 49 switches the EXIT off while a Cross landing runs (the
    game's landing ends with the pilot leaving the ship; Mitori 22:08), on again everywhere else"""
    a.pushi(1); a.pushi(1); a.pushi(exit_on); a.pushi(1); load(G_PLAYER, 5); a.pushi(5); a.pushi(10 << 16 | 0); a.op('NATIVE', FIDX['BFEnableShipBail'])
def allow(name, on): a.pushi(on); a.string(name); load(G_PLAYER, 5); a.native('allowInput')
def probe(c, ctx):
    """test 54 (Mitori 22:33: firing in walk mode is the priority): what the game thinks while R2 is held, per context"""
    pressed('vultureShAny', c + 'pend'); once(c + 'r2', 'V75 R2 ' + ctx)
    pressed('vehicleShoot', c + 'p1'); once(c + 'sh', 'V75 R2 ' + ctx + ': vehicleShoot is on')
    a.label(c + 'p1')
    pressed('vultureShHov', c + 'p2'); once(c + 'hov', 'V75 R2 ' + ctx + ': mapper says hovering')
    a.label(c + 'p2')
    pressed('vultureShFly', c + 'p3'); once(c + 'vf', 'V75 R2 ' + ctx + ': mapper says vehflying')
    a.label(c + 'p3')
    load(G_VEH, 5); a.native('HasFlyingVehicleLanded'); a.jump('JZ', c + 'p4'); once(c + 'ld', 'V75 R2 ' + ctx + ': landed or hovering state'); a.jump('JMP', c + 'p5')
    a.label(c + 'p4'); once(c + 'nld', 'V75 R2 ' + ctx + ': NOT landed / hovering state')
    a.label(c + 'p5')
    load(G_VEH, 5); a.native('isShipTakingOff'); a.jump('JZ', c + 'pend'); once(c + 'to', 'V75 R2 ' + ctx + ': taking-off state')
    a.label(c + 'pend')
def dist(c, ctx):
    """trace how far the rocket (RK) is from the droid position kept in RP: squared distance through proven ops only"""
    load(RK, 5); a.native('propGetPos'); store(RQ, 3)
    a.pushf(0.0)
    for i in range(3):
        a.op('GLOAD', RQ + i); a.op('GLOAD', RP + i); a.op('FSUB'); a.op('GLOAD', RQ + i); a.op('GLOAD', RP + i); a.op('FSUB'); a.op('FMUL')
        a.pushf(-1.0); a.op('FMUL'); a.op('FSUB')
    a.op('F2I'); a.op('GSTORE', flag('rkd'))
    for lim, txt in ((9, 'under 3 m from the droid'), (100, '3 to 10 m from the droid'), (2500, '10 to 50 m from the droid'), (250000, '50 to 500 m away')):
        a.pushi(lim); a.op('GLOAD', flag('rkd')); a.op('GT'); a.jump('JZ', 'd%s%d' % (c, lim))
        once('td%s%d' % (c, lim), 'V75 rocket ' + ctx + ': ' + txt); a.jump('JMP', 'd%send' % c)
        a.label('d%s%d' % (c, lim))
    once('td%sfar' % c, 'V75 rocket ' + ctx + ': over 500 m away')
    a.label('d%send' % c)
def gunsoff(c):
    # test 73: leaving walk mode (flight, exit) DELETES the guns and the target, so no gun is ever left in the world
    a.op('GLOAD', flag('tuon')); a.jump('JZ', 'goff' + c)
    once('toff' + c, 'V75 guns and target deleted outside walk mode (%s)' % c)
    for k, T in enumerate(TUS):
        a.pushi(0); load(T, 5); a.pushi(6 << 16); a.op('NATIVE', FIDX['SetRemoteState']); a.pushi(0); a.op('GSTORE', flag('ton%d' % k))
    for P in TUS + [TG]:
        load(P, 5); a.pushi(1); a.pushi(6 << 16); a.op('NATIVE', FIDX['propDelete'])
    a.pushi(0); a.op('GSTORE', flag('r2n')); a.pushi(0); a.op('GSTORE', flag('tuon'))
    a.label('goff' + c)
def pressed(name, lab): a.string(name); load(G_PLAYER, 5); a.native('playerInputIsPressed'); a.jump('JZ', lab)
for n in ['droid', 'fly', 'lift', 'hold', 'stick', 'walk', 'mapped', 'again', 'tri', 'rules', 'tf', 'tb', 'traw', 'cross', 'tback', 'tf1', 'tb1', 'tiv', 'tcam', 'tsh']: flag(n)
G_LAND = flag('land'); G_WANT = flag('want'); G_ANIM = flag('anim'); G_T0 = flag('t0'); G_SQ = flag('sq')
for n in ['tside', 'tturn', 'tplay', 'tloop1', 'tloop2', 'tloop3', 'tsq', 'tb2']: flag(n)
G_HX, G_HZ, G_OX, G_OZ, G_C, G_TT = [flag(n) for n in ('hx', 'hz', 'ox', 'oz', 'c', 'tt')]
G_PH, G_HV, G_PRB = flag('ph'), flag('hv'), flag('prb')
G_OWN, G_LT, G_DT, G_R, G_PS, G_PL, G_LF, G_LC, G_CC, G_SIN = [flag(n) for n in ('own', 'lt', 'dt', 'r', 'ps', 'pl', 'lf', 'lc', 'cc', 'sin')]
for n in ['tlev', 'tlevc', 'trise', 'tfold']: flag(n)
RISE = 500                                # G_ANIM while the head comes out
NONE = 999                                # G_ANIM: no clip started; else stand = fine level, moving = 100 * want + coarse level
for n in ['tyaw', 'tyawr', 'tfast', 'tpit', 'tpitu', 'tlim', 'tnotown']: flag(n)
for n in ['tph1', 'tph2', 'th0', 'th1', 'thp', 'th2_0', 'th2_1', 'th2_2', 'th2_3', 'th2_9', 'tl1', 'tci', 'tnose', 'town', 'tother', 'tcam1']: flag(n)
G_GT, G_LY, G_RSG, G_RY, G_RY2, G_RB = [flag(n) for n in ('gt', 'ly', 'rsg', 'ry', 'ry2', 'rb')]
G_PR = flag('pr'); flag('tlfast')
G_XL, G_DC, G_LY2 = flag('xl'), flag('dc'), flag('ly2'); flag('tdesc')
G_BV = flag('bv'); flag('tbv0'); flag('tbv1'); flag('tbvc')
[flag(c + k) for c in 'wlf' for k in ('r2', 'sh', 'hov', 'vf', 'ld', 'nld', 'to')]
RK = flag('rk0'); [flag('rk%d' % i) for i in range(1, 5)]; RD = flag('rd0'); flag('rd1'); flag('rd2'); RP = flag('rp0'); flag('rp1'); flag('rp2')
[flag(n) for n in ('r2p', 'r2c', 'rkn', 'trk', 'trkok', 'trkno', 'trk1', 'trk2', 'tteam1', 'tteamx', 'tst1', 'tst0', 'tl1')]
TU = flag('tu0'); [flag('tu%d' % i) for i in range(1, 5)]; TUS = [TU] + [[flag('tv%d_%d' % (k, i)) for i in range(5)][0] for k in (1, 2, 3)]; NT = 4; STAG = 4; [flag('toff%s' % c) for c in 'xfw']; flag('ltk'); flag('r2n'); [flag('ton%d' % k) for k in range(4)]; [flag('tst1_%d' % k) for k in range(4)]; TG = flag('tg0'); [flag('tg%d' % i) for i in range(1, 5)]; flag('tuon')
RS = flag('rs0'); flag('rs1'); flag('rs2'); flag('rkk'); flag('trk0'); RQ = flag('rq0'); flag('rq1'); flag('rq2'); [flag(n) for n in ('rkd', 'rkt', 'trkgone')]; [flag('td%s%s' % (c, k)) for c in 'abc' for k in ('9', '100', '2500', '250000', 'far')]
G_XT = flag('xt'); G_Y0 = flag('y0'); flag('tlow'); flag('tslow'); LANDC = 501        # G_ANIM while the landing clip runs after Cross in flight
G_TO = flag('to'); flag('tto1'); flag('tto2'); flag('tto3'); flag('tto4')      # wings in flight: 0 not levelled, 1 take-off clip runs, 2 flight pose held, 3 landing clip started
for n in ['tgt', 'tnogt', 'trise2', 'troll', 'tflip', 'tref', 'trefcap', 'trot']: flag(n)
G_GY, G_ROT = flag('gy'), flag('rot')
G_AN, G_AX, G_AZ, G_DX, G_DZ, G_EX, G_EZ = [flag(n) for n in ('an', 'ax', 'az', 'dx', 'dz', 'ex', 'ez')]
flag('tanch'); flag('tdrift')
TURN_TICKS = 30
a.op('GLOBALS', 18 + len(flags)); _nflags = len(flags)
for g in [G_LIFT, G_FLY, G_LAND] + list(flags.values()): a.pushi(0); a.op('GSTORE', g)
a.pushi(NONE); a.op('GSTORE', G_ANIM)                                   # no clip started yet
a.pushi(8); a.op('GSTORE', G_CC)
# op 0x16 = "first pushed > second pushed" (integers), read from the interpreter but never run before: test it here
a.pushi(1); a.pushi(0); a.op('GT'); a.op('GSTORE', G_GT)
a.pushi(0); a.pushi(1); a.op('GT'); a.jump('JZ', 'gtok'); a.pushi(0); a.op('GSTORE', G_GT); a.label('gtok')
a.pushi(-5); a.pushi(0); a.op('GT'); a.jump('JZ', 'gtok2'); a.pushi(0); a.op('GSTORE', G_GT); a.label('gtok2')
a.pushf(-1.0); a.op('GSTORE', G_RSG)
a.pushi(2); a.op('GSTORE', G_PH)                                        # clips on from the start
a.pushi(TURN_TICKS); a.op('GSTORE', G_TT)
a.pushi(a.callback('tick')); a.pushi(0x25); a.native('allowCallback')
a.label('idle'); a.pushf(0.1); a.native('waitForGameTime')
# test 74 watchdog (Mitori: the guns outlive a destroyed droid and go on firing): no tick of our droid for 0.4 s = it is gone: delete the guns
a.native('getGameTime'); a.op('GLOAD', flag('ltk')); a.op('FSUB'); a.pushf(1.0 / 0.4); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('GT'); a.jump('JZ', 'idle')
gunsoff('w')
a.jump('JMP', 'idle')

a.label('tick')
a.pushi(1); a.op('NATIVE', 0x133); a.native('getPlayerPropRefFromID'); store(G_PLAYER, 5)
a.string(DROID); a.native('IsPlayerInVehicleType'); a.jump('JNZ', 'in')
a.pushi(0); a.op('GSTORE', G_FLY); a.pushi(0); a.op('GSTORE', G_LIFT); a.pushi(NONE); a.op('GSTORE', G_ANIM); a.pushi(0); a.op('GSTORE', G_HV); a.pushi(0); a.op('GSTORE', G_AN); a.pushi(0); a.op('GSTORE', G_TO)
allow('vehicleSteerUD', 1); allow('vehicleShootSec', 1); bail(1); allow('vehicleLand', 1)
gunsoff('x')
a.jump('JMP', 'tend')
a.label('in')
once('droid', 'V75 in droid')
load(G_PLAYER, 5); a.native('getDriverVehicle'); store(G_VEH, 5)
load(G_VEH, 5); a.native('propExists'); a.jump('JZ', 'tend')
# is the tick's own ship the player's droid? (same position) Only that droid's own script instance drives it.
def ship(): [a.op('LLOAD', 3 + i) for i in range(5)]
ship(); a.native('propGetPos'); store(G_A, 3)
load(G_VEH, 5); a.native('propGetPos'); store(G_P, 3)
a.op('GLOAD', G_A); a.op('GLOAD', G_P); a.op('FSUB'); a.op('GSTORE', G_A)
a.op('GLOAD', G_A + 2); a.op('GLOAD', G_P + 2); a.op('FSUB'); a.op('GSTORE', G_A + 2)
for i in (0, 2):                                                               # under 0.1 m apart on x and on z
    a.op('GLOAD', G_A + i); a.op('GLOAD', G_A + i); a.op('FMUL'); a.pushf(100.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JZ', 'other')
a.native('getGameTime'); a.op('GSTORE', flag('ltk')); a.pushi(1); a.op('GSTORE', G_OWN); once('town', 'V75 tick ship is at the player droid position'); a.jump('JMP', 'ownend')
a.label('other'); a.pushi(0); a.op('GSTORE', G_OWN); once('tother', 'V75 tick ship is somewhere else'); a.jump('JMP', 'tend')     # another droid's script: nothing to do
a.label('ownend')
a.op('GLOAD', flag('cross')); a.op('GSTORE', G_A)                      # previous Cross state
a.string('faceCross'); load(G_PLAYER, 5); a.native('playerInputIsPressed'); a.op('GSTORE', flag('cross'))
a.op('GLOAD', G_FLY); a.jump('JNZ', 'flying')
a.op('GLOAD', flag('cross')); a.jump('JZ', 'hold')
a.op('GLOAD', G_A); a.jump('JNZ', 'hold')
a.pushi(1); a.op('GSTORE', G_FLY); once('fly', 'V75 cross: flying'); a.pushi(0); a.op('GSTORE', G_HV); a.pushi(0); a.op('GSTORE', G_AN); a.pushi(0); a.op('GSTORE', G_TO)
a.pushi(NONE); a.op('GSTORE', G_ANIM)
# test 47: the wings start levelling at the Cross press (Mitori 21:51); the height of the take-off point is kept
a.pushi(1); a.string('takeoff'); a.native('StringToChar16'); load(G_VEH, 5); a.native('BFShipPlayAnim'); a.native('getGameTime'); a.op('GSTORE', G_T0)
a.pushi(1); a.op('GSTORE', G_TO)
load(G_VEH, 5); a.native('propGetPos'); store(G_P, 3); a.op('GLOAD', G_P + 1); a.op('GSTORE', G_Y0)
allow('vehicleSteerUD', 1); allow('vehicleShootSec', 1)
a.jump('JMP', 'tend')
a.label('hold')
# exit stays off for 3 s after a Cross that went straight from slow flight to walk mode (the same press may have sent vehicleLand)
a.native('getGameTime'); a.op('GLOAD', G_XT); a.op('FSUB'); a.pushf(1.0 / 3.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JZ', 'xon'); bail(0); a.jump('JMP', 'xoff')
a.label('xon'); bail(1); a.label('xoff'); allow('vehicleLand', 0)       # test 50: in walk mode Cross sent vehicleLand through the new rule and the pilot got out (Mitori 22:13)
once('hold', 'V75 walk mode: holding down')
allow('vehicleSteerUD', 0); allow('vehicleShootSec', 0)
probe('w', 'in walk mode')
# test 60 (Mitori 23:18: wants the real lasers; script-moved rockets dropped): a sentry gun of the game, spawned once on the
# first R2 press, carried above the droid every tick, and told to shoot at a target prop held 150 m ahead while R2 is down.
a.string('vultureShAny'); load(G_PLAYER, 5); a.native('playerInputIsPressed'); a.op('GSTORE', flag('r2c'))
a.op('GLOAD', flag('tuon')); a.jump('JNZ', 'tuhave')
a.op('GLOAD', flag('r2c')); a.jump('JZ', 'tuend')
once('trk', 'V75 first R2 press in walk mode: spawning the turret')
a.pushf(0.0); a.pushf(3.0); a.pushf(0.0); load(G_VEH, 5); a.string('vulture_gun'); a.native('SpawnPropFromTemplate'); store(TU, 5)
for T in TUS[1:]:      # test 70: four guns, fired in turn, for four times the rate
    a.pushf(0.0); a.pushf(3.0); a.pushf(0.0); load(G_VEH, 5); a.string('vulture_gun'); a.native('SpawnPropFromTemplate'); store(T, 5)
a.pushf(0.0); a.pushf(3.0); a.pushf(0.0); load(G_VEH, 5); a.string('vulture_tgt'); a.native('SpawnPropFromTemplate'); store(TG, 5)
a.pushi(1); a.op('GSTORE', flag('tuon')); a.pushi(0); a.op('GSTORE', flag('r2p'))
load(TU, 5); a.native('propExists'); a.jump('JZ', 'tuno'); once('trkok', 'V75 the turret prop exists')
for T in TUS: load(G_PLAYER, 5); a.native('playerGetTeamNum'); load(T, 5); a.native('BFPropSetTeamNum')
a.jump('JMP', 'tutg')
a.label('tuno'); once('trkno', 'V75 turret spawn gave NO prop')
a.label('tutg'); load(TG, 5); a.native('propExists'); a.jump('JZ', 'tuhave'); once('trk0', 'V75 the target prop exists')
# the target must be a live prop of ANOTHER team (validity test 0x80310950): team 2 if the player is team 1, else team 1; switched off so it never shoots
load(G_PLAYER, 5); a.native('playerGetTeamNum'); a.pushi(1); a.op('EQ'); a.jump('JZ', 'tgt1')
once('tteam1', 'V75 player team is 1: target gets team 2'); a.pushi(2); load(TG, 5); a.native('BFPropSetTeamNum'); a.jump('JMP', 'tgt2')
a.label('tgt1'); once('tteamx', 'V75 player team is not 1: target gets team 1'); a.pushi(1); load(TG, 5); a.native('BFPropSetTeamNum')
# test 63: both props hidden and without collisions from the start (test 62: firing went on after L1 took the target's collisions away)
for P in TUS + [TG]:
    a.pushi(0); load(P, 5); a.native('propSetVisible'); a.pushi(0); load(P, 5); a.native('propEnableCollision')
a.label('tgt2'); a.pushi(0); load(TG, 5); a.pushi(6 << 16); a.op('NATIVE', FIDX['SetRemoteState'])
a.label('tuhave')
load(TU, 5); a.native('propExists'); a.jump('JZ', 'tuend')
# test 64: propSetVisible / propEnableCollision did nothing on the turrets (Mitori): hide every model part, every tick
for P in TUS + [TG]:
    for part in ('BTOP', 'B_BASE', 'B_SEAT', 'B_GUN', 'B_BARREL1', 'B_BARREL2', 'B_BARREL3', 'B_BARREL4', 'B_DAMAGED'):
        a.pushi(0); a.string(part); load(P, 5); a.pushi(7 << 16); a.op('NATIVE', FIDX['propSetPartVisible'])
a.pushf(1.0); load(G_VEH, 5); a.pushi(2); a.pushi(7 << 16 | 3); a.op('NATIVE', FIDX['propGetPointAheadBF']); store(RD, 3)
load(G_VEH, 5); a.native('propGetPos'); store(RP, 3)
for i in range(3): a.op('GLOAD', RD + i); a.op('GLOAD', RP + i); a.op('FSUB'); a.op('GSTORE', RD + i)       # unit vector ahead
for T in TUS:
  for i in (2, 1, 0):
    a.op('GLOAD', RP + i); a.op('GLOAD', RD + i); a.pushf(1.5); a.op('FMUL'); a.op('FSUB')      # test 65: muzzle (3.35 m up, 2.75 m ahead of the turret origin) near the head
    if i == 1: a.pushf(3.05); a.op('FSUB')
  load(T, 5); a.native('propSetPosUsingVector')
load(TG, 5); a.native('propExists'); a.jump('JZ', 'tuend')
for i in (2, 1, 0):
    a.op('GLOAD', RP + i); a.op('GLOAD', RD + i); a.pushf(-600.0); a.op('FMUL'); a.op('FSUB')
    if i == 1: a.pushf(-0.3); a.op('FSUB')
load(TG, 5); a.native('propSetPosUsingVector')
# test 70: R2 held: a tick counter; gun k is switched to idle (1) STAG * k ticks after the press, then given the target every tick. Release: all off (0).
a.op('GLOAD', flag('r2c')); a.jump('JZ', 'tuoff')
a.op('GLOAD', flag('r2n')); a.pushi(1); a.op('ADD'); a.op('GSTORE', flag('r2n'))
for k, T in enumerate(TUS):
    a.op('GLOAD', flag('ton%d' % k)); a.jump('JNZ', 'tgive%d' % k)
    a.op('GLOAD', flag('r2n')); a.pushi(STAG * k); a.op('GT'); a.jump('JZ', 'tnext%d' % k)
    once('tst1_%d' % k, 'V75 gun %d switched to idle' % k)
    a.pushi(1); load(T, 5); a.pushi(6 << 16); a.op('NATIVE', FIDX['SetRemoteState']); a.pushi(1); a.op('GSTORE', flag('ton%d' % k))
    a.label('tgive%d' % k)
    a.pushi(1); a.pushi(1); load(TG, 5); load(T, 5); a.native('SetRemoteTargetPropBF')     # test 72: forced target again (test 71 without it: erratic fire, Mitori)
    a.label('tnext%d' % k)
a.jump('JMP', 'tuend')
a.label('tuoff')
a.op('GLOAD', flag('r2n')); a.jump('JZ', 'tuend')
once('tst0', 'V75 R2 released: guns off'); a.pushi(0); a.op('GSTORE', flag('r2n'))
for k, T in enumerate(TUS):
    a.pushi(0); load(T, 5); a.pushi(6 << 16); a.op('NATIVE', FIDX['SetRemoteState']); a.pushi(0); a.op('GSTORE', flag('ton%d' % k))
a.label('tuend')
a.op('GLOAD', G_PH); a.jump('JZ', 'ph0')
once('tph1', 'V75 square: phase 1 (vehicleCameraLR is read)')
pressed('vehicleCameraLR', 'nocam'); once('tcam1', 'V75 vehicleCameraLR seen in walk mode'); a.label('nocam')
a.op('GLOAD', G_PH); a.pushi(2); a.op('EQ'); a.jump('JZ', 'ph0')
once('tph2', 'V75 square: phase 2 (clips on)')
a.label('ph0')
# time since the last tick in walk mode (0 on the first tick and after a pause)
a.native('getGameTime'); a.op('GLOAD', G_LT); a.op('FSUB'); a.op('GSTORE', G_DT); a.native('getGameTime'); a.op('GSTORE', G_LT)
a.op('GLOAD', G_HV); a.jump('JZ', 'dt0')
a.op('GLOAD', G_DT); a.pushf(10.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JNZ', 'dtok')
a.label('dt0'); a.pushf(0.0); a.op('GSTORE', G_DT)
a.label('dtok')
a.pushi(0); a.op('GSTORE', G_PRB)
a.pushi(0); a.op('GSTORE', G_ROT)
a.op('GLOAD', G_OWN); a.jump('JNZ', 'own'); once('tnotown', 'V75 this script is not the player droid one: no turning'); a.jump('JMP', 'noaim')
a.label('own')
# right stick X: turn on the spot
pressed('vultureTurnAny', 'noyawin'); once('tyaw', 'V75 vultureTurnAny seen: turning by script')
a.pushf(45.0); a.op('GSTORE', G_R)
pressed('vultureTurnFast', 'slow'); once('tfast', 'V75 vultureTurnFast seen'); a.pushf(100.0); a.op('GSTORE', G_R)
a.label('slow')
pressed('vultureTurnR', 'left'); once('tyawr', 'V75 vultureTurnR seen'); a.op('GLOAD', G_R); a.pushf(-1.0); a.op('FMUL'); a.op('GSTORE', G_R)
a.label('left')
a.pushi(1); a.op('GSTORE', G_ROT); a.pushi(0); a.op('GSTORE', G_TT)     # turn clip: only from the turn input
a.pushf(0.0); a.op('GLOAD', G_R); a.op('GLOAD', G_DT); a.op('FMUL'); a.pushf(0.0); load(G_VEH, 5); a.native('RotateProp')
# test 61: the turret's base turns with the droid, so its rest direction stays the droid's heading
a.op('GLOAD', flag('tuon')); a.jump('JZ', 'tunoyaw'); load(TU, 5); a.native('propExists'); a.jump('JZ', 'tunoyaw')
for T in TUS: a.pushf(0.0); a.op('GLOAD', G_R); a.op('GLOAD', G_DT); a.op('FMUL'); a.pushf(0.0); load(T, 5); a.native('RotateProp')
a.label('tunoyaw')
a.label('noyawin')
# right stick Y: pitch about the level side axis; sin(pitch) = height of the point 1 m ahead
a.pushf(1.0); load(G_VEH, 5); a.pushi(2); a.pushi(7 << 16 | 3); a.op('NATIVE', FIDX['propGetPointAheadBF']); store(G_A, 3)
load(G_VEH, 5); a.native('propGetPos'); store(G_P, 3)
a.op('GLOAD', G_A + 1); a.op('GLOAD', G_P + 1); a.op('FSUB'); a.op('GSTORE', G_SIN)                # sin(pitch), nose up positive
pressed('vultureLookAny', 'noaim'); once('tpit', 'V75 vultureLookAny seen: pitching by script')
a.pushf(1.0); a.op('GSTORE', G_PS)
pressed('vultureLookU', 'pdn'); once('tpitu', 'V75 vultureLookU seen'); a.pushf(-1.0); a.op('GSTORE', G_PS)
a.label('pdn')
# past the limit (sin 0.64 = 40 deg) the direction that led there is refused, the other one stays free
a.op('GLOAD', G_SIN); a.op('GLOAD', G_SIN); a.op('FMUL'); a.pushf(1 / 0.64 ** 2); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JZ', 'plim')
a.pushi(0); a.op('GSTORE', G_PL); a.jump('JMP', 'pgo')
a.label('plim')
once('tlim', 'V75 pitch limit reached')
a.op('GLOAD', G_PL); a.jump('JNZ', 'plk'); a.op('GLOAD', G_PS); a.op('GSTORE', G_PL)
a.label('plk')
a.op('GLOAD', G_PL); a.op('GLOAD', G_PS); a.op('EQ'); a.jump('JNZ', 'noaim')
a.label('pgo')
# test 45: same speeds as the turn (45 deg/s, 100 with the stick pushed fully)
a.pushf(45.0); a.op('GSTORE', G_PR)
pressed('vultureLookFast', 'pslow'); once('tlfast', 'V75 vultureLookFast seen'); a.pushf(100.0); a.op('GSTORE', G_PR)
a.label('pslow')
a.pushi(1); a.op('GSTORE', G_ROT)
a.op('GLOAD', G_PS); a.op('GSTORE', G_R)
a.op('GLOAD', G_R); a.op('GLOAD', G_PR); a.op('FMUL'); a.op('GLOAD', G_DT); a.op('FMUL'); a.op('GSTORE', G_R)      # angle of this tick, degrees
a.pushf(1.0); a.pushf(0.0); load(G_VEH, 5); a.pushi(3); a.pushi(8 << 16 | 3); a.op('NATIVE', FIDX['propGetPointAheadBF']); store(G_A, 3)   # 1 m to the side
a.op('GLOAD', G_A + 2); a.op('GLOAD', G_P + 2); a.op('FSUB'); a.op('GLOAD', G_R); a.op('FMUL')
a.pushf(0.0)
a.op('GLOAD', G_A); a.op('GLOAD', G_P); a.op('FSUB'); a.op('GLOAD', G_R); a.op('FMUL')
load(G_VEH, 5); a.native('RotateProp')
a.label('noaim')
# test 37: the droid must neither rise nor lean over (Mitori 20:51: both sticks up = lifts off, both sticks left = falls to the left)
a.op('GLOAD', G_GT); a.jump('JNZ', 'gtyes'); once('tnogt', 'V75 compare op FAILED its test: no rise / roll correction'); a.jump('JMP', 'nofix')
a.label('gtyes'); once('tgt', 'V75 compare op works')
load(G_VEH, 5); a.native('propGetPos'); store(G_P, 3)
a.op('GLOAD', G_P + 1); a.op('GLOAD', G_LY); a.op('FSUB'); a.op('GSTORE', G_R)        # rise since the last tick
a.op('GLOAD', G_P + 1); a.op('GSTORE', G_LY)
# test 44: the rise damping and the reference height act only while the droid walks or side-steps (G_WANT of the last tick):
# at rest they slowed the nose-up aiming down enormously (Mitori 21:29), and the lift-off only ever happened while moving
a.op('GLOAD', G_WANT); a.pushi(1); a.op('EQ'); a.jump('JNZ', 'ymove')
a.op('GLOAD', G_WANT); a.pushi(3); a.op('EQ'); a.jump('JZ', 'refset')
a.label('ymove')
a.op('GLOAD', G_HV); a.jump('JZ', 'norise2')
a.op('GLOAD', G_DT); a.jump('JZ', 'norise2')
a.op('GLOAD', G_R); a.pushf(2000.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('GT'); a.jump('JZ', 'norise2')      # over 0.5 mm a tick
once('trise2', 'V75 rising: pushed down')
a.pushf(0.0); a.op('GLOAD', G_R); a.pushf(-60.0); a.op('FMUL'); a.pushf(1.0); a.op('FSUB'); a.pushf(0.0); load(G_VEH, 5); a.native('propAddVelocity')
a.label('norise2')
# reference height (test 39): follows the droid down at once, up only at 0.5 m/s; above it the droid is pushed down
a.op('GLOAD', G_HV); a.jump('JZ', 'refset')
a.op('GLOAD', G_P + 1); a.op('GLOAD', G_GY); a.op('FSUB'); a.op('GSTORE', G_R)
a.op('GLOAD', G_R); a.pushf(1000.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('GT'); a.jump('JZ', 'refset')          # over 1 mm above
once('tref', 'V75 above the reference height: pushed down')
a.op('GLOAD', G_R); a.pushf(1000.0); a.op('FMUL'); a.op('F2I'); a.pushi(300); a.op('GT'); a.jump('JZ', 'refok')         # at most 0.3 m
once('trefcap', 'V75 over 0.3 m above the reference height')
a.op('GLOAD', G_P + 1); a.pushf(0.3); a.op('FSUB'); a.op('GSTORE', G_GY); a.pushf(0.3); a.op('GSTORE', G_R)
a.label('refok')
a.pushf(0.0); a.op('GLOAD', G_R); a.pushf(-5.0); a.op('FMUL'); a.pushf(1.0); a.op('FSUB'); a.pushf(0.0); load(G_VEH, 5); a.native('propAddVelocity')
a.op('GLOAD', G_GY); a.op('GLOAD', G_DT); a.pushf(-0.5); a.op('FMUL'); a.op('FSUB'); a.op('GSTORE', G_GY); a.jump('JMP', 'refend')
a.label('refset'); a.op('GLOAD', G_P + 1); a.op('GSTORE', G_GY)
a.label('refend')
# roll = height of the point 1 m to the left; turned back about the level forward axis. The sense of RotateProp about that
# axis is not proven: G_RSG flips when the roll grew over 3 corrected ticks in a row.
a.pushf(1.0); a.pushf(0.0); load(G_VEH, 5); a.pushi(3); a.pushi(8 << 16 | 3); a.op('NATIVE', FIDX['propGetPointAheadBF']); store(G_A, 3)
a.op('GLOAD', G_A + 1); a.op('GLOAD', G_P + 1); a.op('FSUB'); a.op('GSTORE', G_RY)
a.op('GLOAD', G_RY); a.op('GLOAD', G_RY); a.op('FMUL'); a.op('GSTORE', G_R)
a.op('GLOAD', G_R); a.pushf(10000.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JZ', 'rolled')       # under 0.01 = 0.6 deg: fine
a.pushi(0); a.op('GSTORE', G_RB); a.op('GLOAD', G_R); a.op('GSTORE', G_RY2); a.jump('JMP', 'nofix')
a.label('rolled'); once('troll', 'V75 roll over 0.6 deg seen: turning it back')
a.op('GLOAD', G_R); a.op('GLOAD', G_RY2); a.op('FSUB'); a.pushf(100000.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('GT'); a.jump('JZ', 'notgrow')
a.op('GLOAD', G_RB); a.pushi(1); a.op('ADD'); a.op('GSTORE', G_RB)
a.op('GLOAD', G_RB); a.pushi(3); a.op('EQ'); a.jump('JZ', 'grown')
a.op('GLOAD', G_RSG); a.pushf(-1.0); a.op('FMUL'); a.op('GSTORE', G_RSG); once('tflip', 'V75 roll correction sense flipped')
a.label('notgrow'); a.pushi(0); a.op('GSTORE', G_RB)
a.label('grown')
a.op('GLOAD', G_R); a.op('GSTORE', G_RY2)
a.op('GLOAD', G_RY); a.op('GLOAD', G_RSG); a.op('FMUL'); a.pushf(20.0); a.op('FMUL'); a.op('GSTORE', G_R)             # degrees this tick (full = 57.3 * roll)
a.pushf(1.0); load(G_VEH, 5); a.pushi(2); a.pushi(7 << 16 | 3); a.op('NATIVE', FIDX['propGetPointAheadBF']); store(G_A, 3)
a.op('GLOAD', G_A + 2); a.op('GLOAD', G_P + 2); a.op('FSUB'); a.op('GLOAD', G_R); a.op('FMUL')
a.pushf(0.0)
a.op('GLOAD', G_A); a.op('GLOAD', G_P); a.op('FSUB'); a.op('GLOAD', G_R); a.op('FMUL')
load(G_VEH, 5); a.native('RotateProp')
a.label('nofix')
CAP = 34.56; WALK = 8.64; SIDE = 6.92          # test 46: doubled again (Mitori 21:39)
#          # test 45: doubled (Mitori 21:35)
def push(fwd, side, k):
    """level push of k m/s per tick towards the point (fwd, side) metres from the droid, while slower than CAP m/s"""
    lab = 'np%d' % len(a.code)
    load(G_VEH, 5); a.native('propGetSpeedBF'); a.pushf(1.0 / CAP); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JZ', lab)
    a.pushf(side); a.pushf(fwd); load(G_VEH, 5); a.pushi(3); a.pushi(8 << 16 | 3); a.op('NATIVE', FIDX['propGetPointAheadBF']); store(G_A, 3)
    load(G_VEH, 5); a.native('propGetPos'); store(G_P, 3)
    for i in (2, 1, 0):
        if i == 1: a.pushf(0.0)
        else: a.op('GLOAD', G_A + i); a.op('GLOAD', G_P + i); a.op('FSUB'); a.pushf(k); a.op('FMUL')
    load(G_VEH, 5); a.native('propAddVelocity')
    a.label(lab)
def want(n): a.pushi(n); a.op('GSTORE', G_WANT)
def play(key):
    a.pushi(1); a.string(key); a.native('StringToChar16'); load(G_VEH, 5); a.native('BFShipPlayAnim')
    a.native('getGameTime'); a.op('GSTORE', G_T0)
want(0)
# heading (level) and its change since the last tick: cross product of the two headings = sine of the turn per tick
a.pushf(1.0); load(G_VEH, 5); a.pushi(2); a.pushi(7 << 16 | 3); a.op('NATIVE', FIDX['propGetPointAheadBF']); store(G_A, 3)
load(G_VEH, 5); a.native('propGetPos'); store(G_P, 3)
a.op('GLOAD', G_A); a.op('GLOAD', G_P); a.op('FSUB'); a.op('GSTORE', G_HX)
a.op('GLOAD', G_A + 2); a.op('GLOAD', G_P + 2); a.op('FSUB'); a.op('GSTORE', G_HZ)
a.op('GLOAD', G_HX); a.op('GLOAD', G_OZ); a.op('FMUL'); a.op('GLOAD', G_HZ); a.op('GLOAD', G_OX); a.op('FMUL'); a.op('FSUB'); a.op('GSTORE', G_C)
a.op('GLOAD', G_HX); a.op('GSTORE', G_OX); a.op('GLOAD', G_HZ); a.op('GSTORE', G_OZ)
a.op('GLOAD', G_HV); a.jump('JNZ', 'hv'); a.pushf(0.0); a.op('GSTORE', G_C); a.label('hv'); a.pushi(1); a.op('GSTORE', G_HV)
a.op('GLOAD', G_PRB); a.jump('JZ', 'nonose')
a.op('GLOAD', G_A + 1); a.op('GLOAD', G_P + 1); a.op('FSUB'); a.pushf(10.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JNZ', 'nonose')
once('tnose', 'V75 probe held: nose off level by over 0.1 (pitch follows)')
a.label('nonose')
a.op('GLOAD', G_C); a.op('GLOAD', G_C); a.op('FMUL'); a.pushf(1 / 0.002 ** 2); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JNZ', 'noyaw')
# (test 40: the turn clip no longer starts from a heading change: aiming up / down changed the heading a little)
a.op('GLOAD', G_PRB); a.jump('JZ', 'hnp'); once('thp', 'V75 heading changed while a probe button was held'); a.jump('JMP', 'noyaw')
a.label('hnp')
once('th0', 'V75 heading changed')
a.label('noyaw')
# ahead / back
pressed('vultureFwd', 'nofwd'); once('tf1', 'V75 vultureFwd seen')
a.pushi(1); a.op('GSTORE', flag('rules')); push(1.0, 0.0, WALK); want(1); a.jump('JMP', 'side')
a.label('nofwd')
pressed('vultureBack', 'nob1'); a.jump('JMP', 'back')
a.label('nob1')
pressed('vultureAny', 'noany'); once('tb1', 'V75 vultureAny seen')
a.label('back')
a.pushi(1); a.op('GSTORE', flag('rules')); push(1.0, 0.0, -WALK); want(1)
a.label('noany')
# side steps
a.label('side')
pressed('vultureRight', 'noright'); once('tside', 'V75 vultureRight seen'); push(0.0, -1.0, SIDE); a.jump('JMP', 'sidew')
a.label('noright')
pressed('vultureSide', 'turn'); once('tb2', 'V75 vultureSide seen'); push(0.0, 1.0, SIDE)
a.label('sidew')
a.op('GLOAD', G_WANT); a.jump('JNZ', 'held'); want(3); a.jump('JMP', 'held')
# turning on the spot
a.label('turn')
a.op('GLOAD', G_TT); a.pushi(TURN_TICKS); a.op('EQ'); a.jump('JNZ', 'held')     # the turn clip stays TURN_TICKS ticks after the last change
a.op('GLOAD', G_TT); a.pushi(1); a.op('ADD'); a.op('GSTORE', G_TT)
a.op('GLOAD', G_WANT); a.jump('JNZ', 'held'); want(2)
# pinned to the ground: softer while it moves
a.label('held')
# test 41: anchor. Without a walk or side push the droid is held at the place where it stood (aiming made it drift):
# velocity = -5 * offset - 30 * (offset change of this tick), level only
a.op('GLOAD', G_WANT); a.pushi(1); a.op('EQ'); a.jump('JNZ', 'anoff')
a.op('GLOAD', G_WANT); a.pushi(3); a.op('EQ'); a.jump('JNZ', 'anoff')
load(G_VEH, 5); a.native('propGetPos'); store(G_P, 3)
a.op('GLOAD', G_AN); a.jump('JNZ', 'anon')
a.pushi(1); a.op('GSTORE', G_AN); a.op('GLOAD', G_P); a.op('GSTORE', G_AX); a.op('GLOAD', G_P + 2); a.op('GSTORE', G_AZ)
a.pushf(0.0); a.op('GSTORE', G_DX); a.pushf(0.0); a.op('GSTORE', G_DZ); once('tanch', 'V75 anchor set')
a.label('anon')
a.op('GLOAD', G_P); a.op('GLOAD', G_AX); a.op('FSUB'); a.op('GSTORE', G_EX)
a.op('GLOAD', G_P + 2); a.op('GLOAD', G_AZ); a.op('FSUB'); a.op('GSTORE', G_EZ)
for e in (G_EX, G_EZ):
    a.op('GLOAD', e); a.op('GLOAD', e); a.op('FMUL'); a.pushf(400.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JZ', 'drift')
a.jump('JMP', 'nodrift'); a.label('drift'); once('tdrift', 'V75 over 5 cm off the anchor'); a.label('nodrift')
def spring(e, d):          # -3 * e - 15 * (e - d) (test 41 had -5 / -30: aiming felt irregular)
    a.op('GLOAD', e); a.pushf(-3.0); a.op('FMUL'); a.op('GLOAD', e); a.op('GLOAD', d); a.op('FSUB'); a.pushf(15.0); a.op('FMUL'); a.op('FSUB')
spring(G_EZ, G_DZ); a.pushf(0.0); spring(G_EX, G_DX); load(G_VEH, 5); a.native('propAddVelocity')
a.op('GLOAD', G_EX); a.op('GSTORE', G_DX); a.op('GLOAD', G_EZ); a.op('GSTORE', G_DZ)
a.jump('JMP', 'anend')
a.label('anoff'); a.pushi(0); a.op('GSTORE', G_AN)
a.label('anend')
a.op('GLOAD', G_ROT); a.jump('JZ', 'norot'); once('trot', 'V75 turning or aiming: firm hold'); a.jump('JMP', 'firm')
a.label('norot')
a.op('GLOAD', G_WANT); a.pushi(1); a.op('EQ'); a.jump('JNZ', 'soft')
a.op('GLOAD', G_WANT); a.pushi(3); a.op('EQ'); a.jump('JNZ', 'soft')
a.label('firm')
a.pushf(0.0); a.pushf(-1.5); a.pushf(0.0); load(G_VEH, 5); a.native('propAddVelocity'); a.jump('JMP', 'clip')
a.label('soft')
a.pushf(0.0); a.pushf(-0.3); a.pushf(0.0); load(G_VEH, 5); a.native('propAddVelocity')
# clips: start on a change, start a moving clip again when its length has passed
a.label('clip')
from vclips import clips, FINE, FSTEP, COARSE, CSTEP
KEYS = {(kind, idx): mapkey for kind, idx, sinp, folder, info, mapkey in clips()}
LEN = {1: ('walk', 5.04), 2: ('turn', 5.4), 3: ('side', 5.04)}
def level(g, off, step):
    """nearest level index of sin(pitch) + off: F2I((sin + half range + half step + off) / step)"""
    a.op('GLOAD', G_SIN); a.pushf(-((FINE // 2) * FSTEP + step / 2 + off)); a.op('FSUB'); a.pushf(1 / step); a.op('FMUL'); a.op('F2I'); a.op('GSTORE', g)
level(G_LF, 0.0, FSTEP)
# coarse level with hysteresis: stay while the pitch is within 3/4 of a step of the current level
for k, off in enumerate((-CSTEP / 4, CSTEP / 4)):
    level(G_LC, off, CSTEP); a.op('GLOAD', G_LC); a.op('GLOAD', G_CC); a.op('EQ'); a.jump('JNZ', 'ckeep')
level(G_LC, 0.0, CSTEP); a.op('GLOAD', G_LC); a.op('GSTORE', G_CC); once('tlevc', 'V75 coarse pitch level changed')
a.label('ckeep')
a.op('GLOAD', G_WANT); a.jump('JNZ', 'moving')
a.op('GLOAD', G_ANIM); a.pushi(NONE); a.op('EQ'); a.jump('JZ', 'norise')          # walk mode starts: the head comes out
a.pushi(RISE); a.op('GSTORE', G_ANIM); play('vrise00'); once('trise', 'V75 head rises'); a.jump('JMP', 'tend')
a.label('norise')
a.op('GLOAD', G_ANIM); a.pushi(RISE); a.op('EQ'); a.jump('JZ', 'risen')
a.native('getGameTime'); a.op('GLOAD', G_T0); a.op('FSUB'); a.pushf(1.0 / 0.45); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JNZ', 'tend')
a.label('risen')
a.op('GLOAD', G_ANIM); a.pushi(LANDC); a.op('EQ'); a.jump('JZ', 'landc')
a.native('getGameTime'); a.op('GLOAD', G_T0); a.op('FSUB'); a.pushf(1.0 / 1.05); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JNZ', 'tend')
a.label('landc')
a.op('GLOAD', G_ANIM); a.op('GLOAD', G_LF); a.op('EQ'); a.jump('JNZ', 'tend')
a.op('GLOAD', G_LF); a.pushi(FINE // 2); a.op('EQ'); a.jump('JNZ', 'lev0'); once('tlev', 'V75 stand clip of a pitched level wanted'); a.label('lev0')
for f in range(FINE):
    a.op('GLOAD', G_LF); a.pushi(f); a.op('EQ'); a.jump('JZ', 'sf%d' % f)
    a.pushi(f); a.op('GSTORE', G_ANIM); play(KEYS['stand', f])
    a.jump('JMP', 'tend')
    a.label('sf%d' % f)
a.jump('JMP', 'tend')                                                     # pitch outside the levels: keep the last clip
a.label('moving')
for n, (kind, length) in LEN.items():
    a.op('GLOAD', G_WANT); a.pushi(n); a.op('EQ'); a.jump('JZ', 'cn%d' % n)
    a.op('GLOAD', G_CC); a.pushi(100 * n); a.op('ADD'); a.op('GLOAD', G_ANIM); a.op('EQ'); a.jump('JZ', 'cs%d' % n)
    a.native('getGameTime'); a.op('GLOAD', G_T0); a.op('FSUB'); a.pushf(1.0 / length); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JNZ', 'tend')
    once('tloop%d' % n, 'V75 clip %s started again after its length' % kind)
    a.label('cs%d' % n)
    if n == 1: once('tplay', 'V75 walk clip started')
    for c in range(COARSE):
        a.op('GLOAD', G_CC); a.pushi(c); a.op('EQ'); a.jump('JZ', 'c%d_%d' % (n, c))
        a.pushi(100 * n + c); a.op('GSTORE', G_ANIM); play(KEYS[kind, c])
        a.jump('JMP', 'tend')
        a.label('c%d_%d' % (n, c))
    a.jump('JMP', 'tend')
    a.label('cn%d' % n)
a.jump('JMP', 'tend')
a.label('flying')
gunsoff('f')
a.op('GLOAD', G_LIFT); a.pushi(90); a.op('EQ'); a.jump('JZ', 'lifting')
allow('vehicleLand', 1)
probe('f', 'in flight')
# test 46: wings of the PLAYER's droid in flight are driven here. The game starts its own "takeoff" clip for a player only
# when the ship leaves the hangar region / has enough free height, and never while a clip is busy (0x801e1b40). So: over
# 8 m/s the script plays "takeoff" itself, then replays the static flight pose vflight00 every tick (always busy = the
# game never starts its clip late), until Triangle: then "landing" is played once and the script lets go.
a.op('GLOAD', G_TO); a.jump('JNZ', 'to1')
load(G_VEH, 5); a.native('propGetSpeedBF'); a.pushf(1.0 / 8.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JNZ', 'toend')
play('takeoff'); a.pushi(1); a.op('GSTORE', G_TO); once('tto1', 'V75 over 8 m/s: take-off clip started by script'); a.jump('JMP', 'toend')
a.label('to1')
a.op('GLOAD', G_TO); a.pushi(1); a.op('EQ'); a.jump('JZ', 'to2')
a.native('getGameTime'); a.op('GLOAD', G_T0); a.op('FSUB'); a.pushf(1.0 / 2.05); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JNZ', 'toend')
a.pushi(2); a.op('GSTORE', G_TO); once('tto2', 'V75 flight pose held by script')
a.label('to2')
a.op('GLOAD', G_TO); a.pushi(2); a.op('EQ'); a.jump('JZ', 'toend')
a.pushi(1); a.string('vflight00'); a.native('StringToChar16'); load(G_VEH, 5); a.native('BFShipPlayAnim')
a.op('GLOAD', G_TO); a.pushi(3); a.op('EQ'); a.jump('JZ', 'toend')
a.native('getGameTime'); a.op('GLOAD', G_T0); a.op('FSUB'); a.pushf(1.0 / 8.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JNZ', 'toend')
a.pushi(0); a.op('GSTORE', G_TO); once('tto4', 'V75 no landing 8 s after the landing clip: wings level again')
a.label('toend')
a.op('GLOAD', flag('cross')); a.jump('JZ', 'nox'); a.op('GLOAD', G_A); a.jump('JNZ', 'nox')
# test 48 (Mitori 22:00: the scripted landing of test 47 was unstable): Cross in flight = the game's OWN landing through the new
# pad rule vehicleLand-2 (faceCross, vehflying); the script only arms G_LAND like Triangle and walk mode starts once the game
# says landed. Slower than 10 m/s (hover after the lift) Cross still goes straight to walk mode, as since test 20.
load(G_VEH, 5); a.native('propGetSpeedBF'); a.pushf(0.1); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JZ', 'xfast')
once('tslow', 'V75 cross in flight under 10 m/s: walk mode'); a.native('getGameTime'); a.op('GSTORE', G_XT)
a.pushi(NONE); a.op('GSTORE', G_ANIM)
a.op('GLOAD', G_TO); a.jump('JZ', 'xnoclip')
a.pushi(LANDC); a.op('GSTORE', G_ANIM); play('landing')                  # wings back to standing (1 s), then the stand clips
a.label('xnoclip')
for g in (G_FLY, G_LIFT, G_LAND, G_HV, G_TO): a.pushi(0); a.op('GSTORE', g)
once('tback', 'V75 cross in flight: walk mode again'); a.jump('JMP', 'tend')
a.label('xfast')
once('tlow', 'V75 cross in flight: native landing asked, exit switched off'); bail(0); a.pushi(2); a.op('GSTORE', G_LAND); a.native('getGameTime'); a.op('GSTORE', G_XL); a.jump('JMP', 'notri')     # test 51: no landing clip at the press (the game may refuse the landing: wings stood up in flight, Mitori 22:18)
a.label('nox')
pressed('faceTriangle', 'notri'); once('tri', 'V75 triangle in flight'); bail(1)
a.pushi(1); a.op('GSTORE', G_LAND); a.native('getGameTime'); a.op('GSTORE', G_XL)
a.label('notri')
# test 52: the landing clip starts when the droid really comes down after a landing press (Cross or Triangle): within 4 s of
# the press, 12 ticks in a row losing over 1 cm of height. A refused landing changes nothing (Mitori 22:18 / 22:21).
load(G_VEH, 5); a.native('propGetPos'); store(G_P, 3)
a.op('GLOAD', G_P + 1); a.op('GLOAD', G_LY2); a.op('FSUB'); a.op('GSTORE', G_R); a.op('GLOAD', G_P + 1); a.op('GSTORE', G_LY2)
# test 53 (Mitori 22:26: wings must NEVER stand up in flight when landing is not allowed): the descent alone is not enough.
# BFShipHasLanded(ship) ("has the ship landed or has the player aborted") is read in plain flight (G_BV) and the clip
# may start only once its value has CHANGED after a landing press. If the native never changes, the clip waits for the ground.
a.op('GLOAD', G_LAND); a.jump('JNZ', 'bvarmed')
load(G_VEH, 5); a.native('BFShipHasLanded'); a.op('GSTORE', G_BV)
a.op('GLOAD', G_BV); a.jump('JZ', 'bv0'); once('tbv1', 'V75 BFShipHasLanded is TRUE in plain flight'); a.jump('JMP', 'nodesc')
a.label('bv0'); once('tbv0', 'V75 BFShipHasLanded is FALSE in plain flight'); a.jump('JMP', 'nodesc')
a.label('bvarmed')
a.op('GLOAD', G_TO); a.pushi(2); a.op('EQ'); a.jump('JZ', 'nodesc')
load(G_VEH, 5); a.native('BFShipHasLanded'); a.op('GLOAD', G_BV); a.op('EQ'); a.jump('JNZ', 'nodesc')
once('tbvc', 'V75 BFShipHasLanded changed after a landing press')
a.native('getGameTime'); a.op('GLOAD', G_XL); a.op('FSUB'); a.pushf(0.25); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('EQ'); a.jump('JZ', 'nodesc')
a.op('GLOAD', G_R); a.pushf(-100.0); a.op('FMUL'); a.op('F2I'); a.pushi(0); a.op('GT'); a.jump('JNZ', 'desc')
a.pushi(0); a.op('GSTORE', G_DC); a.jump('JMP', 'nodesc')
a.label('desc')
a.op('GLOAD', G_DC); a.pushi(1); a.op('ADD'); a.op('GSTORE', G_DC)
a.op('GLOAD', G_DC); a.pushi(12); a.op('EQ'); a.jump('JZ', 'nodesc')
play('landing'); a.pushi(3); a.op('GSTORE', G_TO); a.pushi(0); a.op('GSTORE', G_DC); once('tdesc', 'V75 coming down after a landing press: landing clip started')
a.label('nodesc')
a.op('GLOAD', G_LAND); a.pushi(2); a.op('EQ'); a.jump('JZ', 'nob0'); bail(0); a.label('nob0')      # Cross landing: exit stays off every tick
a.op('GLOAD', G_LAND); a.jump('JZ', 'tend')
load(G_VEH, 5); a.native('HasFlyingVehicleLanded'); a.jump('JZ', 'tend')
a.pushi(NONE); a.op('GSTORE', G_ANIM)
a.op('GLOAD', G_TO); a.pushi(3); a.op('EQ'); a.jump('JZ', 'lnot3'); a.pushi(LANDC); a.op('GSTORE', G_ANIM); a.label('lnot3')     # landing clip already running: let it end
a.op('GLOAD', G_TO); a.pushi(2); a.op('EQ'); a.jump('JZ', 'lnoclip')     # wings still level: they stand up now, on the ground
a.pushi(LANDC); a.op('GSTORE', G_ANIM); play('landing')
a.label('lnoclip')
for g in (G_FLY, G_LIFT, G_LAND, G_HV, G_TO): a.pushi(0); a.op('GSTORE', g)
once('again', 'V75 landed: walk mode again')
a.jump('JMP', 'tend')
a.label('lifting')
a.op('GLOAD', G_LIFT); a.pushi(1); a.op('ADD'); a.op('GSTORE', G_LIFT)
once('lift', 'V75 lifting')
probe('l', 'during the lift')
a.pushf(0.0); a.pushf(0.5); a.pushf(0.0); load(G_VEH, 5); a.native('propAddVelocity')
a.label('tend'); a.op('POPN', 5); a.op('RET')
open(sys.argv[1], 'wb').write(a.build()); print('written', sys.argv[1])
