# How it works

The PC port loads a mod's files instead of the game's own files at the same paths. The mod holds no program: everything
is game data and one game script. All paths below are under `mod/assets/bf/`.

## Files

| File | What changed |
|---|---|
| `embed_wi_v4/data/bf/templates.war` | `cis_droidfighter` gets a script component (`vulture_walk.vms`); its animation map `am_droidfighter` gets the walk-mode clips; new controller rules for the sticks, the keyboard and the mouse; the hidden gun props used for walk-mode fire (`vulture_gun`, `vulture_tgt`) |
| `omv_v10/vulture_walk.omv` | The walk-mode script (compiled game script, built by `tools/build_script.py`) |
| `embed_wi_v4/data/bf/buildfiles/resfiles/make_all_anims.war` | Registers the 119 new animation clips |
| `anim_wi_v21/vehicles/cis/droidfighter/droidfighter_*_NN/anim.war` | The walk-mode clips: standing (65 pitch levels), walking, side-stepping and turning (17 pitch levels each), flight pose, head rise / fold |
| `anim_wi_v21/vehicles/cis/droidfighter/droidfighter_new_take_off`, `..._new_landing` | Take-off and landing clips with crossed blades when standing and level wings in flight |
| `embed_wi_v4/data/bf/mgrsetup/vehicle_descriptions.war` | Droid physics: take-off clip starts closer to the ground, no vertical take-off thrust at entry |
| `embed_wi_v4/data/bf/mgrsetup/guninfomgr.war` | New gun info `vultureWalkGun` (laser, no AI inaccuracy) for walk-mode fire |
| `ob_wi_v194/vehicles/animated/cis/cis_droidfighter_lod1`, `_lod2` | Far models bind the wing blades like the main model, so far droids fold their blades in flight too |

## Walk mode

A piloted ship in this game never stays landed: it rises into a hover. The script runs on every droid's tick and, for
the player's own droid only, holds it down on the ground with a downward push every tick, blocks the game's throttle
and secondary fire inputs, and moves it itself:

- **Walking and side-stepping**: velocity pushes along the droid's heading, capped.
- **Turning and aiming**: the game ignores look input on a pinned ship, so the script rotates the droid itself.
- **Staying on the ground**: a reference height and a position anchor keep the droid from rising or drifting while it
  turns or aims.
- **Legs**: every leg clip exists once per pitch level with the wing roots turned back, so the legs stay upright while
  the body aims up or down. The script plays the clip that matches the current pitch.
- **Controls**: the pad's own vehicle inputs are switched off with the script function `allowInput`. That does not work
  for keyboard keys (the game reads keys raw in its control mapper), so walk mode also switches the mapper conditions
  `hovering` and `vehflying` off with `SetMapperRule`: every hover and flight control rule of the game then stays quiet.
  The mod's own rules (same names for pad and keyboard, no condition) are read by the script, and its exit rules
  (Triangle / E) use a condition the script switches on in walk mode.
- **Take-off**: Cross releases the hold, allows the game's inputs again, gives back the condition the game had set,
  plays the take-off clip and lifts the droid.
- **Landing into walk mode**: Cross in flight, slow or close to the take-off height, asks the game for its own landing
  and switches walk mode back on when the droid is down.

## Firing in walk mode

The game only lets a ship's own lasers fire in real forward flight, and a data mod cannot change that. Walk-mode fire
therefore uses carried gun props: on the first R2 in walk mode the script spawns four invisible, collision-free gun
turrets under the droid's head and a target far ahead along the aim, and while R2 is held it switches the guns on one
after another and gives them that target. On release they switch off; leaving walk mode or the droid deletes them.
