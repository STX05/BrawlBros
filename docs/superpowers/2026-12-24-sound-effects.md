# Sound effects

**Why:** the game was silent. Every hit, special and ultimate of every fighter should have a sound that fits it.
Agreed on 2026-12-24.

## Rules
- Style: punchy and slightly exaggerated, like an arcade fighter. No meme sounds, no music, no voices.
- Every move has a swing (or cast) and, if it can hit, an impact. Moves that fire something also have a shot.
- Every ultimate has a build-up for its cutscene and a strike of its own.
- Shared: block, fall, sidestep, jump, landing, Rising Kick, round start, menu buttons.
- `death.mp3` plays on a K.O. It was supplied and is not changed. `select.mp3` rang too much for picking a fighter;
  `common/pick.ogg`, a low thump, took its place.
- The options panel has a volume slider; it is remembered in `user://settings.cfg`.
- Only CC0 sources, listed in `assets/audio/CREDITS.md`.

## Approach
Sounds are found by name, like clips and effects: `assets/audio/moves/<fighter>/<clip name>[_shot|_hit].ogg`. The swing
starts one step before the move can hit and a shot when the projectile appears, so timing follows the move data.
`FightSounds` (a node of the match) listens to signals of the fighters and projectiles; the autoload `Sfx` does menus and
volume. `tools/sfx/build.py` mixes the files from the downloaded sources and evens out their loudness.

Alternatives: sound fields in all 18 data files (more to keep in step, nothing gained), or one player node per fighter
that calls the sounds itself (would mix sound into the fight rules).

## Tasks
1. Recipes and build script. 2. Test part `sounds`. 3. Signals, `FightSounds`, `Sfx`, volume slider.
4. Check loudness and timing in a recorded fight. 5. Whole suite.
