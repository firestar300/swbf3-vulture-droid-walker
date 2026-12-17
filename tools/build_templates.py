"""templates.war: gives cis_droidfighter its own vmcomp (script component) that starts a script when the droid first gets a pilot,
adds the walk-mode control rules and the walk-mode clips to the droid's animation map.
Everything else in the file stays as it is (records are appended)."""
import sys, os
sys.path.insert(0, os.environ.get('RES_MOD_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib')))
import res_mod as R
src, out, script = sys.argv[1:4]
w = R.War(src)
cls, fl = w.decode('cis_droidfighter')
assert cls == 'fighterVehicle' and not any(k == 'vmcomp' for k, t, v in fl)
recs = {'cis_droidfighter.vmcomp': ('vmComp', [('scriptfile', 0x10, script), ('active', 0x10, 'true')]),
        'cis_droidfighter': (cls, fl + [('vmcomp', 0x20, ('ref', 'cis_droidfighter.vmcomp'))])}
# walk-mode inputs: signed stick rules the script can read (pad), W / S (keyboard)
changed = {'cis_droidfighter'}
def add_rules(base, rules):
    c, f = recs[base] if base in recs else w.decode(base)      # a second call for the same mapper adds to the first call's rules
    for n, fields in rules:
        assert not any(k == n for k, t, v in f)
        recs[base + '.' + n] = ('PlayerControlMapperRule', [(k, 0x10, v) for k, v in fields])
        i = min(j for j, (k, t, v) in enumerate(f) if t == 0x20)          # before every other rule: an earlier rule can block its source
        f = f[:i] + [(n, 0x20, ('ref', base + '.' + n))] + f[i:]
    recs[base] = (c, f); changed.add(base)
add_rules('playerInputMapper_PS3_and_360_base', [   # same again under new names and with no condition
    ('vultureFwd', [('source', 'leftStickY'), ('filter', 'kControlMapperFilter_isFloatOverValue 0.3'), ('blockKey', 'FALSE')]),
    ('vultureAny', [('source', 'leftStickY'), ('filter', 'kControlMapperFilter_isFloatOverValueABS 0.3'), ('blockKey', 'FALSE')])])
# 1.1.0: keyboard and mouse. The PC mapper (playerInputMapper_pc) is used while the keyboard / mouse is in use; its rules carry
# the SAME names as the pad rules, so the script reads one name for both. No condition, as the pad rules (blockKey FALSE: on foot
# W / A / S / D and the mouse still move and turn the soldier).
MT, MF = 0.3, 2.0          # mouse thresholds (mouseMoveX / Y per frame; a mouse at rest reports up to about 0.02, so 0.3 ignores it)
FB = [('positiveKey', 'W'), ('negativeKey', 'S')]; LR = [('positiveKey', 'D'), ('negativeKey', 'A')]
def r(fields, flt=None):
    return fields + ([('filter', 'kControlMapperFilter_' + flt)] if flt else []) + [('blockKey', 'FALSE')]
add_rules('playerInputMapper_pc', [
    # test 92: the game's keyboard hover rules (vehicleAccelerate-2 W, vehicleBrake-2 S, vehicleSteerUD-2 W / S) take the ship off:
    # key rules ignore allowInput and cannot be blocked (main.dol 0x8030941c: keys are read raw, no blockKey check). The walk-mode
    # script therefore switches the mapper condition 'hovering' off (SetMapperRule), which silences every hover rule. Exit (E) is then
    # given back by this rule under our own walk-mode condition viewingIonBeam (the ship reads vehicleExit in every state).
    ('vehicleExit-4', [('key', 'E'), ('condition', 'viewingIonBeam'), ('filter', 'kControlMapperFilter_newPress'), ('blockKey', 'FALSE')]),
    ('vultureFwd', r([('key', 'W')])),
    ('vultureBack', r([('key', 'S')])),
    ('vultureAny', r(FB, 'isFloatOverValueABS 0.3')),
    ('vultureRight', r(LR, 'isFloatOverValue 0.3')),
    ('vultureSide', r(LR, 'isFloatOverValueABS 0.3')),
    ('vultureTurnR', r([('source', 'mouseMoveX')], 'isFloatOverValue %g' % MT)),
    ('vultureTurnAny', r([('source', 'mouseMoveX')], 'isFloatOverValueABS %g' % MT)),
    ('vultureTurnFast', r([('source', 'mouseMoveX')], 'isFloatOverValueABS %g' % MF)),
    ('vultureLookU', r([('source', 'mouseMoveY')], 'isFloatOverValue %g' % MT)),
    ('vultureLookAny', r([('source', 'mouseMoveY')], 'isFloatOverValueABS %g' % MT)),
    ('vultureLookFast', r([('source', 'mouseMoveY')], 'isFloatOverValueABS %g' % MF)),
    ('vultureShAny', r([('source', 'mouseButtonLeft')])),                       # fire in walk mode (pad: R2)
    ('vultureCross', r([('key', ' ')])),                                       # take off / land into walk mode (pad: Cross)
    ('vultureTri', r([('key', 'E'), ('condition', 'vehflying')])),             # landing in flight (pad: Triangle)
    ('vehicleLand-3', [('key', ' '), ('condition', 'vehflying'), ('filter', 'kControlMapperFilter_newPress'), ('blockKey', 'FALSE')])])
