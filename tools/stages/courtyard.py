"""The Temple Courtyard.

  blender --background --factory-startup --python tools/stages/courtyard.py [-- quick|draft]

Writes tools/stages/courtyard.blend, and the .glb and the atlas in assets/3d/courtyard.
`quick` keeps the atlas as it is: for changes that leave the parts alone. `draft` bakes a
small, grainy one in a few seconds; build without it before you are done.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
import kit  # noqa: E402
from kit import Paint, Part  # noqa: E402

OUT = kit.ROOT / "assets/3d/courtyard"
QUICK = "quick" in sys.argv
Tr, Rot = Matrix.Translation, Matrix.Rotation


# --- What things are made of --------------------------------------------------

def dirt(p, color, low=0.0, high=0.5, amount=0.6):
    """Damp and moss creeping up from the ground."""
    z = p.split(p.coords)[2]
    edge = p.plus(z, p.times(p.noise(5, 4), -0.5))
    share = p.times(p.ramp(edge, high - 0.25, low - 0.25), amount)
    return p.mix(share, color, p.mix(p.noise(9, 3), (0.045, 0.045, 0.03), (0.075, 0.09, 0.035)))


def wood(name, dark, light, painted=None, dirty=0.4):
    """Grain runs along v of the flow UVs. `painted` is a coat that has worn off at the edges."""
    p = Paint(name)
    grain = p.noise(1.0, 6, (26, 1.3, 1), 0.62, p.flow)
    ring = p.noise(1.0, 3, (6, 0.5, 1), at=p.flow)
    crack = p.ramp(p.noise(1.0, 5, (34, 0.9, 1), 0.7, p.flow), 0.66, 0.73)
    bare = p.shade(p.mix(p.ramp(ring, 0.35, 0.65), dark, light), p.plus(0.45, grain))
    bare = p.mix(p.times(crack, 0.7), bare, (0.012, 0.008, 0.007))
    height = p.plus(p.times(grain, 0.010), p.times(crack, -0.010))
    color, rough = bare, p.plus(0.62, p.times(grain, 0.3))
    if painted:
        cloud = p.noise(3.1, 5)
        coat = p.shade(painted, p.plus(0.62, p.times(cloud, 0.5), p.times(grain, 0.26)))
        chip = p.plus(p.times(p.wear(0.035), 1.0), p.times(p.noise(8, 6, rough=0.7), 0.9), p.times(crack, 0.25))
        gone = p.ramp(chip, 0.86, 1.02)
        color = p.mix(gone, coat, bare)
        height = p.plus(p.times(grain, 0.004), p.times(gone, -0.006), p.times(crack, -0.004))
        rough = p.plus(0.42, p.times(cloud, 0.2), p.times(gone, 0.3))
    if dirty:
        color = dirt(p, color, 0.0, 0.45, dirty)
    return p.finish(color, rough, height=height, bevel=0.018)


def granite(name, tone=(0.135, 0.128, 0.132), mossy=0.75):
    p = Paint(name)
    cloud = p.noise(2.6, 5)
    grain = p.noise(48, 3, rough=0.75)
    chips = p.ramp(p.noise(11, 5, rough=0.68), 0.60, 0.70)
    color = p.shade(tone, p.plus(0.22, p.times(cloud, 0.75), p.times(grain, 0.7), p.times(p.wear(0.03), 0.35)))
    lichen = p.ramp(p.noise(6.5, 5, rough=0.7), 0.60, 0.66)
    color = p.mix(p.times(lichen, 0.4), color, (0.19, 0.195, 0.15))
    color = dirt(p, color, 0.0, 0.45, mossy)
    height = p.plus(p.times(cloud, 0.02), p.times(grain, 0.006), p.times(chips, -0.012))
    return p.finish(color, 0.88, height=height, bevel=0.022)


def plaster():
    """Lime wash with rain marks from the eaves and brown splashes from the ground."""
    p = Paint("plaster")
    _, _, z = p.split(p.coords)
    cloud = p.noise(1.5, 6)
    fine = p.noise(24, 4, rough=0.7)
    runs = p.ramp(p.noise(1.0, 5, (9, 9, 0.7), 0.65), 0.52, 0.72)
    color = p.shade(p.mix(cloud, (0.24, 0.185, 0.135), (0.33, 0.27, 0.205)), p.plus(0.62, p.times(cloud, 0.45), p.times(fine, 0.28)))
    color = p.mix(p.times(runs, p.ramp(z, 0.75, 1.4, 0.15, 0.62)), color, (0.12, 0.095, 0.085))
    fallen = p.ramp(p.plus(p.noise(1.9, 6, rough=0.62), p.ramp(z, 0.35, 0.8, 0.10, 0.0)), 0.63, 0.65)
    color = p.mix(p.times(fallen, 0.85), color, p.shade((0.20, 0.125, 0.085), p.plus(0.45, fine)))
    crack = p.times(p.cracks(1.3, 0.004), p.ramp(p.noise(1.4, 3), 0.50, 0.58))
    color = p.mix(p.times(crack, 0.7), color, (0.06, 0.045, 0.04))
    color = p.mix(p.ramp(p.plus(z, p.times(p.noise(5, 4), -0.35)), 0.42, 0.18, 0, 0.7), color, (0.085, 0.07, 0.05))
    height = p.plus(p.times(fine, 0.006), p.times(cloud, 0.012), p.times(fallen, -0.014), p.times(crack, -0.006))
    return p.finish(color, 0.93, height=height, bevel=0.01, occlusion=0.7)


def tiles(name="tiles", wide=0.19, long=0.26):
    """Rows of round roof tiles: u of the flow UVs runs along the eave, v up the slope."""
    p = Paint(name)
    u, v, _ = p.split(p.flow)
    across = p.math("FRACT", p.math("DIVIDE", u, wide))
    middle = p.math("ABSOLUTE", p.plus(across, -0.5))
    # A round cover tile on every seam and a shallow trough between them.
    cover = p.math("SQRT", p.math("SUBTRACT", 1.0, p.math("POWER", p.math("MINIMUM", p.math("DIVIDE", middle, 0.21), 1.0), 2.0), True))
    trough = p.times(p.math("POWER", p.math("MULTIPLY", middle, 2.0), 2.0), 0.25)
    step = p.math("FRACT", p.math("DIVIDE", v, long))
    lap = p.ramp(step, 0.0, 0.14, 0.0, 1.0)
    shape = p.plus(p.times(p.math("MAXIMUM", cover, trough), 0.042), p.times(p.math("SUBTRACT", 1.0, step), 0.018), p.times(lap, 0.012))
    cell = p.join(p.math("FLOOR", p.math("DIVIDE", p.plus(u, wide / 2), wide / 2)), p.math("FLOOR", p.math("DIVIDE", v, long)))
    dice = p.add("ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    p.put(dice.inputs["Vector"], cell)
    grain = p.noise(30, 4, rough=0.7)
    cloud = p.noise(1.8, 5)
    light = p.plus(0.34, p.times(dice.outputs["Value"], 0.38), p.times(cover, 0.42), p.times(lap, 0.22), p.times(grain, 0.34), -0.12)
    color = p.shade(p.mix(cloud, (0.030, 0.037, 0.058), (0.055, 0.057, 0.070)), light)
    lichen = p.ramp(p.plus(p.noise(4.2, 6, rough=0.7), p.times(cover, -0.06)), 0.60, 0.68)
    color = p.mix(p.times(lichen, 0.55), color, p.shade((0.13, 0.145, 0.085), p.plus(0.5, grain)))
    return p.finish(color, p.plus(0.46, p.times(grain, 0.3)), height=p.plus(shape, p.times(grain, 0.003)), bevel=0)


def eave():
    """The edge of a roof: the round ends of the tiles over a dark board."""
    p = Paint("eave")
    u, v, _ = p.split(p.flow)
    x = p.times(p.plus(p.math("FRACT", p.math("DIVIDE", u, 0.19)), -0.5), 0.19)
    y = p.plus(v, -0.06)
    far = p.math("SQRT", p.plus(p.times(x, x), p.times(y, y)))
    disc = p.ramp(far, 0.062, 0.054)
    ring = p.times(p.ramp(far, 0.054, 0.046), p.ramp(far, 0.034, 0.042))
    color = p.mix(disc, (0.014, 0.012, 0.014), p.shade((0.105, 0.108, 0.125), p.plus(1.0, p.times(ring, -0.5), p.times(p.noise(30), 0.4), -0.2)))
    return p.finish(color, 0.55, height=p.plus(p.times(disc, 0.03), p.times(ring, -0.01)), bevel=0)


def bronze():
    p = Paint("bronze")
    cloud, fine = p.noise(4, 5), p.noise(30, 4)
    z = p.split(p.coords)[2]
    color = p.shade(p.mix(cloud, (0.13, 0.082, 0.036), (0.24, 0.155, 0.065)), p.plus(0.6, p.times(fine, 0.8)))
    drip = p.ramp(p.plus(p.noise(1.0, 5, (11, 11, 1.2), 0.65), p.times(p.math("SUBTRACT", 1.0, p.occlusion(0.12)), 0.35)), 0.54, 0.72)
    color = p.mix(p.times(drip, 0.75), color, (0.095, 0.19, 0.155))
    band = p.ramp(p.math("ABSOLUTE", p.plus(p.math("FRACT", p.times(z, 5.2)), -0.5)), 0.05, 0.0)
    return p.finish(p.mix(p.times(band, 0.5), color, (0.05, 0.035, 0.02)), p.plus(0.38, p.times(drip, 0.4)), 0.6, p.plus(p.times(fine, 0.004), p.times(band, -0.01)))


def paper(name, lattice, light=1.0):
    """Lit paper behind wooden bars; `lattice` is the size of a pane."""
    p = Paint(name)
    u, v, _ = p.split(p.flow)
    bars = 0.0
    for axis, size in ((u, lattice[0]), (v, lattice[1])):
        off = p.math("ABSOLUTE", p.plus(p.math("FRACT", p.plus(p.math("DIVIDE", axis, size), 0.5)), -0.5))
        bars = p.math("MAXIMUM", bars, p.ramp(off, lattice[2] / size, lattice[2] / size * 0.7))
    cloud = p.noise(2.4, 4)
    glow = p.times(p.math("SUBTRACT", 1.0, bars), p.plus(0.55, p.times(cloud, 0.75)), light)
    color = p.mix(bars, p.mix(cloud, (0.95, 0.42, 0.12), (1.0, 0.68, 0.30)), (0.055, 0.03, 0.022))
    return p.finish(color, 0.8, height=p.times(bars, 0.02), glow=glow, bevel=0)


def rope():
    p = Paint("rope")
    u, v, _ = p.split(p.flow)
    turn = p.math("SINE", p.plus(p.times(v, 44.0), p.times(u, 40.0)))
    strand = p.noise(1.0, 4, (90, 12, 1), at=p.flow)
    color = p.shade((0.50, 0.37, 0.18), p.plus(0.5, p.times(turn, 0.22), p.times(strand, 0.7)))
    return p.finish(color, 0.95, height=p.plus(p.times(turn, 0.02), p.times(strand, 0.008)), bevel=0)


def plain(name, color, rough=0.8, metal=0.0):
    p = Paint(name)
    return p.finish(p.shade(color, p.plus(0.6, p.times(p.noise(9, 5), 0.8))), rough, metal, height=p.times(p.noise(20, 4), 0.005))


# --- Parts -------------------------------------------------------------------

def curved_roof(part, wide, deep, rise, cover, edge, under, steps=4, across=4, lift=0.28, top=0.12, thick=0.12, ridge=None):
    """A hipped roof, hollow like a sail, with its corners turned up. The eave is at z = 0."""
    ridge = ridge if ridge is not None else max(wide - deep, 0.0) / 2

    def spot(side, s, t):
        """s -1..1 along the eave, t 0 at the eave .. 1 at the ridge."""
        half = Vector((wide / 2, deep / 2))
        inner = Vector((ridge + top, top))
        size = half.lerp(inner, t)
        z = rise * (0.62 * t + 0.38 * t * t) + lift * abs(s) ** 3 * (1 - t) ** 2.2
        flare = 1 + 0.035 * abs(s) ** 3 * (1 - t) ** 2
        x, y = (s * size.x, -size.y) if side % 2 == 0 else (size.x, s * size.y)
        if side == 2:
            x, y = -x, -y
        if side == 3:
            x, y = -x, -y
        return Vector((x * flare, y * flare, z))
    for side in range(4):
        long = (wide if side % 2 == 0 else deep)
        for i in range(across):
            a, b = -1 + 2 * i / across, -1 + 2 * (i + 1) / across
            v = 0.0
            for j in range(steps):
                t, w = j / steps, (j + 1) / steps
                quad = [spot(side, a, t), spot(side, b, t), spot(side, b, w), spot(side, a, w)]
                tall = (quad[3] - quad[0]).length if abs(a) < abs(b) else (quad[2] - quad[1]).length
                far = lambda p: p.x if side == 0 else (p.y if side == 1 else (-p.x if side == 2 else -p.y))
                part.face(quad, cover, [(far(quad[0]), v), (far(quad[1]), v), (far(quad[2]), v + tall), (far(quad[3]), v + tall)])
                v += tall
            low, right = spot(side, a, 0), spot(side, b, 0)
            down = Vector((0, 0, -thick))
            part.face([low + down, right + down, right, low], edge, [((a + 1) * long / 2, 0), ((b + 1) * long / 2, 0), ((b + 1) * long / 2, thick), ((a + 1) * long / 2, thick)])
            middle = Vector((0, 0, 0.02))
            inner_a, inner_b = low * 0.45 + middle, right * 0.45 + middle
            part.face([inner_a, inner_b, right + down, low + down], under)
    # Ridges: along the top and down the four corners.
    z = rise + 0.03
    part.box((0, 0, z), (2 * (ridge + top) + 0.1, 0.24, 0.2), cover, skip="z")
    for sx in (-1, 1):
        for sy in (-1, 1):
            side, s = (0, sx) if sy < 0 else (2, -sx)
            line = [spot(side, s, t) + Vector((0, 0, 0.03)) for t in (0.0, 0.4, 1.0)[::1 if steps > 2 else 2]]
            line[0] += Vector((0, 0, 0.04))
            part.tube(line, 0.08, cover, 4, "s", turn=math.pi / 4)


def make_parts():
    red = wood("vermilion", (0.07, 0.035, 0.025), (0.13, 0.07, 0.045), (0.36, 0.024, 0.014))
    timber = wood("timber", (0.055, 0.031, 0.021), (0.125, 0.072, 0.046), dirty=0.3)
    beam = wood("beam", (0.05, 0.028, 0.02), (0.105, 0.06, 0.04), dirty=0)
    stone, pale = granite("granite"), granite("carved", (0.165, 0.158, 0.155), 0.5)
    lime, tile, edge = plaster(), tiles(), eave()
    straw, white, gold = rope(), plain("paper", (0.75, 0.72, 0.68)), plain("gold", (0.55, 0.32, 0.08), 0.35, 0.7)
    lantern_paper, window, lamp = paper("fire", (0.17, 0.13, 0.016)), paper("shoji", (0.30, 0.275, 0.022), 0.85), paper("lamp", (9, 0.085, 0.007))
    parts = {}

    def part(name, **more):
        parts[name] = Part(name, **more)
        return parts[name]

    # A run of wall, 8.4 m long, facing -y.
    w = part("wall", density=1.0)
    long = 8.4
    w.box((0, 0, 0.17), (long, 0.62, 0.34), stone, skip="zY")
    w.box((0, 0, 0.87), (long, 0.34, 1.06), lime, skip="zZY")
    w.box((0, 0, 0.39), (long, 0.42, 0.1), timber, skip="zYxX")
    w.box((0, 0, 1.33), (long, 0.42, 0.1), timber, skip="ZYxX")
    for i in range(6):
        w.box((-4.12 + i * 1.4 + (0.0 if i else 0.02), -0.02, 0.87), (0.15, 0.40, 0.88), timber, skip="zZY")
    slope = [(-0.47, 1.36), (-0.27, 1.47), (-0.07, 1.63)]
    for side in (1, -1):
        rows = [[Vector((-long / 2 * side, y * side, z)), Vector((long / 2 * side, y * side, z))] for y, z in slope]
        v = 0.0
        for a, b in zip(rows, rows[1:]):
            tall = (b[0] - a[0]).length
            w.face([a[0], a[1], b[1], b[0]], tile, [(0, v), (long, v), (long, v + tall), (0, v + tall)])
            v += tall
        down = Vector((0, 0, -0.12))
        if side > 0:
            w.face([rows[0][0] + down, rows[0][1] + down, rows[0][1], rows[0][0]], edge, [(0, 0), (long, 0), (long, 0.12), (0, 0.12)])
            back = Vector((0, 0.3, -0.02))
            w.face([rows[0][0] + back, rows[0][1] + back, rows[0][1] + down, rows[0][0] + down], beam)
    w.tube([(-long / 2 - 0.02, 0, 1.655), (long / 2 + 0.02, 0, 1.655)], 0.1, tile, 6, "se", turn=math.pi / 6)
    for end in (-1, 1):
        profile = [Vector((end * long / 2, y, z)) for y, z in slope] + [Vector((end * long / 2, -y, z)) for y, z in reversed(slope)]
        w.face(profile if end < 0 else list(reversed(profile)), beam)

    # The gate: leaning pillars, a tie beam through them and a swung double lintel.
    t = part("torii", density=1.0)
    for s in (-1, 1):
        t.lathe([(0.37, 0.0), (0.37, 0.16), (0.32, 0.2), (0.32, 0.42), (0.27, 0.5)], pale, 10, (s * 2.02, 0, 0))
        rings = []
        for z, r in ((0.42, 0.245), (2.2, 0.232), (3.9, 0.21)):
            x = s * (2.02 - 0.075 * z / 3.9)
            rings.append([Vector((x + r * math.cos(math.tau * i / 10), r * math.sin(math.tau * i / 10), z)) for i in range(10)])
        t.sweep(rings, red)
        t.lathe([(0.262, 0.44), (0.262, 0.86), (0.245, 0.9)], beam, 10, (s * 2.0, 0, 0))
        for x in (-0.33, 0.33):
            t.box((s * 1.96 + x, 0, 3.5), (0.16, 0.13, 0.07), beam, skip="z")
    t.box((0, 0, 3.33), (5.1, 0.2, 0.28), red)
    t.box((0, 0, 3.72), (0.3, 0.17, 0.52), red, skip="zZ")
    t.box((0, -0.125, 3.72), (0.44, 0.07, 0.6), beam)
    t.box((0, -0.165, 3.72), (0.32, 0.02, 0.48), gold, skip="Y")

    def swing(x):
        return 0.34 * abs(x / 3.3) ** 2.3

    def lintel(reach, low, high, front, material, cap=False):
        rings = []
        for i in range(11):
            x = reach * (-1 + i / 5)
            z = swing(x)
            lean = 0.10 * x / reach
            if cap:
                rings.append([Vector((x, -front, low + z)), Vector((x + lean, -front, low + 0.07 + z)), Vector((x + lean, 0, high + z)), Vector((x + lean, front, low + 0.07 + z)), Vector((x, front, low + z))])
            else:
                rings.append([Vector((x, -front, low + z)), Vector((x + lean, -front, high + z)), Vector((x + lean, front, high + z)), Vector((x, front, low + z))])
        t.sweep([list(reversed(r)) for r in rings], material, caps="se")
    lintel(2.95, 3.90, 4.10, 0.17, red)
    lintel(3.2, 4.10, 4.33, 0.23, red)
    lintel(3.36, 4.33, 4.50, 0.33, tile, True)
    # The straw rope with its paper streamers.
    line = [Vector((x * 1.72, -0.27, 3.12 - 0.34 * (1 - x * x))) for x in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)]
    t.tube(line, [0.05, 0.065, 0.08, 0.095, 0.105, 0.095, 0.08, 0.065, 0.05], straw, 6, "se")
    for x in (-0.62, -0.22, 0.22, 0.62):
        z = 3.04 - 0.34 * (1 - x * x)
        for k in range(3):
            left = x * 1.72 + (0.045 if k % 2 else -0.045)
            t.face([(left - 0.06, -0.3 - k * 0.012, z - 0.16 * (k + 1)), (left + 0.06, -0.3 - k * 0.012, z - 0.16 * (k + 1)), (left + 0.06, -0.3 - k * 0.012, z - 0.16 * k), (left - 0.06, -0.3 - k * 0.012, z - 0.16 * k)], white)

    # Stone lantern, six-sided.
    s = part("lantern", density=1.5)
    s.lathe([(0.37, 0.0), (0.37, 0.12), (0.31, 0.15), (0.31, 0.2), (0.17, 0.29)], pale, 6)
    s.lathe([(0.125, 0.26), (0.115, 0.56), (0.15, 0.6), (0.15, 0.68), (0.115, 0.72), (0.12, 0.96)], pale, 8)
    s.lathe([(0.13, 0.94), (0.31, 1.05), (0.31, 1.12), (0.22, 1.14)], pale, 6)
    s.lathe([(0.19, 1.13), (0.19, 1.40)], lantern_paper, 6)
    for i in range(6):
        a = math.tau * i / 6
        s.box((0.2 * math.cos(a), 0.2 * math.sin(a), 1.265), (0.055, 0.055, 0.28), pale, Rot(a, 4, "Z"), skip="zZx")
    rings = []
    for r, z, up in ((0.40, 1.375, 0.09), (0.46, 1.44, 0.10), (0.27, 1.54, 0.02), (0.11, 1.66, 0.0)):
        ring = []
        for i in range(12):
            a = math.tau * i / 12
            corner = i % 2 == 0
            ring.append(Vector((r * (1 if corner else 0.88) * math.cos(a), r * (1 if corner else 0.88) * math.sin(a), z + (up if corner else 0))))
        rings.append(ring)
    s.sweep(rings, pale, caps="s")
    s.lathe([(0.10, 1.65), (0.075, 1.69), (0.10, 1.75), (0.07, 1.83), (0.0, 1.90)], pale, 6)

    # Bell tower; the way in is towards -y.
    b = part("belfry", density=0.85)
    b.box((0, 0, 0.16), (4.5, 2.8, 0.32), stone, skip="z")
    b.box((0, -1.55, 0.08), (1.7, 0.36, 0.16), stone, skip="zY")
    for x in (-1.7, 1.7):
        for y in (-0.9, 0.9):
            b.lathe([(0.27, 0.32), (0.25, 0.42), (0.2, 0.46)], pale, 8, (x, y, 0))
            b.lathe([(0.165, 0.44), (0.155, 3.4)], red, 8, (x, y, 0))
    for y in (-0.9, 0.9):
        b.box((0, y, 3.02), (3.9, 0.15, 0.22), red)
        b.box((0, y, 3.42), (4.3, 0.24, 0.2), red)
    for x in (-1.7, 1.7):
        b.box((x, 0, 3.02), (0.15, 2.2, 0.22), red)
        b.box((x, 0, 3.5), (0.22, 2.5, 0.2), red)
    b.box((0, 0, 3.3), (3.6, 0.24, 0.24), beam)
    for x in (-1.7, 0, 1.7):
        b.box((x, -0.95, 3.60), (0.36, 0.42, 0.14), beam, skip="Z")
    b.lathe([(0.55, 1.88), (0.58, 1.93), (0.52, 2.05), (0.47, 2.45), (0.42, 2.78), (0.27, 2.95), (0.0, 3.0)], bronze(), 14)
    b.lathe([(0.0, 1.98), (0.53, 1.88)], beam, 14)
    b.tube([(0, 0, 2.97), (0, 0, 3.2)], 0.05, beam, 5)
    b.tube([(-0.78, 0, 2.2), (-1.55, 0, 2.2)], 0.085, timber, 7, "se")
    for x in (-0.95, -1.4):
        b.tube([(x, 0, 2.2), (x, 0, 3.2)], 0.014, straw, 3)
    for x in (-1.7, 1.7):
        b.lathe([(0.07, 2.42), (0.15, 2.47), (0.175, 2.62), (0.15, 2.77), (0.07, 2.82)], lamp, 8, (x, -1.13, 0), caps="s")
        b.tube([(x, -1.13, 2.8), (x, -1.13, 2.96)], 0.02, beam, 3)
    top = Part("roof")
    curved_roof(top, 6.1, 4.2, 1.15, tile, edge, beam, steps=4, across=6, lift=0.34)
    roof = top.done().object.data
    b.bm.verts.ensure_lookup_table()
    append(b, roof, Tr((0, 0, 3.72)))
    bpy.data.objects.remove(top.object)

    # A storey of a pagoda and its roof, 4.4 m wide; higher ones are smaller copies.
    q = part("storey", density=0.42)
    q.box((0, 0, 0.7), (4.2, 4.2, 1.5), lime, skip="zZ")
    for turn in range(4):
        spin = Rot(turn * math.pi / 2, 4, "Z")
        q.box(spin @ Vector((-2.12, -2.12, 0.7)), (0.2, 0.2, 1.5), red, spin, skip="zZXY")
        for x in (-0.95, 0.95):
            q.box(spin @ Vector((x, -2.12, 0.7)), (0.2, 0.2, 1.5), red, spin, skip="zZY")
    for turn in range(4):
        spin = Rot(turn * math.pi / 2, 4, "Z")
        q.box(spin @ Vector((0, -2.13, 0.16)), (4.3, 0.14, 0.14), red, spin, skip="YxXz")
        q.box(spin @ Vector((0, -2.16, 1.36)), (4.5, 0.2, 0.2), red, spin, skip="YZ")
        for x, half in ((0, 0.84), (-1.53, 0.42), (1.53, 0.42)):
            q.face([spin @ Vector(c) for c in ((x - half, -2.125, 0.28), (x + half, -2.125, 0.28), (x + half, -2.125, 1.2), (x - half, -2.125, 1.2))], window,
                   [(-half, 0), (half, 0), (half, 0.92), (-half, 0.92)])
    r = part("pagoda_roof", density=0.42, grounded=False)
    curved_roof(r, 6.9, 6.9, 0.95, tile, edge, beam, steps=2, across=4, lift=0.42, top=1.55, thick=0.14)
    g = part("spire", density=0.7, grounded=False)
    g.lathe([(0.34, 0.0), (0.34, 0.14), (0.2, 0.3), (0.06, 0.36), (0.05, 1.9), (0.13, 2.0), (0.0, 2.35)], gold, 6)
    for i in range(5):
        g.lathe([(0.05, 0.55 + i * 0.25), (0.25 - i * 0.025, 0.60 + i * 0.25), (0.05, 0.65 + i * 0.25)], gold, 8)
    c = part("curb", density=0.8)
    c.box((0, 0, -0.1), (5.85, 0.4, 0.28), stone, skip="zxX")
    for p in parts.values():
        p.done()
    return parts


def append(part, mesh, matrix):
    """Adds a finished mesh to a part that is still being built."""
    slots = [part._slot(m) for m in mesh.materials]
    flow = mesh.uv_layers["flow"]
    for polygon in mesh.polygons:
        part.face([matrix @ mesh.vertices[v].co for v in polygon.vertices], mesh.materials[polygon.material_index],
                  [tuple(flow.uv[i].vector) for i in polygon.loop_indices])
    return slots


# --- Trees, hills and ground ---------------------------------------------------

def cherry(name, seed, material, reach=1.45, puffs=9):
    """Trunk and boughs with bark, and a crown of flat twigs of blossom. One material:
    a quarter of the picture is bark. The crown is lit as if it were round."""
    dice = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    color = bm.loops.layers.float_color.new("Color")
    normals = {}

    def limb(points, radii, sides):
        rings, up = [], Vector((0, 1, 0))
        for i, p in enumerate(points):
            way = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            side = way.cross(up).normalized()
            up = side.cross(way)
            rings.append([(p + (side * math.cos(math.tau * k / sides) + up * math.sin(math.tau * k / sides)) * radii[i],
                           (side * math.cos(math.tau * k / sides) + up * math.sin(math.tau * k / sides))) for k in range(sides)])
        v = 0.02
        for i in range(len(rings) - 1):
            step = min((points[i + 1] - points[i]).length * 0.17, 0.16)
            for k in range(sides):
                n = (k + 1) % sides
                corners = [(rings[i][k], (k, v)), (rings[i + 1][k], (k, v + step)), (rings[i + 1][n], (k + 1, v + step)), (rings[i][n], (k + 1, v))]
                face = bm.faces.new([bm.verts.new(c[0][0]) for c in corners])
                shade = 0.72 + 0.28 * min(points[i].z / 1.2, 1)
                for loop, ((_, normal), (a, b)) in zip(face.loops, corners):
                    loop[uv].uv = (0.515 + 0.47 * a / sides, 0.01 + min(b, 0.47))
                    loop[color] = (shade, shade, shade, 1)
                    normals[(face, loop.vert)] = normal
            v += step
            if v > 0.46:
                v = 0.02
    lean = Vector((dice.uniform(-0.2, 0.2), dice.uniform(-0.2, 0.2), 0))
    fork = Vector((0, 0, 1.75)) + lean * 1.6
    limb([Vector((0, 0, -0.05)), Vector((0, 0, 0.22)) + lean * 0.1, Vector((0, 0, 0.95)) + lean * 0.4 + Vector((0.05, 0.04, 0)), fork], [0.34, 0.215, 0.165, 0.14], 7)
    centre = Vector((lean.x * 2, lean.y * 2, 3.05))
    tips = []
    start = dice.uniform(0, math.tau)
    for i in range(puffs):
        ring = 0 if i < puffs - 3 else 1
        turn = start + math.tau * (i / (puffs - 3) if ring == 0 else i / 3 + 0.4) + dice.uniform(-0.2, 0.2)
        far = reach * (dice.uniform(0.75, 1.0) if ring == 0 else dice.uniform(0.2, 0.4))
        tips.append(centre + Vector((math.cos(turn) * far, math.sin(turn) * far, dice.uniform(-0.42, 0.0) if ring == 0 else dice.uniform(0.45, 0.75))))
    for i, tip in enumerate(tips):
        if i % 2 == 0 or i >= puffs - 3:
            bend = fork.lerp(tip, 0.5) + Vector((dice.uniform(-0.15, 0.15), dice.uniform(-0.15, 0.15), -0.12))
            limb([fork - Vector((0, 0, 0.1)), bend, tip], [0.1, 0.062, 0.022], 5)
    cells = [(0.0, 0.5), (0.5, 0.5), (0.0, 0.0)]
    for tip in tips:
        size = dice.uniform(0.62, 0.78)
        count = 11
        for k in range(count):
            # Spread evenly over a ball, a little flat.
            z = 1 - 2 * (k + 0.5) / count
            turn = 2.39996 * k + tip.x * 9
            out = Vector((math.sqrt(1 - z * z) * math.cos(turn), math.sqrt(1 - z * z) * math.sin(turn), z * 0.8))
            middle = tip + out * size * 0.52
            face_way = (out + Vector((dice.uniform(-0.5, 0.5), dice.uniform(-0.5, 0.5), dice.uniform(-0.3, 0.5)))).normalized()
            side = face_way.cross(Vector((0.1, 0.2, 1))).normalized()
            up = side.cross(face_way)
            spin = dice.uniform(0, math.tau)
            side, up = side * math.cos(spin) + up * math.sin(spin), up * math.cos(spin) - side * math.sin(spin)
            half = size * dice.uniform(0.62, 0.80)
            cu, cv = cells[dice.randrange(3)]
            corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            points = [middle + (side * a + up * b) * half for a, b in corners]
            face = bm.faces.new([bm.verts.new(p) for p in points])
            depth = ((middle - centre).length / (reach + 0.5))
            shade = 0.50 + 0.38 * min(depth, 1) + 0.24 * max(-0.6, min((middle.z - centre.z) / 0.9, 1))
            warm = dice.uniform(-0.04, 0.04)
            for loop, (a, b), p in zip(face.loops, corners, points):
                loop[uv].uv = (cu + 0.005 + 0.49 * (a + 1) / 2, cv + 0.005 + 0.49 * (b + 1) / 2)
                loop[color] = (min(shade * 1.05, 1), shade * (0.93 + warm), shade, 1)
                normals[(face, loop.vert)] = ((p - centre) * Vector((1, 1, 1.25))).normalized() * 0.7 + (p - tip).normalized() * 0.3
    order = [normals[(face, loop.vert)] for face in bm.faces for loop in face.loops]
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.normals_split_custom_set([n.normalized() for n in order])
    mesh.color_attributes.active_color_index = 0
    mesh.color_attributes.render_color_index = 0
    print(f"PROP {name}: {sum(len(p.vertices) - 2 for p in mesh.polygons)} triangles")
    return mesh


def ridge(name, material, seed, far, tall, count, colors, foot=-1.5):
    """A closed ring of wooded hills: near slopes darker than the ridge."""
    dice = random.Random(seed)
    waves = [(k, dice.uniform(0, math.tau), dice.uniform(0.4, 1.0) / k ** 0.7) for k in (3, 5, 7, 11, 17)]
    total = sum(w[2] for w in waves)

    def high(a):
        h = sum(math.sin(a * k + s) * g for k, s, g in waves) / total
        return tall * (0.72 + 0.5 * h)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    color = bm.loops.layers.float_color.new("Color")
    rings = []
    for level, (out, share) in enumerate(((0.80, 0.0), (0.93, 0.62), (1.0, 1.0))):
        rings.append([bm.verts.new((math.cos(a) * far * out, math.sin(a) * far * out, foot + (high(a) + (dice.uniform(-0.5, 0.5) if level else 0)) * share))
                      for a in (math.tau * i / count for i in range(count))])
    for level in range(2):
        for i in range(count):
            j = (i + 1) % count
            face = bm.faces.new([rings[level][j], rings[level][i], rings[level + 1][i], rings[level + 1][j]])
            face.smooth = True
            for loop, c in zip(face.loops, (level, level, level + 1, level + 1)):
                loop[color] = (*colors[c], 1)
                loop[uv].uv = (0, 0)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material)
    mesh.color_attributes.active_color_index = 0
    mesh.color_attributes.render_color_index = 0
    return mesh


def flat(name, material, size, z, uv_metres, color=(1, 1, 1), at=(0, 0)):
    mesh = bpy.data.meshes.new(name)
    x, y = size[0] / 2, size[1] / 2
    mesh.from_pydata([(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [], [(0, 1, 2, 3)])
    layer = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        p = mesh.vertices[loop.vertex_index].co
        layer.uv[loop.index].vector = ((p.x + at[0]) / uv_metres, (p.y + at[1]) / uv_metres)
    paint = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    paint.data.foreach_set("color", [*color, 1] * 4)
    mesh.materials.append(material)
    return mesh


# --- The stage ---------------------------------------------------------------

def main():
    kit.start()
    parts = make_parts()
    if QUICK:
        kit.unwrap(list(parts.values()))
    else:
        kit.bake(list(parts.values()), "courtyard", OUT, 2048)
    stone = kit.stand_in("courtyard", OUT / "courtyard_albedo.png", OUT / "courtyard_normal.png", OUT / "courtyard_orm.png")
    bloom = kit.stand_in("blossom", OUT / "blossom.png", cutout=True)
    paving = kit.stand_in("paving", OUT / "paving_albedo.png", OUT / "paving_normal.png", OUT / "paving_orm.png")
    earth = kit.stand_in("land", color=(0.2, 0.17, 0.12))
    same = Matrix.Identity(4)
    single = {name: kit.assemble(name.capitalize(), [(parts[name], same)], stone) for name in ("wall", "torii", "lantern", "belfry")}
    floors = []
    for i in range(5):
        small = 1 - i * 0.125
        base = i * 2.0
        floors.append((parts["storey"], Tr((0, 0, base)) @ Matrix.Diagonal((small, small, 1, 1)), 0.92 if i % 2 else 1.0))
        floors.append((parts["pagoda_roof"], Tr((0, 0, base + 1.42)) @ Matrix.Diagonal((small, small, 1, 1))))
    floors.append((parts["spire"], Tr((0, 0, 10.35))))
    pagoda = kit.assemble("Pagoda", floors, stone)
    curbs = []
    for side in range(4):
        for i in range(4):
            curbs.append((parts["curb"], Rot(side * math.pi / 2, 4, "Z") @ Tr(((i - 1.5) * 5.85, -11.9, 0))))
    curb = kit.assemble("Curb", curbs, stone)
    trees = [cherry("CherryA", 3, bloom), cherry("CherryB", 8, bloom, 1.55, 10)]
    kit.clear_parts(parts.values())

    yard, ground = kit.group("Yard"), kit.group("Ground")
    for side in range(4):
        spin = Rot(side * math.pi / 2, 3, "Y")
        turn = side * 90
        for x in (-6.8, 6.8):
            kit.place(single["wall"], yard, spin @ Vector((x, 0, -11)), turn)
        kit.place(single["torii"] if side % 2 == 0 else single["belfry"], yard, spin @ Vector((0, 0, -10.8 if side % 2 == 0 else -11.4)), turn)
    for i, (x, z) in enumerate([(-7.4, -9), (-3.7, -9), (3.7, -9), (7.4, -9), (9, -3.7), (9, 3.7), (7.4, 9), (3.7, 9), (-3.7, 9), (-7.4, 9), (-9, 3.7), (-9, -3.7)]):
        kit.place(single["lantern"], yard, (x, 0, z), 30 * (i % 2), name=f"Lantern{i + 1}")
    for i, (x, z, turn, scale) in enumerate([
            (-8.6, -10, 115, 1.12), (5.6, -13.6, -177, 1.3), (-4.8, -14.2, -146, 1.28), (10, 6.6, 69, 1.09), (13.6, 5.6, 161, 1.25), (14.2, -4.8, -124, 1.25),
            (8.6, 10, -157, 1.04), (-5.6, 13.6, 68, 1.27), (4.8, 14.2, -162, 1.24), (-10, -6.6, -125, 1.11), (-13.6, -5.6, 49, 1.3), (-14.2, 4.8, -125, 1.17)]):
        kit.place(trees[i % 2], yard, (x, 0, z), turn, scale, name=f"Cherry{i + 1}")
    # Those with y below -1 are a storey lower: the ground hides the rest.
    for i, (x, y, z, turn, scale) in enumerate([
            (-13, -0.4, -25, 3, 1.05), (16, -0.4, -30, 8, 1.2), (27, -0.4, 12, 3, 1.1), (30, -2.1, -9, 9, 0.85),
            (-28, -0.4, -7, 1, 1.1), (-26, -2.2, 14, -6, 0.9), (-12, -0.4, 28, 5, 1.1), (13, -2.3, 26, -11, 0.95)]):
        kit.place(pagoda, yard, (x, y, z), turn, scale, name=f"Pagoda{i + 1}")

    # In nine pieces, so that each pays only for the lanterns near it.
    for i in range(9):
        x, y = (i % 3 - 1) * 7.8, (i // 3 - 1) * 7.8
        kit.place(flat(f"Paving{i + 1}", paving, (7.8, 7.8), 0.0, 6.0, at=(x, y)), ground, (x, 0, -y))
    kit.place(curb, ground)
    kit.place(flat("Field", earth, (150, 150), -0.3, 6.0, (0.17, 0.15, 0.075)), ground)
    path = flat("Path", paving, (3.6, 26), -0.02, 6.0)
    for i in range(4):
        kit.place(path, ground, Rot(i * math.pi / 2, 3, "Y") @ Vector((0, -0.2, -25)), i * 90, name=f"Path{i + 1}")
    kit.place(ridge("Hills", earth, 5, 66, 6.5, 44, [(0.10, 0.07, 0.055), (0.13, 0.075, 0.10), (0.17, 0.09, 0.14)]), ground)
    kit.place(ridge("FarHills", earth, 9, 74, 10.5, 36, [(0.16, 0.08, 0.13), (0.18, 0.09, 0.15), (0.24, 0.12, 0.20)]), ground)
    kit.finish("courtyard", "assets/3d/courtyard/courtyard.glb")


main()
