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
import motion
import pose
import rig

FPS = 60                      # the same as animation/fps in the .glb.import files
FINE = 2                      # frames worked out for each one that is kept
DATA_NAME = {"element": "elemental"}


def bake(solver, clip, default_weapon):
    weapon = default_weapon if clip.weapon == "default" else clip.weapon
    n = max(int(round(clip.length * FPS)), 2)
    times = np.linspace(0, clip.length, n * FINE + 1)
    dt = times[1]
    if clip.func:
        wanted = [{k: np.asarray(v, float) for k, v in clip.func(t).items()} for t in times]
    else:
        wanted = motion.poses(clip, times)
    quats, hips, hands = [], [], {side + end: [] for side in ("Left", "Right") for end in ("Hand", "Foot")}
    for p in wanted:
        q, h, ends = solver.local(p, weapon)
        quats.append(q)
        hips.append(h)
        for name, at in ends.items():
            hands[name].append(at)
    # How fast each hand and foot moves, for all the joints above it.
    speed = {name: np.linalg.norm(np.gradient(np.array(at), dt, axis=0), axis=1) for name, at in hands.items()}
    above = {side + bone: speed[side + end] for side in ("Left", "Right") for end, chain in (
        ("Hand", ("UpperArm", "LowerArm", "Hand", "Grip")), ("Foot", ("UpperLeg", "LowerLeg", "Foot"))) for bone in chain}
    above["Neck"] = above["Head"] = np.zeros(len(times))
    quats, hips = np.array(quats), np.array(hips)
    bones = [bone for bone, _ in rig.BONES]
    if clip.loop:                                         # the last frame is the first one again
        q, h = motion.settle_joints(quats[:-1], hips[:-1], {b: s[:-1] for b, s in above.items()}, bones, dt, True)
        quats, hips = np.vstack([q, q[:1]]), np.vstack([h, h[:1]])
    else:
        quats, hips = motion.settle_joints(quats, hips, above, bones, dt, False)
    for i in range(1, len(quats)):                        # shortest way round
        quats[i][(quats[i] * quats[i - 1]).sum(1) < 0] *= -1
    return times[::FINE].astype(np.float32), quats[::FINE].astype(np.float32), hips[::FINE].astype(np.float32)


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