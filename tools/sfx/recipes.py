"""What every sound is mixed from. The format is described in build.py.

MOVES[fighter][clip name] = (weight, parts). Parts are the swing or cast, the shot and the impact;
clip names are those of Fighter3D.clip_name_of. Weights: L light, M direction move, H heavy, S skill,
X special, U ultimate.
"""

# Loudness of the loudest 100 ms in dB, by part and weight.
LEVELS = {
    "swing": {"L": -26.0, "M": -24.0, "H": -23.0, "S": -21.0, "X": -18.0, "U": -15.0},
    "shot": {"L": -19.0, "M": -18.0, "H": -16.5, "S": -18.0, "X": -16.5, "U": -12.0},
    "hit": {"L": -18.0, "M": -16.5, "H": -15.0, "S": -15.0, "X": -14.0, "U": -11.0},
}

# Short names for the sources used most.
PH = "impact_punch_heavy_00"
PM = "impact_punch_medium_00"
FIRE = "LEGIT_FIR_Fire_Staff "

# Sami's Chevy: the same car in every move, always at its own pitch.
CAR_START = "sfx100v2_air_01 rev l0.6 g-3 | 100-CC0-SFX_0/spring_03 g-10"
CAR_DRIVE = "car%20acceleration s1.4 p1.2 l0.9 g-3 | fw_02 p0.6 l0.9 g-2"
CAR_CRASH = "explosion_crunch_000 | 100-CC0-SFX_0/metal_08 p0.85 | sfx100v2_door_03 g-3 | bfh1_glass_breaking_06 s0.4 g-6 | bfh1_metal_falling_01 @0.15 g-7"


def melee(weight, swing, hit):
    return weight, {"swing": swing, "hit": hit}


def shot(weight, cast, fired, hit):
    return weight, {"swing": cast, "shot": fired, "hit": hit}


def ultimate(pose, strike, hit, fired=""):
    parts = {"pose": pose, "swing": strike, "hit": hit}
    if fired:
        parts["shot"] = fired
    return "U", parts


LEVELS["pose"] = {"U": -18.0}

