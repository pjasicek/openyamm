"""The shared LOD builder without skirts, belt and the bodice's lining: blender -b -P lod1.py -- <lod0.glb> <out.glb> (same as tools/build_actor_lods.py --mesh-node M428). It welds a lining to its outer cloth where both share the hem,
and the collapse then tears both. lod1_lining.py puts the linings back as turned-round twins of the reduced cloth. (LOD2 and LOD3 are built anew by build_far.py.)"""
import sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parents[2] / 'tools'), str(P / 'scripts')]; import numpy as np, bmesh; from skirt_parts import WHOLE; import build_actor_lods as b; from mathutils.kdtree import KDTree
g = np.load(P / 'work/rig.npz'); N = [str(x) for x in g['parts']]; fp = g['part'][g['f'][:, 0]]; k = np.flatnonzero(np.isin(fp, [N.index(n) for n in WHOLE + ('Bodice_in',)])); T = g['v'][g['f'][k]]; C = T.mean(1); Q = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); Q /= np.linalg.norm(Q, axis=1)[:, None] + 1e-12
kd = KDTree(len(C)); [kd.insert(c, i) for i, c in enumerate(C)]; kd.balance(); weld = b.weld_skin_seams
def without(bm):
    bm.faces.ensure_lookup_table(); out = []
    for f in bm.faces:
        for _, i, d in kd.find_n(f.calc_center_median(), 3):
            if d < 1e-4 and f.normal.dot(Q[i].tolist()) > .5: out.append(f); break
    print('lining faces left out', len(out)); bmesh.ops.delete(bm, geom=out, context='FACES'); weld(bm)
b.weld_skin_seams = without
def held():
    """vertices that stay: open borders of bodice (front), blouse and arm bands (a gap opened beside the lacing) and eyes, nose and mouth"""
    V, f = g['v'], g['f']; pos, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = inv.ravel(); out = []; first = np.zeros(len(pos), int); first[inv[::-1]] = np.arange(len(V))[::-1]
    for n in ('Bodice', 'Chemise', 'Armband.L', 'Armband.R'):
        t = inv[f[fp == N.index(n)]]; e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); q = np.unique(u[c == 1]); out.append(q[pos[q, 1] < -.03] if n == 'Bodice' else q)
    q = np.unique(inv[f[fp == N.index('Skin')]]); x = pos[q]; out.append(q[(np.abs(x[:, 0]) < .04) & (x[:, 1] < -.06) & (x[:, 2] > 1.575) & (x[:, 2] < 1.69)]); q = np.unique(np.concatenate(out))
    W = g['w']; same = np.ones(len(pos), bool); np.logical_and.at(same, inv, (np.abs(W - W[first[inv]]).reshape(len(V), -1).max(1) < 1e-6)); q = q[same[q]]; print('vertices held', len(q)); return [tuple(map(float, V[first[i]])) for i in q]
a = sys.argv[sys.argv.index('--') + 1:]; b.generate(Path(a[0]), Path(a[1]), 'M428', ratios=(.445, .18, .06), protected_points=held())
