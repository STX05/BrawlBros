# Decisions made while you were asleep

Every line is a choice you may want to change. Nothing here is committed. All nine fighters have all 15 pairs now.

| # | Decision | Why | To change it |
|---|---|---|---|
| 1 | Ultimate is on Space (player 2: Numpad 0) | O is the heavy punch now | Input map in the project settings |
| 2 | Player 2 has Numpad 4 5 6 for the punches, 1 2 3 for the kicks | The same two rows as U I O and J K L | Input map |
| 3 | The first key attacks at once, the second within 0.07 s turns it into the pair | Waiting for a second key would slow every punch down | `PAIR_TIME` in `player_controller.gd` |
| 4 | Toward or away with a punch still gives the direction moves, with a kick it does not | So the kicks can be used while walking | `_direction_move` in `fighter_3d.gd` |
| 5 | Everyone shares three plain kicks: Snap Kick, Side Kick, Roundhouse. The Wrestler keeps Low Kick and Big Boot, the Soldier Front Kick, the Elemental User Tide & Ember Kick | Nobody had kicks for J, K and L | `moves` in the fighter's `.tres` |
| 6 | These old attacks are gone: Rising Cut, Liver Hook, Hook, Knuckle Hook, Arcane Burst, Pistol Shot, System Crash | They had no key left; System Crash became your terminal special | They are in the git history |
| 7 | Down only makes a hit low; it no longer gives a second skill | Every skill has its own keys now | - |
| 8 | A guard breaker that goes through a block cannot kill | The same rule as for grabs | `receive_hit` in `fighter_3d.gd` |
| 9 | Kernel Panic (now his ultimate) has penguins and a big one | A real Linux error, and it fits | `display_name` in `belal.tres` |
| 10 | I went on with the other eight fighters after Belal | You approved the whole list and said to do what I think is best | - |
| 11 | Mo's Ankle Pick is a real grab now, as the list says: it cannot be blocked | It stands on the grab keys | `is_grab` in `mo.tres` |
| 12 | The Wrestler's O is a new punch, Forearm Smash | He only had kicks as heavy attacks | `wrestler.tres` |
| 13 | The Elemental User's O is Flame Fist, stronger than before (11 instead of 6) | It is a heavy punch now | `elemental.tres` |
| 14 | The Soldier's U+L stays the Minigun: it keeps people away instead of closing in | As in the list | - |
| 15 | Tricks last: Iron Body 4 s, Nitro 4 s (half as fast again), Virus 3 s (half speed), turret 3.4 s | Long enough to use, short enough to wait out | The fighters' `.tres` |
| 16 | Hits during Iron Body still hurt, and grabs and ultimates get through it | Otherwise it would be 4 seconds of safety | `_take_clean_hit` in `fighter_3d.gd` |
| 17 | The Sprawl Counter answers close attacks only, the Energy Shield shots as well | You cannot slam a bullet | `_answers` in `fighter_3d.gd` |
| 18 | The pause menu has a move list | 21 attacks per fighter are a lot to remember | `scenes/ui/move_list.tscn` |
| 19 | The select screen shows U+O, U+K, the special and the ultimate | There is no room for all of them | `fighter_panel.gd` |
| 20 | The seven old attacks' sound files are still in `assets/audio/moves`, unused | Deleting them is your call | - |
