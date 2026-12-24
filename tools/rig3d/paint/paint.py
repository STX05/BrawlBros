"""Colours the models that came without a texture:
python tools/rig3d/paint/paint.py [names]        writes painted/<name>.glb, which rig.py reads
The front comes from the character's drawing in assets/people, which the models
were made from. Sides and back come from the old, coloured model, with its
colours shifted to those of the drawing. Needs numpy, scipy and Blender.
"""
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import faces
import rig
import view

ROOT = HERE.parents[2]
OUT = HERE / "painted"
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
SIZE = 2048
# new model, drawing, old model, and a backpack the old one does not have: colour, and the box it is in
MODELS = {
    "mo": ("Mo/Mo2.glb", "Mo", "Mo/Mo.glb", None),
    "belal": ("Belal/Belal2.glb", "Belal", "Belal/Belal.glb", None),
    "sami": ("Sami/Sami2.glb", "Sami", "Sami/Samil.glb", None),
    "rabaa": ("Rabaa/Rabaa2.glb", "Rabaa", "Rabaa/Rabaa.glb", ((104, 88, 62), ((-.082, .635, -.2), (.082, .82, -.062)))),
    "abumeshal": ("AbuMeshal/AbuMeshal2.glb", "Meshal", "AbuMeshal/AbuMeshal.glb", ((84, 68, 54), ((-.07, .67, -.2), (.07, .876, -.078)))),
}
# Where the back of the old model is not worth copying: boxes that get what is beside them.
PLAIN = {"sami": [((-.062, .6, -.2), (.062, .835, -.02))], "belal": [((-.075, .5, -.2), (.075, .84, -.03))]}
# Hair, and a collar, that were taken for skin.
FIXED = {"sami": [((44, 35, 30), ((-.07, .9, -.2), (.07, 1.1, -.012)))],
         "abumeshal": [((40, 31, 29), ((-.07, .905, -.2), (.07, 1.1, .022))), ((40, 31, 29), ((-.07, .962, -.2), (.07, 1.1, .075))),
                       ((112, 36, 46), ((-.08, .85, -.2), (.08, .888, -.004)))]}
# Came with a hole in the back of the head.
OPEN_HEADS = ("abumeshal",)


def blender(script, *args):
    done = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(HERE / script), "--", *map(str, args)],
                          capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stdout[-2000:] + done.stderr[-2000:])
    print("".join(line + "\n" for line in done.stdout.splitlines() if line.startswith(("CLOSED", "REMOVED", "UNWRAPPED"))), end="", flush=True)


def smooth(low, high, x):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def sample(picture, uv):
    """Smoothly read colours at picture points (x, y; pixel centres at .5)."""
    at = [uv[:, 1] - .5, uv[:, 0] - .5]
    return np.stack([ndimage.map_coordinates(picture[..., k].astype(np.float32), at, order=1, mode="nearest")
                     for k in range(picture.shape[2])], -1)


def face_shift(name, art):
    """How far to look beside a projected point, for points around the face."""
    top = np.where((art[..., 3] > 128).any(1))[0][0]
    corner = np.array([art.shape[1] / 2 - 190, top - 20])
    pairs = [(np.array(p[2:], float), np.array(p[:2], float)) for p in faces.FACES[name]] + [(np.array(p, float),) * 2 for p in faces.STILL]
    pairs += [(np.array([760 - m[0], m[1]]), np.array([760 - a[0], a[1]])) for m, a in pairs if m[0] < 375]
    model, drawn = (np.array(side) / 2 + corner for side in zip(*pairs))
    field = RBFInterpolator(model, drawn - model, kernel="thin_plate_spline", smoothing=2)
    centre, radius = corner + np.array([190, 225]), np.array([135, 215])

    def shift(uv):
        out = np.zeros_like(uv)
        r = np.linalg.norm((uv - centre) / radius, axis=1)
        near = r < 1
        out[near] = field(uv[near]) * (1 - smooth(.8, 1, r[near]))[:, None]
        return out
    return shift


def scatter(data, count, rng):
    """Random points on a mesh: triangle, weights in it, place and normal."""
    at, normal = data["at"][data["vertex"]], data["normal"]
    area = np.linalg.norm(np.cross(at[:, 1] - at[:, 0], at[:, 2] - at[:, 0]), axis=1)
    t = rng.choice(len(at), count, p=area / area.sum())
    w = rng.dirichlet((1, 1, 1), count)[..., None]
    normal = (normal[t] * w).sum(1)
    return t, w, (at[t] * w).sum(1), normal / np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)


