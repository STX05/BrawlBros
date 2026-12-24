"""Step 1 of colouring a model, run inside Blender:
blender -b --factory-startup -P unwrap.py -- model.glb art.png old.glb work_folder [close_head]
Lays out a texture for the uncoloured model, and unpacks all pictures into
arrays, because the painting itself happens outside Blender (paint.py).
"""
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

model, art, old, work, *extra = sys.argv[sys.argv.index("--") + 1:]
HEAD = 0.862                     # above this share of the height the texture gets twice the detail
HANDS = 1.25


def pixels(image):
    width, height = image.size
    data = np.empty(width * height * 4, np.float32)
    image.pixels.foreach_get(data)
    return (np.clip(data.reshape(height, width, 4)[::-1], 0, 1) * 255 + .5).astype(np.uint8)       # top row first


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    return max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))


def corners(ob):
    """Everything per triangle corner, in glTF axes (y up, z to the front)."""
    mesh = ob.data
    mesh.calc_loop_triangles()
    loops = np.array([t.loops[:] for t in mesh.loop_triangles])
    vertex = np.array([l.vertex_index for l in mesh.loops])[loops]
    at = np.array([(ob.matrix_world @ v.co)[:] for v in mesh.vertices])
    normal = np.array([n.vector[:] for n in mesh.corner_normals])[loops]
    uv = np.array([d.uv[:] for d in mesh.uv_layers.active.data])[loops]
    turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)
    return dict(vertex=vertex, at=turn(at), normal=turn(normal), uv=uv)


ob = load(old)
np.savez(work + "/old.npz", **corners(ob))
nodes = ob.data.materials[0].node_tree.nodes
images = [i for i in bpy.data.images if i.size[0] > 0]
shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")


def drop_specks(ob):
    """Removes pieces without any size, which may float above a head and make the
    model seem taller than it is, and scales the rest to a height of 1."""
    mesh = ob.data
    group = list(range(len(mesh.vertices)))

    def root(v):
        while group[v] != v:
            group[v] = group[group[v]]
            v = group[v]
        return v
    for edge in mesh.edges:
        a, b = map(root, edge.vertices)
        group[a] = b
    pieces = {}
    for v in range(len(group)):
        pieces.setdefault(root(v), []).append(v)
    at = np.array([v.co[:] for v in mesh.vertices])
    specks = [v for piece in pieces.values() if np.ptp(at[piece], axis=0).max() < 1e-3 for v in piece]
    keep = np.setdiff1d(np.arange(len(at)), specks)
    low, tall = at[keep, 2].min(), np.ptp(at[keep, 2])
    for v in mesh.vertices:
        v.co = (v.co - Vector((0, 0, low))) / tall
    if specks:
        print("REMOVED", len(specks), "stray points; the rest was", round(float(tall), 3), "high")
        loose = bmesh.new()
        loose.from_mesh(mesh)
        loose.verts.ensure_lookup_table()
        bmesh.ops.delete(loose, geom=[loose.verts[v] for v in specks], context="VERTS")
        loose.to_mesh(mesh)
        loose.free()


