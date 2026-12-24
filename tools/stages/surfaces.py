"""Pictures that no prop has to itself: tiling floors, cherry blossom and the crowd.

  blender --background --factory-startup --python tools/stages/surfaces.py -- [paving concrete blossom crowd]
"""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
import kit  # noqa: E402
from kit import Paint, Part  # noqa: E402
from people import person  # noqa: E402

COURTYARD = kit.ROOT / "assets/3d/courtyard"
CAGE = kit.ROOT / "assets/3d/cage"


def photograph(size, wide, tall, data, samples=48):
    """The scene from straight above (or whatever the camera is turned to) as an array, bottom row first."""
    scene = bpy.context.scene
    if scene.camera is None:
        camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
        camera.data.type = "ORTHO"
        camera.location = (0, 0, 5)
        scene.collection.objects.link(camera)
        scene.camera = camera
    scene.camera.data.ortho_scale = max(wide, tall)
    render = scene.render
    render.resolution_x, render.resolution_y = size
    render.resolution_percentage = 100
    render.filter_size = 1.2
    render.film_transparent = True
    render.dither_intensity = 0
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = "Raw" if data else "Standard"
    render.image_settings.file_format = "PNG"
    render.image_settings.color_mode = "RGBA"
    path = Path(bpy.app.tempdir) / "photo.png"
    render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(str(path), check_existing=False)
    image.colorspace_settings.name = "Non-Color"      # the bytes as they are
    image.alpha_mode = "CHANNEL_PACKED"
    array = kit.pixels(image)
    bpy.data.images.remove(image)
    return array


def write(array, path):
    kit.save(array, path, True)


def show(what):
    for paint in kit.PAINTS.values():
        paint.show(what)


def tile_sheets(name, folder, metres, size=2048):
    for what, data in (("color", False), ("orm", True), ("normal", True)):
        show(what)
        array = photograph((size, size), metres, metres, data)
        array[..., 3] = 1
        write(array, folder / f"{name}_{ {'color': 'albedo'}.get(what, what) }.png")


def normal_as_light(paint, normal):
    """The normal as a colour, for floors photographed from above."""
    half = paint.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    paint.put(half.inputs[0], normal)
    half.inputs[1].default_value = half.inputs[2].default_value = (0.5, 0.5, 0.5)
    light = paint.add("ShaderNodeEmission")
    paint.put(light.inputs["Color"], half.outputs[0])
    paint.passes["normal"] = light.outputs[0]


