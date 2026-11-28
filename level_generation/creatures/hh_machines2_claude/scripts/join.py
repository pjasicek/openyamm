"""Join a machine layout's small UV charts across real edges and repack (visible faces); glow copies re-take their
twin's UVs. -- <src layout> <dst layout> (from hh_derelict_claude/scripts/join_fragments.py)."""

from collections import defaultdict
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
import shapely

PROJECT = Path(__file__).resolve().parents[1]
SHARED = PROJECT.parent / 'claude_shared'
REPO = PROJECT.parents[2]
sys.path.insert(0, str(SHARED))
from texture_quality import islands


def join(uv, positions, triangles):
    _, labels = np.unique(islands(uv, positions), return_inverse=True)
    by_edge = defaultdict(list)
    for face, corners in enumerate(triangles):
        for i in range(3):
            a, b = i, (i + 1) % 3
            if corners[a] > corners[b]:
                a, b = b, a
            by_edge[corners[a], corners[b]].append((face, a, b))
    neighbours = defaultdict(list)
    for sides in by_edge.values():
        if len(sides) == 2:
            a, b = sides
            neighbours[a[0]].append((a, b))
            neighbours[b[0]].append((b, a))
    area = np.linalg.norm(
        np.cross(positions[:, 1] - positions[:, 0], positions[:, 2] - positions[:, 0]), axis=1
    )
    joined = 0
    while True:
        size = np.bincount(labels)
        weight = np.bincount(labels, weights=area)
        tiny = np.flatnonzero((size > 0) & (size < 8))
        changed = False
        for label in tiny[np.argsort(-weight[tiny])]:
            members = np.flatnonzero(labels == label)
            if not len(members) or len(members) >= 8:
                continue
            seams = [(a, b) for face in members for a, b in neighbours[face] if labels[b[0]] != label]
            # Joining a large chart saves an island immediately. Prefer the longest physical seam within it.
            seams.sort(
                key=lambda edge: (
                    size[labels[edge[1][0]]],
                    np.linalg.norm(positions[edge[0][0], edge[0][1]] - positions[edge[0][0], edge[0][2]]),
                ),
                reverse=True,
            )
            moved = False
            for src, dst in seams:
                a, b = uv[src[0], list(src[1:])].view(np.complex128).ravel()
                c, d = uv[dst[0], list(dst[1:])].view(np.complex128).ravel()
                if abs(b - a) < 1e-9 or not 0.74 <= abs((d - c) / (b - a)) <= 1.35:
                    continue
                target = labels[dst[0]]
                other = shapely.union_all(shapely.polygons(uv[labels == target]))
                normalised = (uv[members].view(np.complex128)[..., 0] - a) / (b - a)
                for coordinates in (normalised, np.conjugate(normalised)):
                    proposed = c + coordinates * (d - c)
                    proposed = np.stack((proposed.real, proposed.imag), axis=-1)
                    shape = shapely.union_all(shapely.polygons(proposed))
                    if shape.intersection(other).area > 1e-13:
                        continue
                    uv[members] = proposed
                    labels[members] = target
                    size[target] += len(members)
                    size[label] = 0
                    changed = moved = True
                    joined += 1
                    break
                if moved:
                    break
        if not changed:
            break
    _, labels = np.unique(labels, return_inverse=True)
    fragment = float(area[np.bincount(labels)[labels] < 8].sum() / area.sum())
    print(f'Joined {joined} small charts, {fragment:.2%} fragmented surface before packing.', flush=True)
    return labels, fragment


def copy_twins(data):
    from scipy.spatial import cKDTree
    prim = data['primary']
    if prim.all():
        return
    xyz, uv = data['xyz'], data['uv']
    pidx = np.flatnonzero(prim)
    _, hit = cKDTree(xyz[pidx].mean(1)).query(xyz[~prim].mean(1))
    for ci, ti in zip(np.flatnonzero(~prim), pidx[hit]):
        for c in range(3):
            uv[ci, c] = uv[ti, int(np.argmin(np.linalg.norm(xyz[ti] - xyz[ci, c], axis=1)))]


def main():
    src, dst = (PROJECT / 'work' / name for name in sys.argv[1:3])
    if dst.exists():
        raise SystemExit(f'{dst.name} already exists')
    dst.mkdir()
    data = dict(np.load(src / 'layout.npz'))
    prim = data['primary']
    uv = np.asarray(data['uv'][prim], np.float64)
    labels, fragment = join(uv, data['xyz'][prim], data['tri'][prim])
    if fragment > 0.03:
        print(f'WARNING small charts cover {fragment:.2%} after joining')
    inp, out = dst / 'charts.npz', dst / 'packed.npz'
    np.savez_compressed(inp, uv=uv, island=labels)
    subprocess.run(
        [REPO / 'level_generation/projects/hesper_hive/tools/slot.sh', '4', sys.executable, '-I',
         SHARED / 'sparrow_pack.py', inp, out, '--size', '2048', '--seconds', '40', '--runs', '5', '--fill', '.70'],
        check=True,
    )
    data['uv'] = data['uv'].astype(np.float32)
    data['uv'][prim] = np.load(out)['uv']
    copy_twins(data)
    np.savez_compressed(dst / 'layout.npz', **data)
    (dst / 'rigged.blend').symlink_to(os.path.relpath(src / 'rigged.blend', dst))
    report = json.loads((src / 'layout.json').read_text())
    report.update(source=src.name, joined_small_charts=True, fragment_before_packing=fragment)
    (dst / 'layout.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
