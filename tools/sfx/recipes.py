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

# Abu Meshal's sword and bow: short, dull and dry, in the manner of a certain game about blocks, but mixed
# from the same free sounds as everything else. Never put that game's own files here, they are not free.
CUBE_SWEEP = ["sfx100v2_footstep_02 p1.5 lp900 l0.3 | sfx100v2_misc_19 p0.5 lp900 l0.3 g-10",
              "sfx_15b p1.5 lp1800 l0.3 | 100-CC0-SFX_0/spring_06 p1.3 lp900 l0.3 g-6",
              "sfx100v2_misc_19 p0.5 lp900 l0.3 | sfx100v2_footstep_02 p1.5 lp900 l0.3 g-3",
              "sfx_15a p1.5 lp1800 l0.3 | 25-CC0-bang/bang_10 p1.5 l0.3 g-3"]
CUBE_HIT = ["sfx_22a p1.3 lp1800 l0.3 | hits/hit26 p1.5 lp3500 l0.3 g-3",
            "bfh1_hit_04 p1.15 lp900 l0.3 | 100-CC0-SFX_0/door_close_01 p1.5 lp3500 l0.3 g-3",
            "wet_towel_on_floor-09 p1.5 l0.3 | hits/hit14 p0.9 lp3500 l0.3 g-6"]
