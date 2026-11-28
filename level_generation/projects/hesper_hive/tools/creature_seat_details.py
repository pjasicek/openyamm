"""Fit the membranes, teeth, armour and rivets of the two Hesper bodies to their supporting skin.

Run inside the project's creature-workspace lease. The seat map preserves UVs and topology.
apply_seating.py applies it to the matching Blender file before the final actor export.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

SHARED = Path(__file__).resolve().parents[3] / "creatures/claude_shared"
sys.path.insert(0, str(SHARED))
import detached_parts_audit as parts
from glb_pose import COMPONENTS, WIDTHS


def smoothstep(values):
    values = np.clip(values, 0, 1)
    return values * values * (3 - 2 * values)


def fit_claws(position, weights, names, creature, finger_joints):
    """Use the fitted four-claw chains across the full thickness of each digit and its web."""
    changed = set()
    rest = creature.model.world({})
    joints = creature.glb.json["skins"][0]["joints"]
    for side, guides in finger_joints.items():
        prefix = f"B_{side}_"
        hand = names.index(prefix + "Hand")
        wrist = rest[joints[hand], :3, 3]
        chain_names = [[prefix + f"Finger{i}", prefix + f"Finger{i}1", prefix + f"Finger{i}2"] for i in range(4)]
        if side == "R":
            chain_names[0][1:] = [prefix + "Finger0.001", prefix + "Finger0.002"]
        chains = []
        for bones in chain_names:
            points = np.array([guides[name] for name in [*bones, bones[-1] + "_tip"]])
            chains.append(points[:, [0, 2, 1]] * [1, 1, -1])

        knuckles = np.mean([chain[0] for chain in chains], axis=0)
        axis = knuckles - wrist
        along = (position - wrist) @ axis / np.dot(axis, axis)
        arm_columns = [i for i, name in enumerate(names) if name.startswith(prefix)
                       and any(part in name for part in ("Hand", "Forearm", "Finger"))]
        distances, stations = [], []
        for chain in chains:
            direction = np.diff(chain, axis=0)
            delta = position[:, None] - chain[:-1]
            fraction = np.clip((delta * direction).sum(axis=2) / (direction * direction).sum(axis=1), 0, 1)
            separation = np.linalg.norm(delta - fraction[:, :, None] * direction, axis=2)
            segment = separation.argmin(axis=1)
            rows = np.arange(len(position))
            distances.append(separation[rows, segment])
            stations.append(segment + fraction[rows, segment])
        distances = np.stack(distances, axis=1)
        nearest = distances.min(axis=1)
        selected = ((weights[:, arm_columns].sum(axis=1) > .25)
                    & (nearest < .20) & (along > -.48))
        ids = np.flatnonzero(selected)
        d = distances[ids]
        stations = np.stack(stations, axis=1)[ids]
        ownership = np.exp(-np.square((d - nearest[ids, None]) / .026))
        ownership /= ownership.sum(axis=1, keepdims=True)
        fitted = np.zeros_like(weights[ids])
        fitted[:, hand] = 1
        for i, bones in enumerate(chain_names):
            s = stations[:, i]
            influence = ownership[:, i] * smoothstep((.108 - d[:, i]) / .056)
            # Smooth joints across their full width. An open claw has palm weight at the knuckle,
            # and each pair of phalanges shares the skin just before and after its joint.
            start = smoothstep((s + .08) / .70)
            middle = smoothstep((s - .60) / .80)
            end = smoothstep((s - 1.60) / .80)
            fitted[:, hand] -= influence * start
            for bone, amount in zip(bones, (start - middle, middle - end, end)):
                fitted[:, names.index(bone)] += influence * amount
        strength = smoothstep((along[ids] + .48) / .82)
        # Thumb tips curl back beside the palm. Their own fitted chain still controls their skin.
        strength = np.maximum(strength, smoothstep((.097 - nearest[ids]) / .050))
        weights[ids] = (1 - strength[:, None]) * weights[ids] + strength[:, None] * fitted
        changed.update(ids)
    return changed


def fit_body(source, family, preview, seating):
    creature = parts.Creature(source)
    doc = creature.glb
    primitive, = creature.model.primitives
    mesh = doc.json["nodes"][primitive["node"]]["mesh"]
    attr = doc.json["meshes"][mesh]["primitives"][0]["attributes"]
    names = [doc.json["nodes"][i]["name"] for i in doc.json["skins"][0]["joints"]]
    original = creature.rest
    position = original.copy()
    weights = np.zeros((len(position), len(names)))
    # The game uses four influences. Use the same normalized primary set for the projections.
    for joint, influence in zip(primitive["joints"].T, primitive["weights"].T):
        np.add.at(weights, (np.arange(len(position)), joint), influence)
    edited = set()

    def project(piece, faces):
        indices = creature.comp_verts[piece]
        points = original[indices]
        triangles = creature.tris[faces]
        count = min(40, len(triangles))
        _, candidates = cKDTree(position[triangles].mean(1)).query(points, k=count)
        candidates = triangles[candidates.reshape(len(points), count)]
        flat = candidates.reshape(-1, 3)
        query = np.repeat(points, count, axis=0)
        near, bary = parts.closest_on_triangles(query, *(position[flat[:, j]] for j in range(3)))
        distance = np.linalg.norm(near - query, axis=1).reshape(len(points), count)
        rows, best = np.arange(len(points)), distance.argmin(1)
        vertices = candidates[rows, best]
        bary = bary.reshape(len(points), count, 3)[rows, best]
        near = near.reshape(len(points), count, 3)[rows, best]
        return indices, distance[rows, best], near, np.einsum("ij,ijk->ik", bary, weights[vertices])

    def fit_skin(piece, faces):
        indices, distance, near, joint_weight = project(piece, faces)
        weights[indices] = joint_weight
        inner, outer = np.quantile(distance, [.18, .52])
        influence = np.clip((outer - distance) / max(.00001, outer - inner), 0, 1)
        influence = influence**2 * (3 - 2 * influence)
        position[indices] += (near - original[indices]) * influence[:, None] * 1.05
        edited.update(indices)

    main = creature.comp_tris[creature.body]
    if family == "cinderling":
        if creature.ncomp != 30 or creature.body != 1:
            raise ValueError("Expected the 30-piece original-UV Cinderling")
        wings = np.concatenate([creature.comp_tris[i] for i in [1, 0, 2, 3, 4, 26, 27, 28]])
        centres = original[creature.tris[wings]].mean(1)
        wings = wings[(centres[:, 1] > .80) & (centres[:, 2] < -.07)]
        for piece in (5, 24, 25):
            fit_skin(piece, wings)

        # Extend the right inner membrane to the outer panel. These stations follow the
        # scalloped edge from the shoulder toward the wrist in the glTF rest frame.
        indices, _, landing, outer_weights = project(5, creature.comp_tris[0])
        height, span = original[indices, 1], -original[indices, 0]
        stations = [.95, .98, 1.01, 1.055, 1.085, 1.112, 1.15, 1.21, 1.266]
        edge = np.interp(height, stations, [.293, .292, .302, .327, .342, .38, .379, .37, .347])
        stretch = np.interp(height, stations, [.105, .105, .091, .068, .047, .009, .008, .005, 0])
        blend = np.clip((span - (edge - .085)) / .076, 0, 1)
        strength = blend**2 * (3 - 2 * blend) * np.clip((height - .944) / .045, 0, 1)
        position[indices, 0] -= stretch * strength
        position[indices, 1] += np.clip(landing[:, 1] - height, -.025, .035) * strength
        position[indices, 2] += (landing[:, 2] - original[indices, 2]) * strength * .97
        weights[indices] = weights[indices] * (1 - strength[:, None]) + outer_weights * strength[:, None]

        for tooth in range(6, 24):
            indices, distance, near, jaw_weights = project(tooth, main)
            root = distance.argmin()
            weights[indices] = jaw_weights[root]
            # Place the root just inside the gum. The tooth stays rigid there as the jaw turns.
            delta = near[root] - original[indices[root]]
            position[indices] += delta * (1 + .0007 / max(distance[root], .00001))
            edited.update(indices)
        fit_skin(29, main)
    elif family == "pyregog":
        if creature.ncomp != 57 or creature.body != 0:
            raise ValueError("Expected the 57-piece original-UV Pyre-Gog")
        for piece in (3, 52, 11):
            fit_skin(piece, main)
        for holder, decoration in [(3, (1, 2, 4, 5)), (52, (53, 54, 55, 56)), (11, (9, 12, 15, 48))]:
            donor = creature.comp_verts[holder]
            tree = cKDTree(position[donor])
            for piece in decoration:
                # Put the root of each stud or plate on an actual point of its supporting
                # strap and share its deformation. Aprons fasten at their upper edge.
                indices = creature.comp_verts[piece]
                points = original[indices]
                distance, neighbor = tree.query(points)
                if piece in (12, 15):
                    distance[points[:, 1] < np.quantile(points[:, 1], .55)] = np.inf
                root = distance.argmin()
                vertex = donor[neighbor[root]]
                position[indices] += position[vertex] - points[root]
                weights[indices] = weights[vertex]
                edited.update(indices)
        # The centre of the long rear apron hangs from the belt, between the thighs.
        apron = creature.comp_verts[15]
        hang = smoothstep((.77 - position[apron, 1]) / .44)
        weights[apron] *= 1 - hang[:, None]
        weights[apron, names.index("B_Pelvis")] += hang
        edited.update(fit_claws(position, weights, names, creature,
                                json.loads((source.parent / "finger_joints.json").read_text())))
    else:
        raise ValueError(f"Unknown Hesper body {family}")

    def replace(name, values):
        accessor = doc.json["accessors"][attr[name]]
        view = doc.json["bufferViews"][accessor["bufferView"]]
        dtype = np.dtype(COMPONENTS[accessor["componentType"]])
        width = WIDTHS[accessor["type"]]
        offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        stride = view.get("byteStride", 0) or dtype.itemsize * width
        target = np.ndarray((accessor["count"], width), dtype=dtype, buffer=doc.bin,
                            offset=offset, strides=(stride, dtype.itemsize))
        target[ids] = values
        if "min" in accessor:
            accessor["min"] = target.min(0).tolist()
            accessor["max"] = target.max(0).tolist()

    ids = np.array(sorted(edited))
    joints = np.argsort(-weights[ids], axis=1)[:, :4]
    effective = np.take_along_axis(weights[ids], joints, axis=1)
    effective /= effective.sum(1, keepdims=True)
    replace("POSITION", position[ids])
    replace("JOINTS_0", joints)
    replace("WEIGHTS_0", effective)
    if "WEIGHTS_1" in attr:
        replace("WEIGHTS_1", np.zeros_like(effective))
    doc.write(preview)

    def blender_point(point):
        return [float(point[0]), float(-point[2]), float(point[1])]

    rows = {}
    for row, i in enumerate(ids):
        rows[tuple(np.round(original[i], 6))] = [
            blender_point(original[i]), blender_point(position[i]),
            {names[j]: round(float(w), 8) for j, w in zip(joints[row], effective[row]) if w > 1e-7},
        ]
    seating.write_text(json.dumps(list(rows.values())) + "\n")
    moved = np.linalg.norm(position - original, axis=1).max()
    print(f"Fitted {len(rows)} positions with a greatest displacement of {moved:.4f} m")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("preview", type=Path)
    parser.add_argument("seating", type=Path)
    parser.add_argument("family", choices=["cinderling", "pyregog"])
    args = parser.parse_args()
    fit_body(args.source, args.family, args.preview, args.seating)
