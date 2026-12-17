# Building the mod files

Everything in `mod/` can be rebuilt from the game's own data with the Python 3 tools in `tools/`. You need the game's
`DATA/files/assets/bf` folder; Pillow is not needed.

`tools/lib/res_mod.py` reads and writes the game's `.war` resource files. The tools find it there by themselves; set
`RES_MOD_DIR` to use another copy. Tools that read the game data directly take `SWBF3_ASSETS` (path of
`DATA/files/assets/bf`).

```sh
GAME=/path/to/SWBF3/DATA/files/assets/bf
cd tools

# walk-mode script
python3 build_script.py out/vulture_walk.omv

# templates.war (droid script component, animation map keys, pad rules, walk-mode guns)
python3 build_templates.py "$GAME/embed_wi_v4/data/bf/templates.war" out/templates.war vulture_walk.vms

# gun info for walk-mode fire (writes out/mgrsetup/guninfomgr.war)
python3 build_mgr.py "$GAME/embed_wi_v4/data/bf" out

# walk-mode animation clips and their registration
python3 build_walk_anims.py "$GAME/anim_wi_v21/vehicles/cis/droidfighter" out/clips
python3 build_animreg.py "$GAME/embed_wi_v4/data/bf/buildfiles/resfiles/make_all_anims.war" <template clip> out/make_all_anims.war

# droid physics, far models
SWBF3_ASSETS="$GAME" python3 build_phys.py out/vehicle_descriptions.war 0.1f takeOffSpeed=0.0f
python3 build_lod.py "$GAME/ob_wi_v194/vehicles/animated/cis" out
```

Copy the outputs to the matching paths under `mod/assets/bf/` (see [How it works](how-it-works.md)). The first three
commands rebuild the shipped `vulture_walk.omv`, `templates.war` and `guninfomgr.war` byte for byte.

Other tools: `omvasm.py` (game script assembler used by `build_script.py`), `omv.py` / `omvdis.py` (script
disassembler), `ctxfuncs.pkl` (the game's script functions), `animfmt.py` / `animwrite.py` (animation format),
`vclips.py` (list of walk-mode clips), `obfmt.py` (model format reader).

The script prints short trace lines to `log.txt` (they look like `Could not find string with enum V110 ...`): they are
the script's debug output and harmless.
