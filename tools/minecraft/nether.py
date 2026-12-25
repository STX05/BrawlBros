"""Builds the place of Abu Meshal's ultimate out of blocks, and the portal that leads there:
blender --background --factory-startup --python tools/minecraft/nether.py
Writes assets/3d/minecraft/{nether,portal}.glb and blocks.png, which this script draws itself: tiles
of 16 x 16 pixels; whatever glows has a low alpha. Colours of the corners are the shade in nooks.
One block is a metre in the nether; the portal's are smaller. The lava is a shader in Godot."""
import math
import random
from pathlib import Path

import bmesh
import bpy

OUT = Path(__file__).resolve().parents[2] / "assets/3d/minecraft"
TILE, ACROSS = 16, 4
RACK, GLOW, OBSIDIAN, BASALT, MAGMA, BRICK, SOUL = range(7)
rnd = random.Random(7)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def blotches(palette, seeds, seed):
    """Every pixel takes the colour of the nearest of some random points."""
    r = random.Random(seed)
    points = [(r.random() * TILE, r.random() * TILE, r.choice(palette)) for _ in range(seeds)]

    def colour(x, y):
        def away(p):
            dx, dy = abs(p[0] - x), abs(p[1] - y)
            return min(dx, TILE - dx) ** 2 + min(dy, TILE - dy) ** 2
        c = min(points, key=away)[2]
        k = 1 + r.uniform(-.09, .09)
        return tuple(min(v * k, 1) for v in c)
    return colour


def paint():
    size = TILE * ACROSS
    data = [0.0, 0.0, 0.0, 1.0] * (size * size)
    rack = blotches([(.44, .15, .15), (.38, .12, .12), (.52, .2, .19), (.33, .09, .1), (.47, .17, .16)], 60, 1)
    glow = blotches([(1, .85, .5), (.98, .7, .3), (.8, .52, .22), (1, .95, .72), (.66, .4, .2)], 34, 2)
    obsidian = blotches([(.07, .05, .12), (.1, .07, .18), (.05, .03, .08), (.17, .12, .28)], 44, 3)
    basalt = blotches([(.3, .29, .31), (.24, .23, .26), (.36, .35, .37)], 40, 4)
    magma = blotches([(.36, .12, .09), (.3, .09, .08), (.98, .5, .12), (.42, .15, .1), (.92, .36, .07)], 40, 5)
    brick = blotches([(.18, .08, .1), (.22, .1, .12), (.15, .06, .08)], 40, 6)
    soul = blotches([(.33, .25, .2), (.27, .2, .16), (.38, .29, .23)], 44, 8)
    for tile, colour in enumerate((rack, glow, obsidian, basalt, magma, brick, soul)):
        for y in range(TILE):
            for x in range(TILE):
                c, a = colour(x, y), 1.0
                if tile == GLOW:
                    a = .15
                if tile == MAGMA and c[0] > .7:
                    a = .1
                if tile == BRICK and (y % 8 == 0 or (x + (8 if y // 8 % 2 else 0)) % 16 == 0):
                    c = (.09, .04, .05)
                at = ((tile // ACROSS * TILE + y) * size + tile % ACROSS * TILE + x) * 4
                data[at:at + 4] = [*c, a]
    image = bpy.data.images.new("blocks", size, size, alpha=True)
    image.alpha_mode = "CHANNEL_PACKED"
    image.pixels = data
    image.filepath_raw = str(OUT / "blocks.png")
    image.file_format = "PNG"
    image.save()


# way, and the corners counter-clockwise as seen from outside, with their place on the tile
SIDES = (((1, 0, 0), ((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1))), ((-1, 0, 0), ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0))),
         ((0, 1, 0), ((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0))), ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
         ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))), ((0, 0, -1), ((1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0))))
MAP = ((0, 0), (1, 0), (1, 1), (0, 1))