def close_head(ob, bulge=.02):
    """For a model that came without the back of its head: a skull closes the
    hole, in rows from side to side that arch backwards."""
    mesh = ob.data
    used = {}
    for poly in mesh.polygons:
        for key in poly.edge_keys:
            used[key] = used.get(key, 0) + 1
    beside = {}
    for (a, b), count in used.items():
        if count == 1 and mesh.vertices[a].co.z > .83 and mesh.vertices[b].co.z > .83:
            beside.setdefault(a, []).append(b)
            beside.setdefault(b, []).append(a)
    loop, seen = [], set()
    for start in beside:
        chain = [start] if start not in seen else []
        seen.add(start)
        while chain and (after := [v for v in beside[chain[-1]] if v not in seen]):
            chain.append(after[0])
            seen.add(after[0])
        if len(chain) > 12 and chain[0] in beside[chain[-1]]:
            tall = np.ptp([mesh.vertices[v].co.z for v in chain])            # taller than an open eye
            if tall > .05:
                loop = chain
    if not loop:
        print("CLOSED nothing:", len(beside), "points on open edges")
        return
    rim = np.array([mesh.vertices[v].co[:] for v in loop])           # Blender axes: z up, the back is +y
    first, last = rim[:, 2].argmax(), rim[:, 2].argmin()
    turned = np.roll(np.arange(len(loop)), -first)
    cut = int(np.where(turned == min(np.where(np.abs(rim[:, 2] - rim[last, 2]) < .004)[0], key=lambda i: abs(rim[i, 0])))[0][0])
    sides = [rim[turned[:cut + 1]], rim[np.append(turned[cut:], turned[0])][::-1]]
    if sides[0][:, 0].mean() > 0:
        sides.reverse()
    rows, columns = 18, 17

    def along(line):
        far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        return np.stack([np.interp(np.linspace(0, far[-1], rows), far, line[:, k]) for k in range(3)], -1)
    left, right = map(along, sides)
    u = np.linspace(-1, 1, columns)
    points = left[:, None] * (1 - u[:, None]) / 2 + right[:, None] * (1 + u[:, None]) / 2
    arch = np.sqrt(1 - u ** 2)
    chord = np.interp(left[:, 2], [rim[last, 2], rim[first, 2]], [rim[last, 1], rim[first, 1]])
    back = chord + bulge * np.sin(np.pi * np.linspace(0, 1, rows)) ** .7
    points[..., 1] += np.maximum(back - points[..., 1].max(1), 0)[:, None] * arch
    start, corners_before = len(mesh.vertices), len(mesh.polygons)
    faces = [(i * columns + j, i * columns + j + 1, (i + 1) * columns + j + 1, (i + 1) * columns + j)
             for i in range(rows - 1) for j in range(columns - 1)]
    patch = bpy.data.meshes.new("skull")
    patch.from_pydata(points.reshape(-1, 3).tolist(), [], faces)
    patch.update()
    if patch.polygons[len(faces) // 2].normal.y < 0:
        patch.flip_normals()
    patch.shade_smooth()
    skull = bpy.data.objects.new("skull", patch)
    skull.matrix_world = ob.matrix_world
    bpy.context.collection.objects.link(skull)
    names = {g.index: g.name for g in ob.vertex_groups}
    for v, at in enumerate(points.reshape(-1, 3)):
        nearest = mesh.vertices[loop[np.linalg.norm(rim - at, axis=1).argmin()]]
        for g in nearest.groups:
            group = skull.vertex_groups.get(names[g.group]) or skull.vertex_groups.new(name=names[g.group])
            group.add([v], g.weight, "REPLACE")
    bpy.ops.object.select_all(action="DESELECT")
    skull.select_set(True)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    print("CLOSED the back of the head,", len(loop), "points around the hole")


def feeding(socket):
    """The picture that a shader input is painted with, through any nodes between."""
    queue = [socket]
    while queue:
        for link in queue.pop().links:
            if link.from_node.type == "TEX_IMAGE":
                return link.from_node.image
            queue += list(link.from_node.inputs)


for key, name in (("color", "Base Color"), ("rough", "Roughness")):
    image = feeding(shader.inputs[name])
    image.colorspace_settings.name = "Non-Color"
    np.save(f"{work}/old_{key}.npy", pixels(image)[..., :3])

ob = load(model)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.remove_doubles(threshold=1e-6)
bpy.ops.object.mode_set(mode="OBJECT")
drop_specks(ob)
if "close_head" in extra:
    close_head(ob)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=np.radians(62), island_margin=0)
bpy.ops.uv.average_islands_scale()
bpy.ops.object.mode_set(mode="OBJECT")
mesh, layer = ob.data, ob.data.uv_layers.active
top = max((ob.matrix_world @ v.co).z for v in mesh.vertices)
for poly in mesh.polygons:
    middle = ob.matrix_world @ poly.center
    if middle.z > HEAD * top:
        for loop in poly.loop_indices:
            layer.data[loop].uv *= 2.0
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(margin_method="FRACTION", margin=0.0008, rotate=True, shape_method="CONCAVE")
bpy.ops.object.mode_set(mode="OBJECT")
data = corners(ob)
groups = {g.index: g.name for g in ob.vertex_groups}
weights = np.zeros((len(mesh.vertices), len(groups)), np.float32)
for v in mesh.vertices:
    for g in v.groups:
        weights[v.index, g.group] = g.weight
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
joints = {b.name: (arm.matrix_world @ b.head_local)[:] for b in arm.data.bones}
np.savez(work + "/new.npz", weights=weights, bones=np.array([groups[i] for i in range(len(groups))]),
         joint_names=np.array(list(joints)), joints=np.array([(x, z, -y) for x, y, z in joints.values()]), **data)
picture = bpy.data.images.load(art)
picture.colorspace_settings.name = "Non-Color"
np.save(work + "/art.npy", pixels(picture))
print("UNWRAPPED", model, len(mesh.vertices), "points", len(data["uv"]), "triangles, uv area",
      np.abs(np.cross(data["uv"][:, 1] - data["uv"][:, 0], data["uv"][:, 2] - data["uv"][:, 0])).sum() / 2)
