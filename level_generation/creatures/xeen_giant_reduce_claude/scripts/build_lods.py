"""LOD1 (and the provisional LOD2/LOD3 that lodrepair replaces) by tools/build_actor_lods.py at its default ratios and influences (8), as
the creature project built them, with protected points (MM8 batch lesson; Imp copy mm9_imp_reduce_claude/scripts/build_lods.py,
generic): the rest-pose extremes along each axis (TIPS per side: wing tips, cap top, eye bottom), the top (within TOP m) and the
corpse's floor contact (vertices posed within LIE m of the floor at the end of Death and in Dead). Each point is snapped to the
nearest imported vertex first (the Lesser Demon trap: Blender's import moves vertices by ~1e-5 m, build_actor_lods matches to
1e-5 m). Usage: blender -b -P build_lods.py -- <lod0.glb> <out.glb>"""
import os, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / 'tools')); sys.path.insert(0, str(HERE))
from build_actor_lods import generate  # noqa: E402
import glbpack as G, bglbio  # noqa: E402
from cfg import NODE  # noqa: E402
src, dst = sys.argv[sys.argv.index('--') + 1:][:2]
TOP = float(os.environ.get('TOP', '0.004')); LIE = float(os.environ.get('LIE', '0.01')); TIPS = int(os.environ.get('TIPS', '3'))
SOLE = float(os.environ.get('SOLE', '0'))
d, b = G.read(src)
node = next(n for n in d['nodes'] if n.get('name') == NODE and 'mesh' in n)
prims = bglbio.prims(d, bytes(b), node['mesh'])
X = np.vstack([p['POSITION'].astype(np.float64) for p in prims])
keep = [X[X[:, 1] > X[:, 1].max() - TOP]]
if SOLE > 0:
    keep.append(X[X[:, 1] < X[:, 1].min() + SOLE])
for ax in range(3):
    o = np.argsort(X[:, ax]); keep += [X[o[:TIPS]], X[o[-TIPS:]]]
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402
m = Model(Glb(src))
for clip in ('Death', 'Dead'):
    if clip not in m.clips:
        continue
    t = m.clip_times(clip)[-1]
    for k, (posed, _) in enumerate(m.skinned_positions(m.world(m.sample(clip, t)))[:len(prims)]):
        keep.append(prims[k]['POSITION'].astype(np.float64)[posed[:, 1] < posed[:, 1].min() + LIE])
extra = HERE.parent / 'work' / 'lod_tips.npy'
if extra.exists():
    keep.append(np.load(extra)); print('TIP file points', len(keep[-1]))
pts = np.unique(np.vstack(keep).astype(np.float32), axis=0)
import bpy  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402
bpy.ops.import_scene.gltf(filepath=str(Path(src).resolve()))
o = bpy.data.objects[NODE]; Wv = [o.matrix_world @ v.co for v in o.data.vertices]
kd = KDTree(len(Wv)); [kd.insert(w, i) for i, w in enumerate(Wv)]; kd.balance()
mapped = []; worst = 0.0
for x, y, z in pts:
    co, i, dist = kd.find((float(x), float(-z), float(y)))
    if dist < 1e-4:
        mapped.append(tuple(co)); worst = max(worst, dist)
print('PROTECTED mapped', len(mapped), 'of', len(pts), 'worst offset', worst)
pts = list({tuple(round(c, 7) for c in p): p for p in mapped}.values())
bpy.ops.wm.read_factory_settings(use_empty=True)
print('PROTECTED points', len(pts))
generate(Path(src).resolve(), Path(dst).resolve(), NODE, max_influences=int(os.environ.get("MAXINF", "8")), protected_points=pts)   # the CLI default (8), as the project built it