def bumpy(paint, height):
    bump = paint.add("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 1.0
    bump.inputs["Distance"].default_value = 1.0
    paint.put(bump.inputs["Height"], height)
    return bump.outputs[0]


# --- Floors ------------------------------------------------------------------

def paving():
    """Flagstones of different lengths, worn round, with moss in the gaps. Repeats after 6 m."""
    kit.start()
    size = 6.0
    dice = random.Random(4)
    stone = Paint("stone", size)
    own = stone.add("ShaderNodeVertexColor", layer_name="own").outputs[0]
    tone, warm, _ = stone.split(own)
    cloud = stone.noise(1.6, 5)
    grain = stone.noise(26, 5, rough=0.7)
    pits = stone.ramp(stone.noise(38, 3), 0.60, 0.72)
    crack = stone.times(stone.cracks(0.75, 0.0035), stone.ramp(stone.noise(1.1, 3), 0.54, 0.62))
    shut = stone.occlusion(0.12)
    base = stone.mix(warm, (0.20, 0.195, 0.215), (0.27, 0.235, 0.215))
    light = stone.plus(0.28, stone.times(tone, 0.40), stone.times(cloud, 0.75), stone.times(grain, 0.60), stone.times(pits, -0.22))
    color = stone.shade(base, light)
    moss = stone.times(stone.ramp(shut, 0.95, 0.65), stone.ramp(cloud, 0.42, 0.62))
    color = stone.mix(stone.times(moss, 0.75), color, stone.mix(grain, (0.055, 0.07, 0.03), (0.12, 0.13, 0.05)))
    color = stone.mix(stone.times(crack, 0.8), color, (0.05, 0.045, 0.05))
    stone.finish(color, stone.plus(0.62, stone.times(grain, 0.3), stone.times(moss, 0.2)), bevel=0, occlusion=0.12)
    normal_as_light(stone, bumpy(stone, stone.plus(stone.times(cloud, 0.010), stone.times(grain, 0.008), stone.times(pits, -0.003), stone.times(crack, -0.012))))
    earth = Paint("earth", size)
    dirt = earth.noise(20, 5)
    patch = earth.noise(1.4, 4)
    earth.finish(earth.mix(earth.ramp(patch, 0.42, 0.6), earth.shade((0.075, 0.062, 0.058), earth.plus(0.5, dirt)), earth.shade((0.07, 0.085, 0.03), earth.plus(0.5, dirt))), 0.95, bevel=0, occlusion=0.12)
    normal_as_light(earth, bumpy(earth, earth.times(dirt, 0.02)))
    verts, faces, colors = [], [], []
    for row in range(6):
        cuts = [0.0]
        while cuts[-1] < size - 2.0:
            cuts.append(cuts[-1] + dice.uniform(0.95, 1.85))
        cuts = [c * size / (cuts[-1] + dice.uniform(1.0, 1.6)) for c in cuts] + [size]
        shift = dice.uniform(0, size)
        for a, b in zip(cuts, cuts[1:]):
            look = (dice.random(), dice.random() ** 2, 0, 1)
            high, lean = dice.uniform(-0.010, 0.010), (dice.uniform(-0.010, 0.010), dice.uniform(-0.010, 0.010))
            chips = [dice.uniform(0.03, 0.05) if dice.random() < 0.75 else dice.uniform(0.09, 0.2) for _ in range(4)]
            waves = [dice.uniform(0, math.tau) for _ in range(6)]
            w, h = b - a - 0.035, 0.965
            nx, ny = int(w / 0.024), int(h / 0.024)
            for ox in (-size, 0, size):
                for oy in (-size, 0, size):
                    x0, y0 = a + shift + 0.0175 - size / 2 + ox, row + 0.0175 - size / 2 + oy
                    if x0 > size / 2 + 0.1 or x0 + w < -size / 2 - 0.1 or y0 > size / 2 + 0.1 or y0 + h < -size / 2 - 0.1:
                        continue
                    start = len(verts)
                    for j in range(ny + 1):
                        for i in range(nx + 1):
                            u, v = i / nx * w, j / ny * h
                            wob = 0.008 * (math.sin(u * 7 + waves[0]) + math.sin(v * 9 + waves[1]) + math.sin(u * 19 + v * 17 + waves[2]))
                            edge = min(u, w - u, v, h - v) + wob * 0.6
                            for k, (cu, cv) in enumerate(((0, 0), (w, 0), (w, h), (0, h))):
                                edge = min(edge, (abs(u - cu) + abs(v - cv) - chips[k]) * 0.707 + wob)
                            drop = max(0.0, 1 - max(edge, 0) / 0.05) ** 2 * 0.021 + max(0.0, -edge) * 0.85
                            verts.append((x0 + u, y0 + v, high + lean[0] * (u / w - 0.5) + lean[1] * (v - 0.5) - drop))
                            colors.append(look)
                    for j in range(ny):
                        for i in range(nx):
                            p = start + j * (nx + 1) + i
                            faces.append((p, p + 1, p + nx + 2, p + nx + 1))
    mesh = bpy.data.meshes.new("stones")
    mesh.from_pydata(verts, [], faces)
    mesh.color_attributes.new("own", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(colors, np.float32).ravel())
    mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
    mesh.materials.append(stone.material)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("stones", mesh))
    ground = bpy.data.meshes.new("earth")
    ground.from_pydata([(-5, -5, -0.021), (5, -5, -0.021), (5, 5, -0.021), (-5, 5, -0.021)], [], [(0, 1, 2, 3)])
    ground.materials.append(earth.material)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("earth", ground))
    tile_sheets("paving", COURTYARD, size)


