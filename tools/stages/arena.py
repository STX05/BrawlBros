"""The Brawl Arena: an eight-sided cage at night, after the main menu's picture.

  blender --background --factory-startup --python tools/stages/arena.py [-- quick|draft]

Writes tools/stages/arena.blend, and the .glb and the atlas in assets/3d/cage. `quick` and
`draft` as in courtyard.py. Screens, light beams, the chain-link and the crowd are shaders in
Godot; scripts/3d/arena/cage_3d.gd fills the stands with people.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
import kit  # noqa: E402
from kit import Paint, Part, panel  # noqa: E402
from people import person  # noqa: E402

OUT = kit.ROOT / "assets/3d/cage"
QUICK = "quick" in sys.argv
Tr, Rot = Matrix.Translation, Matrix.Rotation
SAME = Matrix.Identity(4)

SIDES = 8
HALF = math.pi / SIDES
FENCE = 9.2                 # from the middle to the fence
TOP = 1.62                  # of the fence
TRUSS = 5.35                # height of the girders
STAND = 14.0                # the origin of a stand
WIDTH = 2 * FENCE * math.tan(HALF)
INNER = WIDTH / 2 - 0.27    # where the ropes meet the corner posts
ROPES = [0.45 + i * 0.375 for i in range(4)]
SPREAD = 2 * math.tan(HALF)
# Rows of seats: metres out from the middle and height. The same list is in cage_3d.gd.
LOWER = [(13.2 + i * 0.94, 0.45 + i * 0.27) for i in range(7)]
UPPER = [(21.0 + i * 0.94, 4.6 + i * 0.42) for i in range(3)]


# --- What things are made of --------------------------------------------------

def steel(name, tone, rust=0.35, shine=1.0, scratched=1.0):
    """Painted metal, bare and bright where hands and boots have worn it, rusty in the corners."""
    p = Paint(name)
    cloud, fine = p.noise(3.4, 5), p.noise(38, 4, rough=0.7)
    scratch = p.times(p.ramp(p.noise(1.0, 5, (4, 60, 4), 0.7), 0.64, 0.72), p.ramp(cloud, 0.42, 0.6), scratched)
    worn = p.ramp(p.plus(p.wear(0.022), p.times(p.noise(9, 6, rough=0.7), 0.8), -0.4), 0.32, 0.62)
    worn = p.math("MAXIMUM", worn, p.times(scratch, 0.6))
    shut = p.occlusion(0.18)
    stain = p.ramp(p.plus(p.noise(5, 6, rough=0.68), p.times(p.math("SUBTRACT", 1.0, shut), 0.35)), 0.58, 0.72)
    color = p.shade(tone, p.plus(0.45, p.times(cloud, 0.7), p.times(fine, 0.4)))
    color = p.mix(p.times(stain, rust), color, p.shade((0.16, 0.055, 0.022), p.plus(0.3, fine)))
    color = p.mix(p.times(worn, 0.8), color, p.shade((0.30, 0.285, 0.29), p.plus(0.55, p.times(fine, 0.8))))
    rough = p.plus(0.50, p.times(cloud, 0.2), p.times(worn, -0.14 * shine), p.times(stain, 0.25))
    return p.finish(color, rough, p.plus(0.55, p.times(worn, 0.4)), p.plus(p.times(fine, 0.002), p.times(worn, -0.002), p.times(scratch, -0.002)), bevel=0.012, occlusion=0.45)


def wrapped(name, tone):
    """A rope in tape: a slanted seam every hand's width, scuffed and a little wet."""
    p = Paint(name)
    u, v, _ = p.split(p.flow)
    turn = p.math("FRACT", p.plus(p.math("DIVIDE", v, 0.21), p.math("DIVIDE", u, 0.24)))
    seam = p.ramp(turn, 0.0, 0.10, 1.0, 0.0)
    fine, cloud = p.noise(32, 4, rough=0.7), p.noise(3, 5)
    scuff = p.ramp(p.noise(8, 6, (0.5, 1, 1), 0.7), 0.58, 0.70)
    color = p.shade(tone, p.plus(0.55, p.times(cloud, 0.55), p.times(fine, 0.3), p.times(seam, -0.45)))
    color = p.mix(p.times(scuff, 0.45), color, (0.055, 0.02, 0.028))
    return p.finish(color, p.plus(0.34, p.times(cloud, 0.2), p.times(scuff, 0.3)), 0.0, p.plus(p.times(turn, 0.007), p.times(fine, 0.002)), bevel=0, occlusion=0.2)


