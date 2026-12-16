# Installation

Needs Star Wars Battlefront III PC **0.6.1** or later.

## With the manager (recommended)

1. Download `vulture-droid-walker-<version>.zip` from the repository's latest release. Do not unzip it.
2. Start `BattlefrontIII.exe` (the manager) and open **Mods**.
3. **Installed > Install from file**, pick the zip.
4. Make sure **Vulture Droid Walker** is ticked, then start the game.

## By hand

1. Unzip the release into a new folder `Addon\Vulture Droid Walker\` next to `BattlefrontIII.exe`, so that the folder
   holds `mod.json` and `assets\`.
2. A mod folder copied in by hand is on. Start the game.

## Checking that it loaded

Open `log.txt` next to the exe after playing. Near the top, the lines starting with `[mods]` / `(mod1)` list the mods
the game loaded and how many files each one changed. Vulture Droid Walker should be listed as on.

## Switching it off, updating, removing

- Switch off: untick it under **Mods > Installed** (nothing is deleted). Changes apply at the next start of the game.
- Update: install the newer zip the same way; your on / off choice and order are kept.
- Remove: delete its folder in `Addon\`.

## Upgrading from the test builds

If you had the two earlier test mods, **delete** `Addon\vulture_droid\` and `Addon\vulture_walk_test\` (or switch both
off) before playing with Vulture Droid Walker: they replace the same game files.

## Other mods

The mod replaces `templates.war`, `vehicle_descriptions.war`, `guninfomgr.war` and `make_all_anims.war`. Another mod that
replaces one of these files cannot be used at the same time; the manager warns you when two mods share files, and the
one higher in the Installed list wins.
