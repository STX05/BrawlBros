"""Colours the models that came without a texture:
python tools/rig3d/paint/paint.py [names]        writes painted/<name>.glb, which rig.py reads
The front comes from the character's drawing in assets/people, which the models
were made from. At the sides and back each part gets the colour that its
material has in the drawing (materials.py). Needs numpy, scipy and Blender.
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
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import faces
import materials
import rig
import view

ROOT = HERE.parents[2]
OUT = HERE / "painted"
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
SIZE = 2048
SHINY = ("steel", "middle")
# model, drawing, and the box around a backpack that the drawing does not show
MODELS = {
    "mo": ("Mo/Mo2.glb", "Mo", None),
    "belal": ("Belal/Belal2.glb", "Belal", None),
    "sami": ("Sami/Sami2.glb", "Sami", None),
    "rabaa": ("Rabaa/Rabaa2.glb", "Rabaa", ((-.066, .655, -.2), (.066, .812, -.062))),
    "abumeshal": ("AbuMeshal/AbuMeshal2.glb", "Meshal", ((-.055, .665, -.2), (.055, .85, -.078))),
}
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


def along_arm(points, joints):
    """0 at the shoulder, 1 elbow, 2 wrist, 3 knuckles, 4 finger tips."""
    line = np.array([joints[k] for k in ("shoulder", "elbow", "wrist", "knuckle", "tip")]) + [0, .5]
    at = np.stack([np.abs(points[:, 0]), points[:, 1]], -1)
    best, along = np.full(len(at), np.inf), np.zeros(len(at))
    for i, (a, b) in enumerate(zip(line[:-1], line[1:])):
        t = ((at - a) @ (b - a)) / ((b - a) @ (b - a))
        t = np.clip(t, 0 if i else -2, 1 if i < 3 else 2)
        away = np.linalg.norm(at - a - t[:, None] * (b - a), axis=1)
        along = np.where(away < best, i + t, along)
        best = np.minimum(best, away)
    return along


def tone(color):
    """What tells materials apart: their hue more than how light they are."""
    r, g, b = np.moveaxis(np.asarray(color, float), -1, 0)
    light = (r + g + b) / 3 + 12
    return np.stack([np.log(light) * 1.1, (r - g) / light * 4, (g - b) / light * 4], -1)


def paint(name, work):
    rng = np.random.default_rng(3)
    new, art = np.load(work / "new.npz"), np.load(work / "art.npy")
    kinds = materials.MATERIALS[name]
    keys, table = list(kinds), list(kinds.values())
    pack = MODELS[name][2]
    tris = new["at"][new["vertex"]]
    height, width = art.shape[:2]
    cam, _ = view.fit_camera(tris, art[..., 3] > 128)
    _, _, near = view.z_buffer(cam, tris, (width, height))
    jump = ndimage.maximum_filter(np.where(np.isfinite(near), near, 9), 3) - ndimage.minimum_filter(near, 3) > .012
    contour = ndimage.distance_transform_edt(~jump)                       # pixels to the next edge of something in front
    near = ndimage.minimum_filter(near, 5)
    shift = face_shift(name, art)
    inside = ndimage.distance_transform_edt(art[..., 3] > 200)
    ys, xs = np.where(art[..., 3] > 128)
    corner = np.array([xs.min() - 10, ys.min() - 10])
    arm = new["weights"][:, [i for i, n in enumerate(new["bones"]) if "arm" in str(n) or "Hand" in str(n)]].sum(1)
    head = new["weights"][:, [i for i, n in enumerate(new["bones"]) if "Head" in str(n)]].sum(1)

    def from_drawing(at, normal, is_head):
        """The drawn colour of points, and how well the artist saw them."""
        uv, depth = view.project(cam, at)
        i = np.clip(uv.astype(int), 0, [width - 1, height - 1])
        seen = depth < near[i[:, 1], i[:, 0]] + .012
        eye = np.array([0, cam[2], cam[1]]) - at
        slope = (normal * eye).sum(1) / np.linalg.norm(eye, axis=1)
        look = uv + shift(uv)
        rim = sample(inside[..., None], look)[:, 0]
        ink = np.where(is_head > .3, smooth(9, 21, sample(contour[..., None], uv)[:, 0]), 1)      # nor the lines around a jaw
        return sample(art[..., :3], look), smooth(.16, .46, slope) * seen * smooth(7, 13, rim) * ink, look

    # Loose points all over the model; each one gets a material.
    t, w, at, normal = scatter(new, 300_000, rng)
    mix = lambda values: (values[new["vertex"][t]] * w[..., 0]).sum(1)
    p_arm, p_along, p_head = mix(arm) > .5, along_arm(at, rig.JOINTS[name]), mix(head)
    drawn, share, look = from_drawing(at, normal, p_head)
    allowed = np.stack([materials.fits(m, at, p_arm, p_along) for m in table], -1)
    spots = [(k, corner + s) for k, m in enumerate(table) for s in m.spots]
    swatch = np.array([np.median(art[int(y) - 4:int(y) + 5, int(x) - 4:int(x) + 5, :3].reshape(-1, 3), 0) for _, (x, y) in spots])
    swatch = np.array([color if table[k].color is None else table[k].color for (k, _), color in zip(spots, swatch)])
    far = np.full((len(at), len(table)), 99.)
    here = tone(drawn)
    for (k, _), color in zip(spots, tone(swatch)):
        far[:, k] = np.minimum(far[:, k], np.linalg.norm(here - color, axis=1))
    far[~allowed] = 99
    first = far.argmin(1)
    known = (share > .6) & (far.min(1) < .8) & (drawn.mean(1) > 24)
    vote = np.exp(-(far - far.min(1, keepdims=True)) * 5) * allowed
    vote /= np.maximum(vote.sum(1, keepdims=True), 1e-9)

    # Out of sight: the same as the artist's side at the same place, except what
    # only that side has.
    guess = np.zeros_like(vote)
    only = np.array([m.front for m in table])
    group = p_arm * (1 + (at[:, 0] > 0))
    for g in range(3):
        model_side = known & (group == g) & ~only[first]
        mine = np.where(group == g)[0]
        place = lambda i: np.stack([at[i, 0], at[i, 1] * 1.6, at[i, 2] * .3], -1)
        who = cKDTree(place(model_side)).query(place(mine), k=25, workers=-1)[1]
        guess[mine] = vote[model_side][who].mean(1)
    guess *= allowed & np.stack([p_arm | ((at[:, 1] >= m.behind[0]) & (at[:, 1] <= m.behind[1])) for m in table], -1)
    guess /= np.maximum(guess.sum(1, keepdims=True), 1e-9)
    trust = np.where(known, 1.2, .05)[:, None]
    vote = np.where(known[:, None], vote, guess)

    def ruled(points, normals, on_arm, heads):
        """The material that materials.py asks for, or -1."""
        what = np.full(len(points), -1, np.int8)
        for k, mask in materials.rules(name, points, normals, on_arm, along_arm(points, rig.JOINTS[name]), heads):
            what[mask] = keys.index(k)
        if pack:                                                           # bags that the artist did not draw
            what[((points > pack[0]) & (points < pack[1])).all(1)] = keys.index("gear")
        return what
    told = np.where(share < .5, ruled(at, normal, p_arm, p_head), -1)
    vote[told >= 0], trust[told >= 0] = np.eye(len(table))[told[told >= 0]], 4
    side = np.sign(at[:, :1]) * p_arm[:, None]
    links, who = cKDTree(np.hstack([at, normal * .012, side])).query(np.hstack([at, normal * .012, side]), k=11, workers=-1)
    pull = np.exp(-(links[:, 1:] / .004) ** 2) + 1e-4
    rows = np.repeat(np.arange(len(at)), 10)
    net = csr_matrix((pull.ravel(), (rows, who[:, 1:].ravel())), (len(at),) * 2)
    net = (net + net.T).astype(np.float32)
    total = np.asarray(net.sum(1), np.float32)
    trust = (trust * np.median(total)).astype(np.float32)
    x = vote = vote.astype(np.float32)
    for _ in range(60):
        x = (net @ x + trust * vote) / (total + trust)
    # One material per point, with smooth borders.
    for _ in range(3):
        x = np.eye(len(table), dtype=np.float32)[x.argmax(1)]
        for _ in range(4):
            x = (net @ x) / total
    label = x.argmax(1)
    x = (net @ np.eye(len(table), dtype=np.float32)[label]) / total

    # The colour of each material, changing slowly over the body.
    base = np.zeros((len(at), 3))
    for k, m in enumerate(table):
        mine = np.where(label == k)[0]
        sure = np.where((label == k) & (first == k) & known)[0]
        if len(mine) == 0:
            continue
        if len(sure) < 60:
            base[mine] = np.median(swatch[[i for i, (n, _) in enumerate(spots) if n == k]], 0)
            continue
        light = drawn[sure].mean(1)
        low, high = {"hair": (.1, .7), "beard": (.05, .6)}.get(keys[k], (.25, .9))
        plain = sure[(light > np.quantile(light, low)) & (light < np.quantile(light, high))]
        plain = plain[rng.permutation(len(plain))[:6000]]
        step = np.linspace(at[mine, 1].min(), at[mine, 1].max() + 1e-6, 40)
        gap = np.exp(-((step[:, None] - at[plain, 1][None]) / .05) ** 2) + 1e-5
        shades = gap @ drawn[plain] / gap.sum(1, keepdims=True)
        base[mine] = np.stack([np.interp(at[mine, 1], step, shades[:, c]) for c in range(3)], -1)

    # No seam: next to the drawing each material leans towards what is drawn there.
    for k in range(len(table)):
        mine, edge = np.where(label == k)[0], np.where((label == k) & (share > .8) & known)[0]
        if len(edge) > 200:
            dark = drawn[edge].mean(1) < .72 * base[edge].mean(1)
            edge = edge[~dark] if keys[k] in ("skin", "arm") else edge
            skin = keys[k] == "skin"                                           # shaded more gently
            away, who = cKDTree(at[edge]).query(at[mine], k=160 if skin else 60, workers=-1)
            lean = np.median((drawn[edge] - base[edge])[who], 1)
            base[mine] += lean * np.exp(-away[:, :1] / (.03 if skin else .012))
    base = np.clip(base, 0, 255)

    # Hollows are darker, and the artist's folds go through to the other side.
    near_by = cKDTree(at).query(at, k=40, workers=-1)[1]
    step = at[near_by] - at[:, None]
    hollow = ((step * normal[:, None]).sum(-1) / np.maximum(np.linalg.norm(step, axis=-1), 1e-5))[:, 1:].mean(1)
    light = (1 - .5 * smooth(.06, .3, hollow)) * (.93 + .07 * normal[:, 1]) * (1 + .1 * smooth(.05, .25, -hollow))
    mean = np.array([np.median(drawn[(first == k) & known].mean(1)) if ((first == k) & known).any() else 1 for k in range(len(table))])
    seen_tree = cKDTree(look[known])
    seen_label = first[known]

    def folds(points, normals, labels):
        uv, _ = view.project(cam, points)
        gap, who = seen_tree.query(uv, workers=-1)
        same = (seen_label[who] == labels) & (gap < 4)
        ratio = (sample(art[..., :3], uv).mean(1) + 8) / (mean[labels] + 8)
        amount = np.array([m.folds for m in table])[labels] * same * smooth(.25, .6, np.abs(normals[:, 2])) * smooth(8, 16, sample(inside[..., None], uv)[:, 0])
        low = .8 if name == "mo" else .38                                      # backs differ from fronts
        plain = smooth(low - .03, low + .03, points[:, 1]) * (normals[:, 2] < 0) * (np.abs(points[:, 0]) < .115)
        return 1 + (np.clip(ratio, .45, 1.35) - 1) * amount * (1 - plain) * .8

    def strands(points):
        """Hair falls from the crown."""
        across = np.arctan2(points[:, 0], -points[:, 2] - .005) + .06 * np.sin(points[:, 1] * 90)
        wave = lambda many, seed: np.interp((across / np.pi + 1) * many, np.arange(many * 2 + 1), np.random.default_rng(seed).normal(0, 1, many * 2 + 1))
        sheen = np.exp(-((points[:, 1] - .955 - .004 * wave(24, 5)) / .010) ** 2)
        return np.clip(1 + .10 * wave(40, 1) + .10 * wave(110, 2) + sheen * (.22 + .22 * wave(60, 3)), .6, 1.7)

    # Every point of the texture that lies on the model.
    flat = np.stack([new["uv"][..., 0], 1 - new["uv"][..., 1]], -1) * SIZE
    t, px, py, w = view.cover(flat, (SIZE, SIZE))
    spot = (tris[t] * w[..., None]).sum(1)
    turn = (new["normal"][t] * w[..., None]).sum(1)
    turn /= np.linalg.norm(turn, axis=1, keepdims=True)
    t_head = (head[new["vertex"][t]] * w).sum(1)
    seen, share, _ = from_drawing(spot, turn, t_head)
    t_side = np.sign(spot[:, :1]) * ((arm[new["vertex"][t]] * w).sum(1) > .5)[:, None]
    gap, who = cKDTree(np.hstack([at, normal * .012, side])).query(np.hstack([spot, turn * .012, t_side]), k=18, workers=-1)
    pull = np.exp(-(gap / .0034) ** 2) + 1e-6
    pull /= pull.sum(1, keepdims=True)
    odds = np.zeros((len(spot), len(table)), np.float32)
    for j in range(18):
        odds += x[who[:, j]] * pull[:, j, None]
    # What the rules say is looked up right here, so that hems and straps are straight.
    free = np.where(share < .6)[0]
    on_arm = (arm[new["vertex"][t[free]]] * w[free]).sum(1) > .5
    asked = np.stack([ruled(spot[free] + move, turn[free], on_arm, t_head[free])
                      for move in np.array([(0, 0, 0), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)]) * .0012], -1)
    faint = np.array([m.soft for m in table] + [True])                     # heads keep their soft borders
    clear = (asked[:, 0] >= 0) & ~faint[asked].all(1)
    exact = np.zeros((clear.sum(), len(table)), np.float32)
    for j in range(5):
        said = np.where(asked[clear, j] >= 0, asked[clear, j], asked[clear, 0])
        exact[np.arange(len(exact)), said] += (.4, .15, .15, .15, .15)[j]
    odds[free[clear]] = exact
    top = odds.argmax(1)
    order = np.sort(odds, 1)
    mine = (label[who] == top[:, None]) * pull
    mine = (mine + 1e-9 * pull) / (mine + 1e-9 * pull).sum(1, keepdims=True)
    crisp = (base[who] * mine[..., None]).sum(1)
    faded = (base[who] * pull[..., None]).sum(1)
    second = np.argsort(odds, 1)[:, -2]
    gentle = np.array([m.soft for m in table])
    gentle = gentle[top] & gentle[second]
    ink = np.where(gentle, 0, 1 - smooth(.12, .5, order[:, -1] - order[:, -2]))
    color = np.where(gentle[:, None], faded, crisp) * (light[who] * pull).sum(1)[:, None]
    if "beard" in keys:                                                      # short hairs
        beard = top == keys.index("beard")
        down, over = (spot[:, 2] + spot[:, 1] * .6) * 700, spot[:, 1] * 160
        grain = np.random.default_rng(7).normal(0, 1, (64, 64)).astype(np.float32)
        color[beard] *= (1 + .09 * ndimage.map_coordinates(grain, [down[beard], over[beard]], order=1, mode="grid-wrap"))[:, None]
    is_hair = top == keys.index("hair")
    color *= (np.where(is_hair, strands(spot), folds(spot, turn, top)) * np.where(t_side[:, 0] == 0, materials.sewn(name, spot, turn), 1) * (1 - .72 * ink))[:, None]
    color = np.clip(color + (seen - color) * share[:, None], 0, 255)
    shine = np.array([(130 if k in SHINY else 215, 50 if k in SHINY else 0) for k in keys], float)[top]

    def spread(values):
        image, known = np.zeros((SIZE, SIZE, 3), np.float32), np.zeros((SIZE, SIZE), bool)
        image[py, px], known[py, px] = values, True
        return image[tuple(ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True))]
    surface = spread(np.hstack([np.full((len(top), 1), 255), shine]))
    view.save_png(work / "color.png", spread(color) + .5)
    view.save_png(work / "rough.png", surface[::2, ::2] + .5)
    print(f"{name}: {len(spot) / SIZE ** 2:.0%} of the texture used, {(share > .5).mean():.0%} of it from the drawing", flush=True)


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
    model, person, _ = MODELS[name]
    with tempfile.TemporaryDirectory() as folder:
        work = Path(os.environ.get("PAINT_WORK", folder)) / name
        work.mkdir(parents=True, exist_ok=True)
        blender("unwrap.py", rig.MODELS / model, ROOT / "assets/people" / f"{person}.png", work, *(["close_head"] if name in OPEN_HEADS else []))
        paint(name, work)
        blender("to_jpeg.py", work / "color.png", work / "rough.png")
        write(name, work)
    return name


if __name__ == "__main__":
    wanted = sys.argv[1:] or list(MODELS)
    with ProcessPoolExecutor(2) as pool:                      # each already uses all cores
        for name in pool.map(run, wanted):
            print("painted", name)
