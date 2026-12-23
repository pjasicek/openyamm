#!/usr/bin/env python3
"""OY-1315 gate: how far an eyeball leaves its socket, over every clip with the head look at its limits (the engine's
turn: game/fx/ActorModelAim.h, engine/models/ModelInstance.cpp). The socket is the skin within 1.3 ball radii; its best
rigid motion carries the ball's rest vertices, and the drift is the largest distance to the posed ball. No Blender.
Usage (gltf_venv python):
  eye_drift_gate.py <xeen_toad.glb> [--limit 4]          the toad: exit 1 above the limit (cm in the model's metres)
  eye_drift_gate.py --world xeen [--root assets_dev]     a survey: every look binding whose model has loose eye-sized
                                                         pieces that hang on look bones alone (a report, no gate)"""
import argparse
import itertools
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor')); sys.path.insert(0, str(HERE))
from glb_pose import Glb, Model, quaternion_matrix   # noqa: E402
from patch_eye_weights import pieces   # noqa: E402

TOAD_LOOK = (['Head'], 30.0, 20.0)


def turn(axis, degrees):
    half = np.radians(degrees) / 2
    return quaternion_matrix(np.r_[np.array(axis, float) * np.sin(half), np.cos(half)])


def looks(yaw, pitch):
    return [(y, p) for y, p in itertools.product((0, -yaw, yaw), (0, -pitch, pitch))]


def share(rotation, count):
    """The rotation's 1/count power."""
    if count == 1:
        return rotation
    angle = np.arccos(np.clip((np.trace(rotation) - 1) / 2, -1, 1))
    if angle < 1e-6:
        return rotation
    axis = np.array([rotation[2, 1] - rotation[1, 2], rotation[0, 2] - rotation[2, 0], rotation[1, 0] - rotation[0, 1]])
    return turn(axis / (2 * np.sin(angle)), np.degrees(angle) / count)


def look_pose(model, world, nodes, yaw, pitch):
    """The engine's look on a posed hierarchy. The models face glTF +Z (yaw_offset -pi/2): side axis X, up axis Y."""
    if not yaw and not pitch:
        return world
    rotation = share(turn((0, 1, 0), yaw) @ turn((1, 0, 0), -pitch), len(nodes))
    world = world.copy()
    for node in nodes:
        pivot = world[node][:3, 3].copy(); about = np.eye(4)
        about[:3, :3] = rotation; about[:3, 3] = pivot - rotation @ pivot
        turned = set()
        for index in model.order:
            if index == node or model.parent[index] in turned:
                turned.add(index); world[index] = about @ world[index]
    return world


def rigid_fit(a, b):
    ca, cb = a.mean(0), b.mean(0); u, _, v = np.linalg.svd((a - ca).T @ (b - cb))
    r = v.T @ np.diag([1, 1, np.sign(np.linalg.det(v.T @ u.T))]) @ u.T
    return r, cb - r @ ca


def skinned(entry, palette, rows):
    h = np.c_[entry['positions'][rows], np.ones(len(rows))]
    return np.einsum('vk,vkij,vj->vi', entry['weights'][rows], palette[entry['joints'][rows]], h)[:, :3]


def socket(points, own, others, centre, radius):
    return np.flatnonzero(others & ~own & (np.linalg.norm(points - centre, axis=1) < 1.3 * radius))


def measure(model, eyes, nodes, yaw, pitch, step=1):
    """{clip: (drift without look, worst drift, its yaw, its pitch)} in cm; eyes: (entry, ball rows, socket rows)."""
    result = {}
    for clip in model.clips:
        still, worst = 0.0, (0.0, 0, 0)
        for time in model.clip_times(clip)[::step]:
            base = model.world(model.sample(clip, time))
            for y, p in looks(yaw, pitch):
                world = look_pose(model, base, nodes, y, p)
                palette = world[model.joints] @ model.inverse_binds
                for entry, ball, ring in eyes:
                    r, t = rigid_fit(entry['positions'][ring], skinned(entry, palette, ring))
                    d = np.linalg.norm(entry['positions'][ball] @ r.T + t - skinned(entry, palette, ball), axis=1).max() * 100
                    if not y and not p:
                        still = max(still, d)
                    if d > worst[0]:
                        worst = (d, y, p)
        result[clip] = (still, *worst)
    return result


