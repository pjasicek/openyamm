"""T2R face graft, LOD1: the LOD0 face (work/face_graft.npz, made by face_graft.py) reduced by Monk_LOD1's own ratio
to LOD0 (3,804 / 7,047) with decimate.py (outline kept, vertices a subset of the LOD0 face's: same place, same
100 % B_Head), checked in the bind pose against the base's Monk_LOD1 (hood and plate labelled by
face_lod1_labels.py), saved as work/face_graft_lod1.npz and, with --write, appended to the Monk_LOD1 primitive of
work/source_mm6_mnk1.glb (rewritten in place; refused unless that primitive is still the base's).
Usage: face_lod1.py [--target N] [--write]"""
import argparse
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import facelib as fl  # noqa: E402
from decimate import decimate  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
BASE = HERE / 'base' / 'mm6_mnk1.glb'
SRC = HERE / 'work' / 'source_mm6_mnk1.glb'
ap = argparse.ArgumentParser()
ap.add_argument('--target', type=int, default=0, help='triangles (default: LOD0 face x LOD1/LOD0 ratio)')
ap.add_argument('--write', action='store_true')
a = ap.parse_args()

f = np.load(HERE / 'work' / 'face_graft.npz')
bg = Glb(BASE)
mi = [i for i, m in enumerate(bg.doc['meshes']) if m['name'] == 'Monk_LOD1'][0]
n_lod0 = bg.doc['accessors'][bg.doc['meshes'][0]['primitives'][0]['indices']]['count'] // 3
pr1 = bg.doc['meshes'][mi]['primitives'][0]
n_lod1 = bg.doc['accessors'][pr1['indices']]['count'] // 3
target = a.target or int(round(len(f['T']) * n_lod1 / n_lod0))
FV, FN, FUV, FT = decimate(f['V'], f['N'], f['UV'], f['T'], target)
V1 = bg.accessor(pr1['attributes']['POSITION']).astype(float)
T1 = bg.accessor(pr1['indices']).reshape(-1, 3).astype(np.int64)
pl = np.load(HERE / 'work' / 'face_piece_labels_lod1.npy')
d_hood, _ = fl.min_dist(FV, V1, T1[pl == 7])
d_plate, _ = fl.min_dist(FV, V1, T1[pl == 8])
d_rest, _ = fl.min_dist(FV, V1, T1[(pl != 7) & (pl != 8)])
hits = fl.intersections(FV, FT, V1, T1[pl != 8])
# the LOD1 face's vertices are LOD0 face vertices: check that
lod0_keys = {tuple(v) for v in f['V'].round(7)}
subset = all(tuple(v) in lod0_keys for v in FV.round(7))
print(f'LOD1 face: {len(FT)} triangles (LOD0 face {len(f["T"])}, ratio {n_lod1}/{n_lod0} = {n_lod1 / n_lod0:.3f}), '
      f'{len(FV)} vertices, all LOD0 face vertices: {subset}')
print(f'bind vs Monk_LOD1: hood {d_hood.min() * 1000:.2f} mm, plate {d_plate.min() * 1000:.2f} mm, rest '
      f'{d_rest.min() * 1000:.2f} mm, crossings {hits}')
np.savez(HERE / 'work' / 'face_graft_lod1.npz', V=FV, N=FN, UV=FUV, T=FT, target=target)

if a.write:
    g = Glb(SRC)
    d = g.doc
    pr = d['meshes'][mi]['primitives'][0]
    at = pr['attributes']
    for key in at:
        if not np.array_equal(g.accessor(at[key]), bg.accessor(pr1['attributes'][key])):
            sys.exit(f'Monk_LOD1 {key} of {SRC.name} is not the base\'s (already grafted?); re-run face_graft.py --write')
    names = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]
    n0 = d['accessors'][at['POSITION']]['count']
    nf = len(FV)
    J0 = np.zeros((nf, 4), np.uint8)
    J0[:, 0] = names.index('B_Head')
    W0 = np.zeros((nf, 4), np.float32)
    W0[:, 0] = 1.0
    new = {'POSITION': FV, 'NORMAL': FN, 'TEXCOORD_0': FUV, 'JOINTS_0': J0, 'WEIGHTS_0': W0,
           'JOINTS_1': np.zeros((nf, 4), np.uint8), 'WEIGHTS_1': np.zeros((nf, 4), np.float32)}
    assert set(new) == set(at), (sorted(at), sorted(new))
    for key, arr in new.items():
        old = g.accessor(at[key])
        g.set_accessor(at[key], np.concatenate([old, np.asarray(arr).astype(old.dtype)]))
    idx = g.accessor(pr['indices']).reshape(-1, 3)
    g.set_accessor(pr['indices'], np.concatenate([idx, FT + n0]).reshape(-1).astype(idx.dtype))
    tmp = SRC.with_suffix('.tmp.glb')
    g.save(tmp)
    os.replace(tmp, SRC)
    print('wrote', SRC, 'Monk_LOD1 tris', len(idx) + len(FT), 'verts', n0 + nf)
