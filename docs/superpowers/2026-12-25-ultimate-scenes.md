# Ultimates as scenes

Asked for on 2026-12-25: every ultimate starts with Space and a strike; when that lands, a scene begins, like a film.

**How it works.** `FighterLook3D.ultimate` is the starting strike (clip `ultimate`). A miss is just a miss. When it lands, `Fighter3D` works out the damage (60% of the current health, or 30 below 50; through a block it cannot kill) and `Match3D` shows `FighterLook3D.ultimate_scene`, an `UltimateScene` (`scripts/3d/ultimates`). Its `_compose()` fills a timeline: where everybody is (`at`, `put`, `tie`), which clips they play (`act`), the camera (`shot`, `follow`), sounds, effects, and parts of the damage (`hurt`; all shares together are 1). Clips: `ultimate_pose` for the title in `clips_ultimate.py`, the rest in `clips_scene.py` (`v_...` are for the victim, everyone has them).

| Fighter | Start | Scene |
|---|---|---|
| Ninja, Thousand Cuts | dash slash | moonlight, cuts from all sides, the sword goes back, and all of them open at once |
| Wrestler, Titan Crusher | grab | lifted overhead, up above the clouds, and down like a meteor |
| Elemental User, Cataclysm | orb | earth, water, wind and fire in turn, then all four |
| Soldier, Siege Rocket | tracer dart | lock-on, a chase by rocket, the salvo, and no look back |
| Mo, World Breaker | takedown | in one shot without a cut: two suplexes, a giant swing by the ankles that ends on the floor, a powerbomb that breaks the ground |
| Belal, Kernel Panic | glitch bolt | the terminal: penguins from both sides, then a giant one from above |
| Sami, Full Throttle | tow chain | chained to a wall, the Bolt's headlights, and through the wall |
| Rabaa, Dragon's Wrath | little dragon's fire | darkness, a ring of dragons, no way out |
| Abu Meshal, Nether Portal | ender pearl and grab | thrown through the portal, falls into the lava of the nether |

## Decisions to keep or change

| # | Decision | Why | To change it |
|---|---|---|---|
| 1 | The old 1.5 second pose before the strike is gone; it is the title of the scene now | "Starts by pressing Space, the hit lands, then the scene begins" | `title()` in each scene |
| 2 | All nine ultimates became scenes, also the five without a request of their own | "The ultimate for every player should be like a scene" | - |
| 3 | Damage, blocking and dodging are as before: 60% of the current health (30 below 50 health), a block does not stop it but cannot be killed by it, a jump or sidestep avoids it | Only the look was to change | constants in `fighter_3d.gd` |
| 4 | Total Blackout does 30 as Belal's special | About as much as the other specials | `belal.tres` |
| 5 | Mo's stance lasts 1.2 seconds, ducks under upper hits, and is left by holding back or jumping. It blocks nothing | A stance that also blocks would have no risk | `stance_steps` in `mo.tres` |
| 6 | The high kick of the stance has to be blocked standing, everything else ducking | So the opponent has to guess | `middle_only` in `mo.tres` |
| 7 | After Soul Swap the opponent turns round at once, and Rabaa can do nothing for 0.7 seconds | They can hit first | frames of `Clip_soul_swap` in `rabaa.tres` |
| 8 | The bow replaces the pistol, the shotgun and the plasma rifle, the diamond sword the machete and the energy blade. Hyper Beam, drone, turret and gauntlet stay | They are neither a sword nor a gun in his hand | `held_for` in `3d/abumeshal.tres` |
| 9 | The names of those moves changed to fit | A bow has no "Shotgun Blast" | `display_name`, then rebuild clips and sounds |

## Rules since the evening of 2026-12-25

- The ultimate can be used once a player's own health has come down to 50, and only once per round, whether it lands or not. Getting some health back does not take it away again.
- Whoever has it glows orange. The glow goes out when it is used.
- The bar at the bottom is only for the special: one full bar, one special. It fills as fast as its first half did before.
- Training: the ultimate comes back with the health, so that it can be practised.