def concrete(name, tone=(0.030, 0.026, 0.034)):
    p = Paint(name)
    cloud, fine = p.noise(1.6, 6), p.noise(26, 4, rough=0.7)
    runs = p.ramp(p.noise(1.0, 5, (6, 6, 0.8), 0.65), 0.54, 0.70)
    color = p.shade(tone, p.plus(0.35, p.times(cloud, 0.95), p.times(fine, 0.4), p.times(runs, -0.35), p.times(p.wear(0.03), 0.8)))
    return p.finish(color, 0.92, 0, p.plus(p.times(cloud, 0.01), p.times(fine, 0.005)), bevel=0.02, occlusion=0.7)


def light(name, color, strength=1.0, dots=None):
    """Something that glows; `dots` (metres) breaks it up into single lamps."""
    p = Paint(name)
    glow = strength
    if dots:
        u, v, _ = p.split(p.flow)
        x = p.plus(p.math("FRACT", p.math("DIVIDE", u, dots)), -0.5)
        y = p.plus(p.math("FRACT", p.math("DIVIDE", v, dots)), -0.5)
        glow = p.times(p.ramp(p.math("SQRT", p.plus(p.times(x, x), p.times(y, y))), 0.42, 0.34), strength)
    return p.finish(color, 0.5, glow=glow, bevel=0, occlusion=0.2)


def grate():
    """Bearing bars across a pit, with a cross bar every hand's width."""
    p = Paint("grate")
    x, y, _ = p.split(p.coords)
    a = p.math("ABSOLUTE", p.plus(p.math("FRACT", p.math("DIVIDE", x, 0.065)), -0.5))
    b = p.math("ABSOLUTE", p.plus(p.math("FRACT", p.math("DIVIDE", y, 0.25)), -0.5))
    bar = p.math("MAXIMUM", p.ramp(a, 0.24, 0.30), p.ramp(b, 0.42, 0.45))
    fine = p.noise(20, 5, rough=0.7)
    color = p.mix(bar, (0.004, 0.003, 0.005), p.shade((0.125, 0.115, 0.125), p.plus(0.25, p.times(fine, 1.3))))
    return p.finish(color, p.plus(0.9, p.times(bar, -0.45)), p.times(bar, 0.8), p.times(bar, 0.012), bevel=0)


def cloth():
    """Banner: red with a gold edge and the winged emblem of the menu's picture."""
    p = Paint("cloth")
    u, v, _ = p.split(p.flow)                     # -0.5..0.5 across, 0..1 down
    x = p.math("ABSOLUTE", p.times(u, 2.0))

    def wing(ax, ay, bx, by, cx, cy):
        """Inside a triangle of the emblem."""
        y = p.times(p.plus(v, -0.43), 2.2)
        sides = []
        for (px, py), (qx, qy) in (((ax, ay), (bx, by)), ((bx, by), (cx, cy)), ((cx, cy), (ax, ay))):
            sides.append(p.plus(p.times(p.plus(y, -py), qx - px), p.times(p.plus(x, -px), -(qy - py))))
        turn = math.copysign(1, (bx - ax) * (cy - ay) - (by - ay) * (cx - ax))
        least = p.math("MINIMUM", p.math("MINIMUM", p.times(sides[0], turn), p.times(sides[1], turn)), p.times(sides[2], turn))
        return p.math("GREATER_THAN", least, 0.0)
    emblem = 0.0
    for shape in ((0, 0.42, 0.12, -0.06, 0.3, 0.12), (0.05, 0.2, 0.62, -0.32, 0.5, 0.05), (0.02, 0, 0.34, -0.52, 0.3, -0.12), (0, -0.1, 0, -0.36, 0.12, -0.16)):
        emblem = p.math("MAXIMUM", emblem, wing(*shape))
    foot = p.plus(1.0, p.times(p.plus(x, -1.0), 0.16))
    edge = p.math("MINIMUM", p.math("MINIMUM", p.times(p.math("SUBTRACT", 1.0, x), 0.5), p.times(v, 2.2)), p.times(p.math("SUBTRACT", foot, v), 2.0))
    gold = p.math("MAXIMUM", emblem, p.math("LESS_THAN", edge, 0.055))
    weave = p.noise(26, 4)
    folds = p.math("SINE", p.plus(p.times(u, 19.0), p.times(v, 2.5)))
    color = p.shade(p.mix(gold, (0.17, 0.010, 0.012), (0.50, 0.17, 0.03)), p.plus(0.65, p.times(weave, 0.5), p.times(folds, 0.2)))
    return p.finish(color, 0.95, 0, p.times(folds, 0.012), bevel=0, glow=0.0)


