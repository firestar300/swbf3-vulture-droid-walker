# Releasing a version

1. Raise `version` in `mod/mod.json` (for example `1.0.1`) and add a `## 1.0.1` section at the top of `CHANGELOG.md`.
2. Commit, then tag and push:

   ```sh
   git tag v1.0.1
   git push origin main v1.0.1
   ```

3. The **Release** workflow (`.github/workflows/release.yml`) checks `mod.json` (the tag must match its version),
   refuses files the game's manager does not accept (programs, scripts), zips `mod.json` + `assets/` as
   `vulture-droid-walker-<version>.zip`, writes its SHA-256, and publishes a GitHub release with the zip, the checksum,
   the mod picture and the changelog section as notes.

Run it by hand from the Actions tab to only build the zip (kept as a workflow artifact).

## Sharing in the game's mod list

The manager's **Mods > Browse** list is the public repository `xbenjames/SWBF-PC-Mods`. To be listed, submit the
release zip and `images/1.jpg` there (Issues > Submit a mod) with the same mod id, `vulture-droid-walker`. Never change
the id: it is how updates find the mod. Pictures: 16:9, 1920x1080 or 1280x720, `.jpg` or `.png`, under 2 MB.
