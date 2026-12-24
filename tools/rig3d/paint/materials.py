"""What each fighter is made of. A material is:
spots   where the drawing shows it, in pixels from 10 left of and above the figure
arm     True only on arms, False only elsewhere, None on both
along   where on an arm: 0 shoulder, 1 elbow, 2 wrist, 3 knuckles, 4 finger tips
high    where on the rest of the body, 0 floor to 1 hair
front   only the artist's side of the body has it
soft    fades into its neighbours instead of ending in a line of ink
"""
from dataclasses import dataclass

import numpy as np


@dataclass
class Material:
    spots: list
    arm: bool = None
    along: tuple = (-9, 9)
    high: tuple = (0, 1)
    front: bool = False
    soft: bool = False
    behind: tuple = (0, 1)          # and only this high where the artist did not see the body
    color: tuple = None             # if no spot shows it well
    folds: float = 1.0              # how much of the artist's folds the other side repeats


def fits(m, at, on_arm, along):
    ok = np.where(on_arm, (along >= m.along[0]) & (along <= m.along[1]), (at[:, 1] >= m.high[0]) & (at[:, 1] <= m.high[1]))
    return ok if m.arm is None else ok & (on_arm == m.arm)


M = Material
HEADS = dict(high=(.868, 1), arm=False, soft=True)
MATERIALS = {
    "mo": dict(
        hair=M([(440, 60), (340, 100), (545, 110), (440, 90)], **HEADS),
        skin=M([(440, 140), (400, 250), (440, 420), (380, 260)], arm=False, high=(.77, .97), soft=True),
        arm=M([(100, 830), (780, 830), (90, 1250), (130, 1190)], arm=True, along=(.85, 9)),
        cloth=M([(440, 870), (340, 430), (420, 1180), (240, 1400), (460, 460), (250, 1720), (300, 1700)], along=(-9, .8), high=(.13, .87)),
        cuff=M([(730, 740), (150, 740)], arm=True, along=(.55, 1.05)),
        steel=M([(200, 500), (740, 600), (60, 960), (230, 1850), (130, 2030), (690, 500), (180, 1970)], along=(-9, 3.2), high=(0, .80), folds=.5, behind=(0, .17)),
        kneecap=M([(260, 1500), (260, 1580), (620, 1500)], arm=False, high=(.22, .34), front=True),
        middle=M([(440, 620), (440, 660)], arm=False, high=(.66, .75), front=True),
        plate=M([(330, 610), (530, 740), (440, 550), (310, 690)], arm=False, high=(.62, .79), folds=.6),
        leather=M([(300, 430), (420, 975), (240, 1250), (630, 1300), (140, 960), (270, 1660), (290, 1850), (210, 1170), (630, 960)],
                  along=(1.1, 2.4), high=(0, .83)),
        glove=M([(100, 1130), (780, 1130), (60, 1200)], arm=True, along=(2.0, 3.8)),
    ),
    "belal": dict(
        hair=M([(470, 50), (380, 120), (560, 100)], **HEADS),
        skin=M([(480, 120), (480, 300), (480, 370), (400, 250)], arm=False, high=(.80, .97), soft=True),
        arm=M([(75, 1250), (130, 1190), (40, 1100)], arm=True, along=(2.0, 9)),
        shirt=M([(430, 480), (420, 880), (420, 400)], arm=False, high=(.55, .87)),
        cuff=M([(80, 1038), (880, 1038)], arm=True, along=(1.75, 2.12)),
        suit=M([(300, 520), (150, 900), (300, 1300), (270, 1800), (650, 1050), (820, 900)], along=(-9, 2.0), high=(.05, .86)),
        black=M([(480, 700), (390, 570), (480, 860), (420, 650)], arm=False, high=(.55, .82), front=True),
        belt=M([(420, 975), (540, 975)], arm=False, high=(.53, .57), front=True),
        glove=M([(80, 1130), (110, 1080), (850, 1130), (50, 1190)], arm=True, along=(1.95, 3.75)),
        shoe=M([(250, 2080), (180, 2110), (700, 2080)], arm=False, high=(0, .08), folds=.25),
    ),
    "sami": dict(
        hair=M([(490, 50), (400, 130), (590, 120)], **HEADS),
        skin=M([(500, 130), (470, 300), (500, 400), (440, 250)], arm=False, high=(.78, .97), soft=True),
        ankle=M([(270, 1860), (720, 1860)], arm=False, high=(.06, .115)),
        arm=M([(140, 830), (850, 830), (50, 1190), (100, 1130)], arm=True, along=(.8, 9)),
        gi=M([(380, 600), (650, 740), (170, 700), (330, 1080), (280, 440), (540, 1080)], along=(-9, 1.1), high=(.43, .86)),
        vest=M([(500, 520), (480, 480)], arm=False, high=(.68, .82), front=True),
        navy=M([(450, 822), (400, 915), (600, 820)], arm=False, high=(.535, .62)),
        orange=M([(500, 870), (350, 860), (620, 1000), (690, 1130)], arm=False, high=(.39, .60)),
        strap=M([(300, 985), (350, 960)], arm=False, high=(.5, .56)),
        trousers=M([(380, 1250), (300, 1700), (330, 1480), (700, 1700)], arm=False, high=(.1, .48)),
        band=M([(100, 930), (890, 930)], arm=True, along=(1.45, 1.85)),
        wrap=M([(90, 985), (70, 1040), (290, 1815), (910, 1040)], along=(1.65, 3.3), high=(.095, .15)),
        glove=M([(55, 1110), (110, 1080)], arm=True, along=(2.4, 3.7)),
        shoe=M([(200, 1985), (290, 1940), (780, 1985)], arm=False, high=(0, .09), folds=.25),
        shoe_dark=M([(250, 1950), (300, 1980), (180, 2045)], arm=False, high=(0, .09), folds=.25),
        stripe=M([(290, 1950), (270, 2030)], arm=False, high=(0, .05), folds=.25),
    ),
    "rabaa": dict(
        hair=M([(470, 50), (390, 120), (555, 120)], **HEADS),
        skin=M([(470, 120), (440, 290), (420, 240), (480, 320)], arm=False, high=(.82, .97), soft=True),
        arm=M([(60, 1200), (110, 1140)], arm=True, along=(2.6, 9)),
        jacket=M([(400, 700), (150, 700), (110, 880), (400, 850), (420, 600), (380, 340), (200, 600)], along=(-9, 1.75), high=(.55, .89)),
        rib=M([(340, 920), (100, 955), (600, 920)], along=(1.55, 2.02), high=(.545, .585)),
        neck=M([(450, 340), (450, 420)], arm=False, high=(.78, .87), front=True),
        gear=M([(330, 430), (390, 970), (680, 1130), (330, 540), (420, 1180), (260, 960), (430, 530)], arm=False, high=(.41, .84)),
        pocket=M([(180, 600), (760, 600), (190, 540)], arm=True, along=(.2, .85)),
        pad=M([(110, 740), (170, 740), (190, 790)], arm=True, along=(.75, 1.3)),
        trousers=M([(330, 1250), (310, 1750), (400, 1060), (250, 1300), (600, 1250)], arm=False, high=(.1, .56)),
        kneecap=M([(300, 1480), (300, 1550), (640, 1500)], arm=False, high=(.23, .34), front=True),
        glove=M([(80, 1060), (60, 1130), (860, 1060)], arm=True, along=(1.85, 3.5)),
        boot=M([(160, 2010), (280, 1920), (780, 2010), (250, 1870)], arm=False, high=(0, .115), folds=.25),
        boot_dark=M([(210, 1955), (180, 2050), (310, 1880)], arm=False, high=(0, .115), folds=.25),
    ),
    "abumeshal": dict(
        hair=M([(540, 45), (470, 70), (610, 80)], **HEADS),
        skin=M([(530, 120), (480, 230), (530, 390), (600, 230)], arm=False, high=(.79, .97), soft=True),
        beard=M([(480, 290), (540, 322), (600, 290), (465, 265)], arm=False, high=(.82, .905), soft=True),
        arm=M([(200, 700), (120, 820), (870, 700), (60, 1200), (130, 1150)], arm=True, along=(.55, 9)),
        lining=M([(440, 330), (640, 330), (660, 350)], arm=False, high=(.77, .89), behind=(1, 1)),
        vest=M([(340, 730), (720, 850), (340, 860), (400, 380), (750, 400)], arm=False, high=(.54, .89)),
        tee=M([(540, 780), (250, 480), (850, 500), (540, 440)], along=(-9, .62), high=(.55, .83), front=False),
        gold=M([(540, 960), (540, 530), (470, 780)], arm=False, high=(.5, .83), front=True),
        hem=M([(340, 965), (720, 965), (470, 960)], arm=False, high=(.53, .565)),
        trim=M([(230, 650), (850, 650)], arm=True, along=(.3, .8)),
        band=M([(130, 910), (940, 910)], arm=True, along=(1.35, 1.95)),
        glove=M([(60, 1110), (130, 1000), (100, 1080), (1000, 1110)], arm=True, along=(1.75, 3.5)),
        glove_red=M([(55, 1048), (1010, 1048)], arm=True, along=(1.75, 2.6)),
        trousers=M([(400, 1050), (300, 1650), (420, 1230), (680, 1080), (380, 1370)], arm=False, high=(.13, .55)),
        gear=M([(345, 420), (430, 1305), (310, 1190), (420, 1480), (300, 1290)], arm=False, high=(.22, .85)),
        kneecap=M([(350, 1470), (350, 1540), (720, 1500)], arm=False, high=(.23, .34), front=True),
        sock=M([(320, 1800), (750, 1800)], arm=False, high=(.095, .15)),
        shoe=M([(220, 2010), (290, 1880), (800, 1880)], arm=False, high=(0, .115), folds=.25),
        shoe_red=M([(280, 1970), (360, 1890), (790, 1970)], arm=False, high=(0, .115), folds=.25),
        sole=M([(230, 2030), (200, 2034)], arm=False, high=(0, .05), color=(205, 190, 172)),
    ),
}


