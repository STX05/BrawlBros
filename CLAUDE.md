# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Brawl Bros: a 1-on-1 fighting game in Godot 4.8 (GL Compatibility) and typed GDScript, with nine fighters. It started in 2D and was ported to 3D; the 2D version was deleted on 2026-12-23 and lives only in the git history (commit d5f6180).

## Rules

- **Some files look like 2D leftovers but are in use.** `scripts/fighter` holds the controllers that the 3D ones extend, and `FighterSprite`, which the character select screen plays idle animations with. `scripts/arena/backdrop.gd` and `scenes/arena/backdrop.tscn` are that screen's background. The file names of the pictures in `assets/processed/fx` pick the 3D effect scenes. The `.tres` files refer to the sprite sheets.
- **Never modify the supplied art**: `assets/models/<Name>/<Name>.glb` (and its textures), `assets/people`, `assets/Sources`, and the `.png` sheets directly in `assets/`. `*_rigged.glb` files are generated; change the tools, not the output.
- The user usually has the Godot editor open. Stop only processes you started, by process id, never by name.
- Do not commit or push unless the user asks.
- **The rules of a fight must give the same result every time, on every computer** (online play, see below): no `randf`, timers, `await`, tweens, physics engine or bones in them.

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

- Test parts: `models controls steps moves directions heights ultimate combat risks answers floor rounds stages sounds ai menus`. Without `only=` all of them run one after another, which is slow. For the full suite, start one process per part, at most 8 at once, and split `models`, `moves`, `sounds` and `ai` by `ids` (`risks` and `answers` can be, too).
- Roster numbers: 0 Samurai/Ninja, 1 Wrestler, 2 Elemental User, 3 Soldier, 4 Mo, 5 Belal, 6 Sami, 7 Rabaa, 8 AbuMeshal (`Game.ROSTER_PATHS`).
- For balance, run all shards of a split in parallel and add up their JSON. Win rates from a few dozen rounds are mostly noise; compare changes over about 300 rounds per fighter.
- To look at something, `tests/strip_3d.tscn` plays scripted inputs and saves chosen frames as one picture. It needs a window (no `--headless`); its arguments are described at the top of `tests/strip_3d.gd`.

```powershell
# Online: two copies of a fight with a bad connection between them, then two whole games that meet in a room
& $godot --headless --path . --fixed-fps 60 res://tests/rollback_3d.tscn -- ids=4,6 ticks=3000 late=5 loss=10
node tools/room_server/local.js 8787      # then tests/online_3d.tscn twice, see the top of its script
node tools/room_server/test.js
```

- After changing anything in `Fighter3D`, `Hitbox3D`, `Projectile3D`, `Match3D` or the controllers, run `rollback_3d` with `only=lists` and for some pairs of fighters. It prints which variable differs first.
- To find stutters in the menus, run `res://tests/hitches.tscn` in a window, without `--headless` and `--fixed-fps`. It clicks through all the screens and prints the longest frame the player sees after each action.

## Architecture

**Data drives the fighters.** `FighterData` (`assets/fighters/<id>.tres`) holds stats and `MoveData`; `FighterLook3D` (`assets/fighters/3d/<id>.tres`, same file name) adds the rest: model, held items, effects, the ultimate with its scene, and the four direction moves. New moves or values for one fighter belong in the look; rules and numbers that are the same for everyone are constants in `Fighter3D`, `Match3D` and `FightCamera3D`.

**Keys and pairs.** Attacks are named after player 1's keys, also for player 2: `u i o` punches, `j k l` kicks, and a pair for every two of them (`FighterData.PAIRS`, always in that order: `uj`, never `ju`). `FighterData.moves` holds a fighter's moves by these names. The first key attacks at once; a second one within `PlayerController.PAIR_TIME` turns the attack into the pair (`Fighter3D._can_pair_up`), so never make a single key wait. Each pair has the same job for everyone, `uk` is homing and `ol` the special; the list is in `docs/superpowers/2026-12-25-two-button-moves.md`. The plain kicks in `assets/fighters/shared` belong to several fighters, and their sounds are in `assets/audio/common`.