def build(name, blocks, size=1.0, origin=(0, 0, 0), keep=None):
    """blocks: {(x, y, z): tile} in Godot's axes. Faces between blocks, and those keep() refuses, are left out."""
    mesh = bmesh.new()
    uv = mesh.loops.layers.uv.new("UVMap")
    shade = mesh.loops.layers.float_color.new("Col")
    for cell, tile in blocks.items():
        for way, corners in SIDES:
            if tuple(a + b for a, b in zip(cell, way)) in blocks or (keep and not keep(cell, way)):
                continue
            axis = [i for i in range(3) if way[i]][0]
            others = [i for i in range(3) if i != axis]
            verts, shades = [], []
            for corner in corners:
                at = [(c + o + d) * size for c, o, d in zip(cell, corner, origin)]
                verts.append(mesh.verts.new((at[0], -at[2], at[1])))
                # Darker where other blocks stand around this corner.
                side = [0, 0, 0]
                for i in others:
                    side[i] = 1 if corner[i] else -1
                front = [c + w for c, w in zip(cell, way)]
                one, two = list(front), list(front)
                one[others[0]] += side[others[0]]
                two[others[1]] += side[others[1]]
                both = [front[i] + side[i] for i in range(3)]
                a, b, c = tuple(one) in blocks, tuple(two) in blocks, tuple(both) in blocks
                shades.append(1 - .22 * (3 if a and b else a + b + c))
            face = mesh.faces.new(verts)
            for loop, (u, v), s in zip(face.loops, MAP, shades):
                inset = .01
                u, v = (inset if u == 0 else 1 - inset), (inset if v == 0 else 1 - inset)
                loop[uv].uv = ((tile % ACROSS + u) / ACROSS, (tile // ACROSS + v) / ACROSS)
                loop[shade] = (s, s, s, 1)
    data = bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    data.color_attributes.active_color_index = data.color_attributes.render_color_index = 0
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT / (name + ".glb")), export_format="GLB", export_yup=True, use_selection=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="NONE", export_animations=False)
    print(name, "faces", len(data.polygons))


def noise(x, y, seed):
    def value(i, j):
        return random.Random(i * 7919 + j * 104729 + seed * 1299709).random()
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (value(i, j) * (1 - u) + value(i + 1, j) * u) * (1 - v) + (value(i, j + 1) * (1 - u) + value(i + 1, j + 1) * u) * v


def nether():
    blocks = {}
    for x in range(-26, 27):
        for z in range(-24, 13):
            roof = 19 - int(5 * noise(x / 6, z / 6, 1) + 3 * noise(x / 2.5, z / 2.5, 2))
            for y in range(roof, roof + 3):
                blocks[x, y, z] = RACK
            if noise(x / 3.1, z / 3.1, 3) > .8 and not (-6 < x < 7 and z > -7):                         # glowstone hangs from the roof
                for y in range(roof - 1 - rnd.randrange(3), roof):
                    blocks[x, y, z] = GLOW
            # Shores and hills at the back and the sides, the sea in the middle.
            edge = max((-z - 11) / 4, (abs(x) - 15) / 4) + 1.6 * (noise(x / 4, z / 4, 4) - .5)
            if edge > 0:
                top = int(min(edge * 3.2, 9) + 4 * noise(x / 5, z / 5, 5)) - 1
                for y in range(-1, top + 1):
                    blocks[x, y, z] = (MAGMA if y < 1 and rnd.random() < .35 else SOUL if y == top and noise(x / 5, z / 5, 9) > .62 else RACK)
    for x, z, w in ((9, -9, 2), (-13, -6, 2), (4, -15, 3)):             # pillars up to the roof
        for a in range(-w, w + 1):
            for b in range(-w, w + 1):
                for y in range(-1, 20):
                    r = w * (.55 + .5 * abs(y - 8) / 11)
                    if a * a + b * b <= r * r + .4:
                        blocks.setdefault((x + a, y, z + b), BASALT if rnd.random() < .8 else RACK)
    for x in range(-12, -2):                                            # the ledge the portal stands on
        for z in range(-9, 4):
            reach = noise(x / 2, z / 2, 6) * 2
            if x > -4 - reach * .5 and abs(z + 1) > 2:
                continue
            for y in range(9 - int((-2 - x) * .35 + reach), 11):
                blocks[x, y, z] = BRICK if y == 10 and abs(z + 1) <= 2 else RACK
    for x, z in ((3, -4), (6, 1), (-7, 6), (10, 3)):                    # small rocks in the sea
        for a in range(-1, 2):
            for b in range(-1, 2):
                if abs(a) + abs(b) < 2 or rnd.random() < .3:
                    blocks[x + a, 0 if a or b else rnd.randrange(2), z + b] = MAGMA if rnd.random() < .5 else RACK
                    blocks[x + a, -1, z + b] = RACK
    # Nobody looks at the outside, or from behind.
    build("nether", blocks, 1.0, (0, 0, 0), lambda cell, way: not (way[1] == 1 and cell[1] > 13) and cell[1] + way[1] >= -1 and way != (0, 0, 1) or (way == (0, 0, 1) and cell[2] < 12))


def portal():
    frame = {}
    for y in range(5):
        for z in range(4):
            if y in (0, 4) or z in (0, 3):
                frame[0, y, z] = OBSIDIAN
    build("portal", frame, .66, (-.5, 0, -2))


bpy.ops.wm.read_factory_settings(use_empty=True)
paint()
portal()
nether()