add_rules('playerInputMapper_PS3_and_360_base', [   # side steps: the left stick's other axis, signed (no condition, as vultureFwd)
    ('vultureRight', [('source', 'leftStickX'), ('filter', 'kControlMapperFilter_isFloatOverValue 0.3'), ('blockKey', 'FALSE')]),
    ('vultureSide', [('source', 'leftStickX'), ('filter', 'kControlMapperFilter_isFloatOverValueABS 0.3'), ('blockKey', 'FALSE')])])
add_rules('playerInputMapper_PS3_and_360_base', [   # right stick, signed, for turning and aiming by script (the game ignores look input on the pinned droid)
    ('vultureTurnR', [('source', 'rightStickX'), ('filter', 'kControlMapperFilter_isFloatOverValue 0.3'), ('blockKey', 'FALSE')]),
    ('vultureTurnAny', [('source', 'rightStickX'), ('filter', 'kControlMapperFilter_isFloatOverValueABS 0.3'), ('blockKey', 'FALSE')]),
    ('vultureTurnFast', [('source', 'rightStickX'), ('filter', 'kControlMapperFilter_isFloatOverValueABS 0.85'), ('blockKey', 'FALSE')]),
    ('vultureLookU', [('source', 'rightStickY'), ('filter', 'kControlMapperFilter_isFloatOverValue 0.3'), ('blockKey', 'FALSE')]),
    ('vultureLookAny', [('source', 'rightStickY'), ('filter', 'kControlMapperFilter_isFloatOverValueABS 0.3'), ('blockKey', 'FALSE')]),
    ('vultureLookFast', [('source', 'rightStickY'), ('filter', 'kControlMapperFilter_isFloatOverValueABS 0.85'), ('blockKey', 'FALSE')])])
add_rules('playerInputMapper_PS3_and_360_base', [   # the pinned droid is "inVehicle" for the mapper: give it look and fire. Added LAST = first rules of the mapper, as in tests 25-30 where the right stick turned the droid
    ('vehicleCameraLR-3', [('source', 'rightStickX'), ('condition', 'inVehicle'), ('blockKey', 'FALSE')]),
    ('vehicleCameraUD-3', [('source', 'rightStickY'), ('condition', 'inVehicle'), ('blockKey', 'FALSE')]),
    ('vehicleShoot-3', [('source', 'triggerR'), ('condition', 'inVehicle'), ('filter', 'kControlMapperFilter_isFloatOverValueABS 0.5'), ('blockKey', 'FALSE')])])
add_rules('playerInputMapper_PS3_and_360_base', [   # test 54: probes on R2, to learn which mapper conditions hold while the droid is pinned
    ('vultureShAny', [('source', 'triggerR'), ('filter', 'kControlMapperFilter_isFloatOverValueABS 0.5'), ('blockKey', 'FALSE')]),
    ('vultureShHov', [('source', 'triggerR'), ('condition', 'hovering'), ('filter', 'kControlMapperFilter_isFloatOverValueABS 0.5'), ('blockKey', 'FALSE')]),
    ('vultureShFly', [('source', 'triggerR'), ('condition', 'vehflying'), ('filter', 'kControlMapperFilter_isFloatOverValueABS 0.5'), ('blockKey', 'FALSE')])])
add_rules('playerInputMapper_PS3_and_360_base', [   # test 92: Triangle exit in walk mode ('hovering' is switched off there, see above)
    ('vehicleExit-4', [('source', 'faceTriangle'), ('condition', 'viewingIonBeam'), ('filter', 'kControlMapperFilter_newPress'), ('blockKey', 'FALSE')])])
add_rules('playerInputMapper_PS3_and_360_base', [   # test 48: Cross in flight = the game's own landing (Triangle = vehicleLand + vehicleExit; Cross = vehicleLand alone)
    ('vehicleLand-2', [('source', 'faceCross'), ('condition', 'vehflying'), ('filter', 'kControlMapperFilter_newPress'), ('blockKey', 'FALSE')])])