def fit_onto(place, turn, goal, goal_turn, rng):
    """Bends the old model onto the new one, in ever smaller patches."""
    place = place.copy()
    some = rng.choice(len(place), 16000, replace=False)
    goals = cKDTree(np.hstack([goal, goal_turn * .06]))
    for patch in (.12, .09, .06, .045, .035, .03):
        at = place[some]
        gap, to = goals.query(np.hstack([at, turn[some] * .06]), workers=-1)
        good = gap < np.quantile(gap, .9)
        near, who = cKDTree(at[good]).query(at, k=48, distance_upper_bound=patch * 2, workers=-1)
        move = np.vstack([(goal[to] - at)[good], np.zeros(3)])[who]
        pull = np.where(np.isfinite(near), np.exp(-(near / patch) ** 2), 0)[..., None]
        move = (move * pull).sum(1) / np.maximum(pull.sum(1), 1e-6)
        near, who = cKDTree(at).query(place, k=6, workers=-1)
        pull = (1 / (near + 1e-3))[..., None]
        place += (move[who] * pull).sum(1) / pull.sum(1)
    return place


def part_of(names):
    """Which limb a bone belongs to, so that an arm is not taken for the ribs next to it."""
    def limb(bone):
        side = 0 if bone.startswith("L_") else 1
        if any(k in bone for k in ("arm", "Hand", "Clavicle")):
            return 1 + side if "Clavicle" not in bone else 0
        if any(k in bone for k in ("Thigh", "Calf", "Foot", "Toe")):
            return 3 + side
        return 5 if bone.startswith(("Head", "Neck")) else 0
    table = np.zeros((len(names), 6))
    table[np.arange(len(names)), [limb(str(n)) for n in names]] = 1
    return table


def material(color):
    """What tells materials apart: their hue more than how light they are."""
    r, g, b = np.moveaxis(color, -1, 0)
    return np.stack([(r + g + b) / 3 * .3, r - g, b - g], -1) / 22


