# Known issues (1.0.0)

- **Walk-mode fire**: shots come from carried hidden guns, not the droid's own cannons. The rate of fire is lower than
  in flight and shots can stray from the crosshair.
- **Destroyed droid**: the hidden guns are deleted when walk mode ends; if the droid is destroyed while firing, they
  may survive and keep firing for a moment.
- **Landing**: collisions when landing back into walk mode are sometimes wrong.
- **HUD**: the button legend on the left of the HUD does not show the Cross landing.
- **Head**: the droid's head does not rise on a neck in walk mode yet.
- **log.txt**: the script writes debug lines (`Could not find string with enum V75 ...`); they are harmless.
- **Other mods**: the mod replaces `templates.war`; a mod replacing the same file cannot be on at the same time.
- Only tested offline (Instant Action).