# Heads from the side: where hair begins at the temple (depth z, height y), the
# box around an ear (z from, to, y from, to), and where hair ends in the neck.
HAIR = {
    "mo": ([(.012, .885), (.023, .904), (.039, .918), (.041, .930), (.07, .942)], (-.008, .018, .873, .916), .872),
    "belal": ([(.0035, .908), (.0065, .911), (.017, .932), (.024, .9490), (.05, .9495)], (-.027, -.001, .887, .928), .884),
    "sami": ([(.0185, .892), (.0195, .901), (.022, .912), (.037, .927), (.06, .936)], (-.015, .005, .871, .912), .873),
    "rabaa": ([(.026, .897), (.0326, .908), (.050, .920), (.068, .930)], (.001, .026, .881, .915), .873),
    "abumeshal": ([(.050, .900), (.058, .915), (.067, .928), (.075, .938)], (.023, .047, .895, .935), .888),
}
# The upper edge of the collar from the side (depth, height), and the neck
# inside it: where it ends at the back, half its width, and how far the collar rises above the line.
NECK = {"mo": (-.037, .037, .010), "belal": (-.043, .042, .003), "sami": (-.041, .038, .004), "rabaa": (-.02, .037, .010), "abumeshal": (-.004, .047, .004)}
COLLAR = {"mo": [(-.048, .8535), (-.0196, .847), (.0326, .814)], "belal": [(-.052, .867), (-.017, .856), (.013, .823), (.026, .81)],
          "sami": [(-.0457, .8505), (0, .840), (.0087, .81)], "rabaa": [(-.0435, .874), (0, .8535), (.043, .827)],
          "abumeshal": [(-.037, .887), (.013, .864), (.065, .836)]}
