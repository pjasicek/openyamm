"""Inspect the exported Hesper bodies at 30 Hz, including contact between the three moving heads."""

import json
from pathlib import Path
import sys

import numpy as np
from mathutils.bvhtree import BVHTree

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parent / "claude_shared/floor"))
sys.path.insert(0, str(PROJECT / "scripts"))
from glb_pose import Glb, Model  # noqa: E402
from head_regions import bone_region  # noqa: E402


def measure(path):
    model = Model(Glb(path))
    names = [node.get("name") for node in model.glb.json["nodes"]]
    tris = []
    sets = {region: [] for region in ("C", "L", "R")}
    start = 0
    for primitive in model.primitives:
        faces = primitive["triangles"]
        n = len(primitive["positions"])
        if primitive["skinned"]:
            groups = primitive["joints"][
                np.arange(n), np.argmax(primitive["weights"], axis=1)
            ]
            regions = [bone_region(names[model.joints[g]]) for g in groups]
            for f in faces:
                labels = [regions[i] for i in f]
                label = max(labels, key=labels.count)
                if label in sets:
                    sets[label].append(tuple((f + start).tolist()))
        tris.extend(faces + start)
        start += n
    tris = np.asarray(tris)
    rest = np.concatenate([p for p, _ in model.skinned_positions(model.world({}))])
    u, v, w = rest[tris].transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(v - u, w - u), axis=1)
    valid = area > 1e-6
    output = {}
    for clip in ("Walking", "Running", "Bite", "Pounce"):
        frames = np.linspace(
            0, max(model.clip_times(clip)), round(max(model.clip_times(clip)) * 30) + 1
        )
        floor = 100.0
        stretch = 0.0
        overlaps = {k: [] for k in ("LC", "RC", "LR")}
        for t in frames:
            world = model.world(model.sample(clip, float(t)))
            p = np.concatenate([v for v, _ in model.skinned_positions(world)])
            floor = min(floor, float(p[:, 1].min()))
            u, v, w = p[tris].transpose(1, 0, 2)
            ratio = np.linalg.norm(np.cross(v - u, w - u), axis=1)[valid] / area[valid]
            stretch = max(stretch, float(ratio.max()))
            if not sets["L"]:
                continue
            pts = p.tolist()
            trees = {
                k: BVHTree.FromPolygons(pts, fs, all_triangles=True)
                for k, fs in sets.items()
            }
            for key, record in overlaps.items():
                collisions = trees[key[0]].overlap(trees[key[1]])
                if collisions:
                    record.append([round(float(t), 4), len(collisions)])
        output[clip] = {
            "samples": len(frames),
            "floor_m": round(floor, 5),
            "max_triangle_area_ratio": round(stretch, 3),
            "head_intersections": overlaps,
        }
    return output


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    root = Path(args[0])
    report = {}
    for revision in ("before", "after"):
        report[revision] = {}
        for name in ("hh_hound", "hh_cerberus"):
            metrics = measure(root / revision / (name + ".glb"))
            report[revision][name] = metrics
            for clip, value in metrics.items():
                print("MOTION_GATE", revision, name, clip, value, flush=True)
    for name, actions in report["after"].items():
        for clip, record in actions.items():
            assert record["floor_m"] >= -0.015, (name, clip, record)
            assert record["max_triangle_area_ratio"] <= 20.0, (name, clip, record)
            assert not any(record["head_intersections"].values()), (name, clip, record)
    (root / "mesh-gates.json").write_text(json.dumps(report, indent=2) + "\n")
