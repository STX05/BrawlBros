"""Slices the four fighter sheets into aligned transparent frames + SpriteFrames.

Usage (from the project root):  python tools/slice_sprites.py [preview_dir]
Needs: pillow, numpy, scipy

Per sheet: clean alpha -> drop labels -> assign blobs to rows -> find frames in
each row by bounding box -> align every frame on a shared bottom-center foot
baseline -> write PNGs and a Godot SpriteFrames (.tres).
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "processed"
ALPHA_MIN = 28      # below this a pixel is only soft halo
SPECK_AREA = 45     # blobs smaller than this many pixels are noise
PAD = 4

SHEETS = {
    "ninja": {
        "file": "Ninja_moves.png", "label_right": 205,
        "rows": ["stand_idle", "walk_run", "crouch_jump", "light_slashes", "heavy_strikes",
                 "ninjutsu_skills", "special_moves", "block_reaction", "defeat_victory"],
        # The last ninjutsu drawing is one double-width afterimage dash.
        "counts": [9, 9, 9, 9, 9, 8, 9, 9, 9],
    },
    "wrestler": {
        "file": "Wrestler_moves.png", "label_right": 278,
        "rows": ["stand_idle", "walk_run", "light_strikes", "heavy_strikes", "grabs_throws",
                 "air_acrobatics", "special_moves", "block_reaction", "defeat_victory"],
        "counts": [9] * 9, "remove_ghosts": True,
    },
    "elemental": {
        "file": "Resources_moves.png", "label_right": 236,
        "rows": ["stand_idle", "walk_run", "light_strikes", "heavy_strikes", "fire_water",
                 "earth_wind", "special_moves", "block_reaction", "defeat_victory"],
        "counts": [9] * 9,
    },
    "soldier": {
        "file": "soldier_moves.png", "label_right": 208,
        "rows": ["stand_idle", "walk_run", "light_strikes", "heavy_strikes", "guns_firearms",
                 "heavy_machines", "special_moves", "block_reaction", "defeat_victory"],
        # The victory row really holds ten drawings.
        "counts": [9, 9, 9, 9, 9, 9, 9, 9, 10],
    },
}


# Projectile/effect art: name -> (fighter, row, frame, crop box on the canvas or None)
FX = {
    "shuriken": ("ninja", "ninjutsu_skills", 0, (351, 58, 390, 98)),
    "smoke": ("ninja", "ninjutsu_skills", 3, None),
    "fireball": ("elemental", "fire_water", 1, (208, 45, 270, 122)),
    "wave": ("elemental", "fire_water", 6, None),
    "tornado": ("elemental", "earth_wind", 6, None),
    "rock_pillar": ("elemental", "block_reaction", 0, (170, 30, 256, 224)),
    "elemental_orb": ("elemental", "special_moves", 8, None),
    "rocket": ("soldier", "heavy_machines", 2, (238, 42, 296, 80)),
    "missile": ("soldier", "special_moves", 1, (253, 61, 293, 76)),
    "grenade": ("soldier", "special_moves", 7, (265, 82, 291, 100)),
    "muzzle_flash": ("soldier", "guns_firearms", 0, (264, 58, 326, 110)),
}


def write_fx():
    folder = OUT / "fx"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    for name, (fighter, row, i, box) in FX.items():
        art = Image.open(OUT / fighter / row / f"{i:02d}.png")
        art = art.crop(box) if box else art
        art.crop(art.getbbox()).save(folder / f"{name}.png", optimize=True)
    # Bullets are too small on the sheet, so draw a glowing tracer.
    y, x = np.mgrid[0:14, 0:56]
    glow = np.clip(1 - np.abs(y - 6.5) / 6.5, 0, 1) ** 1.6 * np.clip(x / 40, 0, 1) * np.clip((56 - x) / 8, 0, 1)
    core = (np.abs(y - 6.5) < 2) & (x > 24)
    tracer = np.zeros((14, 56, 4), np.uint8)
    tracer[..., 0] = 255
    tracer[..., 1] = np.where(core, 250, 190)
    tracer[..., 2] = np.where(core, 215, 60)
    tracer[..., 3] = (np.where(core, np.maximum(glow, 0.9), glow) * 255).astype(np.uint8)
    Image.fromarray(tracer).save(folder / "bullet.png")
    print(f"\nfx: {len(FX) + 1} images")


def hsv_parts(img):
    rgb = img[..., :3].astype(np.float32) / 255.0
    val = rgb.max(-1)
    sat = np.where(val > 0, (val - rgb.min(-1)) / np.maximum(val, 1e-6), 0)
    return sat, val


def remove_ghosts(img):
    """Erase the pale/grey opponent silhouettes on the wrestler sheet."""
    sat, val = hsv_parts(img)
    solid = img[..., 3] >= ALPHA_MIN
    grey = solid & (sat < 0.24) & (val > 0.36)
    core = ndimage.binary_opening(grey, iterations=2)
    labels, count = ndimage.label(core)
    areas = np.bincount(labels.ravel(), minlength=count + 1)
    big = areas > 900           # wrist tape is far smaller than a silhouette
    big[0] = False
    ghost = ndimage.binary_dilation(big[labels], iterations=5) & solid & (sat < 0.32) & (val > 0.2)
    img[ghost] = 0

    # Outline scraps left floating beside an erased silhouette.
    near = ndimage.binary_dilation(ghost, iterations=8)
    labels, count = ndimage.label(img[..., 3] >= ALPHA_MIN, structure=np.ones((3, 3)))
    index = np.arange(count + 1)
    areas = np.bincount(labels.ravel(), minlength=count + 1)
    touched = np.bincount(labels.ravel(), weights=near.ravel(), minlength=count + 1)
    scrap = (areas < 3000) & (touched > areas * 0.3) & (ndimage.mean(sat, labels, index) < 0.42)
    scrap[0] = False
    img[scrap[labels]] = 0


def drop_specks(img):
    labels, count = ndimage.label(img[..., 3] > 0, structure=np.ones((3, 3)))
    areas = np.bincount(labels.ravel(), minlength=count + 1)
    small = areas < SPECK_AREA
    small[0] = False
    img[small[labels]] = 0
    return int(small.sum())


def assign_rows(img, label_right):
    """Returns a per-pixel row index (-1 = nothing)."""
    mask = img[..., 3] > 0
    band = img.shape[0] / 9.0
    # Row cuts sit at the emptiest line near each nominal grid boundary.
    density = mask[:, label_right:].sum(1)
    cuts = [0]
    for k in range(1, 9):
        lo, hi = int(k * band - 26), int(k * band + 26)
        cuts.append(lo + int(np.argmin(ndimage.uniform_filter1d(density[lo:hi].astype(float), 5))))
    cuts.append(img.shape[0])
    row_of_y = np.searchsorted(cuts, np.arange(img.shape[0]), side="right") - 1

    labels, _ = ndimage.label(mask, structure=np.ones((3, 3)))
    rows = np.full(mask.shape, -1, np.int8)
    for i, box in enumerate(ndimage.find_objects(labels), start=1):
        ys, xs = box
        if xs.stop <= label_right:
            continue                                   # text label
        blob = labels[box] == i
        if ys.stop - ys.start > band * 1.25:           # two rows touching: cut
            per_y = row_of_y[ys][:, None]
            rows[box] = np.where(blob, per_y, rows[box])
        else:
            weight = np.bincount(row_of_y[ys], weights=blob.sum(1), minlength=9)
            rows[box][blob] = int(np.argmax(weight))
    return rows


def find_frames(mask, expected):
    """Column spans of the frames in a row, driven by occupied-column runs."""
    cols = mask.sum(0)
    labels, count = ndimage.label(cols > 0)
    spans = [[s[0].start, s[0].stop] for s in ndimage.find_objects(labels)]

    def join(i):
        spans[i:i + 2] = [[spans[i][0], spans[i + 1][1]]]

    def cost(i):
        a, b = spans[i], spans[i + 1]
        return (b[0] - a[1]) + 0.35 * min(a[1] - a[0], b[1] - b[0])

    # Slivers (shell casings, sparks) are never frames of their own.
    while len(spans) > 1:
        i = min(range(len(spans)), key=lambda k: spans[k][1] - spans[k][0])
        if spans[i][1] - spans[i][0] >= 45:
            break
        left = spans[i][0] - spans[i - 1][1] if i > 0 else 9999
        right = spans[i + 1][0] - spans[i][1] if i + 1 < len(spans) else 9999
        join(i - 1 if left < right else i)
    while len(spans) > expected:      # detached effect: join nearest neighbour
        join(min(range(len(spans) - 1), key=cost))
    while len(spans) < expected:      # touching frames: cut at thinnest column
        i = max(range(len(spans)), key=lambda k: spans[k][1] - spans[k][0])
        a, b = spans[i]
        lo, hi = int(a + (b - a) * 0.3), int(a + (b - a) * 0.7)
        cut = lo + int(np.argmin(ndimage.uniform_filter1d(cols[lo:hi].astype(float), 3)))
        spans[i:i + 1] = [[a, cut], [cut, b]]
    return spans


def drop_edge_slivers(part):
    """Removes the neighbour's effect tip left over on the cut edge."""
    labels, count = ndimage.label(part[..., 3] > 0, structure=np.ones((3, 3)))
    areas = np.bincount(labels.ravel(), minlength=count + 1)
    for i in np.unique(labels[:, 0]):
        if i and areas[i] < 900:
            part[labels == i] = 0