def paint(name, work):
    rng = np.random.default_rng(3)
    new, old, art = np.load(work / "new.npz"), np.load(work / "old.npz"), np.load(work / "art.npy")
    pack = MODELS[name][3]
    tris = new["at"][new["vertex"]]
    height, width = art.shape[:2]
    cam, _ = view.fit_camera(tris, art[..., 3] > 128)
    _, _, near = view.z_buffer(cam, tris, (width, height))
    near = ndimage.minimum_filter(near, 5)
    shift = face_shift(name, art)
    inside = ndimage.distance_transform_edt(art[..., 3] > 200)

    def from_drawing(at, normal):
        """The drawn colour of points, and how well the artist saw them."""
        uv, depth = view.project(cam, at)
        i = np.clip(uv.astype(int), 0, [width - 1, height - 1])
        seen = depth < near[i[:, 1], i[:, 0]] + .012
        eye = np.array([0, cam[2], cam[1]]) - at
        slope = (normal * eye).sum(1) / np.linalg.norm(eye, axis=1)
        look = uv + shift(uv)
        rim = sample(inside[..., None], look)[:, 0]
        return sample(art[..., :3], look), smooth(.12, .42, slope) * seen * smooth(7, 13, rim)      # not the black outline

    # The old model, bent onto the new one.
    t, w, place, turn = scatter(old, 700_000, rng)
    place = (place - [0, old["at"][:, 1].min(), 0]) / np.ptp(old["at"][:, 1])
    texel = (old["uv"][t] * w).sum(1)
    texel = np.stack([texel[:, 0], 1 - texel[:, 1]], -1)
    pictures = np.concatenate([np.load(work / "old_color.npy"), np.load(work / "old_rough.npy")], -1)
    looks = sample(pictures, texel * [pictures.shape[1], pictures.shape[0]])
    t, w, p_at, p_normal = scatter(new, 260_000, rng)
    place = fit_onto(place, turn, p_at, p_normal, rng)
    old_tree = cKDTree(np.hstack([place, turn * .04]))

    # Sides and back are worked out on loose points first. Each takes the colour
    # that the artist gave the same material at the same height.
    p_part = (new["weights"][new["vertex"][t]] * w).sum(1) @ part_of(new["bones"])
    p_drawn, p_share = from_drawing(p_at, p_normal)
    around = lambda at, normal, k: old_tree.query(np.hstack([at, normal * .04]), k=k, workers=-1)[1]
    p_was = looks[around(p_at, p_normal, 24), :3].mean(1)
    looked = material(p_was)
    looked[:, 0] *= 1 + 4 * p_part[:, 5]                                    # hair is darker than skin, not another hue
    kind = np.hstack([looked, p_at[:, 1:2] * 11, np.abs(p_at[:, :1]) * 3, p_part * 1.5])
    sure = np.where(p_share > .97)[0]
    beside = cKDTree(p_at[sure]).query(p_at[sure], k=40, workers=-1)[1]
    light = p_drawn[sure].mean(1)
    sure = sure[light > .72 * np.median(light[beside], 1)]                 # not the ink lines
    same = cKDTree(kind[sure]).query(kind, k=60, workers=-1)[1]
    base = np.median(p_drawn[sure][same], 1)
    within = lambda box: np.minimum(p_at - box[0], np.array(box[1]) - p_at).min(1)[:, None]
    for box in PLAIN.get(name, ()):                                        # as beside it at the same height
        low, high = np.array(box[0]), np.array(box[1])
        beside = np.where((within((low - [.04, 0, 0], high + [.04, 0, 0])) > 0)[:, 0] & (within(box) < 0)[:, 0])[0]
        inner = np.where(within(box) > 0)[0]
        level = cKDTree(p_at[beside, 1:2]).query(p_at[inner, 1:2], k=200, workers=-1)[1]
        base[inner] = np.median(base[beside][level], 1)
    for paint_, box in FIXED.get(name, ()):
        base = np.where(within(box) > 0, np.array(paint_, float), base)
    if pack:                                                               # bags that are new
        bag = smooth(-.002, .002, within(pack[1]))
        base = base * (1 - bag) + np.array(pack[0]) * (.86 + .22 * p_normal[:, 1:2]) * bag
    space = cKDTree(np.hstack([p_at, p_normal * .02]))
    base = np.median(base[space.query(np.hstack([p_at, p_normal * .02]), k=90, workers=-1)[1]], 1)

    # No seam: next to the drawing they lean towards what is drawn there.
    edge = np.where(p_share > .75)[0]
    away, who = cKDTree(np.hstack([p_at[edge], p_part[edge] * .1])).query(np.hstack([p_at, p_part * .1]), k=80, workers=-1)
    lean = np.median((p_drawn[edge] - base[edge])[who], 1)
    base = np.clip(base + lean * np.exp(-away[:, :1] / .025), 0, 255)

    # Every point of the texture that lies on the model.
    flat = np.stack([new["uv"][..., 0], 1 - new["uv"][..., 1]], -1) * SIZE
    t, x, y, w = view.cover(flat, (SIZE, SIZE))
    at = (tris[t] * w[..., None]).sum(1)
    normal = (new["normal"][t] * w[..., None]).sum(1)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    drawn, share = from_drawing(at, normal)
    gap, who = space.query(np.hstack([at, normal * .02]), k=5, workers=-1)
    pull = 1 / (gap + 5e-4)[..., None]
    pull /= pull.sum(1, keepdims=True)
    color = (base[who] * pull).sum(1)
    now = looks[around(at, normal, 3)].mean(1)
    # Folds and seams of the old model, as light and dark only.
    fold = (now[:, :3].mean(1) + 12) / ((p_was[who] * pull).sum(1).mean(1) + 12)
    color *= np.clip(fold, .7, 1.18)[:, None] ** .8
    surface = now[:, 3:]
    if pack:
        surface += (np.array([0, 200, 0]) - surface) * (bag[who] * pull).sum(1)
    color = np.clip(color + (drawn - color) * share[:, None], 0, 255)

    def spread(values):
        image, known = np.zeros((SIZE, SIZE, 3), np.float32), np.zeros((SIZE, SIZE), bool)
        image[y, x], known[y, x] = values, True
        return image[tuple(ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True))]
    surface = spread(surface)
    surface = np.stack([np.full((SIZE, SIZE), 255), *(ndimage.uniform_filter(surface[..., k], 5) for k in (1, 2))], -1)
    view.save_png(work / "color.png", spread(color) + .5)
    view.save_png(work / "rough.png", surface[::2, ::2] + .5)
    print(f"{name}: {len(at) / SIZE ** 2:.0%} of the texture used, {(share > .5).mean():.0%} of it from the drawing", flush=True)


