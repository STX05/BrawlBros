# Direction moves, homing skills and 150 health (3D version only)

**Why:** longer rounds in which movement matters more. Agreed on 2026-12-23. The 2D version stays frozen.

## Rules
- Everyone has 150 health in 3D (`Fighter3D.MAX_HEALTH`); the shared 2D numbers are not touched.
- Light (U) or heavy (I) with no direction works as before. On the ground, both buttons give the same new move when
  holding toward, holding away, running toward (double-tap), or during a backdash.
- A running U combo is never interrupted by a held direction. Direction moves can be cancelled into skills, like a heavy.
- Up/down still choose the height of the hit.
- One skill per fighter is homing: it follows a sidestep, and can still be blocked or jumped. Every other attack is linear.

| | Forward ~8 | Back ~7, pushes away | Dash forward ~12, knocks down | Dash back ~9 | Homing |
|---|---|---|---|---|---|
| Samurai/Ninja | Piercing Lunge | Retreating Slash | Flying Knee | Returning Draw | Dash Strike |
| Wrestler | Headbutt | Elbow Check | Running Lariat | Rebound Dropkick | Spinning Handstand |
| Elemental User | Stone Fist | Frost Sweep | Blazing Knee | Gale Kick | Cyclone |
| Soldier | Bayonet Thrust | Stock Shove | Sliding Tackle | Retreat Shot | Rocket Launcher |
| Mo | Pipe Uppercut | Pipe Guard Swing | Shoulder Charge | Hammer Toss | Hammer Spin |
| Belal | Body Hook | Check Hook | Superman Punch | Pull Counter | Brain Hack |
| Sami | Gut Punch | Backhand | Running Haymaker | Dagger Throw | Dagger Rush |
| Rabaa | Rune Jab | Warding Pulse | Comet Kick | Parting Spark | Gravity Well |
| AbuMeshal | Machete Lunge | Cross Cut | Jet Knee | Quick Draw | Strike Drone |

## Approach
Moves are `MoveData` stored in `FighterLook3D` (3D data), so the shared fighter files stay as they are. The alternative,
new slots in the shared `FighterData`, would have reached the 2D version. Clips come from `tools/rig3d/clips_direction.py`.

## Tasks
1. Tests: part `directions` (right move per input and button, each hits, combo not interrupted), homing vs. linear in `steps`, new clips in `models`.
2. `FighterLook3D`: `forward`, `back`, `dash_forward`, `dash_back`, `homing`. `Fighter3D`: health, input rules, tracking. `Projectile3D`: steering.
3. Move data, clips, rebuilt models, thrown hammer and dagger.
4. Computer opponent uses the moves; controls screen lists them.
5. Whole suite, computer-vs-computer rounds, pictures of all 36 moves.
