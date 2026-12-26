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
ROUGH = 80                    # above this (motion.roughness) a clip is worked out both ways


def bake(solver, clip, default_weapon):
    """Times, rotations and hips of a clip: the calmer of two ways past shoulder and hip."""
    best = work_out(solver, clip, default_weapon, True)
    if not clip.func and best[0] > ROUGH:
        best = min(best, work_out(solver, clip, default_weapon, False), key=lambda way: way[0])
    return best[1:]


def work_out(solver, clip, default_weapon, rounded):
    weapon = default_weapon if clip.weapon == "default" else clip.weapon
    n = max(int(round(clip.length * FPS)), 2)
    times = np.linspace(0, clip.length, n * FINE + 1)
    dt = times[1]
    if clip.func:
        wanted = [{k: np.asarray(v, float) for k, v in clip.func(t).items()} for t in times]
    else:
        wanted = motion.poses(clip, times, rounded)
    solver.poles = None
    solved, seen, sunk = [], [], []
    for p in wanted:
        solved.append(solver.local(p, weapon))
        seen.append(dict(solver.seen))
        sunk.append(solver.sunk)
    # A second time where elbows or knees have to go round more calmly than the poses say.
    calm = {}
    for limb in seen[0] if not clip.real else ():
        along, poles, bent = (np.array([frame[limb][i] for frame in seen]) for i in range(3))
        out = np.array([.5 if limb.startswith("Left") else -.5, -1, -.3]) if "Arm" in limb else None
        turned = motion.settle_poles(along, poles, bent, dt, clip.loop, out)
        calm[limb] = turned, np.degrees(np.arccos(np.clip((turned * poles).sum(1), -1, 1)))
    for i, p in enumerate(wanted):
        if any(off[i] > 1 for _, off in calm.values()):
            solver.poles = {limb: turned[i] for limb, (turned, _) in calm.items()}
            solved[i] = solver.local(p, weapon)
    solver.poles = None
    quats, hips = [s[0] for s in solved], [s[1] for s in solved]
    hands = {name: [s[2][name] for s in solved] for name in solved[0][2]}
    # How fast each hand and foot moves, for all the joints above it.
    speed = {name: np.linalg.norm(np.gradient(np.array(at), dt, axis=0), axis=1) for name, at in hands.items()}
    above = {side + bone: speed[side + end] for side in ("Left", "Right") for end, chain in (
        ("Hand", ("UpperArm", "LowerArm", "Hand", "Grip")), ("Foot", ("UpperLeg", "LowerLeg", "Foot"))) for bone in chain}
    above["Neck"] = above["Head"] = np.zeros(len(times))
    if clip.real:                                         # fast, but no joint turns over by mistake
        above = {}
    quats, hips = np.array(quats), np.array(hips)
    hips[:, 1] += motion.lift(np.array(sunk), dt)
    bones = [bone for bone, _ in rig.BONES]
    if clip.loop:                                         # the last frame is the first one again
        q, h = motion.settle_joints(quats[:-1], hips[:-1], {b: s[:-1] for b, s in above.items()}, bones, dt, True)
        quats, hips = np.vstack([q, q[:1]]), np.vstack([h, h[:1]])
    else:
        quats, hips = motion.settle_joints(quats, hips, above, bones, dt, False)
    for i in range(1, len(quats)):                        # shortest way round
        quats[i][(quats[i] * quats[i - 1]).sum(1) < 0] *= -1
    return motion.roughness(quats, hands.values(), dt), times[::FINE].astype(np.float32), quats[::FINE].astype(np.float32), hips[::FINE].astype(np.float32)


def run(name):
    glb, joints = rig.build(name)
    info = json.loads((Path(__file__).parent / "timings.json").read_text())[DATA_NAME.get(name, name)]
    solver = pose.Solver(joints)
    animations = []
    done = {}                                             # upper and lower are often the same clip
    for clip_name, clip in clips.all_clips(name, info).items():
        if id(clip) not in done:
            done[id(clip)] = clip, bake(solver, clip, clips.WEAPON[name])
        times, quats, hips = done[id(clip)][1]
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