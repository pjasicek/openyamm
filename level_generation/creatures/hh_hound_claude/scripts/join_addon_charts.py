"""Unfold each collar spike's small chart across its shared mesh edge, then pack the shared accessories atlas."""
from collections import defaultdict
from pathlib import Path
import json
import subprocess
import sys

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from scipy.spatial import cKDTree

project = Path(__file__).resolve().parents[1]
shared = project.parent / 'claude_shared'
sys.path[:0] = [str(shared), str(project.parent / 'hh_kreegan_claude/scripts')]
from glb import Glb
from texture_quality import islands

work = project / 'work'
d = np.load(work / 'addons_layout.npz')
uv = d['uv'].copy()
pos = d['xyz'].copy()
pos[..., 0] += d['part'][:, None] * .8
keys = np.rint(pos * 100000).astype(int)
labels = islands(uv, pos)
area = np.linalg.norm(np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0]), axis=1) / 2
edges = defaultdict(list)
for i, tri in enumerate(keys):
    for j in range(3):
        a, b = tuple(tri[j]), tuple(tri[(j+1) % 3])
        edge = tuple(sorted((a, b)))
        if a != b:
            edges[edge].append((i, (j, (j+1) % 3) if edge[0] == a else ((j+1) % 3, j)))
links = [pair for pair in edges.values() if len(pair) == 2]

def shape(tris):
    return unary_union([Polygon(tri).buffer(0) for tri in tris])

while True:
    ids, counts = np.unique(labels, return_counts=True)
    small = [key for key, count in zip(ids, counts) if count < 8]
    fraction = sum(area[labels == key].sum() for key in small) / area.sum()
    print('FRAGMENT', round(float(fraction*100), 3), flush=True)
    if fraction <= .027:
        break
    merged = False
    for key in sorted(small, key=lambda k: -area[labels == k].sum()):
        selected = labels == key
        for left, right in links:
            a, ai = left
            b, bi = right
            if labels[a] != key:
                a, ai, b, bi = b, bi, a, ai
            if labels[a] != key or labels[b] == key:
                continue
            ca, cb = uv[a, list(ai)] @ [1, 1j], uv[b, list(bi)] @ [1, 1j]
            for reflect in (False, True):
                starts = ca.conjugate() if reflect else ca
                if abs(starts[1]-starts[0]) < 1e-8:
                    continue
                factor = (cb[1]-cb[0]) / (starts[1]-starts[0])
                if not .85 <= abs(factor) <= 1.2:
                    continue
                points = uv[selected] @ [1, 1j]
                if reflect:
                    points = points.conjugate()
                moved = (points - starts[0])*factor + cb[0]
                coords = np.stack((moved.real, moved.imag), axis=-1)
                added = shape(coords)
                adjacent = shape(uv[labels == labels[b]])
                if added.intersection(adjacent).area > added.area * 1e-6:
                    continue
                uv[selected] = coords
                labels[selected] = labels[b]
                merged = True
                break
            if merged:
                break
        if merged:
            break
    if not merged:
        raise ValueError(f'No valid shared-edge unfolding; {fraction:.2%} remains')
source = work / 'addons_join_input.npz'
target = work / 'addons_join_result.npz'
previous = np.load(source) if source.is_file() and target.is_file() else None
if previous is None or not (np.array_equal(previous['uv'], uv) and np.array_equal(previous['island'], labels)):
    np.savez(source, uv=uv, island=labels)
    subprocess.run([sys.executable, shared / 'sparrow_pack.py', source, target, '--size','1024','--seconds','30',
                    '--runs','3','--fill','.72'], check=True)
packed = np.load(target)['uv']
np.savez(work / 'addons_final.npz', xyz=d['xyz'], uv=packed, part=d['part'], names=d['names'])
source_glb = project / 'texturing/addons_upload.glb'
model = Glb(source_glb)
pr = model.doc['meshes'][0]['primitives'][0]
indices = model.accessor(pr['indices']).astype(int).reshape(-1,3)
position = model.accessor(pr['attributes']['POSITION'])
source_tri = position[indices]
error, matches = cKDTree(pos.mean(1)).query(source_tri.mean(1))
if error.max() > 1e-6 or len(set(matches)) != len(matches):
    raise ValueError('Static upload changed relative to the packed accessory geometry')
new_uv = np.zeros_like(model.accessor(pr['attributes']['TEXCOORD_0']))
wanted = []
for ids, tri, n in zip(indices, source_tri, matches):
    orders = np.linalg.norm(tri[:, None] - pos[n], axis=2)
    if orders.min(1).max() > 1e-6:
        raise ValueError('A static accessory triangle no longer matches its source')
    order = orders.argmin(axis=1)
    new_uv[ids] = packed[n, order]
    wanted.append(packed[n, order])
if not np.allclose(new_uv[indices], wanted, atol=1e-6):
    raise ValueError('Collar paint requires an extra seam')
model.set_accessor(pr['attributes']['TEXCOORD_0'], new_uv)
model.save(project / 'texturing/addons_final_upload.glb')