def anchor_of(frame, whole_height=False):
    """(x, y) of the foot anchor. Body outlines are near-black, effects are not."""
    _, val = hsv_parts(frame)
    solid = frame[..., 3] > 120
    dark = solid & (val < 0.24)
    dark = ndimage.binary_opening(dark, structure=np.ones((2, 2)))
    if dark.sum() < 700:
        return frame.shape[1] // 2, frame.shape[0]
    ys, xs = np.nonzero(dark)
    if whole_height:        # sheet has no ground effects below the feet
        return int(np.median(xs)), frame.shape[0]
    foot = np.nonzero(dark.sum(1) >= 3)[0].max() + 2
    if frame.shape[0] - foot <= 9:      # bare feet have no dark sole
        foot = frame.shape[0]
    return int(np.median(xs)), int(min(foot, frame.shape[0]))


def steady_idle(cut):
    """Locks the planted feet of the idle loop so it does not jitter sideways."""
    idle = [i for i, c in enumerate(cut) if c[0] == "stand_idle"]
    feet = {}
    for i in idle:
        xs = np.nonzero(cut[i][1][-34:, :, 3].any(0))[0]
        feet[i] = (xs.min() + xs.max()) / 2
    lean = np.median([cut[i][2][0] - feet[i] for i in idle])
    for i in idle:
        name, part, (_, ay) = cut[i]
        cut[i] = (name, part, (int(round(feet[i] + lean)), ay))