# --- Parts -------------------------------------------------------------------

def make_parts():
    dark = steel("dark_steel", (0.020, 0.019, 0.023), 0.45)
    grey = steel("grey_steel", (0.062, 0.058, 0.064), 0.5)
    link = steel("link", (0.050, 0.047, 0.050), 0.5)
    truss = steel("truss_steel", (0.045, 0.042, 0.048), 0.55, scratched=0.3)
    red, pink = wrapped("red_rope", (0.46, 0.014, 0.022)), wrapped("pink_rope", (0.62, 0.028, 0.115))
    stone, pale = concrete("stand"), concrete("ledge", (0.046, 0.040, 0.049))
    black = concrete("hollow", (0.004, 0.003, 0.005))
    neon, white, amber = light("neon", (1.0, 0.022, 0.028)), light("white_lamp", (0.86, 0.92, 1.0)), light("amber_lamp", (1.0, 0.45, 0.10))
    rose = light("red_lamp", (1.0, 0.42, 0.36))
    small = light("sign", (1.0, 0.03, 0.045), 0.8, 0.06)
    parts = {}

    def part(name, **more):
        parts[name] = Part(name, **more)
        return parts[name]

    # One side of the fence, without its chain-link. Its face is towards -y.
    f = part("fence", density=1.0)
    f.box((0, 0, 0.08), (WIDTH, 0.22, 0.16), dark, skip="z")
    f.box((0, 0.05, 0.2), (WIDTH - 0.5, 0.08, 0.08), grey, skip="zxX")
    f.box((0, 0.08, TOP - 0.09), (WIDTH - 0.5, 0.05, 0.05), grey, skip="xX")
    f.box((0, -0.15, 0.025), (WIDTH - 0.9, 0.05, 0.045), neon, skip="zY")
    cuts = [-INNER, -INNER * 0.42, INNER * 0.35, INNER]
    for i, z in enumerate(ROPES):
        for k in range(3):
            f.tube([(cuts[k], -0.06, z), (cuts[k + 1], -0.06, z)], 0.04, pink if (i + k) % 2 else red, 6)
            if k:
                f.tube([(cuts[k] - 0.06, -0.06, z), (cuts[k] + 0.06, -0.06, z)], 0.052, dark, 6, "se")
        for s in (-1, 1):                          # turnbuckles
            f.tube([(s * (INNER - 0.17), -0.06, z), (s * (INNER + 0.03), -0.06, z)], [0.066, 0.055], grey, 6, "se")
    for x, wide in ((-INNER * 0.68, 0.14), (-INNER * 0.36, 0.09), (INNER * 0.3, 0.09), (INNER * 0.68, 0.14)):
        thick = wide > 0.1
        f.box((x, 0.03, TOP / 2 + 0.08), (wide, 0.1, TOP - 0.12), dark if thick else grey, skip="z")
        f.box((x, 0.0, 0.19), (wide + 0.1, 0.18, 0.06), grey, skip="z")
        for z in ROPES:
            f.box((x, -0.055, z), (wide * 0.95, 0.115, 0.115), grey if thick else dark, skip="Y")

    # Corner post: a bevelled steel case with a strip of light.
    q = part("post", density=1.4)

    def case(rows, material, caps=""):
        """Rings of an oblong with cut corners: (half width, half depth, cut, height, forward)."""
        rings = []
        for x, y, c, z, ahead in rows:
            rings.append([Vector((a, b - ahead, z)) for a, b in ((-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c))])
        q.sweep(rings, material, caps=caps)
    case([(0.35, 0.33, 0.06, 0.0, 0), (0.35, 0.33, 0.06, 0.2, 0), (0.29, 0.27, 0.07, 0.27, 0)], dark)
    case([(0.27, 0.25, 0.07, 0.25, 0), (0.27, 0.25, 0.07, 1.84, 0)], grey)
    case([(0.31, 0.29, 0.07, 1.82, 0), (0.31, 0.29, 0.07, 1.93, 0), (0.25, 0.23, 0.07, 2.02, 0.02), (0.20, 0.18, 0.05, 2.05, 0.02)], dark, "e")
    q.box((0, -0.265, 1.1), (0.30, 0.05, 1.34), dark, skip="Y")
    q.box((0, -0.297, 1.14), (0.095, 0.02, 1.04), neon, skip="Y")
    for x in (-0.075, 0.075):
        q.box((x, -0.30, 1.14), (0.03, 0.04, 1.14), grey, skip="Y")
    for z in (0.6, 1.68):
        q.box((0, -0.30, z), (0.18, 0.045, 0.04), grey, skip="Y")
    q.box((0, -0.262, 0.345), (0.25, 0.03, 0.12), link, skip="Y")
    for x in (-0.2, 0.2):
        for z in (0.42, 1.76):
            q.box((x, -0.255, z), (0.05, 0.03, 0.05), link, Rot(math.pi / 4, 4, "Y"), skip="Y")
    for x in (-1, 1):
        for z in ROPES:
            q.tube([(x * 0.26, -0.09, z), (x * 0.33, -0.09, z)], 0.082, dark, 7, "se")

    # Truss work: 1 m of a tube, a brace, and a joint. Everything hanging overhead is made of these.
    t = part("tube", density=0.8, grounded=False)
    t.tube([(0, 0, -0.5), (0, 0, 0.5)], 0.5, truss, 5)
    r = part("brace", density=0.8, grounded=False)
    r.tube([(0, 0, -0.5), (0, 0, 0.5)], 0.5, truss, 3)
    k = part("chain", density=1.6, grounded=False)      # two crossed strips; the links are painted on
    k.box((0, 0, 0), (0.075, 0.028, 0.13), link, skip="zZ")
    k.box((0, 0, 0.115), (0.028, 0.075, 0.13), link, skip="zZ")

    # Lamps.
    a = part("spot", density=1.6, grounded=False)       # shines along -z of its own axes
    a.lathe([(0.0, 0.30), (0.14, 0.28), (0.17, 0.10), (0.17, -0.12), (0.235, -0.24)], dark, 10)
    a.lathe([(0.0, -0.20), (0.20, -0.215)][::-1], rose, 10)
    for s in (-1, 1):
        a.box((s * 0.21, 0, 0.18), (0.03, 0.08, 0.5), grey)
    a.box((0, 0, 0.44), (0.45, 0.08, 0.04), grey)
    e = part("eight", density=1.3, grounded=False)      # two rows of four
    e.box((0, 0.04, 0), (1.06, 0.12, 0.58), dark)
    for i in range(8):
        c = Vector(((i % 4 - 1.5) * 0.245, -0.03, 0.125 if i < 4 else -0.125))
        ring = [c + Vector((0.105 * math.cos(math.tau * j / 8), 0, 0.105 * math.sin(math.tau * j / 8))) for j in range(8)]
        e.face(ring, white)
    m = part("bank", density=1.0, grounded=False)       # six floodlights in a row
    m.box((0, 0.05, 0), (3.3, 0.12, 0.14), dark)
    for i in range(6):
        c = Vector(((i - 2.5) * 0.54, 0, 0))
        m.sweep([[c + Vector((r * math.cos(-math.tau * j / 8), y, r * math.sin(-math.tau * j / 8))) for j in range(8)] for r, y in ((0.12, 0.06), (0.2, -0.10))], dark)
        m.face([c + Vector((0.185 * math.cos(math.tau * j / 8), -0.08, 0.185 * math.sin(math.tau * j / 8))) for j in range(8)], white)

    # Stands, in pieces 4 m wide.
    s = part("step", density=0.5)
    s.box((0, 0, -0.14), (4, 0.94, 0.28), stone, skip="zYxX")
    i = part("aisle", density=0.7)
    i.box((0, 0, 0.03), (0.62, 0.94, 0.06), pale, skip="zY")
    i.box((0, -0.32, 0.12), (0.62, 0.30, 0.13), pale, skip="zY")
    d = part("door", density=0.8)
    d.box((0, 0, 0.95), (2.1, 1.3, 1.9), pale, skip="zY")
    d.box((0, -0.66, 0.72), (1.16, 0.03, 1.44), black, skip="zY")
    d.box((0, -0.70, 1.64), (1.3, 0.06, 0.30), dark, skip="Y")
    d.box((0, -0.735, 1.64), (1.18, 0.02, 0.2), small, skip="Y")
    w = part("wall", density=0.4)
    w.box((0, 0, 0), (4, 0.3, 3.9), stone, skip="zZYxX")
    g = part("ledge", density=0.6)
    g.box((0, 0, 0), (4, 0.34, 0.14), pale, skip="YxX")
    o = part("glow_lamp", density=1.0, grounded=False)
    o.box((0, 0, 0), (0.26, 0.1, 0.06), amber, skip="Y")
    c = part("frame", density=0.45, grounded=False)     # the case of a screen, 1 m square, drawn out
    c.box((0, 0, 0), (1, 0.2, 1), dark, skip="")
    n = part("banner", density=1.3, grounded=False)
    n.face([(-0.475, 0, 1.05), (-0.475, 0, -1.05 + 0.34), (0, 0, -1.05), (0, 0, 1.05)], cloth(), [(-0.5, 0), (-0.5, 0.84), (0, 1), (0, 0)])
    n.face([(0, 0, 1.05), (0, 0, -1.05), (0.475, 0, -1.05 + 0.34), (0.475, 0, 1.05)], n.slots[0], [(0, 0), (0, 1), (0.5, 0.84), (0.5, 0)])
    n.tube([(-0.55, 0, 1.07), (0.55, 0, 1.07)], 0.035, dark, 5)

    # The floor's grates: two panels in a frame.
    h = part("grate", density=1.5)
    for x in (-0.99, 0.99):
        h.box((x, 0, -0.03), (1.86, 1.4, 0.06), grate(), skip="zxXyY")
    for y in (-0.74, 0.74):
        h.box((0, y, -0.02), (3.96, 0.08, 0.06), grey, skip="z")
    for x in (-1.95, 0, 1.95):
        h.box((x, 0, -0.02), (0.08, 1.4, 0.06), grey, skip="zyY")
    for x in parts.values():
        x.done()
    return parts


