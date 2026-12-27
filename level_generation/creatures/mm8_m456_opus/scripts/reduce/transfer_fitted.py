"""transfer_fitted.py <moved.npz> <built.glb> <node> <unwrap dir>: lod_repair_claude/transfer_textures.py for levels whose vertices were moved onto LOD0 (lods.py, LOD_FIT). It finds the part of a triangle by the place of its corner, which must be a vertex of LOD0:
the moved places (Y) are turned back into the old ones (X) for that question only. The nearest faces are then looked up among the triangle's own part (else the mail deep under the belt took the belt's colour)."""
import sys; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'lod_repair_claude/scripts')); import transfer_textures as t; from scipy.spatial import cKDTree
z = np.load(sys.argv.pop(1)); back = cKDTree(z['Y']); X = z['X']; pieces, raster = t.pieces, t.rasterize; S = {}
def pieces_(p, f): S['face'], S['point'] = pieces(p, f); S['first'] = np.unique(p.astype(np.float32), axis=0, return_index=True)[1]; return S['face'], S['point']
def raster_(uv, size):
    r = raster(uv, size); S['tri'], S['at'] = r[0], 0; return r      # the last call before the chunks is the level's own
class Tree(cKDTree):
    def query(s, p, k=1, **q):
        if k == 1: d, i = back.query(p); assert d.max() < 1e-5, d.max(); r = super().query(X[i]); S['own'] = S['point'][S['first'][r[1]]]; return r
        pc = S['own'][S['tri'][S['at']:S['at'] + len(p)]]; S['at'] += len(p); out = np.zeros((len(p), k), int)
        for n in np.unique(pc): f = np.flatnonzero(S['face'] == n); m = pc == n; i = cKDTree(s.data[f]).query(p[m], k=min(k, len(f)))[1].reshape(m.sum(), -1); out[m] = f[np.pad(i, ((0, 0), (0, k - i.shape[1])), mode='edge')]
        return None, out
t.pieces, t.rasterize, t.cKDTree = pieces_, raster_, Tree; t.main()