def write(name, work):
    """A plain .glb: one mesh, two pictures, and the skeleton without its turned bones."""
    new = np.load(work / "new.npz")
    corner = np.hstack([new["vertex"].reshape(-1, 1), np.round(new["uv"].reshape(-1, 2), 6), np.round(new["normal"].reshape(-1, 3), 3)])
    _, first, index = np.unique(corner, axis=0, return_index=True, return_inverse=True)
    vertex = new["vertex"].reshape(-1)[first]
    uv = new["uv"].reshape(-1, 2)[first]
    names = [str(n) for n in new["bones"]]
    joints = dict(zip(map(str, new["joint_names"]), new["joints"]))
    order = np.argsort(-new["weights"], axis=1)[:, :4]
    weights = np.take_along_axis(new["weights"], order, 1)
    weights /= np.maximum(weights.sum(1, keepdims=True), 1e-9)
    down = np.array([0, .5, 0])

    glb = rig.Glb.__new__(rig.Glb)
    glb.bin = bytearray()
    glb.json = {"asset": {"version": "2.0", "generator": "MyFightingGame paint"}, "bufferViews": [], "accessors": [], "scene": 0}
    attributes = {
        "POSITION": glb.add((new["at"][vertex] - down).astype(np.float32), "VEC3", 5126, 34962, True),
        "NORMAL": glb.add(new["normal"].reshape(-1, 3)[first].astype(np.float32), "VEC3", 5126, 34962),
        "TEXCOORD_0": glb.add(np.stack([uv[:, 0], 1 - uv[:, 1]], -1).astype(np.float32), "VEC2", 5126, 34962),
        "JOINTS_0": glb.add(order[vertex].astype(np.uint8), "VEC4", 5121, 34962),
        "WEIGHTS_0": glb.add(weights[vertex].astype(np.float32), "VEC4", 5126, 34962)}
    indices = glb.add(index.reshape(-1).astype(np.uint32), "SCALAR", 5125, 34963)
    inverse = np.tile(np.eye(4, dtype=np.float32), (len(names), 1, 1))
    nodes = [{"name": "Body", "mesh": 0, "skin": 0}]
    for i, bone in enumerate(names):
        inverse[i, 3, :3] = down - joints[bone]
        nodes.append({"name": bone, "translation": (joints[bone] - down).tolist()})
    glb.json["skins"] = [{"joints": list(range(1, len(nodes))), "inverseBindMatrices": glb.add(inverse, "MAT4", 5126)}]
    images = []
    for picture in ("color.jpg", "rough.jpg"):
        data = (work / picture).read_bytes()
        while len(glb.bin) % 4:
            glb.bin.append(0)
        glb.json["bufferViews"].append({"buffer": 0, "byteOffset": len(glb.bin), "byteLength": len(data)})
        glb.bin += data
        images.append({"bufferView": len(glb.json["bufferViews"]) - 1, "mimeType": "image/jpeg"})
    glb.json.update(
        nodes=nodes, scenes=[{"nodes": list(range(len(nodes)))}], images=images, textures=[{"source": 0}, {"source": 1}],
        materials=[{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}, "doubleSided": True}],
        meshes=[{"primitives": [{"attributes": attributes, "indices": indices, "material": 0}]}])
    glb.save(OUT / f"{name}.glb")


def run(name):
    model, person, old, _ = MODELS[name]
    with tempfile.TemporaryDirectory() as folder:
        work = Path(os.environ.get("PAINT_WORK", folder)) / name
        work.mkdir(parents=True, exist_ok=True)
        blender("unwrap.py", rig.MODELS / model, ROOT / "assets/people" / f"{person}.png", rig.MODELS / old, work, *(["close_head"] if name in OPEN_HEADS else []))
        paint(name, work)
        blender("to_jpeg.py", work / "color.png", work / "rough.png")
        write(name, work)
    return name


if __name__ == "__main__":
    wanted = sys.argv[1:] or list(MODELS)
    with ProcessPoolExecutor(2) as pool:                      # each already uses all cores
        for name in pool.map(run, wanted):
            print("painted", name)