def concrete():
    """Stained, scuffed and cracked concrete; the wet patches are smooth. Repeats after 5 m."""
    kit.start()
    size = 5.0
    p = Paint("concrete", size)
    cloud = p.noise(0.7, 6, rough=0.6)
    stain = p.noise(1.9, 6, rough=0.65)
    grain = p.noise(34, 4, rough=0.7)
    grit = p.ramp(p.noise(55, 2), 0.64, 0.74)
    scuff = p.times(p.ramp(p.noise(2.2, 6, (9, 0.8, 1), 0.7), 0.60, 0.72), p.ramp(stain, 0.45, 0.6))
    scuff2 = p.times(p.ramp(p.noise(2.0, 6, (0.8, 9, 1), 0.7), 0.62, 0.74), p.ramp(cloud, 0.45, 0.6))
    crack = p.times(p.cracks(0.5, 0.003), p.ramp(p.noise(0.9, 4), 0.50, 0.58))
    wet = p.ramp(cloud, 0.50, 0.62)
    light = p.plus(0.02, p.times(stain, 1.35), p.times(grain, 0.65), p.times(grit, -0.25), p.times(p.plus(scuff, scuff2), 0.5))
    color = p.shade((0.235, 0.222, 0.23), light)
    color = p.mix(p.times(p.ramp(stain, 0.54, 0.68), 0.4), color, p.shade((0.15, 0.10, 0.085), light))
    color = p.mix(p.times(wet, 0.62), color, p.shade((0.085, 0.082, 0.098), light))
    color = p.mix(p.times(crack, 0.85), color, (0.02, 0.018, 0.02))
    rough = p.mix(wet, p.shade((1, 1, 1), p.plus(0.70, p.times(grain, 0.25))), p.shade((1, 1, 1), p.plus(0.22, p.times(grain, 0.16))))
    p.finish(color, p.split(rough)[0], bevel=0, occlusion=0.1, metal=wet)
    dry = p.math("SUBTRACT", 1.0, p.times(wet, 0.85))
    normal_as_light(p, bumpy(p, p.plus(p.times(stain, 0.012, dry), p.times(grain, 0.007, dry), p.times(grit, -0.003, dry), p.times(crack, -0.012))))
    # Without the shading of corners there is room for the wet mask: r occlusion, g roughness, b wet.
    mesh = bpy.data.meshes.new("floor")
    mesh.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)])
    mesh.materials.append(p.material)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("floor", mesh))
    tile_sheets("concrete", CAGE, size)


# --- Cut-outs ----------------------------------------------------------------

def bleed(array):
    """Carries the colours on into the transparent parts, so that no dark rim shows."""
    alpha = array[..., 3:4]
    levels = [(array[..., :3] * alpha, alpha)]
    while min(levels[-1][0].shape[:2]) > 1:
        c, a = levels[-1]
        h, w = c.shape[0] // 2 * 2, c.shape[1] // 2 * 2
        half = lambda m: (m[0:h:2, 0:w:2] + m[1:h:2, 0:w:2] + m[0:h:2, 1:w:2] + m[1:h:2, 1:w:2]) / 4
        levels.append((half(c), half(a)))
    fill = levels[-1][0] / np.maximum(levels[-1][1], 1e-6)
    for c, a in reversed(levels[:-1]):
        fill = np.repeat(np.repeat(fill, 2, 0), 2, 1)[:c.shape[0], :c.shape[1]]
        fill = c + fill * (1 - np.clip(a, 0, 1)) if c is levels[0][0] else np.where(a > 1e-3, c / np.maximum(a, 1e-3), fill)
    array[..., :3] = np.where(alpha > 0.02, array[..., :3], fill)
    return array


def look(name, color, height=None):
    paint = Paint(name)
    shut = paint.occlusion(0.18)
    paint.finish(paint.shade(color, paint.plus(0.42, paint.times(shut, 0.62))), bevel=0)
    return paint.material


