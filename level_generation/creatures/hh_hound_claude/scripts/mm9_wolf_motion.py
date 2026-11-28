#!/usr/bin/env python3
"""Fit MM9 WOLF gait and Hattack1 to the existing Hesper rig, paw pads and impact clock."""

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
sys.path.insert(0, str(PROJECT.parent / "claude_shared/floor"))
from glb_pose import Glb, Model  # noqa: E402

# The installed MM9 source supplies the original walk and bite and the seam-corrected run.
WOLF = REPO / "assets_source/worlds/mm9/models/mm9_wolf.glb"
CLIPS = {"Walking": "Walking", "Running": "Running", "Bite": "AttackMelee"}
LEGS = {
    "FrontPaw_L": ("UpperArm_L", "ForeArm_L", "Bone19"),
    "FrontPaw_R": ("UpperArm_R", "ForeArm_R", "Bone05"),
    "HindPaw_L": ("Thigh_L", "Shin_L", "Bone09"),
    "HindPaw_R": ("Thigh_R", "Shin_R", "Bone42"),
}
TRUNK = {
    "Spine1": ("Bone33", 0.68),
    "Spine2": ("Bone35", 0.72),
    "Spine3": ("Bone32", 0.76),
    "Neck1": ("Bone26", 0.68),
    "Head": ("Bone27", 0.72),
    "Tail1": ("Bone34", 0.35),
    "Tail2": ("Bone21", 0.40),
    "Tail3": ("Bone22", 0.42),
    "Tail4": ("Bone23", 0.45),
    "Tail5": ("Bone24", 0.45),
    "Tail6": ("Bone24", 0.45),
}


def names(model):
    return {node.get("name"): i for i, node in enumerate(model.glb.json["nodes"])}


def vector(v):
    return v / max(np.linalg.norm(v), 1e-10)


def orientation(matrix):
    return Rotation.from_matrix(matrix[:3, :3] / np.linalg.norm(matrix[:3, :3], axis=0))


def swung(a, b):
    cross = np.cross(vector(a), vector(b))
    return Rotation.from_rotvec(
        vector(cross) * np.arctan2(np.linalg.norm(cross), np.dot(vector(a), vector(b)))
    )


def local_rotation(model, local, world, joint, rotation):
    parent = model.parent[joint]
    local[joint][1] = (
        (orientation(world[parent]).inv() * rotation).as_quat()
        if parent >= 0
        else rotation.as_quat()
    )


def fit_leg(model, local, joint_ids, ankle, foot_rotation, pole):
    upper, lower, paw = joint_ids
    world = model.world(local)
    a, b, c = world[[upper, lower, paw], :3, 3]
    first, second = np.linalg.norm(b - a), np.linalg.norm(c - b)
    goal = ankle - a
    reach = first + second - 0.0005
    # Preserve contact height when a long donor stride would hyperextend the shorter hound leg.
    max_horizontal = np.sqrt(max(0.000001, reach * reach - goal[1] * goal[1]))
    goal[[0, 2]] *= min(1.0, max_horizontal / max(np.linalg.norm(goal[[0, 2]]), 1e-9))
    distance = min(reach, np.linalg.norm(goal))
    axis = vector(goal)
    along = (first * first - second * second + distance * distance) / (2 * distance)
    normal = vector(pole - axis * np.dot(axis, pole))
    bend = a + along * axis + np.sqrt(max(0.0, first * first - along * along)) * normal
    local_rotation(
        model, local, world, upper, swung(b - a, bend - a) * orientation(world[upper])
    )
    world = model.world(local)
    current = world[paw, :3, 3] - world[lower, :3, 3]
    local_rotation(
        model,
        local,
        world,
        lower,
        swung(current, a + axis * distance - bend) * orientation(world[lower]),
    )
    world = model.world(local)
    local_rotation(model, local, world, paw, foot_rotation)