MOVES = {
    # Steel: whistling cuts, and a slice over a dull thud where they land.
    "ninja": {
        "slash": melee("L", "sword.3 l0.35 | swish-10 g-4", f"knife_slice_48 l0.35 | {PM}0 g-3"),
        "thrust": melee("L", "sword.4 p1.15 l0.3 | swish-11 g-4", f"knife_slice2 s0.2 l0.3 | {PM}1 g-2"),
        "rising_cut": melee("L", "sword.6 l0.4 | swish-9 p0.9 g-3", f"knife_slice_48 p1.15 | {PM}2 g-2 | slime_04 g-9"),
        "heavy_strike": melee("H", "sword.2 p0.85 l0.6 | swish-7 p0.8", f"knife_slice2 p0.85 s0.2 | {PH}0 | sword_clash.2 g-12 l0.5"),
        "shuriken": shot("S", "swish-12 p1.1 | blade_03 g-6", "blade_02 p1.2 | sword.3 p1.4 l0.3 g-4", f"sfx100v2_hit_03 | knife_slice_48 p1.35 g-3 | sfx100v2_metal_hit_02 g-6 | {PM}3 g-5"),
        "dash_strike": melee("S", "sfx100v2_air_02 l0.6 g-3 | sword.1 l0.6", f"knife_slice2 p0.92 s0.2 | {PH}1 | slime_04 g-7"),
        "smoke_escape": ("S", {"swing": "25-CC0-bang/bang_08 p0.8 l0.4 | sfx100v2_air_01 l0.9 g-2 | spell_fire_06 g-6"}),
        "whirlwind_blade": melee("X", "Wind Spell Impact 3 p1.2 l1.1 g-3 | sword.1 l0.4 | sword.2 @0.15 l0.4 | sword.3 @0.3 l0.4 | sword.4 @0.45 l0.4 | sword.7 @0.6 l0.4", f"knife_slice_48 l0.3 | {PM}4 | sword_clash.4 g-11 l0.4"),
        "piercing_lunge": melee("M", "sword.4 p0.95 l0.4 | sfx100v2_air_03 g-3", f"knife_slice2 p1.1 s0.2 | {PM}3 g-1"),
        "retreating_slash": melee("M", "sword.7 l0.5 | swish-8 g-3", f"knife_slice_48 p0.92 | {PM}4 g-2"),
        "flying_knee": melee("M", "swish-3 p0.9 | sfx100v2_air_03 p0.8 g-3", f"{PH}2 | qubodupPunch01 g-3"),
        "returning_draw": melee("M", "draw_knife3 g-3 | sword.6 p0.92 l0.45", f"knife_slice2 p0.95 s0.2 | {PH}3 g-3 | sword_clash.5 g-14 l0.4"),
        "ultimate": ultimate(
            "sword_clash.7 g-2 | Wind Spell Impact 4 raw p0.95 l1.5 | sword.9 @0.55 g-4 l0.9 | Retro Charge StereoUP 01 @0.5 g-10 l0.9",
            "Wind Spell Impact 1 l1.4 g-3 | sword.1 l0.3 | sword.3 @0.07 l0.3 | sword.4 @0.14 l0.3 | sword.2 @0.21 l0.3 | sword.6 @0.28 l0.3 | sword.7 @0.36 l0.3 | sword.4 p1.2 @0.44 l0.3",
            f"sword_clash.1 l0.9 g-3 | {PH}0 | knife_slice_48 @0.04 | knife_slice2 s0.2 @0.1 | knife_slice_48 p1.2 @0.17 | knife_slice2 p0.9 s0.2 @0.24 | explosion_crunch_000 g-3"),
    },
    # Weight: thick thuds, mat slams, and fire on the tackle.
    "wrestler": {
        "jab": melee("L", "swish-1", f"{PM}0 | hit14 g-4 l0.3"),
        "back_fist": melee("L", "swish-5 p0.95", f"{PM}1 p0.95 | wet_towel_on_floor-05 g-5 l0.3"),
        "low_kick": melee("L", "swish-3", f"{PM}2 p0.9 | wet_towel_on_floor-03 g-3 l0.35"),
        "big_boot": melee("H", "swish-7 p0.75 | sfx100v2_air_03 p0.7 g-4", f"{PH}0 p0.9 | hit20 g-2 l0.45"),
        "suplex": melee("S", "swish-8 p0.8 | paper_02 p0.8 g-4", f"wet_towel_on_floor-06 l0.3 | {PH}1 p0.85 @0.05 | hit34 g-2 l0.4 @0.05"),
        "shove_throw": melee("S", "swish-9 p0.85 | paper_03 g-5", f"wet_towel_on_floor-09 l0.3 | {PM}3 p0.8 | sfx100v2_air_03 p0.7 g-5 @0.05"),
        "flying_press": melee("S", "sfx100v2_air_02 p0.75 l0.7 | swish-7 p0.7 g-2", f"{PH}2 p0.8 | wet_towel_on_floor-07 g-1 | hit21 g-3 l0.5"),
        "spinning_handstand": melee("S", "swish-3 | swish-7 @0.13 | swish-9 @0.26 | sfx100v2_air_02 g-6 l0.6", f"{PM}4 p0.9 | qubodupPunch02 g-2 | wet_towel_on_floor-10 g-6 l0.3"),
        "blazing_tackle": melee("X", f"{FIRE}1-Audio l1.1 | {FIRE}13-Audio l1.1 g-3 | sfx100v2_air_02 p0.7 g-6", f"{PH}3 p0.9 | {FIRE}11-Audio g-2 l0.5 | hit22 g-4 l0.4"),
        "headbutt": melee("M", "swish-5 p0.85", f"sfx100v2_wood_hit_01 p0.9 | {PH}4 g-1"),
        "elbow_check": melee("M", "swish-6 p0.9", f"{PM}0 p0.85 | sfx100v2_wood_hit_02 g-6 | wet_towel_on_floor-08 g-6 l0.3"),
        "running_lariat": melee("M", "sfx100v2_air_03 p0.65 | swish-7 p0.7", f"{PH}0 p0.85 | wet_towel_on_floor-01 g-1 l0.35 | hit24 g-4 l0.45"),
        "rebound_dropkick": melee("M", "sfx100v2_air_02 p0.9 l0.5 | swish-3 p0.8 g-2", f"{PH}1 | hit19 g-3 l0.4"),
        "ultimate": ultimate(
            f"{FIRE}10-Audio raw l1.5 p0.9 | {FIRE}18-Audio l1.4 g-3 fi0.4 | sfx100v2_thunder_01 raw p0.8 l1.4 g-6 fi0.6",
            f"{FIRE}3-Audio l1.2 | sfx100v2_air_02 p0.6 l0.9 g-2 | {FIRE}17-Audio g-4 l1.2",
            f"{PH}2 p0.75 | explosion_crunch_001 g-1 | Earth Spell Impact 4 s0.2 g-3 l1.3 | hit35 p0.85 | wet_towel_on_floor-03 p0.8 g-4"),
    },
    # Each attack sounds like its element.
    "elemental": {
        "gust_palm": melee("L", "sfx100v2_air_03 | swish-9 g-5", f"{PM}0 g-2 | sfx100v2_air_03 p0.8"),
        "water_whip": melee("L", "splash_14 p1.1 | swish-10 g-3", f"splash_10 | splash_03 l0.4 g-3 | {PM}1 g-4"),
        "flame_fist": melee("L", f"{FIRE}7-Audio l0.35 | swish-5 g-5", f"{FIRE}6-Audio l0.4 | {PM}2 g-1"),
        "tide_ember_kick": melee("H", f"splash_08 l0.4 | {FIRE}9-Audio l0.45 @0.08 | swish-7 g-4", f"{PM}3 | splash_10 g-3 | {FIRE}8-Audio l0.4 g-3"),
        "fireball": shot("S", f"{FIRE}14-Audio l0.35 fi0.1 | spell_fire_07 g-5", f"{FIRE}11-Audio l0.7 | sfx100v2_air_02 p0.8 l0.5 g-7", f"Fire Spell Impact 5 s0.2 l0.9 | explosion_crunch_000 g-4 l0.6 | {PM}4 g-5"),
        "tidal_wave": shot("S", "bubble_03 | splash_11 l0.4 g-3", "Water Spell Impact 3 l1.2 | splash_07 p0.8 g-3 | splash_04 p0.8 g-4", f"splash_10 p0.9 | splash_12 g-2 l0.5 | {PM}0 g-4"),
        "cyclone": shot("S", "sfx100v2_air_03 p0.8 | swish-9 @0.1 g-3", "Wind Spell Impact 5 l1.3 | sfx100v2_air_01 p0.7 l1.2 g-5", f"sfx100v2_air_03 p0.75 | {PM}1 | Wind Spell Impact 1 s0.2 l0.4 g-6"),
        "rock_wall": shot("S", "stones_04 | swish-7 p0.7 g-6", "Earth Spell Impact 3 l1.1 | rock_break_0 g-4 | bfh1_rock_falling_01 g-6", f"rock_break_0 p0.85 | {PH}0 g-2 | stones_01 g-6"),
        "four_element_orb": shot("X", f"Retro Charge 07 s0.1 l0.6 g-6 fi0.15 | {FIRE}16-Audio l0.5 g-3 | splash_11 g-6 l0.5 | Wind Spell Impact 3 l0.6 g-5", f"Healing Spell Impact 11 l1.1 g-2 | {FIRE}12-Audio l1.0 | Water Spell Impact 2 s0.2 l0.9 g-4", f"Fire Spell Impact 3 s0.3 l0.6 | splash_10 g-4 | stones_04 g-5 | {PM}2 g-4"),
        "stone_fist": melee("M", "swish-3 p0.8 | stones_04 g-8", f"rock_break_0 l0.35 | {PH}1 g-2"),
        "frost_sweep": melee("M", "swish-7 | sfx100v2_misc_18 g-6", f"bfh1_glass_hit_02 | Ice Spell Impact 5 s0.15 l0.6 g-1 | {PM}3 g-3"),
        "blazing_knee": melee("M", f"{FIRE}8-Audio p0.9 l0.5 | swish-3 g-4", f"{FIRE}1-Audio l0.6 g-1 | {PH}2"),
        "gale_kick": melee("M", "sfx100v2_air_02 p0.9 l0.5 | swish-4 g-4", f"{PM}4 | sfx100v2_air_03 p0.65 g-1"),
        "ultimate": ultimate(
            f"{FIRE}5-Audio raw l1.5 g-1 | Water Spell Impact 1 raw @0.3 l1.2 g-4 | Wind Spell Impact 2 raw @0.1 l1.4 g-3 | Earth%20Element raw @0.4 l1.1 g-4",
            "Retro Charge 13 raw l0.9 g-4 fi0.3 | Wind Spell Impact 5 l0.9 g-2 | bfh1_rock_falling_03 g-6",
            f"Fire Spell Impact 4 | explosion_crunch_004 g-2 | Water Spell Impact 4 s0.2 g-5 | cave_in g-7 l2.0 | {PH}0 g-4",
            f"{FIRE}2-Audio s1.1 l1.3 | Healing Spell Impact 11 g-2 l1.3 | sfx100v2_thunder_01 g-6 l1.3"),
    },
    # Recorded guns, boots and gun metal.
    "soldier": {
        "knife_stab": melee("L", "draw_knife3 l0.25 | swish-12 g-3", f"knife_slice_48 p1.05 l0.3 | {PM}0 g-3"),
        "elbow": melee("L", "swish-4", f"{PM}1 | hit17 g-4 l0.3"),
        "front_kick": melee("L", "swish-7", f"{PM}2 p0.9 | hit30 g-3 l0.35"),
        "rifle_butt": melee("H", "swish-3 p0.85 | 100-CC0-SFX_0/metal_03 g-9", f"{PH}0 | 100-CC0-SFX_0/metal_01 g-4 | sfx100v2_wood_hit_02 g-5"),
        "rifle_burst": shot("S", "100-CC0-SFX_0/switch_01 | lock_02 g-3", "C_28P l0.45 | HeavyShot_02 g-8", f"sfx100v2_hit_02 | {PM}3 g-2 | sfx100v2_hit_03 g-5"),
        "grenade": shot("S", "lock_01 | 100-CC0-SFX_0/tools_02 g-5 l0.3", "swish-7 p0.85 | 100-CC0-SFX_0/metal_02 g-10", "BlastImpact_01 g-3 | Chunky%20Explosion l1.5 | bfh1_rock_falling_01 g-9"),
        "rocket_launcher": shot("S", "100-CC0-SFX_0/machine_02 g-3 l0.3 | lock_03 @0.1", "rocket_01 l1.3 | cannon_02 g-3 l0.7 | sfx100v2_air_02 p0.7 g-6", "explosion_crunch_001 | Chunky%20Explosion l1.6 g-3 | BlastImpact_02 g-4"),
        "minigun": shot("S", "sfx100v2_loop_machine_04 p1.5 l0.6 fi0.1 | sfx100v2_loop_machine_03 g-4 l0.6", "G_22P l0.35 | HeavyShot_01 g-9 l0.2", f"sfx100v2_hit_02 p1.1 | {PM}4 g-3"),
        "missile_barrage": shot("X", "100-CC0-SFX_0/machine_01 p0.9 l0.4 | 100-CC0-SFX_0/metal_12 g-6 l0.7 | beep_02 @0.2 g-8", "rocket_01 p1.35 l0.8 | fw_02 g-6 l0.6 | cannon_04 g-5 l0.4", "BlastImpact_03 g-2 | explosion_crunch_000 | explosion_01 g-3 l0.9"),
        "bayonet_thrust": melee("M", "swish-11 p0.8 | sword.4 p1.1 g-5 l0.3", f"knife_slice2 s0.2 | {PM}0 g-1 | 100-CC0-SFX_0/metal_03 g-10"),
        "stock_shove": melee("M", "swish-6 p0.85", f"sfx100v2_wood_hit_02 p0.85 | {PM}1 p0.85 | 100-CC0-SFX_0/metal_04 g-9 l0.3"),
        "sliding_tackle": melee("M", "sfx100v2_air_02 p0.65 l0.6 | bfh1_rock_falling_09 g-4 l0.5", f"{PH}1 p0.95 | wet_towel_on_floor-02 g-3 l0.3"),
        "retreat_shot": shot("M", "swish-4 | 100-CC0-SFX_0/switch_02 g-3", "D_32P l0.7", f"sfx100v2_hit_02 p0.9 | {PH}2 g-3 | sfx100v2_hit_03 g-5"),
        "ultimate": ultimate(
            "sfx100v2_loop_machine_04 raw p0.8 l1.4 fi0.7 g-3 | 100-CC0-SFX_0/metal_12 g-2 | beep_01 @0.55 g-6 | beep_01 @0.75 g-5 | beep_01 @0.95 g-4 p1.1 | beep_01 @1.12 g-3 p1.2 | beep_01 @1.26 g-2 p1.3",
            "lock_03 | 100-CC0-SFX_0/machine_02 g-3",
            "explosion_crunch_004 | Chunky%20Explosion l2.8 g-1 | BlastImpact_01 g-3 | low_frequency_explosion_000 g-5 | bfh1_rock_falling_01 @0.3 g-10",
            "rocket_01 p0.75 l1.8 | cannon_01 p0.8 g-1 | explosion_02 g-5 | sfx100v2_air_01 p0.6 l1.5 g-6"),
    },
    # Bare fists and shin bone: dry cracks with a deep body.
    "mo": {
        "power_jab": melee("L", "swish-13 p0.7", f"qubodupPunch01 | {PM}0 g-3"),
        "straight_cross": melee("L", "swish-12 p0.75", f"qubodupPunch04 | {PM}1 g-3"),
        "liver_hook": melee("L", "swish-5 p0.9", f"qubodupPunch02 p0.9 | {PM}2 g-2 | hit27 g-6 l0.3"),
        "overhand_right": melee("H", "swish-7 p0.75 | sfx100v2_air_03 p0.75 g-5", f"{PH}0 | qubodupPunch05 g-1 | hit33 g-3 l0.4"),
        "flying_elbow": melee("S", "sfx100v2_air_02 p0.85 l0.5 | swish-3 p0.8 g-1", f"{PH}1 | sfx100v2_wood_hit_01 g-3 | hit25 g-4 l0.4"),
        "calf_kick": melee("S", "swish-3 p0.9 | swish-9 g-3", f"wet_towel_on_floor-03 l0.35 | {PH}2 | sfx100v2_wood_hit_03 g-9 l0.2"),
        "double_leg_takedown": melee("S", "sfx100v2_air_02 p0.7 l0.6 g-2 | bfh1_rock_falling_09 p0.8 g-7 l0.4", f"wet_towel_on_floor-06 p0.9 l0.3 | {PM}3 p0.8 | paper_02 g-8 l0.3"),
        "takedown_slam": melee("S", "swish-8 p0.65 | paper_02 p0.7 g-5", f"{PH}3 p0.75 | wet_towel_on_floor-03 p0.8 | hit21 g-2 l0.5 | explosion_crunch_000 g-8 l0.5"),
        "ankle_pick": melee("S", "swish-8 p0.8 | bfh1_rock_falling_09 g-7 l0.4", f"wet_towel_on_floor-02 p0.9 l0.3 | {PH}4 p0.9 g-1"),
        "cage_blitz": melee("X", "sfx100v2_air_02 p0.8 l0.5 | swish-13 p0.7 @0.05 | swish-12 p0.7 @0.19 | swish-5 @0.33 | swish-3 @0.48 | swish-7 p0.8 @0.63", f"qubodupPunch04 | {PH}0 g-2 | hit23 g-4 l0.3"),
        "lunging_uppercut": melee("M", "swish-9 p0.85", f"{PH}1 p1.1 | qubodupPunch03 g-2"),
        "stiff_arm": melee("M", "swish-6", f"{PM}4 p0.85 | wet_towel_on_floor-05 g-4 l0.3"),
        "blitz_hook": melee("M", "sfx100v2_air_03 p0.8 | swish-5 p0.75", f"{PH}2 | qubodupPunch02 g-2 | hit31 g-4 l0.4"),
        "spinning_backfist": melee("M", "swish-7 p0.95 | swish-9 @0.07", f"qubodupPunch05 | {PH}3 g-2 | wet_towel_on_floor-08 g-5 l0.3"),
        "ultimate": ultimate(
            f"Earth%20Element raw p0.85 l1.5 | {FIRE}18-Audio l1.4 g-4 fi0.5 | sfx100v2_thunder_01 raw p0.7 l1.5 g-3 fi0.5 | bfh1_rock_falling_01 @0.6 g-9",
            "sfx100v2_air_02 p0.55 l0.6 | swish-7 p0.6 @0.15",
            f"Earth Spell Impact 5 s0.4 l1.6 | {PH}0 p0.8 | cave_in g-6 l2.0 | rock_break_0 g-3",
            f"{PH}4 p0.65 g-1 | low_frequency_explosion_000 | Earth Spell Impact 4 s0.1 l1.6 | rock_break_0 p0.7 g-2 | cave_in p0.85 g-5 l2.4"),
    },
    # Crisp gloves, and a laptop full of static.
    "belal": {
        "jab": melee("L", "swish-12", f"{PM}0 p1.15 | hit10 g-3 l0.25"),
        "cross": melee("L", "swish-10 p0.9", f"{PM}1 p1.08 | hit15 g-3 l0.3"),
        "hook": melee("L", "swish-6 p1.05", f"{PM}2 p1.05 | hit28 g-3 l0.3"),
        "uppercut": melee("H", "swish-9 p0.8 | swish-3 g-4", f"{PH}1 p1.05 | hit37 g-2 l0.4"),
        "brain_hack": shot("S", "terminal_01 | terminal_08 @0.09 | terminal_06 @0.18", "sci-fi-sfx/weird_01 g-1 | retro_beep_04 g-4 | sfx_08a g-3", "retro_beep_05 l0.35 g-3 | EnergyZap | Retro Electric Sparks 01 g-6 l0.4"),
        "firewall": shot("S", "terminal_07 | terminal_04 @0.1 g-3", f"powerup g-1 l0.9 | {FIRE}19-Audio l1.0 g-3 | Retro Electronic Burst 05 g-6 l0.7", f"ElectroZap | {FIRE}6-Audio l0.4 g-3 | {PM}3 g-4"),
        "phone_shock": shot("S", "beep_03 | sfx_05a g-4", "ZapLauncher_01 l0.7 | Retro Electric Sparks 22 g-4 l0.6", f"ElectroZap p1.1 | Retro Electric Sparks 01 g-4 l0.35 | {PM}4 g-6"),
        "overcharge": melee("S", "HeavyZap p0.9 | retro_beep_06 g-7 | swish-5 g-5", f"HeavyZap p1.1 l0.4 | {PM}0 g-1 | Retro Electric Sparks 01 g-6 l0.4"),
        "system_crash": shot("X", "terminal_01 | terminal_08 @0.07 | terminal_06 @0.14 | terminal_07 @0.2 | Retro Charge 07 p1.2 l0.45 fi0.1 g-5", "EMP_02 l1.2 g-1 | powerdown g-3 l1.4 | Laser Beam 1 l1.3 g-4", f"EnergyZap p0.9 | ElectroZap p0.85 g-2 | {PM}1 g-5"),
        "body_hook": melee("M", "swish-1 p0.9", f"{PM}3 p0.95 | wet_towel_on_floor-04 g-3 l0.25"),
        "check_hook": melee("M", "swish-6 p0.95", f"{PM}4 p1.1 | hit32 g-3 l0.3"),
        "superman_punch": melee("M", "sfx100v2_air_03 p0.85 | swish-12 p0.8 @0.03", f"{PH}2 p1.05 | hit36 g-3 l0.4"),
        "pull_counter": melee("M", "swish-8 | swish-10 @0.05", f"{PH}3 p1.1 g-1 | hit12 g-3 l0.3"),
        "ultimate": ultimate(
            "powerdown raw l1.5 g-1 | terminal_01 @0.05 g-5 | terminal_08 @0.2 g-5 | terminal_06 @0.33 g-5 | terminal_09 @0.46 g-5 | terminal_04 @0.58 g-6 | Retro Electric LoFi 01 g-7 l1.4 | charge p1.4 raw l1.5 g-5",
            "Retro Charge StereoUP 12 l0.8 | terminal_02 g-8",
            f"ElectricExplosion | EMP_03 g-3 | hit35 g-6 l0.4 | {PH}0 g-4 | bfh1_glass_breaking_06 @0.1 g-10",
            "EMP_01 p0.8 | Retro Electronic Burst 05 g-2 l1.6 | Lightning Spell Impact 3 l1.6 g-3 | deathboom l1.6 g-6"),
    },
    # Brass knuckles, daggers and one Chevy.
    "sami": {
        "knuckle_jab": melee("L", "swish-1 p1.05", f"{PM}0 | bfh1_metal_hit_01 g-8 | sfx100v2_hit_01 g-4 l0.25"),
        "body_blow": melee("L", "swish-2", f"{PM}1 p0.9 | wet_towel_on_floor-08 g-4 l0.25 | bfh1_metal_hit_05 g-9"),
        "knuckle_hook": melee("L", "swish-5", f"{PM}2 | sfx100v2_hit_01 g-2 l0.3 | bfh1_metal_hit_04 g-9 l0.25"),
        "iron_haymaker": melee("H", "swish-7 p0.7 | sfx100v2_air_03 p0.7 g-5", f"{PH}0 | 100-CC0-SFX_0/metal_09 g-4 | hit24 g-4 l0.4"),
        "chevy_bolt": shot("S", CAR_START, CAR_DRIVE, CAR_CRASH),
        "bolt_drop": shot("S", CAR_START, CAR_DRIVE, CAR_CRASH),
        "dagger_rush": melee("S", "sword.3 p1.2 l0.25 | sword.4 p1.25 @0.12 l0.25 | sword.6 p1.2 @0.24 l0.25 | swish-10 g-4 | swish-11 @0.13 g-4 | swish-12 @0.25 g-4", f"knife_slice_48 p1.2 l0.25 | {PM}3 g-5"),
        "twin_fang": melee("S", "sword.4 l0.3 | sword.3 p0.95 @0.07 l0.35 | swish-9 g-3", f"knife_slice2 p1.05 s0.2 | knife_slice_48 @0.06 g-2 | {PM}4 g-2"),
        "bolt_rampage": shot("X", CAR_START, CAR_DRIVE, CAR_CRASH),
        "gut_punch": melee("M", "swish-2 p0.9", f"{PM}4 p0.85 | wet_towel_on_floor-06 g-2 l0.3 | bfh1_metal_hit_05 g-9"),
        "backhand": melee("M", "swish-6 p1.1", f"wet_towel_on_floor-05 p1.15 l0.3 | {PM}0 g-1 | bfh1_metal_hit_06 g-10 l0.2"),
        "running_haymaker": melee("M", "sfx100v2_air_03 p0.7 | swish-7 p0.75", f"{PH}3 | 100-CC0-SFX_0/metal_01 g-6 | hit22 g-4 l0.4"),
        "dagger_throw": shot("M", "swish-13 p0.9 | draw_knife3 g-5", "blade_01 | swish-10 p1.1 g-3 | sword.4 p1.4 l0.25 g-5", f"knife_slice2 p1.15 s0.2 | {PM}1 g-3 | sfx100v2_metal_hit_02 g-9"),
        "ultimate": ultimate(
            f"{CAR_START} | car%20acceleration s0.6 p1.2 @0.5 l1.0",
            "car%20acceleration s1.4 p1.2 l0.5 fi0.1",
            CAR_CRASH, CAR_DRIVE),
    },
    # Glassy runes, deep space and dragons.
    "rabaa": {
        "spark_palm": melee("L", "sfx_12c | swish-10 g-5", f"EnergyZap p1.2 l0.3 | {PM}0 g-2 | spell_02 g-6"),
        "rune_swipe": melee("L", "sfx_12a | swish-9 p1.1 g-5", f"spell_02 p1.1 | {PM}1 g-1"),
        "arcane_burst": melee("L", "sfx_12b p0.9 | swish-5 g-5", f"spell_01 p1.1 | {PM}2 | GravityBomb_01 g-6"),
        "arcane_lance": melee("H", "Retro Charge Magic 11 l0.5 | sword.4 p1.1 l0.35 g-3", f"spell_01 p0.9 | {PH}0 g-1 | sfx100v2_glass_03 g-7"),
        "little_dragon": shot("S", "creature_roar_03 p1.3 | dragonflap p1.6 l0.5 g-6", f"{FIRE}8-Audio l0.5 | {FIRE}7-Audio p0.9 g-3 l0.5", f"{FIRE}6-Audio l0.45 | {PM}3 g-2 | spell_02 g-10"),
        "rune_eruption": shot("S", "Healing Spell Impact 4 l0.5 | stones_04 g-8", "Earth Spell Impact 2 l0.9 | Healing Spell Impact 14 s0.1 l0.9 g-3", f"spell_01 | {PM}4 | bfh1_rock_hit_01 g-6"),
        "gravity_well": shot("S", "fout-02 l0.5 g-2 fi0.1", "GravityBomb_03 p0.7 | teleport_02 raw s0.4 l1.2 g-2 | fout-01 l1.3 g-5", f"GravityBomb_02 | {PM}0 g-3"),
        "blink": ("S", {"swing": "teleport_1 | Healing Spell Impact 10 l0.6 g-4 | sfx100v2_air_03 g-5"}),
        "meteor_storm": shot("X", "fout-03 raw s0.4 l0.9 g-1 | sfx100v2_thunder_01 raw s0.3 l0.9 g-5 fi0.2", f"{FIRE}3-Audio p0.85 l0.8 | fw_02 p0.55 l0.8 g-3", "BlastImpact_02 g-1 | Fire Spell Impact 2 s0.4 l0.9 g-1 | rock_break_0 g-4"),
        "rune_jab": melee("M", "sfx_12c p0.9 | swish-12 g-5", f"spell_02 p0.95 | {PM}1 | sfx100v2_glass_04 g-9"),
        "warding_pulse": melee("M", "Healing Spell Impact 9 l0.45 g-1 | swish-8 g-5", f"GravityBomb_01 p1.1 | {PM}2 g-1 | spell_02 p0.8 g-4"),
        "comet_kick": melee("M", f"Retro Charge StereoUP 01 l0.6 g-3 | sfx100v2_air_02 p0.8 l0.5 | {FIRE}9-Audio g-8 l0.4", f"{PH}1 | spell_01 g-1 | {FIRE}7-Audio g-6 l0.3"),
        "parting_spark": shot("M", "sfx_12b p1.1 | swish-8 g-4", "Healing Spell Impact 12 l0.7 g-1 | EnergyZap p1.3 g-3", f"spell_02 p1.15 | EnergyZap g-3 | {PM}3 g-3"),
        "ultimate": ultimate(
            f"creature_roar_02 p0.6 @0.35 l1.1 | creature_roar_03 p0.5 @0.4 g-2 l1.1 | dragonflap p0.9 g-4 l0.9 | fout-03 raw s0.3 l1.4 g-7 | {FIRE}23-Audio s6.5 raw l1.4 g-8 fi0.8",
            "creature_roar_01 p0.65 | dragonflap g-3 l0.8 | Healing Spell Impact 1_s08 l0.8 g-6",
            f"Fire Spell Impact 1 | {FIRE}13-Audio l1.6 g-2 | explosion_crunch_004 g-3 | {PH}0 g-4",
            f"{FIRE}4-Audio l2.6 | {FIRE}15-Audio l2.6 g-2 | creature_roar_02 p0.55 g-3 | {FIRE}18-Audio p0.8 l2.6 g-3"),
    },
    # Machete, real firearms, and energy weapons with a synthetic edge.
    "abumeshal": {
        "machete_slash": melee("L", "machete_vs_spatula_8 l0.3 g-6 | sword.3 p0.85 l0.35 | swish-10 g-3", f"knife_slice_48 p0.9 | {PM}0 g-2"),
        "back_slash": melee("L", "sword.6 p0.85 l0.35 | swish-9 g-3", f"knife_slice2 p0.95 s0.2 | {PM}1 g-2"),
        "pistol_shot": shot("L", "100-CC0-SFX_0/switch_02", "X_31P l0.6", f"sfx100v2_hit_02 p1.05 | {PM}2 g-3 | sfx100v2_hit_03 g-5"),
        "shotgun_blast": shot("H", "lock_02 | 100-CC0-SFX_0/switch_01 @0.06", "N_26P l1.1 | HeavyShot_03 g-6", f"{PH}0 | sfx100v2_hit_02 g-2 | wet_towel_on_floor-01 g-5 l0.3"),
        "plasma_rifle": shot("S", "sfx_13c l0.4 | sfx_07c g-4", "Laser Pistol 2 l0.45 | sfx_01c g-6", f"EnergyZap | {PM}3 g-3 | sfx_07b g-6"),
        "strike_drone": shot("S", "beep_03 | sfx100v2_loop_machine_03 p1.5 l0.5 fi0.1 g-3", "sfx100v2_loop_machine_03 p1.7 l1.4 | sfx100v2_loop_machine_02 p2 l1.4 g-6 | sfx_08b g-9", "BlastImpact_03 | explosion_01 g-1 l1.0 | ElectroZap g-7"),
        "energy_blade": melee("S", "Laser Rifle 5 p1.2 l0.8 g-3 | sword.7 p0.8 l0.5 g-3 | swish-7 g-4", f"HeavyZap l0.45 | knife_slice2 s0.2 g-3 | {PM}4 g-2"),
        "power_gauntlet": melee("S", "powerup p1.4 l0.5 g-3 | swish-7 p0.7", f"{PH}1 p0.9 | shieldhit l0.6 g-3 | 100-CC0-SFX_0/metal_09 g-6"),
        "hyper_beam": shot("X", "Retro Charge StereoUP 12 p0.9 l0.6 | charge p1.6 raw s1.2 l0.6 g-4 | sfx_13a g-8", "Laser Beam 2 l1.6 | Laser Rifle 2 g-4 l1.0", f"EnergyZap p0.85 | {PM}0 g-4 | ElectroZap p0.8 g-4"),
        "machete_lunge": melee("M", "sword.4 p0.8 l0.4 | sfx100v2_air_03 g-4", f"knife_slice2 p0.88 s0.2 | {PM}2 g-1"),
        "cross_cut": melee("M", "sword.3 p0.8 l0.3 | sword.6 p0.85 @0.08 l0.35 | swish-9 g-4", f"knife_slice_48 p0.85 | knife_slice2 s0.2 @0.05 g-3 | {PM}4 g-2"),
        "jet_knee": melee("M", "rocket_01 p1.8 l0.5 | sfx100v2_air_03 g-3", f"{PH}2 | shieldhit p1.2 l0.4 g-6"),
        "quick_draw": shot("M", "swish-13 | 100-CC0-SFX_0/switch_02 g-2", "A_42P l0.75", f"sfx100v2_hit_02 p0.95 | {PH}3 g-3 | sfx100v2_hit_03 g-5"),
        "ultimate": ultimate(
            "charge p1.6 raw s0.8 l1.5 | Retro Charge 13 raw p1.2 l1.5 g-3 fi0.5 | beep_01 @0.3 g-9 | beep_01 @0.7 g-8 p1.1 | beep_01 @1.1 g-7 p1.2",
            "sfx_13b | Laser Rifle 3 raw l0.5 g-3 fi0.1",
            f"ElectricExplosion g-1 | explosion_crunch_004 g-1 | BlastImpact_01 g-3 | {PH}0 g-5 | low_frequency_explosion_000 g-4",
            "doomsday_laser_cannon s3.5 l2.6 g-2 | Laser Beam 4 l2.6 | Laser Rifle 2 g-3 | explosion_crunch_001 g-6"),
    },
}