# --- Props -------------------------------------------------------------------

def bar(part, a, b, radius, tint=1.0):
    """A copy of the tube or brace from a to b."""
    a, b = Vector(a), Vector(b)
    way = b - a
    return part, Tr((a + b) / 2) @ way.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((radius * 2, radius * 2, way.length, 1)), tint


def lattice(parts, a, b, width, tint=1.0, every=1.0, sides=4):
    """A square mast or girder: four tubes, and braces that zigzag on every side."""
    a, b = Vector(a), Vector(b)
    turn = (b - a).to_track_quat("Z", "Y").to_matrix()
    rails = [turn @ Vector((x * width / 2, y * width / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    steps = max(1, round((b - a).length / (width * every)))
    pieces = [bar(parts["tube"], a + r, b + r, width * 0.075, tint) for r in rails]
    for i in range(sides):
        r, n = rails[i], rails[(i + 1) % 4]
        for step in range(steps):
            here, there = a.lerp(b, step / steps), a.lerp(b, (step + 1) / steps)
            pieces.append(bar(parts["brace"], here + (r if step % 2 == 0 else n), there + (n if step % 2 == 0 else r), width * 0.042, tint * 0.9))
    for step in range(0, steps + 1, 2):
        here = a.lerp(b, step / steps)
        pieces += [bar(parts["brace"], here + rails[i], here + rails[(i + 1) % 4], width * 0.042, tint * 0.9) for i in range(sides)]
    return pieces


def chain(parts, a, b, sag=0.0, size=1.0, tint=1.0):
    a, b = Vector(a), Vector(b)
    link = 0.23 * size
    count = max(2, round(((b - a).length + sag) / link))
    points = [a.lerp(b, i / count) - Vector((0, 0, 4 * sag * (i / count) * (1 - i / count))) for i in range(count + 1)]
    pieces = []
    for p, q in zip(points, points[1:]):
        way = q - p
        pieces.append((parts["chain"], Tr(p) @ way.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((size, size, way.length / 0.23, 1)) @ Tr((0, 0, 0.0575)), tint))
    return pieces


def cone(a, b, radius, wide, sides=14):
    """A beam of light for `extra`: v runs from the lamp to the end."""
    a, b = Vector(a), Vector(b)
    turn = (b - a).to_track_quat("Z", "Y").to_matrix()

    def add(bm, uv, color, slot):
        for i in range(sides):
            ring = [turn @ Vector((math.cos(math.tau * k / sides), math.sin(math.tau * k / sides), 0)) for k in (i, i + 1)]
            face = panel(bm, uv, color, slot, [a + ring[0] * radius, a + ring[1] * radius, b + ring[1] * wide, b + ring[0] * wide],
                         [(i / sides, 1), ((i + 1) / sides, 1), ((i + 1) / sides, 0), (i / sides, 0)])
            face.smooth = True
    return add


def upright(bm, uv, color, slot, matrix, size, spots):
    """A panel facing -y; `spots` is (u, v) from its top left to its bottom right, as Godot counts v."""
    x, z = size[0] / 2, size[1] / 2
    (u0, v0), (u1, v1) = spots
    return panel(bm, uv, color, slot, [matrix @ Vector(p) for p in ((-x, 0, -z), (x, 0, -z), (x, 0, z), (-x, 0, z))],
                 [(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)])


def out(metres, height, x=0.0):
    """A spot of a stand by its distance from the middle of the ring."""
    return Vector((x, metres - STAND, height))


def crowd_figure(material):
    """The 3D spectator. u is light and shade, plus 1 on skin; v is 0 on the arms (which is 1 in Godot)."""
    names = ["skin", "cloth", "legs", "hair", "arm_skin", "arm_cloth"]
    marks = {n: bpy.data.materials.new(n) for n in names}
    mesh = person("someone", list(marks.values()), 7).done(60).object.data
    layer = mesh.uv_layers.new(name="UVMap")
    for polygon in mesh.polygons:
        kind = mesh.materials[polygon.material_index].name.split(".")[0]
        for loop in polygon.loop_indices:
            z = mesh.vertices[mesh.loops[loop].vertex_index].co.z
            shade = {"legs": 0.4, "hair": 0.18}.get(kind, 1.0) * (0.55 + 0.45 * min(max((z - 0.8) / 0.6, 0), 1))
            layer.uv[loop].vector = (0.9 * shade + (kind in ("skin", "arm_skin", "hair")), 0 if kind.startswith("arm") else 1)
    mesh.uv_layers.remove(mesh.uv_layers["flow"])
    mesh.materials.clear()
    mesh.materials.append(material)
    mesh.polygons.foreach_set("material_index", [0] * len(mesh.polygons))
    figure = mesh.copy()
    figure.name = "Fan"
    print(f"PROP Fan: {sum(len(p.vertices) - 2 for p in figure.polygons)} triangles")
    bpy.data.objects.remove(bpy.data.objects["someone"])
    return figure


def octagon(material, reach):
    """The floor: eight wedges with UVs that repeat after 5 m."""
    mesh = bpy.data.meshes.new("Floor")
    rim = [(reach / math.cos(HALF) * math.sin(math.tau * i / 8), reach / math.cos(HALF) * math.cos(math.tau * i / 8), 0) for i in range(8)]
    mesh.from_pydata([(0, 0, 0), *rim], [], [(0, 1 + (i + 1) % 8, 1 + i) for i in range(8)])
    layer = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        p = mesh.vertices[loop.vertex_index].co
        layer.uv[loop.index].vector = (p.x / 5, p.y / 5)
    mesh.materials.append(material)
    return mesh


def main():
    kit.start()
    parts = make_parts()
    if QUICK:
        kit.unwrap(list(parts.values()))
    else:
        kit.bake(list(parts.values()), "cage", OUT, 2048)
    metal = kit.stand_in("cage", OUT / "cage_albedo.png", OUT / "cage_normal.png", OUT / "cage_orm.png")
    floor = kit.stand_in("concrete", OUT / "concrete_albedo.png", OUT / "concrete_normal.png", OUT / "concrete_orm.png")
    wire, ribbon, screen = kit.stand_in("chain_link"), kit.stand_in("ribbon", color=(0.5, 0.05, 0.2)), kit.stand_in("screen", color=(0.6, 0.05, 0.2))
    red_beam, white_beam = kit.stand_in("red_beam", color=(1, 0.2, 0.2)), kit.stand_in("white_beam", color=(0.8, 0.85, 1))
    people, glass = kit.stand_in("crowd", color=(0.3, 0.2, 0.2)), kit.stand_in("tower", color=(0.05, 0.05, 0.1))

    # --- The ring
    tall = TOP - 0.3
    links = []
    for x in (-INNER * 0.68, INNER * 0.68):
        links += chain(parts, (x, -0.055, 0.2), (x, -0.055, TOP), size=0.85, tint=1.0)
    links += chain(parts, (-INNER * 0.68, -0.13, TOP - 0.12), (-INNER * 0.36, -0.13, TOP - 0.12), 0.22, 0.8)
    links += chain(parts, (-INNER * 0.36, -0.13, TOP - 0.12), (INNER * 0.3, -0.13, TOP - 0.12), 0.52, 0.8)
    links += chain(parts, (INNER * 0.68, -0.13, TOP - 0.12), (INNER, -0.13, TOP - 0.12), 0.3, 0.8)

    def wires(bm, uv, color, slot):
        upright(bm, uv, color, slot(wire), Tr((0, 0.07, 0.2 + tall / 2)), (WIDTH - 0.5, tall), ((0, 0), (WIDTH - 0.5, tall)))
    fence = kit.assemble("Fence", [(parts["fence"], SAME), *links], metal, wires)
    post = kit.assemble("Post", [(parts["post"], SAME)], metal)

    # --- Overhead
    mast = kit.assemble("Mast", lattice(parts, (0, 0, 0), (0, 0, TRUSS + 0.6), 0.62), metal)
    reach = 11.4 * math.sin(math.pi / 4)
    pieces = lattice(parts, (-reach, 0, TRUSS), (reach, 0, TRUSS), 0.46, 0.95, 1.15)
    for x in (-5.6, -1.7, 1.1, 4.6):
        pieces += chain(parts, (x, 0, TRUSS - 0.2), (x, 0, TRUSS - 0.75 - (x * 1.7) % 0.6), size=1.0, tint=0.8)
    beams = []
    for x in (-3.6, 3.0):
        lamp, aim = Vector((x, -0.1, TRUSS - 0.72)), Vector((x * 0.55, -2.6, 0))
        way = (aim - lamp).normalized()
        pieces.append((parts["spot"], Tr(lamp) @ (-way).to_track_quat("Z", "Y").to_matrix().to_4x4()))
        beams.append(cone(lamp + way * 0.24, aim, 0.19, 1.25))
    girder = kit.assemble("Girder", pieces, metal, lambda bm, uv, color, slot: [b(bm, uv, color, slot(red_beam)) for b in beams])

    # --- A side of the stadium
    pieces = []
    for metres, height in LOWER + UPPER:
        wide = (metres + 0.47) * SPREAD
        near = metres < 20.5
        count = max(2, round(wide / 5))
        for i in range(count):
            pieces.append((parts["step"], Tr(out(metres, height, (i + 0.5 - count / 2) * wide / count)) @ Matrix.Diagonal((wide / count / 4, 1, 1, 1)), 0.9 if near else 0.7))
        for x in (-0.3, 0.3):
            pieces.append((parts["aisle"], Tr(out(metres, height, x * 13.2 * SPREAD))))
    pieces.append((parts["door"], Tr(out(15.2, 0.52))))
    long = 20.2 * SPREAD
    for i in range(4):
        x = (i - 1.5) * long / 4
        stretch = Matrix.Diagonal((long / 16, 1, 1, 1))
        pieces.append((parts["wall"], Tr(out(20.4, 2.7, x)) @ stretch, 0.75))
        for z in (3.36, 4.58):
            pieces.append((parts["ledge"], Tr(out(20.2, z, x)) @ stretch))
    pieces += [(parts["glow_lamp"], Tr(out(20.0, 3.26, (i - 2.5) * 2.7))) for i in range(6)]
    for x in (-6.9, 6.9):
        pieces += lattice(parts, out(20.6, 4.6, x), out(20.6, 9.6, x), 0.4, 0.55, 1.6)
        pieces.append((parts["banner"], Tr(out(20.42, 5.95, x * 0.86))))
        pieces.append(bar(parts["brace"], out(20.5, 7.03, x), out(20.5, 7.03, x * 0.78), 0.05, 0.8))
    pieces += lattice(parts, out(23.6, 8.0, -9.6), out(23.6, 8.0, 9.6), 0.66, 0.55, 1.7)
    pieces += [(parts["bank"], Tr(out(23.2, 7.5, x))) for x in (-4.6, 4.6)]

    def band(bm, uv, color, slot):
        upright(bm, uv, color, slot(ribbon), Tr(out(20.03, 3.97)), (long - 0.1, 1.08), ((0, 0), (long - 0.1, 1.08)))
    stand = kit.assemble("Stand", pieces, metal, band)

    # --- Three big screens between two masts
    pieces, beams, panels = [], [], []
    for side in (-1, 1):
        pieces += lattice(parts, (side * 6.4, -0.9, 2.0), (side * 6.4, -0.9, 8.8), 0.62, 0.8, 1.2)
        wing = Tr((side * 4.35, -0.45, 5.35)) @ Rot(-side * 0.35, 4, "Z")
        pieces.append((parts["frame"], wing @ Tr((0, 0.12, 0)) @ Matrix.Diagonal((3.2, 1, 2.35, 1))))
        panels.append((wing, (3.0, 2.15)))
        pieces += lattice(parts, (side * 2.72, -0.1, 3.6), (side * 2.72, -0.1, 7.7), 0.3, 0.6, 1.6)
        lamp = Vector((side * 3.3, -1.1, 4.05))
        pieces.append((parts["eight"], Tr(lamp)))
        beams.append(cone(lamp + Vector((0, -0.12, 0)), (side * 1.7, -9.0, 0.2), 0.3, 1.5))
    pieces.append((parts["frame"], Tr((0, 0.1, 5.65)) @ Matrix.Diagonal((5.1, 1, 3.1, 1))))
    panels.append((Tr((0, -0.02, 5.65)), (4.85, 2.85)))
    pieces += lattice(parts, (-2.8, -0.1, 7.5), (2.8, -0.1, 7.5), 0.34, 0.8, 1.4)

    def shows(bm, uv, color, slot):
        for matrix, size in panels:
            upright(bm, uv, color, slot(screen), matrix, size, ((0, 0), (1, 1)))
        for b in beams:
            b(bm, uv, color, slot(white_beam))
    screens = kit.assemble("Screens", pieces, metal, shows)

    grates = kit.assemble("Grates", [(parts["grate"], Rot(-(math.tau * i / 8 + HALF), 4, "Z") @ Tr((0, 7.45, 0.004))) for i in range(8)], metal)

    # --- The city: towers with a lower block beside or a smaller one on top
    dice = random.Random(8)

    def city(bm, uv, color, slot):
        for i in range(14):
            turn = math.tau * i / 14 + dice.uniform(-0.12, 0.12)
            far, wide, high = dice.uniform(62, 84), dice.uniform(7, 12), dice.uniform(13, 26)
            at = Rot(turn, 4, "Z") @ Tr((0, far, 0)) @ Rot(dice.uniform(-0.5, 0.5), 4, "Z")
            blocks = [(Vector((0, 0, 0)), wide, high)]
            blocks.append((Vector((0, 0, high)), wide * 0.6, high * 0.18) if i % 2 else (Vector((wide * 0.8, 0, 0)), wide * 0.7, high * 0.6))
            for shift, w, h in blocks:
                for face in range(4):
                    side = at @ Tr(shift + Vector((0, 0, h / 2))) @ Rot(math.pi / 2 * face, 4, "Z") @ Tr((0, -w / 2, 0))
                    start = (i * 31.0, face * 57.0)
                    upright(bm, uv, color, slot(glass), side, (w, h), (start, (start[0] + w, start[1] + h)))
    towers = kit.assemble("City", [], glass, city)
    fan = crowd_figure(people)
    kit.clear_parts(parts.values())

    # --- The stage: a corner of the cage is straight ahead when a match starts
    yard, ground = kit.group("Yard"), kit.group("Ground")

    def ring(mesh, turn, metres):
        spin = Rot(turn, 3, "Y")
        kit.place(mesh, yard, spin @ Vector((0, 0, -metres)), math.degrees(turn), name=f"{mesh.name}{sum(o.name.startswith(mesh.name) for o in yard.children) + 1}")
    for i in range(SIDES):
        side, corner = -(math.tau * i / SIDES + HALF), -math.tau * i / SIDES
        ring(fence, side, FENCE)
        ring(stand, side, STAND)
        ring(post, corner, FENCE / math.cos(HALF))
        if i % 2 == 0:
            ring(screens, corner, 19.6)
            ring(girder, corner, reach)
        else:
            ring(mast, corner, 11.4)
    kit.place(octagon(floor, 23.0), ground)
    kit.place(grates, ground)
    kit.place(towers, ground)
    kit.place(fan, kit.group("Library"), (0, 0, 0))
    kit.finish("arena", "assets/3d/cage/cage.glb")


main()
