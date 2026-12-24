"""Shared by both stages: shapes, painted materials, baking them into one atlas, export.

Runs inside Blender. Everything is in metres with z up; a prop's front looks along -y,
which is +z in Godot. A stage is made in three steps:

  parts   small unique shapes with procedural materials (`Part`)
  atlas   `bake()` unwraps all parts into one picture set: colour with glow in alpha,
          normal, and occlusion / roughness / metal
  props   `assemble()` joins copies of parts into one mesh, `place()` puts it in the stage

Copies of a part share their piece of the atlas, so detail is paid for once.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
UP = Vector((0, 0, 1))


def start():
    PAINTS.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    cycles = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            cycles.compute_device_type = kind
        except TypeError:
            continue
        cycles.refresh_devices()
        if any(d.type == kind for d in cycles.devices):
            for d in cycles.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            break
    scene.view_settings.view_transform = "Standard"
    return scene


# --- Materials ---------------------------------------------------------------

class Paint:
    """A procedural material, written as sums of sockets. `tile` makes every pattern
    repeat after that many metres in x and y."""

    def __init__(self, name, tile=None):
        self.material = bpy.data.materials.new(name)
        self.material.use_nodes = True
        self.tree = self.material.node_tree
        self.tree.nodes.clear()
        self.tile = tile
        self.passes = {}
        self.coords = self.add("ShaderNodeTexCoord").outputs["Object"]
        self.flow = self.add("ShaderNodeUVMap", uv_map="flow").outputs[0]
        self.geometry = self.add("ShaderNodeNewGeometry")

    def add(self, kind, **settings):
        node = self.tree.nodes.new(kind)
        for key, value in settings.items():
            setattr(node, key, value)
        return node

    def put(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        elif isinstance(value, (tuple, list)) and socket.type == "RGBA" and len(value) == 3:
            socket.default_value = (*value, 1)
        else:
            socket.default_value = value

    def math(self, operation, a, b=0.0, clamp=False):
        node = self.add("ShaderNodeMath", operation=operation, use_clamp=clamp)
        self.put(node.inputs[0], a)
        self.put(node.inputs[1], b)
        return node.outputs[0]

    def plus(self, *parts):
        total = parts[0]
        for part in parts[1:]:
            total = self.math("ADD", total, part)
        return total

    def times(self, *parts):
        total = parts[0]
        for part in parts[1:]:
            total = self.math("MULTIPLY", total, part)
        return total

    def ramp(self, value, low, high, start=0.0, end=1.0):
        """Smooth step from `start` at `low` to `end` at `high`."""
        node = self.add("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for socket, v in zip(node.inputs[:5], (value, low, high, start, end)):
            self.put(socket, v)
        return node.outputs[0]

    def mix(self, share, a, b):
        node = self.add("ShaderNodeMix", data_type="RGBA")
        self.put(node.inputs[0], share)
        self.put(node.inputs[6], a)
        self.put(node.inputs[7], b)
        return node.outputs[2]

    def shade(self, color, amount):
        """Colour times a number."""
        node = self.add("ShaderNodeVectorMath", operation="SCALE")
        self.put(node.inputs[0], color)
        self.put(node.inputs[3], amount)
        return node.outputs[0]

    def split(self, vector):
        node = self.add("ShaderNodeSeparateXYZ")
        self.put(node.inputs[0], vector)
        return node.outputs

    def join(self, x, y, z=0.0):
        node = self.add("ShaderNodeCombineXYZ")
        for socket, v in zip(node.inputs, (x, y, z)):
            self.put(socket, v)
        return node.outputs[0]

    def _spot(self, scale, stretch, at):
        """Where a pattern is read: 3D, or on a 4D ring so that it repeats."""
        if self.tile is None or at is not None:
            source = self.coords if at is None else at
            node = self.add("ShaderNodeVectorMath", operation="MULTIPLY")
            self.put(node.inputs[0], source)
            node.inputs[1].default_value = [scale * s for s in stretch]
            return node.outputs[0], None
        x, y, _ = self.split(self.coords)
        ring = []
        for axis, s in ((x, stretch[0]), (y, stretch[1])):
            turn = self.times(axis, math.tau / self.tile)
            radius = scale * s * self.tile / math.tau
            ring += [self.times(self.math("COSINE", turn), radius), self.times(self.math("SINE", turn), radius)]
        return self.join(*ring[:3]), ring[3]

    def noise(self, scale, detail=4.0, stretch=(1, 1, 1), rough=0.55, at=None):
        spot, w = self._spot(scale, stretch, at)
        node = self.add("ShaderNodeTexNoise", noise_dimensions="4D" if w else "3D")
        self.put(node.inputs["Vector"], spot)
        if w:
            self.put(node.inputs["W"], w)
        node.inputs["Scale"].default_value = 1.0
        node.inputs["Detail"].default_value = detail
        node.inputs["Roughness"].default_value = rough
        return node.outputs[0]

    def cracks(self, scale, width=0.004, stretch=(1, 1, 1)):
        """1 on thin meandering lines, 0 beside them: where a cloudy pattern crosses its middle."""
        off = self.math("ABSOLUTE", self.plus(self.noise(scale, 8, stretch, 0.62), -0.5))
        return self.ramp(off, 0.0, width, 1.0, 0.0)

    def rounded(self, radius):
        node = self.add("ShaderNodeBevel", samples=8)
        node.inputs["Radius"].default_value = radius
        return node.outputs[0]

    def wear(self, radius=0.03):
        """1 on outer and inner edges, 0 on flats."""
        node = self.add("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        self.put(node.inputs[0], self.rounded(radius))
        self.put(node.inputs[1], self.geometry.outputs["Normal"])
        return self.ramp(node.outputs["Value"], 0.99, 0.80, 0.0, 1.0)

    def occlusion(self, distance=0.6):
        node = self.add("ShaderNodeAmbientOcclusion", samples=24)
        node.inputs["Distance"].default_value = distance
        return node.outputs["AO"]

    def finish(self, color, rough=0.8, metal=0.0, height=None, strength=1.0, glow=0.0, bevel=0.015, occlusion=0.8):
        """`height` is in metres."""
        shut = self.occlusion(occlusion)
        orm = self.join(shut, rough, metal)
        soft = self.rounded(bevel) if bevel else None
        if height is not None:
            bump = self.add("ShaderNodeBump")
            bump.inputs["Strength"].default_value = strength
            bump.inputs["Distance"].default_value = 1.0
            self.put(bump.inputs["Height"], height)
            if soft:
                self.put(bump.inputs["Normal"], soft)
            soft = bump.outputs[0]
        surface = self.add("ShaderNodeBsdfDiffuse")
        if soft:
            self.put(surface.inputs["Normal"], soft)
        self.end = self.add("ShaderNodeOutputMaterial")
        self.passes = {"normal": surface.outputs[0]}
        for name, value in (("color", color), ("orm", orm), ("glow", glow)):
            light = self.add("ShaderNodeEmission")
            self.put(light.inputs["Color"], self.join(value, value, value) if name == "glow" else value)
            self.passes[name] = light.outputs[0]
        self.material["painted"] = True
        PAINTS[self.material.name] = self
        return self.material

    def show(self, name):
        self.tree.links.new(self.passes[name], self.end.inputs[0])

    def target(self, image):
        node = self.tree.nodes.get("target") or self.add("ShaderNodeTexImage", name="target")
        node.image = image
        self.tree.nodes.active = node


PAINTS = {}


# --- Shapes ------------------------------------------------------------------

class Part:
    """Collects faces. `flow` UVs are metres on the face: u around or along the prop,
    v along the grain; `density` is how much of the atlas it gets."""

    def __init__(self, name, density=1.0, grounded=True):
        self.name = name
        self.density = density
        self.grounded = grounded
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("flow")
        self.slots = []
        self.object = None

    def _slot(self, material):
        if material not in self.slots:
            self.slots.append(material)
        return self.slots.index(material)

    def face(self, points, material, flow=None):
        verts = [self.bm.verts.new(p) for p in points]
        face = self.bm.faces.new(verts)
        face.material_index = self._slot(material)
        if flow is None:
            a = (Vector(points[1]) - Vector(points[0]))
            n = face.normal if face.normal.length else Vector((0, 0, 1))
            face.normal_update()
            n = face.normal
            a.normalize()
            b = n.cross(a)
            flow = [((Vector(p) - Vector(points[0])).dot(a), (Vector(p) - Vector(points[0])).dot(b)) for p in points]
        for loop, spot in zip(face.loops, flow):
            loop[self.uv].uv = spot
        return face

    def box(self, center, size, material, turn=None, skip="", taper=1.0):
        """`skip` leaves out hidden sides: x X y Y z Z. The grain runs along the longest side."""
        half = Vector(size) / 2
        long = max(range(3), key=lambda i: size[i])
        spin = turn.to_3x3() if turn else Matrix.Identity(3)
        for axis in range(3):
            for sign in (-1, 1):
                if ("xyz"[axis] if sign < 0 else "XYZ"[axis]) in skip:
                    continue
                a, b = (axis + 1) % 3, (axis + 2) % 3
                corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                if sign < 0:
                    corners.reverse()
                points, flow = [], []
                for i, j in corners:
                    p = Vector((0, 0, 0))
                    p[axis], p[a], p[b] = sign * half[axis], i * half[a], j * half[b]
                    if taper != 1.0 and p.z > 0:
                        p.x *= taper
                        p.y *= taper
                    along = b if long == b else a
                    across = a if along == b else b
                    flow.append((p[across] + axis * 0.37, p[along]))
                    points.append(Vector(center) + spin @ p)
                self.face(points, material, flow)

    def sweep(self, rings, material, closed=True, caps="", v=0.0):
        """Skin over rings of points. `caps`: s and e close the ends."""
        n = len(rings[0])
        count = n if closed else n - 1
        for r in range(len(rings) - 1):
            a, b = rings[r], rings[r + 1]
            step = sum(((Vector(b[i]) - Vector(a[i])).length for i in range(n))) / n
            u = 0.0
            for i in range(count):
                j = (i + 1) % n
                wide = max((Vector(a[j]) - Vector(a[i])).length, (Vector(b[j]) - Vector(b[i])).length)
                quad = [a[i], a[j], b[j], b[i]]
                flow = [(u, v), (u + wide, v), (u + wide, v + step), (u, v + step)]
                keep = [k for k in range(4) if (Vector(quad[k]) - Vector(quad[k - 1])).length > 1e-5]
                if len(keep) > 2:
                    self.face([quad[k] for k in keep], material, [flow[k] for k in keep])
                u += wide
            v += step
        if "s" in caps:
            self.face(list(reversed(rings[0])), material)
        if "e" in caps:
            self.face(list(rings[-1]), material)

    def lathe(self, profile, material, sides=12, center=(0, 0, 0), caps="", turn=0.0, squash=1.0):
        """`profile` is (radius, height) from the bottom up."""
        c = Vector(center)
        rings = [[c + Vector((r * math.cos(turn + math.tau * i / sides), squash * r * math.sin(turn + math.tau * i / sides), z))
                  for i in range(sides)] for r, z in profile]
        self.sweep(rings, material, caps=caps)

    def tube(self, points, radius, material, sides=6, caps="", flat=1.0, turn=0.0):
        """Round bar through points; `radius` is a number or one per point."""
        points = [Vector(p) for p in points]
        rings = []
        up = None
        for i, p in enumerate(points):
            way = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            if up is None:
                up = UP if abs(way.z) < 0.9 else Vector((0, 1, 0))
            side = way.cross(up).normalized()
            up = side.cross(way)
            r = radius[i] if isinstance(radius, (list, tuple)) else radius
            rings.append([p + (side * math.cos(turn + math.tau * k / sides) + up * flat * math.sin(turn + math.tau * k / sides)) * r for k in range(sides)])
        # Counter-clockwise seen from outside.
        self.sweep([list(reversed(ring)) for ring in rings], material, caps=caps)

    def done(self, sharp=42.0):
        """Welds, marks edges sharper than `sharp` degrees and makes the object."""
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-4)
        self.bm.normal_update()
        for face in self.bm.faces:
            face.smooth = True
        for edge in self.bm.edges:
            edge.smooth = len(edge.link_faces) == 2 and edge.calc_face_angle(0) < math.radians(sharp) \
                and edge.link_faces[0].material_index == edge.link_faces[1].material_index
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for material in self.slots:
            mesh.materials.append(material)
        self.object = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(self.object)
        return self


# --- Atlas -------------------------------------------------------------------

def _image(name, size, data):
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    image = bpy.data.images.new(name, size[0], size[1], alpha=False, float_buffer=False)
    image.colorspace_settings.name = "Non-Color" if data else "sRGB"
    return image


def pixels(image):
    data = np.empty(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(data)
    return data.reshape(image.size[1], image.size[0], 4)


def save(array, path, data):
    """Saves rows from the bottom up, as Blender keeps them."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    h, w = array.shape[:2]
    image = bpy.data.images.new("out", w, h, alpha=True)
    image.colorspace_settings.name = "Non-Color" if data else "sRGB"
    image.alpha_mode = "CHANNEL_PACKED"
    image.pixels.foreach_set(array.astype(np.float32).ravel())
    image.file_format = "PNG"
    image.filepath_raw = str(path)
    image.save()
    bpy.data.images.remove(image)