def write_sprite_frames(fighter, rows):
    ext, anims = [], []
    for row, count in rows:
        frames = []
        for i in range(count):
            rid = f"{row}_{i}"
            ext.append(f'[ext_resource type="Texture2D" path="res://assets/processed/{fighter}/{row}/{i:02d}.png" id="{rid}"]')
            frames.append(f'{{\n"duration": 1.0,\n"texture": ExtResource("{rid}")\n}}')
        loop = "true" if row in ("stand_idle", "walk_run") else "false"
        anims.append(f'{{\n"frames": [{", ".join(frames)}],\n"loop": {loop},\n"name": &"{row}",\n"speed": 10.0\n}}')
    text = "[gd_resource type=\"SpriteFrames\" format=3]\n\n" + "\n".join(ext)
    text += "\n\n[resource]\nanimations = [" + ", ".join(anims) + "]\n"
    (OUT / fighter / f"{fighter}_frames.tres").write_text(text, encoding="utf-8", newline="\n")


def process(fighter, cfg, preview_dir):
    img = np.array(Image.open(ROOT / "assets" / cfg["file"]).convert("RGBA"))
    if (img[..., 3] == 255).all():      # sheet without alpha: key out white
        sat, val = hsv_parts(img)
        img[(sat < 0.06) & (val > 0.94)] = 0
    img[img[..., 3] < ALPHA_MIN] = 0
    if cfg.get("remove_ghosts"):
        remove_ghosts(img)
    specks = drop_specks(img)
    row_map = assign_rows(img, cfg["label_right"])

    cut = []
    for r, name in enumerate(cfg["rows"]):
        layer = np.where((row_map == r)[..., None], img, 0)
        spans = find_frames(layer[..., 3] > 0, cfg["counts"][r])
        for k, (x0, x1) in enumerate(spans):
            part = layer[:, x0:x1].copy()
            if k > 0 and spans[k - 1][1] == x0:      # cut through touching art
                drop_edge_slivers(part)
            ys = np.nonzero(part[..., 3].any(1))[0]
            part = part[ys.min():ys.max() + 1]
            cut.append((name, part, anchor_of(part, cfg.get("remove_ghosts", False))))

    steady_idle(cut)

    # One canvas for the whole fighter, so a single sprite offset fits all.
    half = max(max(ax, p.shape[1] - ax) for _, p, (ax, _) in cut) + PAD
    above = max(ay for _, _, (_, ay) in cut) + PAD
    below = max(p.shape[0] - ay for _, p, (_, ay) in cut) + PAD
    shutil.rmtree(OUT / fighter, ignore_errors=True)
    counts = {}
    canvases = []
    for name, part, (ax, ay) in cut:
        canvas = np.zeros((above + below, half * 2, 4), np.uint8)
        canvas[above - ay:above - ay + part.shape[0], half - ax:half - ax + part.shape[1]] = part
        i = counts.get(name, 0)
        counts[name] = i + 1
        path = OUT / fighter / name / f"{i:02d}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(canvas).save(path, optimize=True)
        canvases.append((name, i, canvas))
    write_sprite_frames(fighter, list(counts.items()))

    print(f"\n{fighter}: canvas {half * 2}x{above + below}, foot line y={above}, specks removed {specks}")
    for name in cfg["rows"]:
        print(f"  {name:<16} {counts[name]} frames")

    if preview_dir:
        w, h = half, (above + below) // 2
        sheet = Image.new("RGBA", (w * 10, h * 9), (90, 120, 160, 255))
        for name, i, canvas in canvases:
            r = cfg["rows"].index(name)
            tile = Image.fromarray(canvas).resize((w, h), Image.LANCZOS)
            sheet.alpha_composite(tile, (i * w, r * h))
            line = Image.new("RGBA", (w - 2, 1), (255, 255, 0, 255))
            sheet.paste(line, (i * w, r * h + above // 2))
            sheet.paste(Image.new("RGBA", (1, h), (0, 0, 0, 255)), (i * w, r * h))
        sheet.save(Path(preview_dir) / f"preview_{fighter}.png")


if __name__ == "__main__":
    for fighter_name, config in SHEETS.items():
        process(fighter_name, config, sys.argv[1] if len(sys.argv) > 1 else None)
    write_fx()
