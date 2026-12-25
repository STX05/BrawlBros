"""Models the penguin of Belal's Kernel Panic, looking along +X:
blender --background --factory-startup --python tools/terminal/penguin.py
Writes assets/3d/terminal/penguin.glb. Its colours are vertex colours. The parts
that Penguin3D moves are separate and turn around their joints."""
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

OUT = Path(__file__).resolve().parents[2] / "assets/3d/terminal/penguin.glb"
BLACK, WHITE = (.018, .02, .026), (.93, .93, .9)
ORANGE, PUPIL = (.98, .52, .05), (.005, .005, .008)
SHEEN = (.05, .055, .07)

bpy.ops.wm.read_factory_settings(use_empty=True)


def ball(at, size, colour, turn=(0, 0, 0), segments=24, rings=16, shape=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1)
    ob = bpy.context.object
    me = ob.data
    if shape:
        for v in me.vertices:
            v.co = Vector(shape(v.co))
    me.transform(Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn[2]), 4, "Z") @ Matrix.Rotation(math.radians(turn[1]), 4, "Y")
                 @ Matrix.Rotation(math.radians(turn[0]), 4, "X") @ Matrix.Diagonal((*size, 1)))
    layer = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(me.vertices):
        c = colour(v.co) if callable(colour) else colour
        layer.data[i].color = (*c, 1)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def join(name, parts, joint=(0, 0, 0)):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in parts:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    ob = bpy.context.object
    ob.name = ob.data.name = name
    ob.data.transform(Matrix.Translation(-Vector(joint)))
    ob.location = joint
    return ob


def pear(v):                      # wide at the bottom
    wide = 1.0 - .2 * v.z - .1 * v.z * v.z
    return v.x * wide, v.y * wide, v.z


def beak(v):                      # flat and pointed toward the front
    tip = 1.0 - .55 * max(v.x, 0) ** 1.5
    return v.x, v.y * tip, v.z * tip


body = [
    ball((0, 0, .40), (.25, .285, .36), BLACK, shape=pear, segments=48, rings=28),
    ball((.082, 0, .37), (.196, .205, .285), WHITE, shape=pear, segments=48, rings=28),
    ball((.015, 0, .79), (.175, .172, .19), BLACK, segments=28, rings=18),
    ball((-.265, 0, .16), (.12, .09, .04), BLACK, (0, 28, 0)),                              # tail
    ball((.195, 0, .755), (.115, .092, .034), ORANGE, (0, 6, 0), shape=beak),
    ball((.172, 0, .728), (.088, .078, .024), (.86, .40, .03), (0, 14, 0), shape=beak),
]
for side in (-1, 1):
    body += [
        ball((.135, .062 * side, .845), (.047, .052, .068), WHITE, (0, -12, 22 * side), 18, 12),
        ball((.176, .057 * side, .842), (.016, .022, .030), PUPIL, (0, -12, 18 * side), 14, 10),
        ball((.190, .050 * side, .853), (.006, .007, .009), WHITE, (0, 0, 0), 8, 6),
        ball((.10, .095 * side, .765), (.085, .07, .075), WHITE, (0, 0, 20 * side), 18, 12),     # cheeks
    ]
join("Body", body)
for side, name in ((1, "FlipperL"), (-1, "FlipperR")):
    join(name, [ball((0, .285 * side, .43), (.085, .032, .215), BLACK, (14 * side, 8, 0))], (0, .235 * side, .60))
    foot = [ball((.10, .125 * side, .03), (.135, .085, .034), ORANGE, (0, 0, 12 * side), 18, 10)]
    for toe in (-1, 0, 1):
        foot.append(ball((.205, (.125 + .055 * toe) * side + .02 * side, .028), (.055, .032, .03), ORANGE, (0, 0, 12 * side + 14 * toe), 12, 8))
    join("Foot" + name[-1], foot, (0, .12 * side, .06))

OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True, export_vertex_color="ACTIVE",
                          export_all_vertex_colors=False, export_materials="NONE", export_animations=False)
print("triangles", sum(len(p.vertices) - 2 for ob in bpy.data.objects for p in ob.data.polygons))