CUBE_CRIT = "hits/hit12 p1.5 lp1800 l0.5 | bfh1_hit_01 p0.5 lp1800 l0.5 g-3"
CUBE_KNOCK = "hits/hit06 p0.9 lp3500 l0.5 | hits/hit34 p1.15 l0.5 g-3"
CUBE_BOW = "100-CC0-SFX_0/plop_02 p0.8 lp3500 l0.4 | sci-fi-sfx/shoot_01 p1.15 lp3500 l0.4 g-6"
CUBE_ARROW = ["sfx100v2_metal_hit_01 p1.3 l0.5 | Shoot_02 p0.7 l0.5 g-3",
              "qubodupPunch05 p1.15 l0.5 | Shoot_04 p0.8 l0.5 g-3",
              "qubodupPunch01 p1.0 l0.5 | Shoot_04 p0.8 l0.5 g-3"]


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
        "heavy_strike": melee("H", "sword.2 p0.85 l0.6 | swish-7 p0.8", f"knife_slice2 p0.85 s0.2 | {PH}0 | sword_clash.2 g-12 l0.5"),
        "shuriken": shot("S", "swish-12 p1.1 | blade_03 g-6", "blade_02 p1.2 | sword.3 p1.4 l0.3 g-4", f"sfx100v2_hit_03 | knife_slice_48 p1.35 g-3 | sfx100v2_metal_hit_02 g-6 | {PM}3 g-5"),
        "dash_strike": melee("S", "sfx100v2_air_02 l0.6 g-3 | sword.1 l0.6", f"knife_slice2 p0.92 s0.2 | {PH}1 | slime_04 g-7"),
        "smoke_escape": ("S", {"swing": "25-CC0-bang/bang_08 p0.8 l0.4 | sfx100v2_air_01 l0.9 g-2 | spell_fire_06 g-6"}),
        "whirlwind_blade": melee("X", "Wind Spell Impact 3 p1.2 l1.1 g-3 | sword.1 l0.4 | sword.2 @0.15 l0.4 | sword.3 @0.3 l0.4 | sword.4 @0.45 l0.4 | sword.7 @0.6 l0.4", f"knife_slice_48 l0.3 | {PM}4 | sword_clash.4 g-11 l0.4"),
        "piercing_lunge": melee("M", "sword.4 p0.95 l0.4 | sfx100v2_air_03 g-3", f"knife_slice2 p1.1 s0.2 | {PM}3 g-1"),
        "retreating_slash": melee("M", "sword.7 l0.5 | swish-8 g-3", f"knife_slice_48 p0.92 | {PM}4 g-2"),
        "flying_knee": melee("M", "swish-3 p0.9 | sfx100v2_air_03 p0.8 g-3", f"{PH}2 | qubodupPunch01 g-3"),
        "returning_draw": melee("M", "draw_knife3 g-3 | sword.6 p0.92 l0.45", f"knife_slice2 p0.95 s0.2 | {PH}3 g-3 | sword_clash.5 g-14 l0.4"),
        "twin_draw": melee("S", "sword.4 p1.1 l0.3 | sword.3 @0.09 l0.35 g-1 | swish-11 g-4", f"knife_slice_48 l0.35 | {PM}0 g-3 | sword_clash.2 g-10 l0.3"),
        "moon_splitter": melee("S", "sword.2 p0.8 l0.7 | swish-7 p0.75 | sfx100v2_air_02 p0.8 l0.5 g-4", f"knife_slice2 p0.8 s0.2 | {PH}0 p0.9 | slime_04 g-7"),
        "shadow_sweep": melee("S", "sword.6 p0.9 l0.5 | swish-9 p0.85 g-2", f"knife_slice_48 p0.95 l0.35 | {PM}2 g-1 | wet_towel_on_floor-04 g-6 l0.2"),
        "flash_step": melee("S", "sfx100v2_air_02 p1.3 l0.4 | teleport_02 g-7 l0.3 | sword.1 @0.16 l0.5 g-1", f"knife_slice2 s0.2 | {PH}1 g-1 | slime_04 g-8"),
        "shadow_throw": melee("S", "swish-5 p0.9 | paper_02 g-5", f"{PM}3 p0.9 g-2 | wet_towel_on_floor-05 l0.25"),
        "shadow_drop": melee("S", "swish-8 p0.7 | sfx100v2_air_03 @0.15 p0.8 g-3", f"wet_towel_on_floor-03 p0.8 | {PH}3 p0.85 | paper_03 g-7"),
        "hilt_breaker": melee("S", "swish-2 p0.9 | 100-CC0-SFX_0/metal_02 g-10", f"{PH}2 | sfx100v2_metal_hit_01 g-4 l0.4 | hit25 g-4 l0.3"),
        "shadow_clone": shot("S", "fout-02 l0.4 g-3 fi0.05 | swish-11 p0.8", "sfx100v2_air_02 p0.7 l0.7 | teleport_02 p0.8 g-4 l0.5", f"knife_slice_48 l0.35 | {PM}4 g-1 | sfx_08a p0.7 g-8 l0.3"),
        "falling_point": melee("S", "sword.7 p0.9 l0.5 | swish-3 p0.8", f"knife_slice2 p0.85 s0.2 | {PH}4 g-1 | sword_clash.2 g-9 l0.4"),
        "swallow_kicks": melee("S", "swish-6 | swish-10 @0.10 g-1 | swish-9 p0.9 @0.2", f"{PM}1 p1.05 | hit10 g-4 l0.25"),
        "wall_kick": melee("S", "sfx100v2_air_03 p0.95 | swish-3", f"{PH}1 p1.05 | hit32 g-3 l0.3 | paper_02 g-8"),
        "crescent_kick": melee("S", "sfx100v2_air_02 p0.95 l0.6 | swish-3 p0.9 @0.12", f"{PH}3 | hit36 g-3 l0.4"),
        "ultimate": ultimate(
            "sword_clash.7 g-2 | Wind Spell Impact 4 raw p0.95 l1.5 | sword.9 @0.55 g-4 l0.9 | Retro Charge StereoUP 01 @0.5 g-10 l0.9",
            "sword.1 l0.5 | sfx100v2_air_02 l0.6 g-2 | swish-7",
            f"knife_slice2 s0.2 | {PH}0 g-1 | sword_clash.2 g-8 l0.5"),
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
        "forearm_smash": melee("H", "swish-9 p0.75 | paper_02 g-7", f"{PH}2 p0.9 | wet_towel_on_floor-07 g-3 l0.3 | hit34 g-4 l0.3"),
        "thunder_clap": melee("S", "swish-1 p0.8 | swish-2 p0.8", f"sfx100v2_air_03 p1.3 l0.2 g-4 | wet_towel_on_floor-10 p1.2 | {PM}4 p1.2 | sfx100v2_thunder_01 s0.9 g-8 l0.7"),
        "ground_stomp": shot("S", "swish-3 p0.7 | paper_03 g-6", f"rock_break_0 p0.8 g-1 | {PH}0 p0.7 | Earth Spell Impact 3 l0.8 g-3", f"rock_break_0 p1.0 l0.5 | {PM}1 p0.85 | bfh1_rock_hit_01 g-4"),
        "powerbomb": melee("S", "swish-8 p0.75 | paper_02 p0.8 g-4", f"wet_towel_on_floor-06 l0.3 | {PM}3 p0.8 g-1"),
        "powerbomb_slam": melee("S", "swish-7 p0.6 | sfx100v2_air_02 p0.6 l0.8 @0.2 g-2", f"{PH}0 p0.7 | wet_towel_on_floor-03 p0.7 | explosion_crunch_000 g-6 l0.6 | hit21 g-3 l0.5"),
        "chop_block": melee("S", "sfx100v2_air_02 p0.75 l0.5 | swish-9 g-3", f"wet_towel_on_floor-08 l0.3 | {PH}3 p0.9 | sfx100v2_wood_hit_03 g-8 l0.2"),
        "double_axe_handle": melee("S", "swish-7 p0.7 | swish-9 p0.75 @0.05", f"{PH}1 p0.78 | wet_towel_on_floor-10 g-2 | hit34 g-3 l0.4"),
        "iron_body": ("S", {"swing": "shieldhit p0.7 l0.8 | powerup p0.7 l0.7 g-5 | 100-CC0-SFX_0/metal_09 p0.7 g-6"}),
        "elbow_drop": melee("S", "sfx100v2_air_02 p0.7 l0.6 | swish-9 p0.7", f"{PH}4 p0.75 | wet_towel_on_floor-07 p0.85 | hit21 g-4 l0.4"),
        "stomp_combo": melee("S", "swish-9 p0.85 | swish-7 p0.9 @0.11 | swish-3 p0.8 @0.22", f"{PM}2 p0.85 | wet_towel_on_floor-04 g-3 l0.25"),
        "mule_kick": melee("S", "swish-3 p0.8 | paper_02 g-7", f"{PH}2 p0.85 | hit37 g-3 l0.4 | wet_towel_on_floor-09 g-4 l0.3"),
        "flying_heel_kick": melee("S", "sfx100v2_air_02 p0.8 l0.6 | swish-3 p0.75 @0.14", f"{PH}3 p0.82 | hit36 g-2 l0.4 | wet_towel_on_floor-10 g-4"),
        "ultimate": ultimate(
            f"{FIRE}10-Audio raw l1.5 p0.9 | {FIRE}18-Audio l1.4 g-3 fi0.4 | sfx100v2_thunder_01 raw p0.8 l1.4 g-6 fi0.6",
            "sfx100v2_air_02 p0.7 l0.7 | swish-8 p0.75 g-3",
            f"wet_towel_on_floor-06 l0.3 | {PH}1 p0.85 | hit34 g-3 l0.4"),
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
        "steam_burst": melee("S", f"splash_07 g-4 l0.4 | {FIRE}7-Audio l0.4 g-3", f"Water Spell Impact 2 l0.6 | {FIRE}6-Audio l0.5 g-1 | sfx100v2_air_01 p1.4 l0.6 g-3 | {PM}1 g-3"),
        "magma_fist": melee("S", f"{FIRE}14-Audio l0.4 | stones_04 g-5 | swish-7 p0.75 g-3", f"Fire Spell Impact 5 s0.2 l0.9 | {PH}0 p0.85 | rock_break_0 g-4 l0.6"),
        "flame_dash": melee("S", f"{FIRE}3-Audio l0.6 | fw_02 p0.7 l0.5 g-4", f"{FIRE}6-Audio l0.5 g-2 | {PH}1 | hit28 g-5 l0.3"),
        "undertow": melee("S", "splash_11 l0.4 g-2 | bubble_03", f"splash_10 p0.95 l0.4 | {PM}3 g-3"),
        "undertow_flip": melee("S", "Water Spell Impact 3 l0.9 | splash_04 g-4 @0.2", f"splash_12 p0.85 | {PH}3 p0.85 | wet_towel_on_floor-03 g-2"),
        "rock_ram": shot("S", "stones_04 | swish-7 p0.7 g-6", "Earth Spell Impact 2 l0.6 | bfh1_rock_falling_01 g-4 l0.6", f"rock_break_0 | {PH}2 p0.85 | bfh1_rock_hit_01 g-4"),
        "ice_patch": shot("S", "swish-9 p0.8 g-4 | freeze l0.4 g-3", "Ice Spell Impact 3 l0.9 | freeze l0.8 g-3", "Ice Spell Impact 1 l0.35 g-3 | sfx100v2_glass_04 p1.4 l0.2 g-6"),
        "geyser": shot("S", "bubble_03 p0.8 | stones_04 g-6", "Water Spell Impact 5 l1.0 | splash_07 p0.7 g-2 | sfx100v2_air_01 p0.9 l0.7 g-6", f"splash_12 | {PH}4 g-2 | splash_10 g-3 l0.4"),
        "ember_steps": melee("S", f"{FIRE}7-Audio l0.35 g-4 | swish-6 | swish-10 @0.10 g-1 | swish-9 p0.9 @0.2", f"{PM}0 | {FIRE}6-Audio l0.3 g-3 | hit12 g-5 l0.2"),
        "air_cannon": shot("S", "sfx100v2_air_03 p0.9 | swish-3 g-3", "Wind Spell Impact 3 l0.8 | sfx100v2_air_02 p0.65 l0.6 g-2 | cannon_02 g-10 l0.4", f"Wind Spell Impact 1 l0.6 g-1 | {PH}1 p1.0 | sfx100v2_air_03 p0.7 g-4"),
        "phoenix_kick": melee("S", f"{FIRE}11-Audio l0.7 g-1 | creature_roar_03 p2.0 l0.4 g-10 | swish-3 @0.14", f"Fire Spell Impact 2 s0.4 l0.8 | {PH}3 | hit36 g-4 l0.3"),
        "ultimate": ultimate(
            f"{FIRE}5-Audio raw l1.5 g-1 | Water Spell Impact 1 raw @0.3 l1.2 g-4 | Wind Spell Impact 2 raw @0.1 l1.4 g-3 | Earth%20Element raw @0.4 l1.1 g-4",
            "Retro Charge 13 raw l0.6 g-4 fi0.2 | swish-9 g-3",
            f"Fire Spell Impact 5 s0.2 l0.8 | splash_12 g-3 | {PH}0 g-2",
            f"Healing Spell Impact 11 l1.0 g-1 | {FIRE}12-Audio l0.8 g-2"),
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
        "flash_pop": shot("S", "lock_01 g-2 | swish-10 g-3", "explosion_01 p1.5 l0.4 | sfx100v2_glass_04 p1.5 l0.3 g-6 | HeavyShot_01 p1.3 g-4 l0.3", f"shieldhit p1.8 l0.6 g-5 | {PM}2 g-2"),
        "rifle_sweep": melee("S", "swish-9 p0.8 | 100-CC0-SFX_0/metal_02 g-10", f"{PM}3 | sfx100v2_wood_hit_01 g-3 | wet_towel_on_floor-04 g-5 l0.2"),
        "combat_throw": melee("S", "swish-5 | paper_02 g-5", f"wet_towel_on_floor-05 l0.25 | {PM}4 p0.9 g-2"),
        "combat_slam": melee("S", f"{PM}0 g-4 @0.06 | swish-8 p0.75 @0.18", f"{PH}3 p0.82 | wet_towel_on_floor-03 p0.85 | lock_02 g-9"),
        "claymore": shot("S", "lock_01 | 100-CC0-SFX_0/tools_02 g-4 l0.3", "lock_03 | beep_03 @0.12 g-3 | 100-CC0-SFX_0/metal_02 g-8", "explosion_crunch_001 | BlastImpact_02 g-2 | Chunky%20Explosion l1.2 g-4"),
        "breaching_charge": shot("S", "lock_02 | swish-10 g-4", "beep_03 p1.3 l0.1 | lock_03 g-2", f"explosion_01 l0.8 | BlastImpact_01 g-2 | {PH}2 g-4"),
        "airstrike": shot("S", "lock_01 | swish-7 g-2", "swish-12 p0.8 | sfx100v2_air_01 p0.8 l1.4 fi0.3 g-3", "explosion_crunch_002 | Chunky%20Explosion l1.8 | BlastImpact_03 g-2 | deathboom l1.4 g-6"),
        "boot_stomp": melee("S", "swish-3 p0.85 | swish-9 g-3", f"{PH}4 p0.8 | wet_towel_on_floor-08 l0.3 | sfx100v2_footstep_wood_03 g-3"),
        "drill_kicks": melee("S", "swish-6 | swish-10 @0.10 g-1 | swish-9 p0.9 @0.2", f"{PM}1 p0.92 | hit15 g-4 l0.25"),
        "door_kick": melee("S", "swish-3 p0.82 | paper_03 g-7", f"{PH}0 p0.9 | sfx100v2_wood_hit_01 g-2 | hit37 g-4 l0.4"),
        "paratrooper_drop": melee("S", "sfx100v2_air_02 p0.8 l0.7 | paper_02 p0.7 g-4", f"{PH}2 p0.8 | {PH}4 p0.85 @0.03 | wet_towel_on_floor-07 g-3"),
        "ultimate": ultimate(
            "sfx100v2_loop_machine_04 raw p0.8 l1.4 fi0.7 g-3 | 100-CC0-SFX_0/metal_12 g-2 | beep_01 @0.55 g-6 | beep_01 @0.75 g-5 | beep_01 @0.95 g-4 p1.1 | beep_01 @1.12 g-3 p1.2 | beep_01 @1.26 g-2 p1.3",
            "lock_03 | beep_01 @0.15 g-6",
            f"sfx100v2_metal_hit_02 | beep_03 g-3 | {PM}3 g-3",
            "A_42P l0.6 | sfx100v2_air_03 g-6"),
    },
    # Bare fists and shin bone: dry cracks with a deep body.
    "mo": {
        "power_jab": melee("L", "swish-13 p0.7", f"qubodupPunch01 | {PM}0 g-3"),
        "straight_cross": melee("L", "swish-12 p0.75", f"qubodupPunch04 | {PM}1 g-3"),
        "overhand_right": melee("H", "swish-7 p0.75 | sfx100v2_air_03 p0.75 g-5", f"{PH}0 | qubodupPunch05 g-1 | hit33 g-3 l0.4"),
        "elbow_strike": melee("S", "sfx100v2_air_02 p0.85 l0.5 | swish-3 p0.8 g-1", f"{PH}1 | sfx100v2_wood_hit_01 g-3 | hit25 g-4 l0.4"),
        "calf_kick": melee("S", "swish-3 p0.9 | swish-9 g-3", f"wet_towel_on_floor-03 l0.35 | {PH}2 | sfx100v2_wood_hit_03 g-9 l0.2"),
        "double_leg_takedown": melee("S", "sfx100v2_air_02 p0.7 l0.6 g-2 | bfh1_rock_falling_09 p0.8 g-7 l0.4", f"wet_towel_on_floor-06 p0.9 l0.3 | {PM}3 p0.8 | paper_02 g-8 l0.3"),
        "takedown_slam": melee("S", "swish-8 p0.65 | paper_02 p0.7 g-5", f"{PH}3 p0.75 | wet_towel_on_floor-03 p0.8 | hit21 g-2 l0.5 | explosion_crunch_000 g-8 l0.5"),
        "ankle_pick": melee("S", "swish-8 p0.8 | bfh1_rock_falling_09 g-7 l0.4", f"wet_towel_on_floor-02 p0.9 l0.3 | {PH}4 p0.9 g-1"),
        "cage_blitz": melee("X", "sfx100v2_air_02 p0.8 l0.5 | swish-13 p0.7 @0.05 | swish-12 p0.7 @0.19 | swish-5 @0.33 | swish-3 @0.48 | swish-7 p0.8 @0.63", f"qubodupPunch04 | {PH}0 g-2 | hit23 g-4 l0.3"),
        "lunging_uppercut": melee("M", "swish-9 p0.85", f"{PH}1 p1.1 | qubodupPunch03 g-2"),
        "stiff_arm": melee("M", "swish-6", f"{PM}4 p0.85 | wet_towel_on_floor-05 g-4 l0.3"),
        "blitz_hook": melee("M", "sfx100v2_air_03 p0.8 | swish-5 p0.75", f"{PH}2 | qubodupPunch02 g-2 | hit31 g-4 l0.4"),
        "spinning_backfist": melee("M", "swish-7 p0.95 | swish-9 @0.07", f"qubodupPunch05 | {PH}3 g-2 | wet_towel_on_floor-08 g-5 l0.3"),
        "dirty_boxing": melee("S", "swish-2 p0.9 | swish-9 @0.17", f"{PM}4 p0.85 | {PH}1 g-4 | wet_towel_on_floor-04 g-4 l0.2"),
        "teep_kick": melee("S", "swish-3 | sfx100v2_air_03 g-5", f"{PH}2 | hit32 g-3 l0.3"),
        "spinning_hammerfist": melee("S", "sfx100v2_air_03 p0.8 | swish-7 p0.85 @0.1", f"{PH}0 p0.88 | hit35 g-3 l0.4 | sfx100v2_wood_hit_01 g-6"),
        "sprawl_stance": ("S", {"swing": "bfh1_rock_falling_09 p0.8 g-6 l0.3 | swish-8 p0.75"}),
        "low_jab": melee("L", "swish-1 p1.05", f"{PM}0 p1.05 | hit14 g-4 l0.3"),
        "low_cross": melee("L", "swish-5 p0.95", f"{PM}1 | hit10 g-3 l0.3"),
        "low_hammerfist": melee("H", "swish-7 p0.75", f"{PH}3 p0.85 | wet_towel_on_floor-03 p0.9 g-2 | hit21 g-4 l0.4"),
        "ankle_kick": melee("L", "swish-3 p1.05", f"{PM}2 | wet_towel_on_floor-05 g-4 l0.3"),
        "low_sweep": melee("S", "sfx100v2_air_03 p0.9 | swish-9 p0.85 g-2", f"{PM}4 p0.9 | wet_towel_on_floor-04 g-2 l0.3"),
        "rising_high_kick": melee("S", "swish-3 p0.8 | sfx100v2_air_02 p0.9 l0.5 g-2", f"{PH}2 | hit36 g-3 l0.4 | wet_towel_on_floor-08 g-5 l0.3"),
        "guard_splitter": melee("S", "swish-9 p0.85 | swish-3 g-4", f"{PH}1 p0.95 | hit37 g-2 l0.4 | {PM}2 g-4"),
        "fake_shot": melee("S", "bfh1_rock_falling_09 g-5 l0.3 | swish-6 p0.85 @0.24", f"{PH}4 | hit36 g-2 l0.4"),
        "ground_and_pound": melee("S", "swish-9 p0.8 | swish-7 p0.9 @0.2", f"{PH}2 p0.85 | wet_towel_on_floor-07 g-3 l0.3 | hit21 g-6 l0.3"),
        "switch_kicks": melee("S", "swish-6 | swish-10 @0.10 g-1 | swish-9 p0.9 @0.2", f"{PM}3 p0.9 | hit32 g-3 l0.25 | sfx100v2_wood_hit_03 g-10 l0.2"),
        "spinning_back_kick": melee("S", "sfx100v2_air_03 p0.85 | swish-3 p0.85 @0.05", f"{PH}0 p0.92 | hit37 g-3 l0.4"),
        "flying_switch_knee": melee("S", "sfx100v2_air_02 p0.9 l0.5 | swish-6 p0.8 @0.12", f"{PH}3 p0.95 | hit36 g-3 l0.4"),
        "ultimate": ultimate(
            f"Earth%20Element raw p0.85 l1.5 | {FIRE}18-Audio l1.4 g-4 fi0.5 | sfx100v2_thunder_01 raw p0.7 l1.5 g-3 fi0.5 | bfh1_rock_falling_01 @0.6 g-9",
            "sfx100v2_air_02 p0.7 l0.6 | swish-7 p0.7 g-3",
            f"wet_towel_on_floor-09 l0.3 | {PH}2 p0.85 | paper_02 p0.8 g-4"),
    },
    # Crisp gloves, and a laptop full of static.
    "belal": {
        "jab": melee("L", "swish-12", f"{PM}0 p1.15 | hit10 g-3 l0.25"),
        "cross": melee("L", "swish-10 p0.9", f"{PM}1 p1.08 | hit15 g-3 l0.3"),
        "uppercut": melee("H", "swish-9 p0.8 | swish-3 g-4", f"{PH}1 p1.05 | hit37 g-2 l0.4"),
        "brain_hack": shot("S", "terminal_01 | terminal_08 @0.09 | terminal_06 @0.18", "sci-fi-sfx/weird_01 g-1 | retro_beep_04 g-4 | sfx_08a g-3", "retro_beep_05 l0.35 g-3 | EnergyZap | Retro Electric Sparks 01 g-6 l0.4"),
        "firewall": shot("S", "terminal_07 | terminal_04 @0.1 g-3", f"powerup g-1 l0.9 | {FIRE}19-Audio l1.0 g-3 | Retro Electronic Burst 05 g-6 l0.7", f"ElectroZap | {FIRE}6-Audio l0.4 g-3 | {PM}3 g-4"),
        "phone_shock": shot("S", "beep_03 | sfx_05a g-4", "ZapLauncher_01 l0.7 | Retro Electric Sparks 22 g-4 l0.6", f"ElectroZap p1.1 | Retro Electric Sparks 01 g-4 l0.35 | {PM}4 g-6"),
        "overcharge": melee("S", "HeavyZap p0.9 | retro_beep_06 g-7 | swish-5 g-5", f"HeavyZap p1.1 l0.4 | {PM}0 g-1 | Retro Electric Sparks 01 g-6 l0.4"),
        "data_spike": shot("S", "terminal_02 | swish-8 g-4", "retro_laser_02 p0.9 l0.35 | EnergyZap g-4 l0.35 | swish-12 g-4", f"retro_beep_06 l0.2 g-4 | EnergyZap p1.15 l0.4 | {PM}1 g-2"),
        "cable_trip": melee("S", "swish-3 p1.15 | Retro Electric Sparks 22 g-8 l0.5 | swish-12 @0.06 g-2", f"ElectroZap p1.2 l0.4 g-2 | wet_towel_on_floor-04 p1.2 l0.2 | {PM}2 g-2"),
        "lag_step": melee("S", "teleport_01 l0.5 | retro_beep_02 g-6 l0.12 | retro_beep_02 @0.07 g-6 l0.12", f"{PH}1 p1.08 | hit28 g-3 l0.3 | retro_beep_05 g-9 l0.2"),
        "clinch_shock": melee("S", "swish-5 p0.9 | beep_03 g-8", f"{PM}3 p0.9 g-2 | wet_towel_on_floor-05 l0.25"),
        "clinch_discharge": melee("S", "HeavyZap l0.7 | Retro Electric Sparks 01 g-3 l0.6 | ElectroZap @0.3 g-3 l0.4", f"HeavyZap p1.1 l0.4 g-2 | {PH}2 p0.95 | wet_towel_on_floor-03 p0.8 g-3 @0.04"),
        "total_blackout": shot("X", "terminal_01 | terminal_08 @0.08 | terminal_06 @0.16 | Retro Charge StereoUP 12 l0.5 @0.1 g-4", "EMP_01 p0.8 | Retro Electronic Burst 05 g-2 l1.6 | Lightning Spell Impact 3 l1.6 g-3", f"ElectricExplosion | EMP_03 g-3 | {PH}0 g-4"),
        "password_crack": melee("S", "swish-10 | swish-12 @0.09 g-1 | swish-9 p0.85 @0.18 | retro_beep_01 @0.05 g-10 l0.1", f"{PM}4 p1.05 | hit15 g-3 l0.25 | retro_beep_06 g-9 l0.12"),
        "virus": shot("S", "terminal_03 | terminal_08 @0.1 | terminal_06 @0.2", "sci-fi-sfx/weird_03 l0.7 | creature_slime_03 g-4 l0.5", "sci-fi-sfx/weird_04 l0.5 g-1 | creature_slime_04 g-2 l0.4 | retro_beep_05 p0.8 l0.3 g-6"),
        "blue_screen": shot("S", "terminal_04 | terminal_01 @0.08 | beep_01 @0.14 g-5", "powerdown l0.6 g-2 | swish-3 p0.7 g-1", f"bfh1_glass_breaking_06 l0.7 | {PH}3 p0.8 | EMP_03 g-7 l0.4"),
        "shuffle_kicks": melee("S", "swish-6 | swish-10 @0.11 g-1", f"{PM}2 p0.95 | hit32 g-4 l0.25"),
        "disconnect": melee("S", "sfx100v2_air_03 p0.95 | retro_beep_04 g-8 l0.15", f"{PH}0 p1.0 | EMP_03 p1.2 g-4 l0.5 | hit36 g-4 l0.35"),
        "reboot_kick": melee("S", "powerdown p1.4 l0.35 g-2 | teleport_02 @0.18 l0.4 | swish-3 @0.3 g-2", f"{PH}2 p0.92 | hit35 g-3 l0.4 | retro_beep_05 g-9 l0.2"),
        "body_hook": melee("M", "swish-1 p0.9", f"{PM}3 p0.95 | wet_towel_on_floor-04 g-3 l0.25"),
        "check_hook": melee("M", "swish-6 p0.95", f"{PM}4 p1.1 | hit32 g-3 l0.3"),
        "superman_punch": melee("M", "sfx100v2_air_03 p0.85 | swish-12 p0.8 @0.03", f"{PH}2 p1.05 | hit36 g-3 l0.4"),
        "pull_counter": melee("M", "swish-8 | swish-10 @0.05", f"{PH}3 p1.1 g-1 | hit12 g-3 l0.3"),
        "ultimate": ultimate(
            "powerdown raw l1.5 g-1 | terminal_01 @0.05 g-5 | terminal_08 @0.2 g-5 | terminal_06 @0.33 g-5 | terminal_09 @0.46 g-5 | terminal_04 @0.58 g-6 | Retro Electric LoFi 01 g-7 l1.4 | charge p1.4 raw l1.5 g-5",
            "terminal_01 | terminal_08 @0.08 | terminal_06 @0.16 g-2",
            f"ElectroZap l0.5 | EMP_03 g-4 l0.8 | {PM}2 g-3",
            "Retro Electric Sparks 22 l0.5 | Laser Pistol 2 p0.8 l0.4 g-3"),
    },
    # Brass knuckles, daggers and one Chevy.
    "sami": {
        "knuckle_jab": melee("L", "swish-1 p1.05", f"{PM}0 | bfh1_metal_hit_01 g-8 | sfx100v2_hit_01 g-4 l0.25"),
        "body_blow": melee("L", "swish-2", f"{PM}1 p0.9 | wet_towel_on_floor-08 g-4 l0.25 | bfh1_metal_hit_05 g-9"),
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
        "brass_flurry": melee("S", "swish-1 | swish-2 @0.09 | swish-5 @0.18", f"{PM}0 | bfh1_metal_hit_01 g-7 | sfx100v2_hit_01 g-4 l0.25"),
        "hubcap_roll": shot("S", "swish-9 p0.9 | bfh1_metal_hit_05 g-8", "bfh1_metal_falling_01 l0.7 | sfx100v2_loop_machine_02 p1.8 l0.7 g-9", f"bfh1_metal_hit_04 | {PM}2 g-1 | 100-CC0-SFX_0/metal_08 g-5"),
        "hood_slide": melee("S", "bfh1_metal_falling_01 p0.8 l0.6 g-2 | sfx100v2_air_02 p0.9 l0.6", f"{PH}1 | 100-CC0-SFX_0/metal_08 p0.9 g-3 | hit34 g-5 l0.3"),
        "collar_crusher": melee("S", "swish-5 | paper_02 g-5", f"wet_towel_on_floor-05 l0.25 | {PM}3 p0.95 g-2"),
        "collar_headbutt": melee("S", f"{PM}2 g-2 @0.1 | {PM}4 g-1 @0.28 | swish-9 @0.42", f"{PH}2 p0.92 | hit28 g-3 l0.3 | wet_towel_on_floor-09 g-4"),
        "crowbar": melee("S", "swish-3 p0.9 | bfh1_metal_hit_01 g-10", f"bfh1_metal_hit_04 p0.9 g-1 | {PH}0 | sfx100v2_metal_hit_01 g-5 l0.4"),
        "nitro": ("S", {"swing": "turbo l0.9 | sfx100v2_air_02 p0.8 l0.8 g-3 | fw_02 p0.8 l0.6 g-6"}),
        "tire_drop": shot("S", "swish-8 p0.8 | paper_03 g-6", "swish-7 p0.6 | sfx100v2_air_02 p0.7 l0.4 g-4", f"wet_towel_on_floor-10 p0.7 | {PH}4 p0.75 | 100-CC0-SFX_0/metal_08 g-6"),
        "street_kicks": melee("S", "swish-6 | swish-10 @0.10 g-1 | swish-9 p0.9 @0.2", f"{PM}4 p0.95 | sfx100v2_hit_01 g-4 l0.25 | hit12 g-5 l0.2"),
        "exhaust_kick": melee("S", "fw_02 p0.8 l0.4 g-1 | swish-3", f"{PH}3 | {FIRE}6-Audio l0.35 g-3 | explosion_crunch_000 p1.3 g-7 l0.4"),
        "burnout": melee("S", "car%20acceleration s1.6 p1.4 l0.6 g-4 | swish-3 p0.85 @0.12", f"{PH}1 p0.88 | hit36 g-3 l0.4"),
        "ultimate": ultimate(
            f"{CAR_START} | car%20acceleration s0.6 p1.2 @0.5 l1.0",
            "chain_01 | swish-7 p0.7 @0.1 g-2",
            f"chain_03 | sfx100v2_metal_hit_01 g-2 l0.4 | {PM}1 g-2",
            "chain_02 | sfx100v2_air_02 l0.5 g-4"),
    },
    # Glassy runes, deep space and dragons.
    "rabaa": {
        "spark_palm": melee("L", "sfx_12c | swish-10 g-5", f"EnergyZap p1.2 l0.3 | {PM}0 g-2 | spell_02 g-6"),
        "rune_swipe": melee("L", "sfx_12a | swish-9 p1.1 g-5", f"spell_02 p1.1 | {PM}1 g-1"),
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
        "binding_rune": shot("S", "spell_01 l0.3 g-3 | swish-10 g-4", "Healing Spell Impact 4 l0.6 | teleport_02 p1.3 l0.3 g-3", f"spell_02 | {PM}0 g-3 | sfx100v2_glass_04 p1.2 l0.3 g-6"),
        "serpent_rune": shot("S", "spell_02 p0.8 l0.4 | swish-9 g-4", "creature_slime_02 l0.6 g-3 | Healing Spell Impact 12 l0.8 | sfx100v2_air_01 p1.3 l0.7 g-6", f"spell_01 p0.9 | {PM}2 | creature_slime_01 g-6"),
        "dragon_ride": melee("S", "creature_roar_03 p1.2 l0.7 | dragonflap p1.4 l0.6 g-3 | sfx100v2_air_02 g-5 l0.5", f"{PH}1 | {FIRE}6-Audio l0.4 g-3 | spell_02 g-6"),
        "levitate_slam": melee("S", "spell_02 l0.4 | swish-5 g-4", f"GravityBomb_02 g-1 l0.6 | {PM}3 g-3"),
        "levitate_drop": melee("S", "GravityBomb_03 p0.8 l0.8 g-2 | fout-02 l0.6 g-4 fi0.1", f"{PH}0 p0.8 | wet_towel_on_floor-03 p0.8 | GravityBomb_02 g-5"),
        "seal_breaker": melee("S", "Healing Spell Impact 14 s0.1 l0.4 g-2 | swish-2 g-2", f"spell_01 | {PH}2 | sfx100v2_glass_04 p0.9 l0.5 g-3"),
        "soul_swap": ("S", {"swing": "teleport_01 l0.6 | teleport_02 p0.9 @0.2 l0.7 | Healing Spell Impact 11 g-4 l0.8"}),
        "falling_star": shot("S", "spell_01 l0.3 | swish-10 g-4", f"{FIRE}3-Audio p0.95 l0.6 | fw_02 p0.6 l0.6 g-3", "BlastImpact_02 g-1 | Fire Spell Impact 2 s0.4 l0.8 g-2 | spell_02 g-6"),
        "dancing_sparks": melee("S", "spell_02 p1.4 l0.2 g-6 | swish-6 | swish-10 @0.10 g-1 | swish-9 p0.9 @0.2", f"{PM}1 | EnergyZap p1.3 l0.3 g-4 | spell_02 p1.3 g-9"),
        "repel": melee("S", "Healing Spell Impact 12 l0.4 g-2 | swish-3", f"GravityBomb_01 l0.7 | {PH}3 | sfx100v2_air_03 p0.75 g-3"),
        "dragon_tail": melee("S", "creature_roar_03 p1.0 l0.6 g-3 | sfx100v2_air_02 p0.7 l0.7 | swish-3 p0.7 @0.16", f"{PH}4 p0.85 | spell_01 g-4 | hit36 g-3 l0.4"),
        "ultimate": ultimate(
            f"creature_roar_02 p0.6 @0.35 l1.1 | creature_roar_03 p0.5 @0.4 g-2 l1.1 | dragonflap p0.9 g-4 l0.9 | fout-03 raw s0.3 l1.4 g-7 | {FIRE}23-Audio s6.5 raw l1.4 g-8 fi0.8",
            "dragonflap p1.3 l0.5 | Healing Spell Impact 1_s08 l0.6 g-5",
            f"Fire Spell Impact 1 l0.8 | {FIRE}13-Audio l0.7 g-3 | {PH}0 g-4",
            f"{FIRE}4-Audio l1.0 | creature_roar_03 p1.4 l0.6 g-5"),
    },
    # A diamond sword and a bow, and energy weapons with a synthetic edge.
    "abumeshal": {
        "diamond_slash": melee("L", CUBE_SWEEP[0], CUBE_HIT[0]),
        "back_slash": melee("L", CUBE_SWEEP[1], CUBE_HIT[1]),
        "multishot": shot("H", "paper_02 p0.8 l0.4 | 100-CC0-SFX_0/spring_02 p0.6 l0.3 g-10", f"{CUBE_BOW} | 100-CC0-SFX_0/plop_02 p0.9 lp3500 l0.4 @0.04 g-2 | 100-CC0-SFX_0/plop_02 p0.72 lp3500 l0.4 @0.08 g-3", f"{CUBE_ARROW[0]} | qubodupPunch05 p1.15 l0.4 @0.04 g-3 | qubodupPunch01 p1.1 l0.4 @0.07 g-4"),
        "arrow_volley": shot("S", "paper_02 p1.0 l0.3 | draw_knife3 l0.2 g-8", CUBE_BOW, CUBE_ARROW[1]),
        "strike_drone": shot("S", "beep_03 | sfx100v2_loop_machine_03 p1.5 l0.5 fi0.1 g-3", "sfx100v2_loop_machine_03 p1.7 l1.4 | sfx100v2_loop_machine_02 p2 l1.4 g-6 | sfx_08b g-9", "BlastImpact_03 | explosion_01 g-1 l1.0 | ElectroZap g-7"),
        "sweeping_edge": melee("S", f"{CUBE_SWEEP[2]} | sfx_15a p1.4 lp1800 l0.3 @0.18", f"{CUBE_HIT[2]} | {CUBE_KNOCK}"),
        "power_gauntlet": melee("S", "powerup p1.4 l0.5 g-3 | swish-7 p0.7", f"{PH}1 p0.9 | shieldhit l0.6 g-3 | 100-CC0-SFX_0/metal_09 g-6"),
        "hyper_beam": shot("X", "Retro Charge StereoUP 12 p0.9 l0.6 | charge p1.6 raw s1.2 l0.6 g-4 | sfx_13a g-8", "Laser Beam 2 l1.6 | Laser Rifle 2 g-4 l1.0", f"EnergyZap p0.85 | {PM}0 g-4 | ElectroZap p0.8 g-4"),
        "diamond_lunge": melee("M", CUBE_SWEEP[3], CUBE_CRIT),
        "cross_cut": melee("M", f"{CUBE_SWEEP[0]} | sfx_15b p1.6 lp1800 l0.3 @0.08", f"{CUBE_HIT[0]} | hits/hit12 p1.5 lp1800 l0.5 @0.05 g-2"),
        "jet_knee": melee("M", "rocket_01 p1.8 l0.5 | sfx100v2_air_03 g-3", f"{PH}2 | shieldhit p1.2 l0.4 g-6"),
        "quick_draw": shot("M", "paper_02 p1.1 l0.3 | swish-13 g-5", CUBE_BOW, CUBE_ARROW[2]),
        "stun_baton": melee("S", "beep_03 g-6 | swish-10 | Retro Electric Sparks 22 g-6 l0.4", f"ElectroZap l0.5 | {PM}2 g-2 | Retro Electric Sparks 01 g-5 l0.4"),
        "laser_sweep": melee("S", "sfx_13c l0.3 g-3 | Laser Beam 1 l0.6 g-1", f"EnergyZap | {PM}4 g-4 | Retro Electric Sparks 22 g-5 l0.3"),
        "magnet_grab": melee("S", "powerup p1.3 l0.4 g-3 | sfx_07c g-4", f"shieldhit p0.9 l0.5 | {PM}3 g-3"),
        "magnet_slam": melee("S", "recharge l0.7 g-3 | sfx100v2_loop_machine_03 p1.4 l0.7 fi0.1 g-5", f"{PH}1 p0.8 | wet_towel_on_floor-03 p0.8 | 100-CC0-SFX_0/metal_09 g-5"),
        "energy_shield": ("S", {"swing": "shieldhit p1.2 l0.6 | shieldloop l0.9 g-3 fi0.05"}),
        "shield_burst": melee("S", "powerup p1.5 l0.3 g-4 | sfx100v2_air_03 p0.8", f"shieldhit p0.8 l0.7 | EMP_03 p1.1 l0.6 g-2 | {PH}2 g-3"),
        "piston_punch": melee("S", "100-CC0-SFX_0/machine_02 l0.3 g-2 | powerup p1.5 l0.3 g-4 | swish-7 p0.75 @0.12", f"{PH}0 p0.85 | shieldhit l0.4 g-3 | explosion_crunch_001 g-7 l0.4"),
        "sentry_turret": shot("S", "lock_01 | sfx_07c g-4", "Laser Pistol 1 l0.35 | sfx_01c g-7", "EnergyZap p1.2 l0.3 | sfx_07b g-6"),
        "gravity_boots": melee("S", "GravityBomb_03 p1.1 l0.5 g-3 | swish-9 p0.75", f"{PH}4 p0.75 | GravityBomb_01 l0.6 g-3 | 100-CC0-SFX_0/metal_09 g-7"),
        "servo_kicks": melee("S", "sfx100v2_loop_machine_04 p1.8 l0.3 g-6 | swish-6 | swish-10 @0.10 g-1 | swish-9 p0.9 @0.2", f"{PM}1 p0.95 | 100-CC0-SFX_0/metal_02 g-6 | hit15 g-5 l0.2"),
        "jet_kick": melee("S", "rocket_01 p1.3 l0.5 g-2 | swish-3", f"{PH}3 | explosion_crunch_000 p1.2 g-5 l0.5 | sfx100v2_air_03 p0.7 g-3"),
        "rocket_axe_kick": melee("S", "rocket_01 l0.7 g-2 | sfx100v2_air_02 p0.8 l0.6 g-3", f"{PH}2 p0.8 | 100-CC0-SFX_0/metal_08 p0.85 g-5 | explosion_crunch_003 g-6 l0.5"),
        "ultimate": ultimate(
            "sword.9 l0.9 | draw_knife3 g-4 | Retro Charge StereoUP 01 raw p0.9 @0.3 g-9 l0.9 fi0.3",
            "teleport_02 | swish-8 p0.8 @0.2 g-4",
            f"wet_towel_on_floor-08 l0.3 | {PH}1 g-1"),
    },
}


