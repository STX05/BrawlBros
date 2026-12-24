# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Brawl Bros: a 1-on-1 fighting game in Godot 4.8 (GL Compatibility) and typed GDScript, with nine fighters. It started in 2D and was ported to 3D; the 2D version was deleted on 2026-12-23 and lives only in the git history (commit d5f6180).

## Rules

- **Some files look like 2D leftovers but are in use.** `scripts/fighter` holds the controllers that the 3D ones extend, and `FighterSprite`, which the character select screen plays idle animations with. `scripts/arena/backdrop.gd` and `scenes/arena/backdrop.tscn` are that screen's background. The file names of the pictures in `assets/processed/fx` pick the 3D effect scenes. The `.tres` files refer to the sprite sheets.
- **Never modify the supplied art**: `assets/models/<Name>/<Name>.glb` (and its textures), `assets/people`, `assets/Sources`, and the `.png` sheets directly in `assets/`. `*_rigged.glb` files are generated; change the tools, not the output.
- The user usually has the Godot editor open. Stop only processes you started, by process id, never by name.
- Do not commit or push unless the user asks.

## Commands

PowerShell, from the project root. Godot is not on the PATH:

```powershell
$godot = "$env:USERPROFILE\Downloads\Godot_v4.8-stable_win64.exe\Godot_v4.8-stable_win64_console.exe"

# After adding a class_name script or any asset; headless runs fail to find them otherwise
& $godot --headless --path . --import

# One part of the 3D tests (exit code = failed checks, last line is "RESULT passed=… failed=…")
& $godot --headless --path . --fixed-fps 60 res://tests/smoke_test_3d.tscn -- only=heights

# One part for some fighters only: roster numbers, for the parts models, moves, sounds and ai
& $godot --headless --path . --fixed-fps 60 res://tests/smoke_test_3d.tscn -- only=moves ids=4

# Win rates, computer against computer; only=4 plays just that fighter's pairings
& $godot --headless --path . --fixed-fps 60 res://tests/balance_3d.tscn -- shard=0/8 rounds=2 seed=1 only=4
```

- Test parts: `models controls steps moves directions heights ultimate combat floor rounds stages sounds ai menus`. Without `only=` all of them run one after another, which is slow. For the full suite, start one process per part, at most 8 at once, and split `models`, `moves`, `sounds` and `ai` by `ids`.
- Roster numbers: 0 Samurai/Ninja, 1 Wrestler, 2 Elemental User, 3 Soldier, 4 Mo, 5 Belal, 6 Sami, 7 Rabaa, 8 AbuMeshal (`Game.ROSTER_PATHS`).
- For balance, run all shards of a split in parallel and add up their JSON. Win rates from a few dozen rounds are mostly noise; compare changes over about 300 rounds per fighter.
- To look at something, `tests/strip_3d.tscn` plays scripted inputs and saves chosen frames as one picture. It needs a window (no `--headless`); its arguments are described at the top of `tests/strip_3d.gd`.

- To find stutters in the menus, run `res://tests/hitches.tscn` in a window, without `--headless` and `--fixed-fps`. It clicks through all the screens and prints the longest frame the player sees after each action.

## Architecture

**Data drives the fighters.** `FighterData` (`assets/fighters/<id>.tres`) holds stats and `MoveData`; `FighterLook3D` (`assets/fighters/3d/<id>.tres`, same file name) adds the rest: model, held items, effects, the ultimate, the four direction moves and which skill is homing. New moves or values for one fighter belong in the look; rules and numbers that are the same for everyone are constants in `Fighter3D`, `Match3D` and `FightCamera3D`.

**Units.** All data is in 2D pixels with y pointing down; the 3D world is in metres with y up. `WorldScale` is the only place that converts (`M = 0.0075`).

**Move timing comes from the `AnimClip`s.** `active_steps`, `spawn_steps` and `lunge_steps` count frames of the move's `AnimClip`, so its `fps` sets the speed of the move. `FighterModel3D` counts those steps and plays the matching skeletal clip; `Fighter3D` advances both once per physics tick, so hitstop freezes both. The clips are only for show: nothing in the rules may read a bone. Clips are found by name: `Fighter3D.clip_name_of` turns "Tide & Ember Kick" into `tide_ember_kick`, and each attack also has `_upper` and `_lower` versions. Renaming a move therefore means rebuilding its clips.