def unwrap(parts, margin=0.0025):
    for part in parts:
        mesh = part.object.data
        mesh.uv_layers.new(name="atlas")
        mesh.uv_layers["atlas"].active = True
        bpy.ops.object.select_all(action="DESELECT")
        part.object.select_set(True)
        bpy.context.view_layer.objects.active = part.object
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.001, rotate_method="AXIS_ALIGNED")
        bpy.ops.object.mode_set(mode="OBJECT")
        # The same number of pixels per metre everywhere, times the density of the part.
        layer = mesh.uv_layers["atlas"]
        spots = np.empty(len(mesh.loops) * 2, np.float32)
        layer.uv.foreach_get("vector", spots)
        spots = spots.reshape(-1, 2)
        flat = 0.0
        for polygon in mesh.polygons:
            p = spots[list(polygon.loop_indices)]
            flat += abs(np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1))) / 2
        spots *= 0.02 * part.density * math.sqrt(sum(p.area for p in mesh.polygons) / max(flat, 1e-9))
        layer.uv.foreach_set("vector", spots.ravel())
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.object.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin=margin, margin_method="FRACTION", rotate=True, rotate_method="CARDINAL", scale=True, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def bake(parts, name, folder, size=2048, samples=40):
    """Bakes all parts into <folder>/<name>_albedo.png, _normal.png and _orm.png."""
    if "draft" in sys.argv:
        size, samples = size // 2, 10
    scene = bpy.context.scene
    unwrap(parts)
    # Apart, so that they do not shade each other; on the ground if they stand on it.
    x = 0.0
    for part in parts:
        reach = max((Vector(v.co).to_2d().length for v in part.object.data.vertices), default=1.0)
        part.object.location = (x + reach, 0, 0 if part.grounded else 200)
        x += reach * 2 + 3
    ground = bpy.data.objects.new("ground", bpy.data.meshes.new("ground"))
    ground.data.from_pydata([(-50, -50, 0), (x + 50, -50, 0), (x + 50, 50, 0), (-50, 50, 0)], [], [(0, 1, 2, 3)])
    scene.collection.objects.link(ground)
    scene.render.bake.margin = 8
    scene.render.bake.use_clear = True
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    used = {m.name for part in parts for m in part.object.data.materials}
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.object.select_set(True)
    bpy.context.view_layer.objects.active = parts[0].object
    baked = {}
    for what in ("color", "orm", "glow", "normal"):
        image = _image("bake_" + what, (size, size), what != "color")
        for key in used:
            PAINTS[key].show(what)
            PAINTS[key].target(image)
        bpy.ops.object.bake(type="NORMAL" if what == "normal" else "EMIT")
        baked[what] = pixels(image)
    color = baked["color"]
    color[..., 3] = baked["glow"][..., 0]
    folder = Path(folder)
    save(color, folder / f"{name}_albedo.png", False)
    for what in ("normal", "orm"):
        baked[what][..., 3] = 1
        save(baked[what], folder / f"{name}_{what}.png", True)
    bpy.data.objects.remove(ground)
    filled = float((baked["color"][..., :3].sum(2) > 0.001).mean())
    print(f"ATLAS {name}: {filled:.0%} used")


