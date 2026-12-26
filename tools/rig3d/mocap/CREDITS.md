# Recordings

`takes.npz` holds short pieces of the CMU Graphics Lab Motion Capture Database (http://mocap.cs.cmu.edu), read from
Bruce Hahne's BVH conversion (https://github.com/una-dinosauria/cmu-mocap). CMU: "This data is free for use in research
and commercial projects worldwide." It may not be sold as data. They would like this to be said:

> The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

| Take | File | Used for |
|---|---|---|
| guard | 13_17 | Mo's idle |
| walk | 08_10 | Mo's walk |
| jab, cross | 14_03, 14_01 | Power Jab, Straight Cross |
| power_right | 13_17 | Overhand Right (the arc over the shoulder is added) |
| front_kick, roundhouse, side_kick | 135_04, 135_07, 135_11 | Snap Kick, Roundhouse, Side Kick; the roundhouse also Calf Kick and Switch Kicks |
| roundhouse_low, roundhouse_left | 135_07 | Rising High Kick, Switch Kicks |
| push_kick, ball_kick | 135_04, 74_05 | Teep Kick, Ankle Kick |
| jump_knee | 75_16 | Flying Switch Knee |
| spin_fist, spin_fist_high | 90_05, 90_06 | Spinning Backfist, Spinning Hammerfist |
| uppercut, hook, hook_wide | 15_13 | Lunging Uppercut, Guard Splitter, Dirty Boxing, Cage Blitz (last hit), Fake Shot, Blitz Hook |
| jab_two, combination | 14_03 | Stiff Arm, Cage Blitz |
| pound | 86_06 | Ground and Pound, Low Hammerfist |
| run, walk_back | 09_01, 113_01 | Mo's and Sami's run and walk back |
| guard_loose | 15_13 | Sami's idle |
| swagger | 07_11 | Sami's walk (hips and shoulders turn 1.25 times as much) |
| brawl_jab, brawl_body, brawl_swing | 13_18, 14_03, 13_18 | Knuckle Jab, Body Blow, Iron Haymaker (the arm far behind and the swing through are added) |
| street_kick, street_side, street_round | 86_06, 143_24, 135_07 | Sami's Snap Kick, Side Kick and Roundhouse |
| fists | 79_08 | Brass Flurry |
| kick_combo, side_high, spin_kick | 141_14, 135_11, 90_06 | Street Kicks, Exhaust Kick, Burnout |
| step_through, gut, backfist | 111_19, 02_05, 135_02 | Running Haymaker, Gut Punch, Backhand |
| overhead, overhead_two | 86_06 | Crowbar, Chevy Bolt, Bolt Drop, Bolt Rampage; Dagger Throw |
| wide_swing, arms_up, lift_drop | 14_01, 13_39, 86_08 | Hubcap Roll, Twin Fang, Tire Drop |
| cheer, flex | 79_69, 79_94 | Nitro, Sami's victory pose |

Low Jab, Low Cross and Elbow Strike use the jab and the cross, Dagger Rush the `combination`; guard and crouch the small movements of `guard` (Mo, also Sprawl Stance) and `guard_loose` (Sami).

The other fighters have their own takes, listed in `recorded/<fighter>_<part>.py`. Their names begin with the name of that file; here it is left out.

## Belal (`belal_*.npz`)

| Take | File | Used for |
|---|---|---|
| basics_bounce, hands_combo, hands_rising | 14_02 | idle, crouch, guard; Password Crack |
| basics_stride, basics_run | 07_12, 16_35 | walk, run |
| basics_jab, basics_cross | 143_23 | Jab, Cross |
| basics_uppercut, basics_long, basics_leap | 14_03 | Uppercut, Pull Counter, Superman Punch |
| basics_slip, basics_body | 13_17, 76_01 | Pull Counter (leaning back), Body Hook |
| basics_check, hands_hook | 15_13 | Check Hook, Lag Step |
| basics_snap, basics_side, basics_round | 144_05, 135_11, 135_07 | Snap Kick, Side Kick, Roundhouse |
| basics_point | 14_24 | victory |
| hands_thrust, hands_stabs | 02_05, 144_20 | Phone Shock, Overcharge |
| hands_throw, hands_flick, hands_toss | 111_33, 111_33, 33_01 | Data Spike, Brain Hack, Virus |
| hands_upbeat, hands_crash | 120_04 | Firewall, Blue Screen |
| hands_spell, legs_shove | 120_03 | Total Blackout, Clinch Discharge |
| legs_right, legs_left, legs_push | 144_06, 144_09, 86_01 | Shuffle Kicks, Disconnect |
| legs_jump, legs_bat, legs_lunge | 75_16, 124_07, 144_17 | Reboot Kick, Cable Trip, Clinch Shock |

## Abu Meshal (`abumeshal_*.npz`)

| Take | File | Used for |
|---|---|---|
| basics_ready | 77_03 | idle, crouch, guard |
| basics_walk, basics_back, basics_run | 07_04, 76_11, 16_35 | walk, walk back, run |
| basics_cut, basics_uncoil, basics_thrust | 111_33, 135_02, 135_09 | Diamond Slash, Back Slash, Diamond Lunge |
| basics_down, basics_back_cut | 02_07, 02_08 | Cross Cut |
| basics_front, basics_side, basics_round | 144_06, 135_11, 135_07 | Snap Kick, Side Kick, Roundhouse |
| basics_raise | 14_24 | victory |
| hands_bow | 79_86 | Multishot, Arrow Volley, Quick Draw |
| hands_flick, hands_wide, hands_round | 02_08, 124_07, 135_02 | Stun Baton; Sweeping Edge; its second cut and Laser Sweep |
| hands_send, hands_down | 113_24, 86_08 | Strike Drone; Sentry Turret and lifting the cannon of Hyper Beam |
| legs_front, legs_front_high, legs_side | 144_06, 144_05, 135_11 | Servo Kicks |
| legs_side_deep, legs_swing_up, legs_jump | 135_11, 144_06, 91_39 | Jet Kick, Rocket Axe Kick, Gravity Boots |
| legs_rising, legs_lunge, legs_reach | 113_13, 135_09, 139_25 | Power Gauntlet, Piston Punch, Magnet Grab |
| legs_chop, legs_throw | 80_71, 120_03 | Magnet Slam, Shield Burst |

Jet Knee uses `jump_knee`, Hyper Beam and Energy Shield the small movements of `guard_loose`.

## Rabaa (`rabaa_*.npz`)

| Take | File | Used for |
|---|---|---|
| basics_breath, basics_sway, basics_palm, basics_swipe | 12_04 | idle, crouch, guard; Spark Palm, Rune Swipe |
| basics_walk, basics_back, basics_run | 07_05, 111_01, 16_35 | walk, walk back, run |
| basics_lance, basics_burst, basics_sky | 120_04 | Arcane Lance, Warding Pulse, victory |
| basics_lunge, hands_palm | 135_09 | Rune Jab, Seal Breaker |
| basics_cast, hands_push, legs_throw | 120_03 | Parting Spark, Gravity Well, Levitate Slam |
| basics_snap, basics_side, basics_round, basics_flying | 144_05, 135_11, 135_07, 75_16 | Snap Kick, Side Kick, Roundhouse, Comet Kick |
| basics_arms, hands_star | 05_12 | victory, Falling Star |
| hands_clap, hands_rise, hands_sweep, hands_open, hands_storm | 120_04 | Binding Rune, Rune Eruption, Serpent Rune, Soul Swap, Meteor Storm |
| hands_throw, hands_turn | 111_33, 05_02 | Little Dragon, Blink |
| legs_low, legs_side, legs_high | 144_05, 135_11, 144_06 | Dancing Sparks |
| legs_push, legs_whirl, legs_ride | 144_06, 88_06, 144_17 | Repel, Dragon Tail, Dragon Ride |
| legs_open, legs_raise | 120_04 | arms of Repel and Dancing Sparks, Levitate Drop |

The `.bvh` files are not in the project. To take other pieces, download them, list them in `mocap.py` or in the file of the fighter, and run `mocap.py`.