def pads(model, ids, neutral):
    """Actual load-bearing toes in paw-local coordinates, separately for each of the four feet."""
    paw_data = {}
    posed = model.skinned_positions(neutral)
    for paw in LEGS:
        joint = ids[paw]
        vertices = []
        for primitive, (positions, _) in zip(model.primitives, posed):
            if primitive["skinned"]:
                groups = np.array(model.joints)[
                    primitive["joints"][
                        np.arange(len(positions)),
                        np.argmax(primitive["weights"], axis=1),
                    ]
                ]
                vertices.extend(positions[groups == joint])
        points = np.array(vertices)
        sole = points[points[:, 1] <= points[:, 1].min() + 0.006]
        contact = sole[np.argmax(sole[:, 2])]
        inverse = np.linalg.inv(neutral[joint])
        paw_data[paw] = (
            (inverse[:3, :3] @ points.T).T + inverse[:3, 3],
            inverse[:3, :3] @ contact + inverse[:3, 3],
            contact,
        )
    return paw_data


def action_time(clip, t, length, donor_length):
    if clip != "Bite":
        return donor_length * t / length
    # MM9's first bite note is at .414 s. Hesper's damage event is at .72 s.
    return np.interp(t, [0, 0.72, length], [0, 0.414, donor_length])


def support_curve(trajectory, scaled_z, height, stride):
    """Use the actual wolf's contact phase and the native stride distance to plant the Hound's longer toes."""
    count = len(height) - 1
    z = trajectory[:-1, 2]
    y = trajectory[:-1, 1]
    velocity = (np.roll(z, -1) - np.roll(z, 1)) * count * 0.5
    support = (y < y.min() + 0.20 * np.ptp(y)) & (velocity < -0.18 * np.ptp(z))
    starts = np.flatnonzero(support & ~np.roll(support, 1))
    if not len(starts):
        raise ValueError("Donor paw has no unique ground-contact interval")

    def span(start):
        return next(
            (i for i in range(1, count) if not support[(start + i) % count]), count
        )

    first = max(starts, key=span)
    width = span(first) / count
    phase = np.mod((np.arange(count + 1) - first) / count, 1.0)
    landing = float(np.median((scaled_z + stride * phase)[phase < width]))
    corrected = scaled_z.copy()
    rise = height.copy()
    for i, x in enumerate(phase):
        inside = x < width
        distance = 0.0 if inside else min(x - width, 1 - x)
        a = np.clip((distance - 0.033) / 0.12, 0, 1)
        smooth = a * a * (3 - 2 * a)
        relative = x if inside or x - width < 1 - x else x - 1.0
        corrected[i] = (1 - smooth) * (landing - stride * relative) + smooth * scaled_z[
            i
        ]
        fade = np.clip(distance / 0.055, 0, 1)
        fade = fade * fade * (3 - 2 * fade)
        rise[i] = fade * max(height[i], min(0.040, distance * 0.58))
    return corrected, rise