COMMON = {
    "block_1": (-20.0, f"{PM}0 p0.8 lp1800 | wet_towel_on_floor-05 g-6 l0.2"),
    "block_2": (-20.0, f"{PM}1 p0.8 lp1800 | wet_towel_on_floor-08 g-6 l0.2"),
    "block_3": (-20.0, f"{PM}3 p0.8 lp1800 | wet_towel_on_floor-04 g-6 l0.2"),
    "block_shield": (-19.0, f"sfx100v2_glass_04 p0.7 g-3 | spell_02 p0.75 | {PM}2 p0.8 lp1800 g-2"),
    "fall": (-19.0, f"wet_towel_on_floor-03 p0.75 lp3000 | {PH}4 p0.7 g-1"),
    "step": (-29.0, "swish-9 p1.1 | sfx100v2_footstep_01 g-3"),
    "roll": (-27.0, "sfx100v2_footstep_01 | paper_02 p0.8 g-1 l0.4 | sfx100v2_footstep_02 @0.22 g-2"),
    "jump": (-29.0, "swish-8 p0.9 | sfx100v2_footstep_02 g-2"),
    "land": (-27.0, "sfx100v2_footstep_01 p0.8 | sfx100v2_footstep_wood_03 g-3"),
    "rising_kick": (-23.0, "swish-3 | sfx100v2_air_03 p0.85 g-4"),
    "rising_kick_hit": (-16.0, f"{PH}2 p1.05 | hit29 g-3 l0.35"),
    "round": (-19.0, "bell_01 p0.8 | gong_01 g-5"),
    "fight": (-16.0, "gong_01 p0.8 | gong_02 g-3 | sfx100v2_thunder_01 s0.9 g-10 l0.8"),
    "time_up": (-18.0, "bell_01 p0.8 | bell_01 p0.8 @0.22 | bell_01 p0.8 @0.44"),
    "win": (-18.0, "gong_01 | Healing Spell Impact 13 g-4 l1.2"),
    "menu_move": (-32.0, "item_wood_02 p1.2 l0.12"),
    # A fighter is picked: low and dry, nothing that rings.
    "pick": (-22.0, f"swish-8 g-2 | {PM}1 p0.75 lp1200 l0.25 @0.03 | sfx100v2_wood_hit_01 p0.8 lp1500 g-4 l0.2 @0.03"),
    "menu_press": (-25.0, "sfx100v2_wood_hit_01 p1.2 l0.2 | sfx100v2_metal_04 g-8 l0.25"),
}