**Tricks** are fields of `MoveData`, `HitData` and `ProjectileData`: `breaks_guard`, `slow_time`, `soft` (never stuns), `warp_*` (vanish and come back), `counter`, `armour_time`, `haste_time`, `swap_reach`, `seeks` (appears where the opponent stands), `delay`, `fires` (a turret), `debris`. `stance` makes a move a stance: the fighter stays ducked during `stance_steps`, and each key begins the move listed for it (Mo's Sprawl Stance).

**Units.** All data is in 2D pixels with y pointing down; the 3D world is in metres with y up. `WorldScale` is the only place that converts (`M = 0.0075`).

**Move timing comes from the `AnimClip`s.** `active_steps`, `spawn_steps` and `lunge_steps` count frames of the move's `AnimClip`, so its `fps` sets the speed of the move. `FighterModel3D` counts those steps and plays the matching skeletal clip; `Fighter3D` advances both once per physics tick. Hits never pause the fighters: the user had hitstop removed, so do not add it back. The clips are only for show: nothing in the rules may read a bone. Clips are found by name: `Fighter3D.clip_name_of` turns "Tide & Ember Kick" into `tide_ember_kick`, and each attack also has `_upper` and `_lower` versions, as has `hitstun`, by the height of the hit. Renaming a move therefore means rebuilding its clips.

**Pace.** Measured against Tekken: quick movement, attacks with a visible windup, and whoever lands a hit acts first. `Match3D.PACE` is the speed of the whole fight (`Engine.time_scale`); the user found 0.75 much too slow, so tune attacks instead of this. `Fighter3D.STRIKE_FRAME` is the frame in which light attacks (10), heavy ones and pairs (12) strike, `SHOT_FRAME` (15) the one in which other shots leave: `_plan_windup` slows the steps before it down or speeds them up (by `QUICKEST` at most) at runtime, evenly (the user disliked attacks that start slowly and then hit fast), without the clips being rebuilt, but a leap (`lunge.y`) only waits before `lunge_steps`. `TAKE_BACK` slows the way back of light and heavy attacks. Ultimate scenes and menus run at 1, and keys are timed in real seconds (`PlayerController._clock`).

**Hits, jumps and combos.** A single blow can only touch for 4 frames (`Hitbox3D.LIVE_TIME`), however many `active_steps` hold its pose; charges and leaps can as long as they move. `BEHIND` says how long after the blocker a light or heavy attacker is ready again. Jumps have their own speed and gravity (`JUMP_SPEED`, `JUMP_GRAVITY`, about 35 frames); leaps in attacks and launches use `GRAVITY`. Attacks in a row that cannot be guarded do less and less (`COMBO_SHARES`).

**Drawing between ticks.** The rules run at 60 ticks a second and physics interpolation draws fighters, projectiles and the camera in between; everything else is switched off in `Game`. `FighterModel3D._process` does the same for the pose, and carries pose and speed over from one clip to the next (`SETTLE_FOR` sets how fast). It also adds what no clip knows of (`_add_life`): the jolt of a hit, and breathing once a clip has ended. After moving a fighter or the camera somewhere at once, call `reset_physics_interpolation()`.

**Ultimates are scenes.** They are free once a fighter's own health has come down to 50 (`Fighter3D.ULTIMATE_HEALTH`), one per round, missed or not; an orange glow shows it (`FighterModel3D.set_glow`). The meter only pays for the special. Space begins a strike (`FighterLook3D.ultimate`, clip `ultimate`). Only when it lands does the scene follow (`ultimate_scene`, an `UltimateScene` in `scripts/3d/ultimates`). Its `_compose()` writes a timeline: places (`at`, `put`, `tie` and `hold_ankles` for throws, `settle` to let go), clips (`act`), camera (`shot`, `follow`, and `pan` to go on without a cut), sounds, effects and parts of the damage (`hurt`, whose shares add up to 1). A scene may leave the stage for its own `world` (`go_away`). `Match3D` runs it and, behind the curtain, shows a few moments of every shot once (`_warm_up`), or the first showing stutters; new effects need nothing more than being used in the scene. All victims have the clips `v_...`; clips for scenes are in `clips_scene.py`, and names ending in `_round` repeat (Godot cuts "loop" off names). `tools/minecraft` builds Abu Meshal's sword, bow and arrow from the pictures in his model folder, and the nether; Belal's penguin and terminal text come from `tools/terminal`. What happens in each scene: `docs/superpowers/2026-12-25-ultimate-scenes.md`.

**Fight flow.** `Match3D` spawns the fighters, runs rounds, training mode and the scenes of ultimates, and creates projectiles and effects from fighter signals. `Match3D.tick()` is a whole moment of the fight: it finds out who touches whom (`Box3D`), then calls `tick()` of both fighters and of the shots that already flew. Rounds are phases that count ticks (`Phase`). `Fighter3D` is the state machine and holds the combat rules (`receive_hit`, `_defend`). It only reads a `FighterController`, which is `PlayerController3D`, `AIController3D`, or the idle base class for the training dummy.

**Fighting off the line.** Fighters can sidestep, so "left/right" is not the x axis. Each has a `heading`; one `FightAxis` is shared by both fighters and the camera, which orbits to keep them side by side. `facing` (1/-1) only means the side of the screen.

**Stuns.** Every clean light or heavy hit makes the victim flinch (`State.FLINCH`): it stops their attack and lasts until the attacker is ready again plus `AHEAD`, but they can guard after `GUARD_SHUT`, so a combo can still be blocked. The full stun (`HITSTUN`, no guard) comes with the third clean hit in a row, and with pairs at once. A special or ultimate that begins while the opponent is stunned catches them (`Fighter3D._catching`): the stun lasts until it has struck, melee closes the distance, and shots start or land where they stand. A press of either is kept while the opponent is stunned and cancels any attack.

**Counter hits and escapes.** A blow of a heavy attack or pair that hits into an attack which has not finished striking stuns at once, for `COUNTER_AHEAD` longer than the attacker needs (`Fighter3D._is_countered`). Someone caught by a grab breaks free with a punch within `ESCAPE_TIME`; the first attack key is the only try (`_try_escape`). A grab without a `follow_up` therefore holds on for `GRIP_TIME` before it hurts. Throws that answer an attack cannot be escaped. The signal `noticed` puts "COUNTER" and "ESCAPED" on the screen. The reasons: `docs/superpowers/2026-12-26-counters-escapes-heights.md`.

**Guarding.** Holding back is plain walking, whatever the opponent does; a hit that lands meanwhile is blocked (`_is_guarding`), and only then `State.BLOCK` begins. The user had the early guard stance removed because it stopped them from moving, so do not add it back.

**Heights.** Attacks are upper, middle or lower (`HitHeight`), chosen by the direction held. Its header lists what blocks or avoids each. `lower_only` and `middle_only` moves ignore the direction. A direction that comes up to `LATE_AIM` after the key changes only the height, never the timing: the attack goes on from where it is (`FighterModel3D.change_version`). Lower hits are as fast as the others (the user tried slower ones and did not like them). They pay when blocked: they cannot be cancelled then, and the blocker is ready long before the attacker (`LOW_BEHIND`). Blows aimed low do `LOWER_SHARE` of the damage (not `lower_only` moves, shots or hits on the floor) and go under upper hits. Those are `UPPER_EDGE` safer when blocked.

**Playing online.** Two friends, each at their own computer (`docs/superpowers/2026-12-26-online-play.md`). Both run the same fight and only send keys. `Rollback` guesses the friend's keys, and when a guess was wrong it restores the state of that tick and plays the moments since then again, in one frame. That is why:
- every variable that decides a fight is listed in `STATE` of its script, and every other one in `NOT_STATE`;
- what is only seen or heard goes through `Fighter3D._tell` or `Match3D.journal`: `is_news()` for what must not come twice, `when_sure()` for what must not be taken back (K.O., big words). While `journal.is_replaying`, the model only counts steps, and `catch_up()` brings the picture up to date;
- `moment()` gives the length of a tick, as `Engine.time_scale` does not apply to ticks that are played again;
- ultimates' scenes cannot be played again: `needs_certainty()` makes both wait before one begins and before it ends.

`Online` (autoload) has the room and the lobby, `OnlineLink` the packets: directly by UDP, or through the room server (`tools/room_server`, a Cloudflare Worker; its address is the project setting `brawl_bros/online/room_server`). Everything that arrives is untrusted. Both need the same numbers in all fighters (`Online.fingerprint`).

**Stages.** `Game.STAGES` lists them and character select picks one (`Game.stage`); `Match3D` adds the scene. A stage's root is an `Arena3D`: everything that can stand between the camera and the fighters goes under its `yard`, and `lights` turns with the view. The floor is flat at height 0 and there are no walls: fighters stay within 7.3 m of the middle by themselves. Both are modelled in Blender (see below); the scene holds the exported `.glb` as `Stage`, whose `Yard` is the `yard`. The `.glb` carries no materials of its own: its `.import` file replaces them by name with the `.tres` files in `assets/3d/courtyard` and `assets/3d/cage`. All props of a stage share one atlas and `stage.gdshader` (glow mask in the alpha of the colours), so a prop is one draw. `Cage3D` only fills the stands: 3D people beside the fence, flat pictures behind. The test part `stages` has the budgets for draws and triangles.

**Sounds.** Found by name, like clips: `assets/audio/moves/<fighter>/<clip name>.ogg` is the swing or cast, `_shot` a projectile leaving, `_hit` the impact; ultimates are `ultimate_pose` and `ultimate`, and what only a scene uses is in its `sounds` and under `SCENES` in the recipes. A move without its files is silent, so renaming a move means renaming its sounds. `FightSounds` (in the match scene) plays them from signals of `Fighter3D` and `Projectile3D`; the autoload `Sfx` does the menus and the volume. All of it goes through the bus `SFX`. `tools/sfx/recipes.py` says what each sound is mixed from and how loud it is, `build.py` makes the files; change those, not the `.ogg` files. The downloaded sources are not in the project (`assets/audio/CREDITS.md`).

**Loading.** Nothing may load a fighter's look (`FighterLook3D`) in a menu: it brings the whole 3D model along and takes a third of a second. What a menu needs of it is repeated in `FighterData` (`ultimate_name`; the `models` test compares them). Change screens only with `Game.go_to`, which hides the building of the new one behind a black curtain. `Game` loads all screens and stages in the background and keeps them; the two chosen fighters follow once character select has had no input for half a second.

**Main menu.** The picture is `assets/Sources/Main menu/Main_menu.jpeg` itself, logo included. 

**Buttons and panels.** Everything comes from the user's templates in `assets/Sources` (`Main menu/Buttons.png`, `General`, `Selection`). `tools/menu_art.gd` cuts them up, takes out their sample texts and writes the pictures in `assets/ui`; change it, not the pictures. `game_theme.tres` puts them on the controls: plain `Button` and `PanelContainer`, and the variations `MainButton`, `MainButtonRed`, `MainButtonQuit`, `ToggleButton`, `CardButton`, `StageButton`, `ArrowButton`, `PlateButton`, `HeadingLabel` and `SmallText`. Its style boxes are `TemplateBox`es, which stretch a picture only between the given cuts. New pictures need mipmaps, and a screen's root `texture_filter = 4`. The autoload `ButtonMotion` animates every button that is hovered or has the focus and lets the mouse take the focus; `Game` adds player 1's direction keys to the `ui_*` actions. On a new screen, check that the keys reach every button (`_unreachable()` in the smoke test).

## Changing animations or move timing

Rigs and clips are generated by Python in `tools/rig3d` (`clips*.py` hold the poses, keyed in steps of the move; `clips_pairs.py` has the kicks and pairs, with building blocks such as `strike`, `flurry` and `leap`; `clips_ultimate.py` and `clips_scene.py` have the ultimates; `motion.py` decides how the body flows between them: spins are worked out as the body sees them, so give poses in the middle of a turn `bf=1`; it also shortens windups that have no time, folds a kicking leg before the foot comes down and lets held poses breathe). Clips are baked at 60 frames a second, which has to match `animation/fps` in the `*_rigged.glb.import` files. After changing a move's name, `fps`, frames or steps, or a clip, run in this order:

```powershell
& $godot --headless --path . --script tools/rig3d/export_timings.gd -- tools/rig3d/timings.json
python tools/rig3d/build.py mo          # names, or none for everyone; writes <name>_rigged.glb
& $godot --headless --path . --import
```

**Recordings of real people.** `mocap.py` turns motion capture (`.bvh`, not in the project; `mocap/CREDITS.md`) into the same pose numbers the hand-made clips use, and `clips_mocap.py` fits them to a fighter: stance, planted foot, guard, aim, and the times at which the game draws out windup and way back (`STRIKE_FRAME`, `QUICKEST` and `TAKE_BACK` there must match `Fighter3D`; after changing them there, build the recorded fighters again). The clips of Mo and Sami are in that file; those of Belal, Abu Meshal and Rabaa are in `recorded/<fighter>_<part>.py` (basics, hands, legs), each with its own `TAKES` and `mocap/<fighter>_<part>.npz`. They are recordings or have one on top (Sami's mostly from people who box and kick for fun, so that he moves like a street brawler): `play` puts one strike on a base (the stance, or the hand-made clip, which then keeps the legs, the direction of what he holds and the way out of a car's lane), `chain` puts several in a row, `gait` makes a loop, `alive` adds a waiting boxer's small movements to a held pose, and `Take(name, True)` swaps left and right. Flinches and blocked hits (`waits`, the same for both) are springs, not recordings. For a sword the body is recorded and the blade gets a path of its own (`bladed` in `recorded/abumeshal_basics.py`), and what is held keeps the directions of the hand-made clip. Still made by hand for all five, because there is no recording or it looked worse: jumps, dashes and side steps, falls, rolls and getting up, the ultimates and their scenes; for Mo and Sami also throws (`double_leg_takedown`, `takedown_slam`, `ankle_pick`, `collar_crusher`, `collar_headbutt`), `spinning_back_kick`, `low_sweep`, `hood_slide` and Mo's victory pose. A clip is replaced by giving `mo()`, `sami()` or `clips()` in a file of `recorded` an entry of its name; for another fighter, add files there and the name to `MAKERS`. After changing `TAKES`, run `mocap.py <folder with the .bvh files> [belal_basics ...]`. This is a trial: the hand-made versions stay in the five models as `<clip>_old`, and F8 in a match switches (`FighterModel3D.shows_old`, `Match3D`, `old=1` in `strip_3d`). Once the user has decided, remove what is marked TEMPORARY.

The models of Mo, Belal, Sami, Rabaa and AbuMeshal (`<Name>2.glb`) came without colours. `python tools/rig3d/paint/paint.py [names]` colours them first (about a minute each, needs Blender; `BLENDER` overrides its path) and writes `tools/rig3d/paint/painted/<name>.glb`, which `build.py` reads. The front is the character's drawing in `assets/people`. At the sides and back every part gets the plain colour of its material: `paint/materials.py` says where the drawing shows each material and, in `rules()`, where hair, collars, hems and straps are out of the artist's sight. For a changed model, measure those again and pin its face in `paint/faces.py`. Of the skeletons in those files only the head weights are used, so that jaws do not bend with the neck. Afterwards also run `tools/bake_sprites.gd -- <id>` for the picture on character select.

`build.py` needs numpy and scipy, which the system Python does not have; use a virtual environment outside the project. The elemental fighter is called `element` here and `elemental` in the data.

Projectile and effect pictures in `assets/processed/fx` are photographed from the 3D effect scenes by `tools/bake_sprites.gd`. Make and import the picture before a `.tres` refers to it.

## Exporting

`export_presets.cfg` has a Windows preset, which writes `build/BrawlBros.exe` (`--export-release Windows`); it needs Godot's export templates. The default of an exported packed array has to be packed, too (`PackedInt32Array([0])`, never `[0]`), or the exported game loses its values; `rollback_3d` with `only=lists` checks that. Controls in a scene that others build on need their `layout_mode` written down, or they jump to the corner in the exported game. Godot keeps converted resources in `.godot/exported`: delete that folder if an export has old values.

## Changing the stages

`tools/stages` builds them in Blender: `courtyard.py` and `arena.py` model the props, bake their procedural materials into the atlas and write `<name>.blend` and the `.glb`; `surfaces.py` renders the pictures that repeat (paving, concrete) and the cut-outs (blossom, crowd); `kit.py` has the shapes, materials and baking. Import afterwards.

```powershell
$blender = "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe"
& $blender --background --factory-startup --python tools/stages/courtyard.py            # -- draft: small, grainy atlas; -- quick: keep the atlas
& $blender --background --factory-startup --python tools/stages/surfaces.py -- paving
& $blender --background tools/stages/courtyard.blend --python tools/stages/export.py    # after editing the .blend by hand
```

Building again overwrites edits made by hand in the `.blend`. Keep the names of materials, of the empties `Yard`, `Ground` and `Library`, and of props that the scenes or `Cage3D` look for (`Lantern1`, `Stand1`, `Fence1`, `Post1` ...). Atlas pictures need `fix_alpha_border` off, or Godot repaints everything that does not glow. The pictures on character select (`assets/ui/stage_*.png`) are screenshots; take them again after a visible change.

## Changing Sami's car

`tools/car/bolt.py` models the Bolt in Blender and writes `body.glb`, `wheel.glb` and `hood.glb` (the loose one of Hood Slide) to `assets/3d/bolt`; import afterwards. The body is a formula (`body()`), and windows, lamps and panel gaps are outlines cut out of it. Materials are the `.tres` files there, which the `.import` files connect by name; `bolt.gdshader` paints its own reflections, because the stages have none. Keep its size and the places of the wheels: hits and `sami_scene` count on them. `chevy_bolt.tscn` adds lettering, light and dust. After a visible change take its picture again (`tools/bake_sprites.gd -- fx=chevy_bolt`).

```powershell
& $blender --background --factory-startup --python tools/car/bolt.py            # -- look=<folder> views=front,side: pictures too
```

## Working in parallel (subagents)

- Give each agent its own files. Two agents must not edit the same file at the same time; `fighter_3d.gd`, `smoke_test_3d.gd`, `project.godot` and `timings.json` are the usual collisions. Work on different fighters splits well: `<id>.tres` in both folders is one fighter's.
- Only one agent at a time runs `--import`, `export_timings.gd` or `build.py`; they write shared output. Agents that edit data leave this to the main session, which runs it once at the end.
- Agents run only the test parts that cover their change. The main session runs the full suite after everything is merged.
- Write logs, screenshots and scratch scripts outside the project, because Godot imports whatever it finds inside.
- An agent's report lists the files it changed, the tests it ran with their results, and anything left undone.