**Drawing between ticks.** The rules run at 60 ticks a second and physics interpolation draws fighters, projectiles and the camera in between; everything else is switched off in `Game`. `FighterModel3D._process` does the same for the pose, and carries pose and speed over from one clip to the next (`SETTLE_FOR` sets how fast). After moving a fighter or the camera somewhere at once, call `reset_physics_interpolation()`.

**Fight flow.** `Match3D` spawns the fighters, runs rounds, training mode and the ultimate's cutscene, and creates projectiles and effects from fighter signals. `Fighter3D` is the state machine and holds the combat rules (`receive_hit`, `_defend`). It only reads a `FighterController`, which is `PlayerController3D`, `AIController3D`, or the idle base class for the training dummy.

**Fighting off the line.** Fighters can sidestep, so "left/right" is not the x axis. Each has a `heading`; one `FightAxis` is shared by both fighters and the camera, which orbits to keep them side by side. `facing` (1/-1) only means the side of the screen.

**Stuns.** Light and heavy attacks stun on the third clean hit in a row, everything else at once. A special or ultimate that begins while the opponent is stunned catches them (`Fighter3D._catching`): the stun lasts until it has struck, melee closes the distance, and shots start or land where they stand. A press of either is kept while the opponent is stunned and cancels any attack.

**Heights.** Attacks are upper, middle or lower (`HitHeight`), chosen by the direction held. Its header lists what blocks or avoids each.

**Stages.** `Game.STAGES` lists them and character select picks one (`Game.stage`); `Match3D` adds the scene. A stage's root is an `Arena3D`: everything that can stand between the camera and the fighters goes under its `yard`, and `lights` turns with the view. It needs a floor with collision, and no walls: fighters stay within 7.3 m of the middle by themselves. Both are modelled in Blender (see below); the scene holds the exported `.glb` as `Stage`, whose `Yard` is the `yard`. The `.glb` carries no materials of its own: its `.import` file replaces them by name with the `.tres` files in `assets/3d/courtyard` and `assets/3d/cage`. All props of a stage share one atlas and `stage.gdshader` (glow mask in the alpha of the colours), so a prop is one draw. `Cage3D` only fills the stands: 3D people beside the fence, flat pictures behind. The test part `stages` has the budgets for draws and triangles.

**Sounds.** Found by name, like clips: `assets/audio/moves/<fighter>/<clip name>.ogg` is the swing or cast, `_shot` a projectile leaving, `_hit` the impact; ultimates are `ultimate_pose` and `ultimate`. A move without its files is silent, so renaming a move means renaming its sounds. `FightSounds` (in the match scene) plays them from signals of `Fighter3D` and `Projectile3D`; the autoload `Sfx` does the menus and the volume. All of it goes through the bus `SFX`. `tools/sfx/recipes.py` says what each sound is mixed from and how loud it is, `build.py` makes the files; change those, not the `.ogg` files. The downloaded sources are not in the project (`assets/audio/CREDITS.md`).

**Loading.** Nothing may load a fighter's look (`FighterLook3D`) in a menu: it brings the whole 3D model along and takes a third of a second. What a menu needs of it is repeated in `FighterData` (`ultimate_name`; the `models` test compares them). Change screens only with `Game.go_to`, which hides the building of the new one behind a black curtain. `Game` loads all screens and stages in the background and keeps them; the two chosen fighters follow once character select has had no input for half a second.

**Main menu.** The picture is `assets/Sources/Main menu/Main_menu.jpeg` itself, logo included. 

