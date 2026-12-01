"""Xeen copy (2026-12-01) of the Annud/Hag build_lods.py: tools/build_actor_lods.py (default ratios 0.5 / 0.18 / 0.06, as the
model was built; LOD2/LOD3 are replaced by the lod_repair ladder afterwards) with protected points snapped to the Blender
import (LOD-protection snap, mm9_lesserdemon_reduce_claude): every LOD0 vertex within SOLE m of the rest floor, within TOP m
of the rest top, and the corpse contact (posed within LIE m of the floor at the end of Death and in Dead).
Usage: LOD_NODE=<node> blender -b -P build_lods.py -- <lod0.glb> <out.glb>"""
import os, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / 'tools')); sys.path.insert(0, str(HERE))
from build_actor_lods import generate  # noqa: E402
import bglbio  # noqa: E402
src, dst = sys.argv[sys.argv.index('--') + 1:][:2]
NODE = os.environ['LOD_NODE']
SOLE = float(os.environ.get('SOLE', '0.006')); TOP = float(os.environ.get('TOP', '0.004')); LIE = float(os.environ.get('LIE', '0.01'))
d, b = bglbio.read(src)
ni = next(i for i, n in enumerate(d['nodes']) if n.get('name') == NODE and 'mesh' in n)
prims = bglbio.prims(d, bytes(b), d['nodes'][ni]['mesh'])
allp = np.vstack([p['POSITION'].astype(np.float64) for p in prims])
keep = [allp[allp[:, 1] < allp[:, 1].min() + SOLE], allp[allp[:, 1] > allp[:, 1].max() - TOP]]
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402
m = Model(Glb(src)); mine = [k for k, e in enumerate(m.primitives) if e['node'] == ni]
for clip in ('Death', 'Dead'):
    t = m.clip_times(clip)[-1]
    sp = m.skinned_positions(m.world(m.sample(clip, t)))
    for j, k in enumerate(mine):
        posed = sp[k][0]; rest = prims[j]['POSITION'].astype(np.float64)
        keep.append(rest[posed[:, 1] < posed[:, 1].min() + LIE])
pts = np.unique(np.vstack(keep).astype(np.float32), axis=0)
import bpy  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402
bpy.ops.import_scene.gltf(filepath=str(Path(src).resolve()))
o = bpy.data.objects[NODE]; W = [o.matrix_world @ v.co for v in o.data.vertices]
kd = KDTree(len(W)); [kd.insert(w, i) for i, w in enumerate(W)]; kd.balance()
mapped = []
for x, y, z in pts:
    co, i, dist = kd.find((float(x), float(-z), float(y)))
    if dist < 1e-4:
        mapped.append(tuple(co))
print('PROTECTED mapped', len(mapped), 'of', len(pts))
pts = list({tuple(round(c, 7) for c in p): p for p in mapped}.values())
bpy.ops.wm.read_factory_settings(use_empty=True)
print('PROTECTED points', len(pts))
generate(Path(src).resolve(), Path(dst).resolve(), NODE, ratios=(0.5, 0.18, 0.06), max_influences=4, protected_points=pts)