def toad(path, limit):
    model = Model(Glb(path)); names = [n.get('name') for n in model.glb.json['nodes']]
    entry = max((e for e in model.primitives if names[e['node']] == 'Toad'), key=lambda e: len(e['positions']))
    points = entry['positions']; piece = pieces(points, entry['triangles']); body = piece == np.bincount(piece).argmax()
    eyes = []
    for p in np.unique(piece[~body]):
        own = piece == p; centre = (points[own].min(0) + points[own].max(0)) / 2; extent = np.ptp(points[own], axis=0).max()
        if extent < 0.2 and centre[1] > 0.7:
            eyes.append((entry, np.flatnonzero(own), socket(points, own, body, centre, extent / 2)))
    if len(eyes) != 2:
        raise SystemExit(f'expected two eyeballs, found {len(eyes)}')
    nodes, yaw, pitch = TOAD_LOOK
    worst = 0.0
    for clip, (still, d, y, p) in measure(model, eyes, [names.index(n) for n in nodes], yaw, pitch).items():
        print(f'DRIFT {clip:9s} without look {still:5.1f} cm, worst {d:5.1f} cm at yaw {y:.0f} pitch {p:.0f}')
        worst = max(worst, d)
    print(f'{"PASS" if worst <= limit else "FAIL"} worst {worst:.1f} cm, limit {limit} cm (ball radius 8.7 cm)')
    return worst <= limit


def survey(world, root):
    import yaml
    folder = root / 'worlds' / world / 'models'
    seen = {}
    for binding in yaml.safe_load((folder / 'actors.yml').read_text())['actors']:
        look = (binding.get('animation') or {}).get('look')
        if look:
            key = (binding['model'], tuple(look['nodes']), float(look['max_yaw_degrees']), float(look['max_pitch_degrees']))
            seen.setdefault(key, []).append(binding['descriptor'])
    rows = []; loose = 0
    for (path, nodes, yaw, pitch), users in sorted(seen.items()):
        try:
            model = Model(Glb(root / path)); doc = model.glb.json
            names = [n.get('name') for n in doc['nodes']]; look = [names.index(n) for n in nodes]
            under = set(look)
            for index in model.order:
                if model.parent[index] in under:
                    under.add(index)
            hangs = np.array([j in under for j in model.joints])
            drawn = [e for e in model.primitives if e['skinned'] and 'Shadow' not in
                     (doc['meshes'][doc['nodes'][e['node']]['mesh']].get('name') or '')]
            points = np.concatenate([e['positions'] for e in drawn]); base = 0; triangles = []
            for e in drawn:
                triangles.append(e['triangles'] + base); base += len(e['positions'])
            entry = dict(positions=points, joints=np.concatenate([e['joints'] for e in drawn]),
                         weights=np.concatenate([e['weights'] for e in drawn]))
            triangles = np.concatenate(triangles); piece = pieces(points, triangles)
            on_look = (entry['weights'] * hangs[entry['joints']]).sum(1); height = np.ptp(points, axis=0).max()
            sizes = np.bincount(piece); eyes = []
            for p in np.flatnonzero((sizes >= 8) & (sizes < 0.25 * len(points))):
                own = piece == p; extent = np.ptp(points[own], axis=0)
                if on_look[own].min() < 0.999 or extent.max() > 0.12 * height or extent.min() < 0.35 * extent.max():
                    continue
                centre = (points[own].min(0) + points[own].max(0)) / 2; radius = extent.max() / 2
                ring = socket(points, own, sizes[piece] >= 0.1 * len(points), centre, radius)
                if len(ring) >= 6:
                    eyes.append((entry, np.flatnonzero(own), ring))
            if not eyes:
                continue
            loose += 1
            clips = [c for c in model.clips if c.lower() not in ('dead', 'death')] or list(model.clips)
            model.clips = {c: model.clips[c] for c in clips}
            most = max(len(model.clip_times(c)) for c in clips)
            found = measure(model, eyes, look, yaw, pitch, step=max(1, most // 8))
            clip, (still, d, y, p) = max(found.items(), key=lambda kv: kv[1][1])
            rows.append((d, path.rsplit('/', 1)[1], len(eyes), clip, y, p, max(v[0] for v in found.values()), users))
        except (ValueError, KeyError, FileNotFoundError) as error:
            print(f'SKIPPED {path}: {error}')
    print(f'SURVEY {len(seen)} model and look pairs, {loose} with loose eye-sized pieces on look bones')
    for d, name, count, clip, y, p, still, users in sorted(rows, key=lambda r: -r[0]):
        print(f'{d:6.1f} cm {name:28s} pieces {count:2d} worst {clip} yaw {y:.0f} pitch {p:.0f}; without look {still:.1f}; '
              f'{", ".join(users[:3])}{" ..." if len(users) > 3 else ""}')
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('glb', nargs='?'); parser.add_argument('--limit', type=float, default=4.0)
    parser.add_argument('--world'); parser.add_argument('--root', type=Path, default=HERE.parents[3] / 'assets_dev')
    args = parser.parse_args()
    sys.exit(0 if (survey(args.world, args.root) if args.world else toad(args.glb, args.limit)) else 1)