# test 57: our own projectile for the scripted shot in walk mode: the game's rocket prop with the conquest laser model
recs['vulture_bolt.render'] = ('proj_rocket.render', [('model', 0x10, 'props/conquest/laser_cis')])
recs['vulture_bolt.tick'] = ('proj_rocket.tick', [('fallTimeBeforeExploding', 0x8, 1.2)])
recs['vulture_bolt'] = ('proj_rocket', [('render', 0x20, ('ref', 'vulture_bolt.render')), ('tick', 0x20, ('ref', 'vulture_bolt.tick'))])
# test 61: the carried gun and its target, both from the CIS cruiser sentry gun
recs['vulture_gun.sensor'] = ('cruiserSentryGunDefault.sensor', [('fieldOfView', 0x8, 80.0)])
recs['vulture_gun.health'] = ('cruiserSentryGunDefault.health', [('fullhealth', 0x8, 100000.0)])
# test 62: bf_mAcc_gun only aims 15 to 165 deg ABOVE the horizon (remote_descriptions.war), so a level target was out of reach
recs['vulture_gun.brain'] = ('cruiserSentryGunDefault.brain', [('canAlwaysSeeDesiredTarget', 0x10, 'true'), ('burstfire', 0x10, 'false'), ('lineTestForTargets', 0x10, 'false')])
# test 64: no rigid bodies on the carried gun and its target (they hit the droid)
for T in ('vulture_gun', 'vulture_tgt'):
    recs[T + '.moving.physics'] = ('cruiserSentryGunDefault.moving.physics', [('useRBs', 0x10, 'false')])
    recs[T + '.moving'] = ('cruiserSentryGunDefault.moving', [('physics', 0x20, ('ref', T + '.moving.physics'))])
# test 65: faster gun (the game's CIS automatic turret gun info: 0.15 s between shots), no bursts with lulls
# test 68: the rate is the length of the gun's fire state (ga_tf.Nfire_0: 0.3 s, two shots): our own state set, four times faster
recs['vulture_ga.Nfire_0'] = ('ga_tf.Nfire_0', [('time', 0x8, 0.075)])
recs['vulture_ga'] = ('ga_tf', [('Nfire_0', 0x20, ('ref', 'vulture_ga.Nfire_0'))])
recs['vulture_gun.remoteGun.gunComponent.anims'] = ('cruiserSentryGunDefault.remoteGun.gunComponent.anims', [('set', 0x10, 'vulture_ga')])
recs['vulture_gun.remoteGun.gunComponent'] = ('cruiserSentryGunDefault.remoteGun.gunComponent', [('gunInfoFromMgr', 0x10, 'vultureWalkGun'), ('anims', 0x20, ('ref', 'vulture_gun.remoteGun.gunComponent.anims'))])     # test 67: the droid fighter's own gun info (Mitori)
recs['vulture_gun.remoteGun'] = ('cruiserSentryGunDefault.remoteGun', [('gunComponent', 0x20, ('ref', 'vulture_gun.remoteGun.gunComponent'))])
recs['vulture_gun'] = ('cis_cruiser_turret', [('aiTargetType', 0x10, ''), ('shouldTargetSpaceCraft', 0x10, 'false'), ('shouldTargetCapitalShips', 0x10, 'false'), ('shouldTargetRemotes', 0x10, 'false'), ('shouldTargetPlayers', 0x10, 'false'), ('soundmap', 0x10, 'sndmap_drdftrw'), ('remoteGun', 0x20, ('ref', 'vulture_gun.remoteGun')), ('moving', 0x20, ('ref', 'vulture_gun.moving')), ('startAngles', 0x40, ('arr', 2, 255, [0.0, 0.0])), ('movementDescription', 0x10, 'bf_mhvAutoTurret'), ('brain', 0x20, ('ref', 'vulture_gun.brain')), ('sensor', 0x20, ('ref', 'vulture_gun.sensor')), ('health', 0x20, ('ref', 'vulture_gun.health'))])
recs['vulture_tgt.health'] = ('cruiserSentryGunDefault.health', [('fullhealth', 0x8, 100000.0)])
recs['vulture_tgt'] = ('cis_cruiser_turret', [('moving', 0x20, ('ref', 'vulture_tgt.moving')), ('startState', 0x10, 'k_state_off'), ('health', 0x20, ('ref', 'vulture_tgt.health'))])
# test 74: own gun info vultureWalkGun and movement vulture_walk_mv (tools/build_mgr.py): no AI miss, no lulls, fast turning
# walk-mode clips: new keys in the droid's animation map (played by the script with BFShipPlayAnim; registered in make_all_anims.war)
c, f = w.decode('am_droidfighter')
assert c == 'am_flyingVehicle' and [k for k, t, v in f] == ['takeoff', 'landing']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vclips import clips
recs['am_droidfighter'] = (c, f + [(mapkey, 0x10, info) for kind, idx, sinp, folder, info, mapkey in clips()]); changed.add('am_droidfighter')     # one clip per kind and pitch level
R.emit(w, recs, [k for k in recs if '.' in k] + [k for k in recs if '.' not in k])
b = w.to_bytes()
# check: every other template decodes as before
w0 = R.War(src); w1 = R.War(b)
for k in recs: assert w1.decode(k) == recs[k], k
n = 0
for p in w0.pidx():
    if p not in changed:
        assert w0.decode(p) == w1.decode(p), p
        n += 1
os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'wb').write(b)
print('written', out, len(open(src, 'rb').read()), '->', len(b), '; %d other templates unchanged' % n)