# --- Props -------------------------------------------------------------------

def assemble(name, pieces, material, extra=None):
    """One mesh from (part, matrix[, tint]) pieces; `tint` darkens or colours a copy.
    `extra(bm, uv, color, slot)` may add faces with materials of their own."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    color = bm.loops.layers.float_color.new("Color")
    materials = [material]
    for piece in pieces:
        part, matrix = piece[0], piece[1]
        tint = piece[2] if len(piece) > 2 else (1, 1, 1)
        if isinstance(tint, (int, float)):
            tint = (tint, tint, tint)
        source = bmesh.new()
        source.from_mesh(part.object.data)
        if matrix.determinant() < 0:
            bmesh.ops.reverse_faces(source, faces=source.faces)
        atlas = source.loops.layers.uv["atlas"]
        made = {}
        for vert in source.verts:
            made[vert] = bm.verts.new(matrix @ vert.co)
        for face in source.faces:
            new = bm.faces.new([made[v] for v in face.verts])
            new.smooth = True
            for a, b in zip(face.loops, new.loops):
                b[uv].uv = a[atlas].uv
                b[color] = (*tint, 1)
        for edge in source.edges:
            new = bm.edges.get([made[v] for v in edge.verts])
            if new:
                new.smooth = edge.smooth
        source.free()
    if extra:
        def slot(m):
            if m not in materials:
                materials.append(m)
            return materials.index(m)
        extra(bm, uv, color, slot)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for m in materials:
        mesh.materials.append(m)
    mesh.color_attributes.active_color_index = 0
    mesh.color_attributes.render_color_index = 0
    print(f"PROP {name}: {sum(len(p.vertices) - 2 for p in mesh.polygons)} triangles")
    return mesh


def panel(bm, uv, color, slot, points, spots, tint=(1, 1, 1)):
    """One flat face with its own UVs, for `extra`."""
    face = bm.faces.new([bm.verts.new(p) for p in points])
    face.material_index = slot
    for loop, spot in zip(face.loops, spots):
        loop[uv].uv = spot
        loop[color] = (*tint, 1)
    return face


def group(name):
    """An empty that a set of props hangs under, and its own collection."""
    empty = bpy.data.objects.new(name, None)
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    collection.objects.link(empty)
    return empty


def place(mesh, parent, at=(0, 0, 0), turn=0.0, scale=1.0, name=None):
    """`at` and `turn` as in Godot: x, y up, z towards the viewer; degrees around y."""
    prop = bpy.data.objects.new(name or mesh.name, mesh)
    prop.location = (at[0], -at[2], at[1])
    prop.rotation_euler.z = math.radians(turn)
    prop.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    prop.parent = parent
    parent.users_collection[0].objects.link(prop)
    return prop


def stand_in(name, albedo=None, normal=None, orm=None, color=(0.5, 0.5, 0.5), cutout=False):
    """The plain material that the .blend and the .glb carry. Godot puts its own in its place, by name."""
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*color, 1)

    def picture(path, data):
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path), check_existing=True)
        node.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        node.image.alpha_mode = "CHANNEL_PACKED"
        return node
    if albedo:
        node = picture(albedo, False)
        links.new(node.outputs[0], shader.inputs["Base Color"])
        if cutout:
            links.new(node.outputs[1], shader.inputs["Alpha"])
        elif normal:
            links.new(node.outputs[0], shader.inputs["Emission Color"])
            links.new(node.outputs[1], shader.inputs["Emission Strength"])
    if normal:
        node = nodes.new("ShaderNodeNormalMap")
        links.new(picture(normal, True).outputs[0], node.inputs["Color"])
        links.new(node.outputs[0], shader.inputs["Normal"])
    if orm:
        node = nodes.new("ShaderNodeSeparateColor")
        links.new(picture(orm, True).outputs[0], node.inputs[0])
        links.new(node.outputs[1], shader.inputs["Roughness"])
    return material


def clear_parts(parts):
    """Only the props stay in the .blend; the parts and their paints are in the script."""
    for part in parts:
        bpy.data.meshes.remove(part.object.data)
    for name in list(PAINTS):
        bpy.data.materials.remove(PAINTS.pop(name).material)


def export(path):
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_image_format="NONE",
                              export_vertex_color="ACTIVE", export_animations=False, export_skins=False, export_morph=False)


def finish(name, glb):
    """Saves the .blend next to this script and exports it."""
    blend = Path(__file__).parent / f"{name}.blend"
    scene = bpy.context.scene
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 3
    sun.rotation_euler = (0.9, 0.2, 0.5)
    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.data.angle = math.radians(50)
    camera.location = (0, -10, 1.8)
    camera.rotation_euler = (math.radians(88), 0, 0)
    for extra in (sun, camera):
        scene.collection.objects.link(extra)
    scene.camera = camera
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.3, 0.42, 1)
    scene.world = world
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
    export(ROOT / glb)
