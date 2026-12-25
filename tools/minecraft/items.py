"""Models Abu Meshal's Minecraft items from the 16 x 16 pictures in assets/models/AbuMeshal:
blender --background --factory-startup --python tools/minecraft/items.py
Every pixel becomes a cube, like the game shows items in a hand. Writes assets/3d/minecraft/
{diamond_sword,bow,arrow}.glb. The colours are vertex colours. In Godot an item points along +Z
with its top at +Y and the grip at the origin; the arrow flies along +X."""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
PICTURES = ROOT / "assets/models/AbuMeshal"
OUT = ROOT / "assets/3d/minecraft"
SIZE = 16
# The bowstring is not part of the mesh: Bow3D draws it, because it moves.
STRING = (0x44, 0x44, 0x44)


def light(c):
    """Between sRGB and linear: the dark outlines would vanish in the game's light otherwise."""
    return (c / 255) ** 1.55


def pixels(name):
    """{(column, row from the bottom): (r, g, b)} of a picture, whatever its scale."""
    picture = bpy.data.images.load(str(PICTURES / name))
    w, h = picture.size
    data = list(picture.pixels)
    out = {}
    for y in range(SIZE):
        for x in range(SIZE):
            at = (int((y + .5) * h / SIZE) * w + int((x + .5) * w / SIZE)) * 4
            if data[at + 3] > .5:
                out[x, y] = tuple(round(c * 255) for c in data[at:at + 3])
    return out


SIDES = (((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))), ((-1, 0, 0), ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0))),
         ((0, 1, 0), ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0))), ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
         ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))), ((0, 0, -1), ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0))))


def voxels(name, cells, place):
    """cells: {(x, y, z): colour}. place turns a corner into Godot's coordinates. Faces between cubes are left out."""
    mesh = bmesh.new()
    layer = mesh.loops.layers.float_color.new("Col")
    for cell, colour in cells.items():
        for way, corners in SIDES:
            if tuple(a + b for a, b in zip(cell, way)) in cells:
                continue
            def blender(x, y, z):                                     # Godot's -> Blender's axes
                x, y, z = place(x, y, z)
                return Vector((x, -z, y))
            spots = [blender(*(a + b for a, b in zip(cell, corner))) for corner in corners]
            middle = blender(*(c + .5 for c in cell))
            # Every face has to look away from its cube, or one sees through it. The
            # faces do not hang together, so Blender could only guess.
            if (spots[1] - spots[0]).cross(spots[2] - spots[0]).dot(spots[0] - middle) < 0:
                spots.reverse()
            face = mesh.faces.new([mesh.verts.new(spot) for spot in spots])
            for loop in face.loops:
                loop[layer] = (*(light(c) for c in colour), 1)
    data = bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    data.color_attributes.active_color_index = data.color_attributes.render_color_index = 0
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def save(name, *objects):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(OUT / (name + ".glb")), export_format="GLB", export_yup=True, use_selection=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="NONE", export_animations=False)
    print(name, "faces", sum(len(ob.data.polygons) for ob in objects))


def item(name, picture, grip, forward, size, leave_out=()):
    """A flat picture, one cube thick, held at the pixel `grip` and pointing along `forward`."""
    root = math.hypot(*forward)
    fx, fy = forward[0] / root, forward[1] / root
    ux, uy = -fy, fx                                                  # the picture's "up" when it points forward
    if name == "bow":
        ux, uy = fy, -fx

    def place(x, y, z):
        x, y = x - grip[0], y - grip[1]
        return (z - .5) * size, (x * ux + y * uy) * size, (x * fx + y * fy) * size
    cells = {(x, y, 0): colour for (x, y), colour in picture.items() if colour not in leave_out}
    return voxels(name, cells, place), place


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT.mkdir(parents=True, exist_ok=True)
    sword, _ = item("diamond_sword", pixels("Diamond_Sword.webp"), (3.0, 3.0), (1, 1), .046)
    save("diamond_sword", sword)
    picture = pixels("Bow.png")
    bow, place = item("bow", picture, (5.4, 10.6), (-1, 1), .052, (STRING,))
    save("bow", bow)
    ends = sorted(place(x + .5, y + .5, .5) for (x, y), colour in picture.items() if colour == STRING)
    ends.sort(key=lambda p: p[1])
    print("STRING from", ends[0], "to", ends[-1], "pixels", len(ends))
    # The arrow: a shaft in two browns, a flint head and four feathers around the end.
    wood, dark, flint, stone, feather, grey = (0x89, 0x67, 0x27), (0x68, 0x4E, 0x1E), (0x96, 0x96, 0x96), (0x6B, 0x6B, 0x6B), (0xFF, 0xFF, 0xFF), (0xC6, 0xC6, 0xC6)
    cells = {(x, 0, 0): (wood if x % 2 else dark) for x in range(2, 14)}
    cells.update({(x, 0, 0): flint for x in (14, 15, 16)})
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        cells[14, a, b] = stone
        cells.update({(x, a, b): (feather if x % 2 else grey) for x in (1, 2, 3)})
        cells[0, a, b] = feather
    arrow = voxels("arrow", cells, lambda x, y, z: ((x - 9) * .045, (y - .5) * .045, (z - .5) * .045))
    save("arrow", arrow)


main()