# What the scenes of the ultimates (scripts/3d/ultimates) add: SCENES[fighter][sound] = (level, recipe).
SCENES = {
    "ninja": {
        "night_wind": (-27.0, "Wind Spell Impact 4 raw p0.6 l2.6 fi0.6"),
        "cut_1": (-17.0, f"sword.4 p1.1 l0.25 | knife_slice_48 l0.3 | {PM}0 g-6"),
        "cut_2": (-17.0, f"sword.3 p1.2 l0.25 | knife_slice2 s0.2 l0.3 | {PM}1 g-6"),
        "cut_3": (-17.0, f"sword.6 p1.1 l0.25 | knife_slice_48 p1.15 l0.3 | {PM}3 g-6"),
        "sheathe": (-22.0, "draw_knife3 p0.55 l1.1 | sword.9 p0.8 l1.2 g-10"),
        "sheathe_click": (-17.0, "lock_01 p1.2 | blade_02 p1.5 g-5 l0.4"),
        "thousand_cuts": (-10.5, f"sword.1 l0.3 | sword.3 @0.04 l0.3 | sword.4 @0.08 l0.3 | sword.2 @0.12 l0.3 | sword.6 @0.16 l0.3 | knife_slice_48 @0.2 | knife_slice2 s0.2 @0.24 | explosion_crunch_000 @0.24 g-1 | {PH}0 @0.24 | sword_clash.1 @0.24 g-4 l1.2"),
    },
    "wrestler": {
        "titan_leap": (-13.0, f"sfx100v2_air_02 p0.55 l1.0 | explosion_crunch_001 g-3 l0.6 | {FIRE}3-Audio l1.0 g-3"),
        "sky_wind": (-24.0, "Wind Spell Impact 2 raw p0.6 l1.8 fi0.3"),
        "titan_fall": (-14.0, f"{FIRE}2-Audio l1.4 fi0.1 | sfx100v2_air_01 p0.5 l1.3 g-1 fi0.3"),
        "titan_crash": (-9.5, f"{PH}2 p0.65 | explosion_crunch_001 | Earth Spell Impact 4 s0.2 g-1 l1.6 | low_frequency_explosion_000 g-1 | wet_towel_on_floor-03 p0.7 g-3 | cave_in g-6 l2.2"),
        "titan_roar": (-15.0, f"creature_monster_02 p0.7 l1.1 | {FIRE}17-Audio g-5 l1.2 | sfx100v2_thunder_01 raw p0.8 l1.4 g-7"),
    },
    "elemental": {
        "cataclysm": (-9.5, f"Fire Spell Impact 4 | explosion_crunch_004 g-1 | Water Spell Impact 4 s0.2 g-3 | Wind Spell Impact 5 l1.2 g-5 | cave_in g-5 l2.2 | {PH}0 g-3 | sfx100v2_thunder_01 g-4 l1.6"),
    },
    "soldier": {
        "scope_on": (-20.0, "sfx_07c | 100-CC0-SFX_0/switch_01 | sfx100v2_loop_machine_04 raw p1.4 l1.2 g-12 fi0.2"),
        "scope_beep": (-21.0, "beep_01"),
        "scope_lock": (-18.0, "beep_01 p1.5 | beep_01 p1.5 @0.11 | beep_01 p1.5 @0.22"),
        "rocket_chase": (-15.0, "rocket_01 p0.9 l1.7 fi0.1 | sfx100v2_air_01 p0.8 l1.5 g-5"),
        "missile_rain": (-15.0, "rocket_01 p1.3 l0.9 | rocket_01 p1.1 l0.9 @0.2 | rocket_01 p1.45 l0.9 @0.4"),
        "siege_blast": (-9.5, "explosion_crunch_004 | Chunky%20Explosion l2.8 | BlastImpact_01 g-2 | low_frequency_explosion_000 g-2 | bfh1_rock_falling_01 @0.3 g-9"),
    },
    "mo": {
        "ultimate_quake": (-9.5, f"{PH}4 p0.65 | low_frequency_explosion_000 | Earth Spell Impact 4 s0.1 l1.6 | rock_break_0 p0.7 g-1 | wet_towel_on_floor-06 p0.8 g-2 | cave_in p0.85 g-5 l2.4"),
    },
    "belal": {
        "panic_glitch": (-15.0, "Retro Electric LoFi 01 l0.5 | Retro Electronic Burst 05 p1.2 l0.5 g-3 | ElectroZap l0.4 g-5"),
        "panic_type": (-21.0, "terminal_01 | terminal_08 @0.1 | terminal_06 @0.18 | terminal_09 @0.29 | terminal_04 @0.36 | terminal_01 p1.1 @0.46 | terminal_08 p0.95 @0.55 | terminal_06 p1.1 @0.64 | terminal_09 @0.75"),
        "panic_enter": (-15.0, "terminal_02 p0.7 | 100-CC0-SFX_0/switch_01 p0.7 | beep_03 @0.12 g-3"),
        "panic_slide": (-21.0, "sfx100v2_misc_18 p1.2 l0.6 | swish-3 p0.9 g-3"),
        "panic_bump": (-15.0, f"{PM}0 p0.95 | wet_towel_on_floor-05 p1.2 l0.25 | creature_misc_03 p1.7 l0.3 g-5"),
        "panic_fall": (-18.0, "sfx100v2_air_01 p0.55 l1.1 fi0.2 | creature_monster_03 p0.8 l0.9 g-4"),
        "panic_crash": (-9.5, f"{PH}0 p0.6 | low_frequency_explosion_000 g-1 | wet_towel_on_floor-03 p0.6 | explosion_crunch_000 g-2 | ElectricExplosion g-5 | creature_misc_03 p0.7 l0.6 g-6 @0.1"),
    },
    "sami": {
        "chain_rattle": (-19.0, "chain_01 | chain_03 @0.25 g-1 | chain_02 @0.5 g-2"),
        "bolt_start": (-17.0, "sfx100v2_door_03 | " + CAR_START + " @0.25"),
        "bolt_rev": (-15.0, "car%20acceleration s0.6 p1.2 l1.0 | fw_02 p0.6 l0.9 g-4"),
        "bolt_drive": (-13.0, "car%20acceleration s1.0 p1.2 l1.3 g-1 | fw_02 p0.6 l1.2 g-3 | sfx100v2_air_01 p0.8 l1.1 g-6"),
        "bolt_crash": (-9.0, CAR_CRASH + " | rock_break_0 g-1 | cave_in p1.2 l1.6 g-4 | bfh1_rock_falling_03 @0.2 g-5"),
        "bolt_brake": (-18.0, "fw_02 p1.3 l0.5 g-2 | bfh1_rock_falling_09 g-3 | bfh1_metal_falling_01 @0.3 g-6"),
    },
    "rabaa": {
        "dark_wind": (-25.0, "Wind Spell Impact 4 raw p0.45 l2.8 fi0.6 | creature_misc_01 p0.4 l2.0 g-9 fi0.4"),
        "dragon_growl": (-20.0, "creature_monster_01 p0.55 l1.2 | creature_misc_02 p0.5 l1.0 g-4"),
        "dragon_roar": (-12.0, "creature_roar_01 p0.6 l1.6 | creature_roar_02 p0.5 @0.12 l1.6 g-1 | creature_roar_03 p0.55 @0.25 l1.5 g-3 | dragonflap g-5"),
        "dragon_breath": (-14.0, f"{FIRE}4-Audio l1.1 | {FIRE}13-Audio l1.0 g-2 | creature_roar_03 p0.8 l0.6 g-5"),
        "dragon_breath_long": (-12.0, f"{FIRE}4-Audio l2.3 | {FIRE}15-Audio l2.3 g-1 | {FIRE}18-Audio p0.8 l2.3 g-2 | creature_roar_02 p0.55 g-3 l1.4"),
        "dragon_blast": (-9.0, f"Fire Spell Impact 1 | {FIRE}13-Audio l1.6 g-2 | explosion_crunch_004 | low_frequency_explosion_000 g-3 | {PH}0 g-4 | creature_roar_01 p0.6 @0.2 g-5"),
    },
    "abumeshal": {
        # The throw through the portal, and the way out of it over the edge.
        "nether_throw": (-12.5, f"swish-7 p0.65 | sfx100v2_air_02 p0.75 l0.7 g-1 | {PH}0 p0.75 @0.05 g-2 | paper_02 p0.8 l0.4 g-8"),
        "nether_fling": (-15.0, f"swish-3 p0.6 @0.05 | sfx100v2_air_03 p0.6 l0.8 | {PM}1 p0.7 g-4"),
        "portal_open": (-15.0, f"{FIRE}7-Audio l0.5 | teleport_01 p0.6 l1.4 g-1 | GravityBomb_03 p0.7 l1.0 g-5"),
        "portal_in": (-14.0, "teleport_02 p0.65 l1.2 | teleport_1 p0.8 l1.0 g-3 | sfx100v2_air_02 p0.6 l0.7 g-6"),
        "lava_fall": (-17.0, "sfx100v2_air_01 p0.6 l1.3 fi0.3"),
        "lava_splash": (-10.5, f"splash_07 p0.6 | splash_12 p0.6 g-1 | Fire Spell Impact 5 s0.2 g-1 l1.2 | explosion_crunch_000 g-5 | bubble_01 p0.6 @0.4 g-5"),
        # Every bite of the lava: a blow, and flesh hissing.
        "lava_burn": (-12.5, f"{PM}2 p0.85 | wet_towel_on_floor-05 l0.25 g-3 | spell_fire_06 l0.6 g-1 | {FIRE}6-Audio l0.6 g-2 | sfx100v2_air_03 hp3500 l0.6 g-4"),
        "lava_burn_2": (-12.5, f"{PM}4 p0.8 | wet_towel_on_floor-08 l0.25 g-3 | spell_fire_04 l0.6 g-1 | {FIRE}11-Audio l0.6 g-2 | sfx100v2_air_01 hp3500 l0.6 g-4"),
        "lava_boil": (-20.0, f"loop_bubbles_1 raw p0.6 l2.1 fi0.2 | {FIRE}2-Audio l2.0 fi0.2 g-2 | bubble_01 p0.6 @0.5 g-3 | bubble_03 p0.55 @1.1 g-3"),
        "portal_out": (-15.0, "teleport_02 p0.9 l0.9 | sfx100v2_air_03 p0.7 g-3 | paper_02 g-8"),
    },
}

