"""tools/build_actor_lods.py (same arguments) with a weld that keeps cloth and lining apart. The shared weld joins every pair of vertices at the same place with the same weights: at a hem that is
the cloth, its cut edge and its lining. The collapse then slid the lining's UVs and averaged normals round to the outside: dark hems, caps and boot cuffs at LOD1. Here only vertices whose own
surfaces face the same way (within 60 degrees) are joined, which still closes every UV seam inside a cloth."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'tools')); import build_actor_lods as b
def weld(bm):
    import bmesh
    bm.normal_update(); deform = bm.verts.layers.deform.active; at = {}
    for v in bm.verts:
        w = tuple(sorted((j, round(x, 6)) for j, x in v[deform].items() if x > 0)) if deform else (); at.setdefault((w, tuple(round(c * 1e5) for c in v.co)), []).append(v)
    to = {}
    for group in at.values():
        heads = []
        for v in group:
            h = next((h for h in heads if h.normal.dot(v.normal) > .5), None)
            if h is None: heads.append(v)
            else: to[v] = h
    n = len(bm.verts); sheets = len(at); bmesh.ops.weld_verts(bm, targetmap=to); print('WELD', n, '->', len(bm.verts), 'vertices at', sheets, 'places')
b.weld_skin_seams = weld
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; src, dst = Path(a[0]).resolve(), Path(a[1]).resolve(); dst.parent.mkdir(parents=True, exist_ok=True)
    # belt, skirt band, lapels and collar are thin plates of few triangles: the collapse pulled corners of the front onto the cut edge (dents, dark ticks). They stay as they are at LOD0.
    import numpy as np; g = np.load(Path(__file__).resolve().parents[1] / 'work/frozen/rig.npz'); n = np.array([str(x) for x in g['parts']])[g['part'][g['f'][:, 0]]]; v = g['v'][np.unique(g['f'][np.isin(n, ['Belt', 'Skirt_band', 'Lapel', 'Collar'])])]
    # the trousers' chart borders too: the collapse pushed triangles 12 texels over the border, onto the vest's dye in the next chart (a coloured speck on the thigh)
    q = np.load(Path(__file__).resolve().parents[1] / 'work/frozen/geo_Body.npz'); t = n[q['fid']] == 'Trousers'; X = q['v'][q['f'][t]].reshape(-1, 3); U = q['uv'][t].reshape(-1, 2); k = np.unique(X.round(5), axis=0, return_inverse=True)[1].reshape(-1); span = np.zeros((k.max() + 1, 2)); lo = span + 9; hi = span - 9; np.minimum.at(lo, k, U); np.maximum.at(hi, k, U); seam = np.linalg.norm(hi - lo, axis=1)[k] > 1e-4; v = np.r_[v, np.unique(X[seam], axis=0)]; print('trouser seam points', len(np.unique(X[seam].round(5), axis=0)))
    v = v[np.unique(np.round(v, 5), axis=0, return_index=True)[1]]; print('KEPT points', len(v)); b.generate(src, dst, a[a.index('--mesh-node') + 1], ratios=(.53, .18, .06), protected_points=[tuple(map(float, x)) for x in v])