**Buttons and panels.** Everything comes from the user's templates in `assets/Sources` (`Main menu/Buttons.png`, `General`, `Selection`). `tools/menu_art.gd` cuts them up, takes out their sample texts and writes the pictures in `assets/ui`; change it, not the pictures. `game_theme.tres` puts them on the controls: plain `Button` and `PanelContainer`, and the variations `MainButton`, `MainButtonRed`, `MainButtonQuit`, `ToggleButton`, `CardButton`, `StageButton`, `ArrowButton`, `PlateButton`, `HeadingLabel` and `SmallText`. Its style boxes are `TemplateBox`es, which stretch a picture only between the given cuts. New pictures need mipmaps, and a screen's root `texture_filter = 4`. The autoload `ButtonMotion` animates every button that is hovered or has the focus and lets the mouse take the focus; `Game` adds player 1's direction keys to the `ui_*` actions. On a new screen, check that the keys reach every button (`_unreachable()` in the smoke test).

## Changing animations or move timing

Rigs and clips are generated by Python in `tools/rig3d` (`clips*.py` hold the poses, keyed in steps of the move; `motion.py` decides how the body flows between them). Clips are baked at 60 frames a second, which has to match `animation/fps` in the `*_rigged.glb.import` files. After changing a move's name, `fps`, frames or steps, or a clip, run in this order:

```powershell
& $godot --headless --path . --script tools/rig3d/export_timings.gd -- tools/rig3d/timings.json
python tools/rig3d/build.py mo          # names, or none for everyone; writes <name>_rigged.glb
& $godot --headless --path . --import
```

The models of Mo, Belal, Sami, Rabaa and AbuMeshal (`<Name>2.glb`) came without colours. `python tools/rig3d/paint/paint.py [names]` colours them first (about a minute each, needs Blender; `BLENDER` overrides its path) and writes `tools/rig3d/paint/painted/<name>.glb`, which `build.py` reads. The front is the character's drawing in `assets/people`. At the sides and back every part gets the plain colour of its material: `paint/materials.py` says where the drawing shows each material and, in `rules()`, where hair, collars, hems and straps are out of the artist's sight. For a changed model, measure those again and pin its face in `paint/faces.py`. Of the skeletons in those files only the head weights are used, so that jaws do not bend with the neck. Afterwards also run `tools/bake_sprites.gd -- <id>` for the picture on character select.

`build.py` needs numpy and scipy, which the system Python does not have; use a virtual environment outside the project. The elemental fighter is called `element` here and `elemental` in the data.

Projectile and effect pictures in `assets/processed/fx` are photographed from the 3D effect scenes by `tools/bake_sprites.gd`. Make and import the picture before a `.tres` refers to it.

## Changing the stages

`tools/stages` builds them in Blender: `courtyard.py` and `arena.py` model the props, bake their procedural materials into the atlas and write `<name>.blend` and the `.glb`; `surfaces.py` renders the pictures that repeat (paving, concrete) and the cut-outs (blossom, crowd); `kit.py` has the shapes, materials and baking. Import afterwards.

```powershell
$blender = "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe"
& $blender --background --factory-startup --python tools/stages/courtyard.py            # -- draft: small, grainy atlas; -- quick: keep the atlas
& $blender --background --factory-startup --python tools/stages/surfaces.py -- paving
& $blender --background tools/stages/courtyard.blend --python tools/stages/export.py    # after editing the .blend by hand
```

Building again overwrites edits made by hand in the `.blend`. Keep the names of materials, of the empties `Yard`, `Ground` and `Library`, and of props that the scenes or `Cage3D` look for (`Lantern1`, `Stand1`, `Fence1`, `Post1` ...). Atlas pictures need `fix_alpha_border` off, or Godot repaints everything that does not glow. The pictures on character select (`assets/ui/stage_*.png`) are screenshots; take them again after a visible change.

## Working in parallel (subagents)

- Give each agent its own files. Two agents must not edit the same file at the same time; `fighter_3d.gd`, `smoke_test_3d.gd`, `project.godot` and `timings.json` are the usual collisions. Work on different fighters splits well: `<id>.tres` in both folders is one fighter's.
- Only one agent at a time runs `--import`, `export_timings.gd` or `build.py`; they write shared output. Agents that edit data leave this to the main session, which runs it once at the end.
- Agents run only the test parts that cover their change. The main session runs the full suite after everything is merged.
- Write logs, screenshots and scratch scripts outside the project, because Godot imports whatever it finds inside.
- An agent's report lists the files it changed, the tests it ran with their results, and anything left undone.