COMMON = {
    "ultimate_start": (-17.0, "powerup p0.8 l0.6 | sword_clash.7 g-7 l0.5 | sfx100v2_air_03 p1.2 g-4"),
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
    # The plain kicks that several fighters have.
    "snap_kick": (-26.0, "swish-11 p0.95"),
    "snap_kick_hit": (-18.0, f"{PM}1 p1.05 | hit10 g-4 l0.25"),
    "side_kick": (-25.0, "swish-6 p0.95"),
    "side_kick_hit": (-17.5, f"{PM}3 p0.95 | hit12 g-3 l0.3"),
    "roundhouse": (-23.0, "swish-3 p0.95 | swish-9 p0.8 g-3"),
    "roundhouse_hit": (-15.0, f"{PH}4 p1.0 | hit37 g-3 l0.4"),
    "guard_break": (-15.0, f"sfx100v2_glass_04 p0.9 l0.5 | {PH}3 p0.85 | bfh1_metal_hit_01 g-5"),
    "round": (-19.0, "bell_01 p0.8 | gong_01 g-5"),
    "fight": (-16.0, "gong_01 p0.8 | gong_02 g-3 | sfx100v2_thunder_01 s0.9 g-10 l0.8"),
    "time_up": (-18.0, "bell_01 p0.8 | bell_01 p0.8 @0.22 | bell_01 p0.8 @0.44"),
    "win": (-18.0, "gong_01 | Healing Spell Impact 13 g-4 l1.2"),
    "menu_move": (-32.0, "item_wood_02 p1.2 l0.12"),
    # A fighter is picked: low and dry, nothing that rings.
    "pick": (-22.0, f"swish-8 g-2 | {PM}1 p0.75 lp1200 l0.25 @0.03 | sfx100v2_wood_hit_01 p0.8 lp1500 g-4 l0.2 @0.03"),
    "menu_press": (-25.0, "sfx100v2_wood_hit_01 p1.2 l0.2 | sfx100v2_metal_04 g-8 l0.25"),
}
