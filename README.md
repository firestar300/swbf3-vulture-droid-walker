# Vulture Droid Walker

A mod for **Star Wars Battlefront III PC** (the PC port, game version 0.6.1 or later) that lets the CIS Vulture droid
walk on its four wing-legs, fight on the ground and take off whenever you want.

![Vulture droid standing in a hangar](images/1.jpg)

- **Walk mode**: climb into a Vulture droid and it stays planted on the ground. Walk, side-step, turn on the spot and aim
  with the sticks, or with W / A / S / D and the mouse; the legs stay on the ground and follow the terrain.
- **Blasters on foot**: R2 (or left click) fires the droid's cannons in walk mode.
- **Take off and land at will**: Cross / Space takes off (the wings unfold into flight position at once); Cross / Space
  again near the ground lands straight back into walk mode, without leaving the cockpit.
- **Film-accurate stance**: parked droids stand with their wing blades crossed, and the wings level out as soon as the
  droid leaves the ground, for AI pilots too.

## Install

Download `vulture-droid-walker-<version>.zip` from the [latest release](../../releases/latest), then in the game's
manager (`BattlefrontIII.exe`) go to **Mods > Installed > Install from file**. Full steps, including a manual install,
in [docs/installation.md](docs/installation.md).

## Documentation

| Page | What is in it |
|---|---|
| [Installation](docs/installation.md) | Installing, switching off, updating, removing |
| [Controls](docs/controls.md) | Every button and key in walk mode and in flight |
| [How it works](docs/how-it-works.md) | Which game files the mod changes and why |
| [Building](docs/building.md) | Rebuilding the mod files from the game data with the tools in `tools/` |
| [Releasing](docs/releasing.md) | Publishing a new version with the release workflow |
| [Known issues](docs/known-issues.md) | What does not work yet |

## Repository layout

```
mod/          the mod exactly as it ships: mod.json + the game files it replaces (zipped by the release workflow)
images/       the mod's picture (16:9) for the mod list
tools/        Python tools that build the mod files from the game's own data
docs/         documentation
.github/      release workflow
```

## Credits

- **Mitori**: mod.
- **KadeFett**: Battlefront III PC port and its mod manager.
- Free Radical Design: original Battlefront III. Star Wars is a trademark of Lucasfilm Ltd.

This is an unofficial, non-commercial fan project.