def fit_action(target, wolf, clip):
    tid, wid = names(target), names(wolf)
    base = target.world(target.sample("Standing", 0))
    wbase = wolf.world(wolf.sample("Standing", 0))
    soles = pads(target, tid, base)
    source = CLIPS[clip]
    length = max(target.clip_times(clip))
    duration = max(wolf.clip_times(source))
    times = np.linspace(0, length, round(length * 60) + 1)
    sampled = np.array(
        [
            wolf.world(wolf.sample(source, action_time(clip, t, length, duration)))
            for t in times
        ]
    )
    root = tid["Spine1"]
    wroot = wid["Bone33"]
    attack = clip == "Bite"
    run = clip == "Running"
    scale_z = 0.30 if attack else (0.30 if run else 0.365)
    scale_y = 0.31 if attack else (0.54 if run else 0.43)
    roots = sampled[:, wroot, :3, 3]
    root_centre = roots[0] if attack else roots.mean(axis=0)
    contacts = {}
    for name, (_, _, source_paw) in LEGS.items():
        trajectory = sampled[:, wid[source_paw], :3, 3]
        centre = (
            trajectory[0].copy()
            if attack
            else (trajectory.min(axis=0) + trajectory.max(axis=0)) / 2
        )
        floor = np.percentile(trajectory[:, 1], 12)
        # One centimetre of sole compression stabilises the noisy native vertex keys during support.
        height = np.maximum(0.0, trajectory[:, 1] - floor - 0.012) * scale_y
        forward = (trajectory[:, 2] - centre[2]) * scale_z
        if not attack:
            forward, height = support_curve(
                trajectory, forward, height, 1.25 if run else 0.72
            )
        contacts[name] = (trajectory, centre, height, forward)
    fixed_jaw = (
        target.sample("Standing", 0).get(tid["Jaw"], target.rest[tid["Jaw"]])[1].copy()
    )
    keys = []
    for frame, time in enumerate(times):
        src = sampled[frame]
        local = {i: [v.copy() for v in x] for i, x in enumerate(target.rest)}
        initial = target.sample("Standing", 0)
        local.update(initial)
        w = target.world(local)
        offset = (roots[frame] - root_centre) * np.array(
            [0.36, 0.43, 0.315 if attack else 0.0]
        )
        if not attack:
            offset[1] -= 0.066 if run else 0.069
        else:
            offset[1] -= 0.022 * np.sin(np.pi * time / length)
        local[root][0] += np.linalg.solve(w[target.parent[root], :3, :3], offset)
        for name, (donor, magnitude) in TRUNK.items():
            i, j = tid[name], wid[donor]
            delta = orientation(src[j]) * orientation(wbase[j]).inv()
            # The single and triple heads share the same posed sternum.
            move = Rotation.from_rotvec(delta.as_rotvec() * magnitude) * orientation(
                base[i]
            )
            w = target.world(local)
            local_rotation(target, local, w, i, move)
        # The wolf's narrow skull opens 72 degrees. Drive the Hound's measured 18-degree hinge
        # from that opening/closing motion while retaining its original lip webbing and teeth.
        wolf_jaw = orientation(src[wid["Bone27"]]).inv() * orientation(
            src[wid["Bone30"]]
        )
        wolf_closed = orientation(wbase[wid["Bone27"]]).inv() * orientation(
            wbase[wid["Bone30"]]
        )
        hinge = np.clip(
            (wolf_closed.inv() * wolf_jaw).as_rotvec()[0] * 0.245, -np.radians(18), 0.0
        )
        jaw = tid["Jaw"]
        local[jaw][1] = (
            Rotation.from_quat(fixed_jaw) * Rotation.from_rotvec([hinge, 0, 0])
        ).as_quat()
        for paw, (upper, lower, donor) in LEGS.items():
            i, j = tid[paw], wid[donor]
            sign = 1 if paw.endswith("_L") else -1
            p, centre, height, forward = contacts[paw]
            cloud, toe, plant = soles[paw]
            rotation = orientation(src[j]) * orientation(wbase[j]).inv()
            # A wolf's extra ankle has more rotation than the Hesper paw. Fit its roll at the load-bearing pad.
            angle = np.clip(rotation.as_rotvec()[0] * 0.36, -0.46, 0.48)
            foot_rotation = Rotation.from_rotvec([angle, 0, 0]) * orientation(base[i])
            goal = plant.copy()
            goal[0] += (p[frame, 0] - centre[0]) * 0.26
            goal[2] += forward[frame]
            if not attack:
                goal[2] += -0.045 if paw.startswith("Front") else 0.070
            ankle = goal - foot_rotation.apply(toe)
            ankle[1] = height[frame] + 0.002 - np.min(foot_rotation.apply(cloud)[:, 1])
            if paw.startswith("Front"):
                pole = np.array([0.15 * sign, -0.1, -1.0])
            else:
                pole = np.array([0.12 * sign, 0.1, 1.0])
            fit_leg(
                target, local, (tid[upper], tid[lower], i), ankle, foot_rotation, pole
            )
        # Use the skinned toe surface to set the floor. Preserve the donor's brief gallop suspension.
        w = target.world(local)
        posed = target.skinned_positions(w)
        lowest = min(float(x[:, 1].min()) for x, _ in posed)
        desired = min(item[2][frame] for item in contacts.values()) + 0.002
        local[root][0] += np.linalg.solve(
            w[target.parent[root], :3, :3], np.array([0, desired - lowest, 0])
        )
        if attack:
            native = target.sample(clip, time)
            for n in ("MawGlow", "MawGlow_L", "MawGlow_R"):
                if n in tid:
                    local[tid[n]][2] = native.get(tid[n], target.rest[tid[n]])[2].copy()
        keys.append(local)
    # Duplicate the fitted centre motion onto the independently clocked side chains. Keep their authored
    # shoulder offsets, yaw spread and collision corrections by multiplying only the central motion delta.
    if "Neck1_L" in tid:
        start = {
            n: np.array([k[tid[n]][1] for k in keys]) for n in ("Neck1", "Head", "Jaw")
        }
        center = {n: Slerp(times, Rotation.from_quat(q)) for n, q in start.items()}
        for f, t in enumerate(times):
            original = target.sample(clip, t)
            for side, lead in (("L", 0.07), ("R", -0.05)):
                phase = (
                    (t + lead * np.sin(np.pi * t / length))
                    if attack
                    else (t + lead) % length
                )
                old = target.sample(clip, phase)
                for n in ("Neck1", "Head", "Jaw"):
                    i = tid[n]
                    extra = tid[n + "_" + side]
                    diff = Rotation.from_quat(
                        old.get(i, target.rest[i])[1]
                    ).inv() * center[n](phase)
                    keys[f][extra][1] = (
                        Rotation.from_quat(original.get(extra, target.rest[extra])[1])
                        * diff
                    ).as_quat()
    # An identical first and last sample makes the native short-loop renderer interpolate seamlessly.
    if not attack:
        keys[-1] = keys[0]
    return times, keys