def blossom():
    """Three twigs full of blossom and a strip of bark, in a square of four."""
    kit.start()
    dice = random.Random(11)
    pinks = [look(f"pink{i}", c) for i, c in enumerate([(0.86, 0.42, 0.56), (0.93, 0.58, 0.70), (0.78, 0.30, 0.47), (0.96, 0.72, 0.80)])]
    heart = look("heart", (0.55, 0.10, 0.22))
    twig = look("twig", (0.10, 0.06, 0.05))
    leaf = look("leaf", (0.42, 0.20, 0.13))
    cells = [(-1, 1), (1, 1), (-1, -1)]
    for index, (cx, cy) in enumerate(cells):
        part = Part(f"cluster{index}")
        middle = Vector((cx * 0.5, cy * 0.5, 0))
        for _ in range(9):
            turn, far = dice.uniform(0, math.tau), dice.uniform(0.2, 0.4)
            end = middle + Vector((math.cos(turn) * far, math.sin(turn) * far, dice.uniform(-0.12, 0.05)))
            part.tube([middle, (middle + end) / 2 + Vector((dice.uniform(-0.04, 0.04), dice.uniform(-0.04, 0.04), 0)), end], [0.012, 0.008, 0.004], twig, 5)
        for _ in range(330):
            turn, far = dice.uniform(0, math.tau), 0.44 * dice.random() ** 0.62
            lobes = 0.80 + 0.2 * math.sin(turn * (3 + index) + index * 2)
            at = middle + Vector((math.cos(turn) * far * lobes, math.sin(turn) * far * lobes, dice.uniform(-0.16, 0.16)))
            tilt = Matrix.Translation(at) @ Matrix.Rotation(dice.uniform(-0.9, 0.9), 4, "X") @ Matrix.Rotation(dice.uniform(-0.9, 0.9), 4, "Y") @ Matrix.Rotation(dice.uniform(0, math.tau), 4, "Z")
            if dice.random() < 0.07:
                part.face([tilt @ Vector(p) for p in ((0, 0, 0), (0.022, 0.035, 0.005), (0, 0.085, 0), (-0.022, 0.035, 0.005))], leaf)
                continue
            r = dice.uniform(0.030, 0.044)
            pink = pinks[min(int(dice.random() * 3 + (at.z > 0.04)), 3)]
            for k in range(5):
                spin = tilt @ Matrix.Rotation(math.tau * k / 5, 4, "Z")
                part.face([spin @ Vector(p) for p in ((0, 0, 0), (r * 0.5, r * 0.5, r * 0.22), (r * 0.36, r * 0.98, r * 0.3), (0, r * 0.88, r * 0.3), (-r * 0.36, r * 0.98, r * 0.3), (-r * 0.5, r * 0.5, r * 0.22))], pink)
            part.face([tilt @ Vector((math.cos(k * 1.257) * r * 0.2, math.sin(k * 1.257) * r * 0.2, r * 0.12)) for k in range(5)], heart)
        part.done()
    # Bark fills the last square; the trunk's UVs stay inside it.
    p = Paint("bark")
    ridges = p.noise(5.0, 5, (4.5, 0.7, 1), 0.6)
    bands = p.noise(4.0, 3, (0.8, 7, 1))
    fine = p.noise(40, 4)
    height = p.plus(p.times(ridges, 1.0), p.times(bands, 0.45))
    p.finish(p.mix(p.ramp(height, 0.5, 0.95), (0.035, 0.022, 0.022), p.shade((0.21, 0.135, 0.115), p.plus(0.6, p.times(fine, 0.8)))), bevel=0)
    square = Part("bark")
    square.face([(0.01, -1.05, -0.3), (1.05, -1.05, -0.3), (1.05, -0.01, -0.3), (0.01, -0.01, -0.3)], p.material)
    square.done()
    show("color")
    write(bleed(photograph((1024, 1024), 2, 2, False, 96)), COURTYARD / "blossom.png")


def crowd():
    """Eight people, above with their arms up and below with them down. Red is light and shade,
    green is 1 on what they wear, so that the shader can give everybody their own colours."""
    kit.start()
    dice = random.Random(5)

    def flat(name, light, worn):
        paint = Paint(name)
        shut = paint.occlusion(0.35)
        up = paint.split(paint.geometry.outputs["Normal"])
        # Lit from above and a little from the front.
        shine = paint.plus(0.50, paint.times(up[2], 0.26), paint.times(up[1], -0.16))
        paint.finish(paint.join(paint.times(shine, shut, light), worn, 0), bevel=0)
        return paint.material
    looks = [flat("skin", 1.25, 0.0), flat("cloth", 1.2, 1.0), flat("legs", 0.45, 1.0), flat("hair", 0.16, 0.0), None, None]
    looks[4], looks[5] = looks[0], looks[1]
    hairs = ["short", "long", "cap", "short", "bald", "long", "short", "cap"]
    for i, hair in enumerate(hairs):
        wide = dice.uniform(0.92, 1.12)
        up = [((s * dice.uniform(0.30, 0.42), -0.06, dice.uniform(1.5, 1.66)), (s * dice.uniform(0.18, 0.40), -0.12, dice.uniform(1.80, 1.93))) for s in (-1, 1)]
        if i % 3 == 1:
            up[0] = ((-0.27, -0.05, 1.1), (-0.13, -0.2, 1.22))
        down = [((s * dice.uniform(0.25, 0.32), 0.0, 1.12), (s * dice.uniform(0.12, 0.30), -0.12, dice.uniform(0.86, 1.15))) for s in (-1, 1)]
        for row, arms in enumerate((up, down)):
            someone = person(f"fan{i}{row}", looks, 14, wide, hair, arms).done(70).object
            someone.location = ((i - 3.5) * 1.05, 0, (0.03 if row == 0 else -2.07))
    show("color")
    scene = bpy.context.scene
    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.data.type = "ORTHO"
    camera.location = (0, -8, 0)
    camera.rotation_euler = (math.pi / 2, 0, 0)
    scene.collection.objects.link(camera)
    scene.camera = camera
    write(bleed(photograph((1024, 512), 8.4, 4.2, True, 64)), CAGE / "crowd.png")


wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for job in (paving, concrete, blossom, crowd):
    if not wanted or job.__name__ in wanted:
        job()
        print("DONE", job.__name__)
