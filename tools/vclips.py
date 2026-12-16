"""The walk-mode clips of the droid fighter, shared by the clip builder, the register builder, the template builder and the script.
Aiming up / down pitches the whole droid (the crosshair follows the ship), so every clip exists once per pitch level with the
wings turned back by the same angle at their roots: the legs stay upright on the ground while hull and head tilt.
  stand: 65 fine levels   f = 0..64, sin(pitch) = (f - 32) * 0.02      (static pose, changed every tick while aiming)
  walk / turn / side: 17 coarse levels   c = 0..16, sin(pitch) = (c - 8) * 0.08
  rise / fold: one clip each (level droid), played when walk mode starts / when Cross leaves it.
A clip = (kind, level index, sin(pitch), folder name, infoname, animation-map key)."""
FINE, FSTEP, COARSE, CSTEP = 65, 0.02, 17, 0.08
def clips():
    out = [('stand', f, (f - FINE // 2) * FSTEP) for f in range(FINE)]
    for kind in ('walk', 'turn', 'side'): out += [(kind, c, (c - COARSE // 2) * CSTEP) for c in range(COARSE)]
    out += [('rise', 0, 0.0), ('fold', 0, 0.0)]
    out += [('flight', 0, 0.0)]                          # static flight pose = last keys of the take-off clip (test 46)          # level stand pose with the head coming out of / going back into the hull
    return [(k, i, s, 'droidfighter_%s_%02d' % (k, i), 'AN_Vul%s%02d' % (k.capitalize(), i), 'v%s%02d' % (k, i)) for k, i, s in out]