def replace(model, name, times, keys):
    g = model.glb
    clip = g.json["animations"][model.clips[name]]
    channels = []
    samplers = []
    times_id = g.append_accessor(times[:, None], "SCALAR")
    for i in model.joints:
        for axis, (path, kind) in enumerate(
            (("translation", "VEC3"), ("rotation", "VEC4"), ("scale", "VEC3"))
        ):
            values = np.array([k[i][axis] for k in keys])
            default = model.rest[i][axis]
            if path == "rotation":
                for j in range(1, len(values)):
                    if values[j - 1] @ values[j] < 0:
                        values[j] *= -1
                if values[0] @ default < 0:
                    values *= -1
            if np.max(np.abs(values - default)) < 1e-6:
                continue
            out = g.append_accessor(values, kind)
            channels.append(
                {"sampler": len(samplers), "target": {"node": i, "path": path}}
            )
            samplers.append(
                {"input": times_id, "output": out, "interpolation": "LINEAR"}
            )
    clip.update(channels=channels, samplers=samplers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    a = parser.parse_args()
    target = Model(Glb(a.source))
    wolf = Model(Glb(WOLF))
    # Keep the source untouched until every candidate clip has been sampled, including its side-neck offsets.
    actions = {clip: fit_action(target, wolf, clip) for clip in CLIPS}
    for clip, (times, keys) in actions.items():
        replace(target, clip, times, keys)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.output.parent) as directory:
        working = Path(directory)
        expanded = working / "expanded.glb"
        packed = working / "packed.glb"
        target.glb.write(expanded)
        subprocess.run(
            [
                sys.executable,
                PROJECT.parent / "hes_hound_codex/scripts/compact_glb.py",
                expanded,
                packed,
            ],
            check=True,
        )
        packed.replace(a.output)
    print(a.output.name, {clip: len(action[0]) for clip, action in actions.items()})


if __name__ == "__main__":
    main()
