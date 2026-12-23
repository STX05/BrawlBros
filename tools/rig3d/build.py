"""Rigs and animates the models:  python tools/rig3d/build.py [names]
Needs numpy + scipy. Reads assets/models/<name>/<name>.glb (never changed) and
writes <name>_rigged.glb next to it. Clip timings come from timings.json,
exported from the shared fighter .tres files by tools/rig3d/export_timings.gd.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import clips
import pose
import rig

FPS = 30
DATA_NAME = {"element": "elemental"}


def bake(solver, clip, default_weapon):
    weapon = default_weapon if clip.weapon == "default" else clip.weapon
    n = max(int(round(clip.length * FPS)), 2)
    times = np.linspace(0, clip.length, n + 1)
    quats, hips = [], []
    for t in times:
        p = {k: np.asarray(v, float) for k, v in clip.func(t).items()} if clip.func else pose.sample(clip.keys, t)
        q, h = solver.local(p, weapon)
        if quats:
            q[(q * quats[-1]).sum(1) < 0] *= -1          # shortest way round
        quats.append(q)
        hips.append(h)
    return times.astype(np.float32), np.array(quats, np.float32), np.array(hips, np.float32)


def run(name):
    glb, joints = rig.build(name)
    info = json.loads((Path(__file__).parent / "timings.json").read_text())[DATA_NAME.get(name, name)]
    solver = pose.Solver(joints)
    animations = []
    for clip_name, clip in clips.all_clips(name, info).items():
        times, quats, hips = bake(solver, clip, clips.WEAPON[name])
        t = glb.add(times, "SCALAR", 5126, bounds=True)
        samplers, channels = [], []
        for bone in range(len(rig.BONES)):
            samplers.append({"input": t, "output": glb.add(quats[:, bone], "VEC4", 5126), "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": bone, "path": "rotation"}})
        samplers.append({"input": t, "output": glb.add(hips, "VEC3", 5126), "interpolation": "LINEAR"})
        channels.append({"sampler": len(samplers) - 1, "target": {"node": 0, "path": "translation"}})
        animations.append({"name": clip_name, "samplers": samplers, "channels": channels})
    glb.json["animations"] = animations
    glb.json["asset"]["generator"] = "MyFightingGame rig3d (source mesh: Ludo.ai)"
    out = (rig.MODELS / rig.JOINTS[name]["file"]).parent / f"{name}_rigged.glb"
    glb.save(out)
    return f"{name}: {len(animations)} clips, {len(rig.BONES)} bones, {out.stat().st_size // 1024} KB"


if __name__ == "__main__":
    wanted = sys.argv[1:] or list(rig.JOINTS)                # names, or everyone
    with ProcessPoolExecutor(5) as pool:
        for line in pool.map(run, wanted):
            print(line)