# Lines sewn into the back: (across, height), drawn on both halves.
SEAMS = {
    "belal": [[(0, .848), (0, .47)], [(0, .778), (.06, .774), (.105, .757)], [(.05, .774), (.043, .66), (.052, .49)]],
    "sami": [[(0, .792), (.06, .787), (.112, .765)], [(.05, .787), (.046, .615)], [(0, .463), (.12, .468)], [(0, .54), (0, .463)]],
    "rabaa": [[(.076, .74), (.07, .66), (.074, .592)]],
    "abumeshal": [[(.072, .66), (.066, .62), (.068, .575)], [(0, .645), (0, .575)]],
}
# Folds on the back: darker wedges between these corners, on both halves.
WEDGE = [[(.108, .725), (.036, .690), (.102, .702)], [(.104, .672), (.028, .652), (.098, .655)], [(.09, .612), (.02, .636), (.088, .624)]]
FOLDS = {"belal": WEDGE + [[(.10, .50), (.03, .545), (.098, .52)]], "sami": WEDGE + [[(.09, .52), (.06, .463), (.075, .463)], [(.03, .53), (.018, .463), (.03, .463)]],
         "rabaa": WEDGE[2:], "abumeshal": WEDGE[2:]}


def rules(name, at, normal, on_arm, along, head):
    """What the drawing cannot tell: (material, which points), later ones win.
    Only used where the artist did not see the body."""
    x, y, z = np.abs(at[:, 0]), at[:, 1], at[:, 2]
    body, behind, out = ~on_arm, normal[:, 2] < .1, []
    edge = COLLAR[name]
    back, wide, rise = NECK[name]
    outside = (x / wide) ** 2 + ((z - back) / .036 - 1) ** 2 > 1.15
    collar = outside & (y < np.interp(z, [p[0] for p in edge], [p[1] for p in edge]) + rise) & (z < edge[-1][0])
    collar |= (head < .3) | (x > wide + .005) & (head < .8) & (z < .05)
    if name in ("belal", "rabaa"):                       # their necks are pieces of their own that only follow the head
        collar = (head < .93) & (y < .872) | collar & (name == "rabaa")

    def outer(a, b):                                     # how far a point lies on the outside of the line a-b, an arm bone
        a, b = np.array(a) + [0, .5], np.array(b) + [0, .5]
        return ((x - a[0]) * (a[1] - b[1]) + (y - a[1]) * (b[0] - a[0])) / np.linalg.norm(b - a)

    def rings(*steps):                                   # along an arm
        for k, low, high in steps:
            out.append((k, on_arm & (along >= low) & (along < high)))

    def levels(*steps, where=True):                      # up the body
        for k, low, high in steps:
            out.append((k, body & (y >= low) & (y < high) & where))
    if name == "mo":
        rings(("cloth", -9, .68), ("cuff", .68, .95), ("arm", .95, 1.2), ("leather", 1.2, 2.1), ("arm", 3.6, 9))
        out.append(("steel", on_arm & (along < .53) & (outer((.12, .265), (.15, .125)) > -.014)))
        out.append(("steel", on_arm & (along > 1.24) & (along < 2.06) & (outer((.15, .125), (.172, .005)) > .002)))
        levels(("leather", 0, .165), where=behind)
        levels(("cloth", .165, .365), ("leather", .243, .262), ("leather", .285, .308))
        levels(("leather", .525, .585), ("cloth", .585, .645), ("plate", .645, .762), ("cloth", .762, .9), where=behind & collar)
        levels(("leather", .745, .835), where=(head < .3) & (np.abs(x - np.interp(z, [-.02, .03], [.055, .063])) < .014))
    elif name == "belal":
        rings(("suit", -9, 2.05), ("cuff", 2.05, 2.16), ("glove", 2.16, 3.6), ("arm", 3.6, 9))
        levels(("shoe", 0, .055), ("suit", .055, .56))
        levels(("suit", .56, .858), ("shirt", .858, .9), where=behind & collar)
    elif name == "sami":
        rings(("gi", -9, 1.0), ("arm", 1.0, 1.68), ("band", 1.68, 1.82), ("wrap", 1.82, 3.0), ("glove", 3.0, 3.42), ("arm", 3.42, 9))
        levels(("stripe", 0, .018), ("shoe", .018, .07), ("ankle", .07, .092), ("wrap", .092, .115), ("trousers", .115, .447))
        levels(("shoe_dark", .036, .056), where=behind)
        levels(("gi", .449, .54), where=behind & (z < .03))
        levels(("strap", .50, .56), where=behind & (at[:, 0] < -.024) & (np.abs(y - .555 - at[:, 0] * .30) < .0085))
        levels(("orange", .38, .60), where=(at[:, 0] > .035) & (at[:, 0] < .102) & (z > .047))
        levels(("navy", .54, .556), ("orange", .556, .583), ("navy", .583, .607), ("gi", .607, .87), where=behind & (z < .03) & collar)
    elif name == "rabaa":
        rings(("jacket", -9, 1.72), ("rib", 1.72, 2.02), ("glove", 2.02, 3.45), ("arm", 3.45, 9))
        out.append(("pocket", on_arm & (along > .22) & (along < .78) & (outer((.115, .262), (.163, .13)) > .014)))
        out.append(("pad", on_arm & (along > .80) & (along < 1.24) & (normal[:, 2] < .15)))
        levels(("boot_dark", 0, .016), ("boot", .016, .07), ("boot_dark", .07, .1), ("trousers", .1, .41), ("trousers", .452, .535))
        levels(("gear", .535, .555), ("rib", .555, .588), ("jacket", .588, .9), where=behind & collar & (z < .045))
        levels(("jacket", .76, .9), where=collar & (x > .04))
        levels(("gear", .76, .86), where=(x > .054) & (x < .084) & (z > -.012) & (head < .3))
        levels(("rib", .548, .582), ("jacket", .582, .68), where=~behind & (x > .08))
        levels(("gear", .494, .567), where=(x > .045) & (x < .118) & (z < -.018))
    elif name == "abumeshal":
        rings(("tee", -9, .43), ("trim", .43, .62), ("arm", .62, 1.5), ("band", 1.5, 1.84), ("arm", 3.4, 9))
        out.append(("vest", on_arm & (x < .113) & (y < .77) & (along < 1)))
        levels(("shoe_red", 0, .012), ("sole", .012, .028), ("shoe_red", .028, .07), ("shoe", .07, .105), ("sock", .105, .145),
               ("trousers", .145, .538))
        levels(("gear", .360, .394), ("gear", .243, .262), ("gear", .278, .306))
        levels(("gear", .33, .44), where=x > .128)
        low = np.interp(z, [-.03, .07], [.538, .522])
        levels(("trousers", .5, .6), where=y < low)
        levels(("hem", .5, .6), where=(y >= low) & (y < low + .032))
        levels(("vest", .54, .67), where=(y >= low + .032) & (behind | (x > .08)))
        away = normal[:, 0] * at[:, 0] + normal[:, 2] * (z - .02) > -.3 * np.hypot(at[:, 0], z - .02)
        levels(("vest", .67, .92), where=collar & behind & (z < .06) & away)
        levels(("vest", .76, .9), where=(head < .3) & away)
        strap = np.interp(y, [.68, .72, .77, .83], [.1, .082, .068, .06]) + np.interp(z, [-.02, .04], [0, .02])
        levels(("gear", .68, .86), where=(behind | (y > .78)) & (np.abs(x - strap) < .013) & (head < .3))
        levels(("lining", .80, .92), where=collar & (z < .06) & ~away)
    temple, (back, front, low, high), nape = HAIR[name]
    on_head = body & ~collar & (y > .8) & (head > .3)
    out.append(("skin", on_head))
    edge = np.interp(y, [p[1] for p in temple], [p[0] for p in temple])
    ear = (z > back) & (z < front) & (y > low) & (y < high) & (x > .040)
    hair = np.where(y > high, (z < edge) | (y > temple[-1][1]) | (z > .079) & (y > .922) & (name == "rabaa"), (z < back) | ((z > front) & (z < edge) & (y > temple[0][1])))
    out.append(("hair", on_head & hair & (y > nape) & ~ear))
    if name == "abumeshal":
        jaw = np.interp(z, [.028, .09], [.888, .84])
        out.append(("beard", on_head & (z > .03) & (y > jaw - .004) & (y < jaw + .026) & ~ear))
    return out


def sewn(name, at, normal):
    """How much darker seams and folds make points of the back."""
    p, light = np.stack([np.abs(at[:, 0]), at[:, 1]], -1), np.ones(len(at))
    across = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
    ease = lambda low, high, v: np.clip((v - low) / (high - low), 0, 1)
    for corners in FOLDS.get(name, ()):
        c = np.array(corners)
        turned = np.sign(across(c[1] - c[0], c[2] - c[0]))
        deep = np.min([across(b - a, p - a) * turned / np.linalg.norm(b - a) for a, b in zip(c, np.roll(c, -1, 0))], 0)
        light *= 1 - .13 * ease(-.0015, .006, deep)
    for line in SEAMS.get(name, ()):
        for a, b in zip(np.array(line[:-1]), np.array(line[1:])):
            t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            light *= 1 - .45 * (1 - ease(.0005, .0013, np.linalg.norm(p - a - t[:, None] * (b - a), axis=1)))
    return 1 + (light - 1) * ease(.1, .4, -normal[:, 2])
