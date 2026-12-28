"""head_src.py (gltf_venv): the installed skull's sources, read only -> work/head/src.npz: st_* the fine Smart Topology skull (loose parts), tp_* the textured 2,416-triangle skull with its UVs; both in our axes (z up, face to -y, metres of the installed model)"""
import numpy as np, pygltflib
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from pathlib import Path
P = Path(__file__).resolve().parents[1]; C = P.parent
def load(f):
    g = pygltflib.GLTF2().load(str(f)); b = g.binary_blob(); V, F, U = [], [], []; n = 0
    def acc(i):
        a = g.accessors[i]; v = g.bufferViews[a.bufferView]; t = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}[a.componentType]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a.type]; o = (v.byteOffset or 0) + (a.byteOffset or 0); return np.frombuffer(b, t, a.count * k, o).reshape(a.count, k)
    for nd in g.nodes:
        if nd.mesh is None: continue
        M = np.eye(4); 
        if nd.matrix: M = np.array(nd.matrix).reshape(4, 4).T
        if nd.scale: M[:3, :3] *= np.array(nd.scale)
        if nd.translation: M[:3, 3] = nd.translation
        for p in g.meshes[nd.mesh].primitives: v = acc(p.attributes.POSITION).astype(float); V.append(v @ M[:3, :3].T + M[:3, 3]); F.append(acc(p.indices).reshape(-1, 3).astype(int) + n); U.append(acc(p.attributes.TEXCOORD_0).astype(float) if p.attributes.TEXCOORD_0 is not None else np.zeros((len(v), 2))); n += len(v)
    return np.vstack(V), np.vstack(F), np.vstack(U)
ax = lambda v: np.c_[v[:, 0], -v[:, 2], v[:, 1]]
def parts(v, f):
    i, g = np.unique(np.round(v, 6), axis=0, return_inverse=True); g = g.ravel()[f]; e = np.vstack([g[:, :2], g[:, 1:]]); return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(i),) * 2), False)[1][g[:, 0]]
if __name__ == '__main__':
    o = {}
    for k, f in (('st', C / 'mm6_ske_claude/meshy/skull_smart_topology_v1/model_urls_glb.glb'), ('tp', C / 'mm6_ske_texpass_claude/meshy/head_retexture_v1/model_urls_glb.glb'), ('up', C / 'mm6_ske_texpass_claude/texturing/uv_v2_head_upload.glb')):
        v, f, u = load(f); v = ax(v); c = parts(v, f); o.update({k + '_v': v, k + '_f': f, k + '_u': u, k + '_c': c}); n = np.bincount(c); print(k, len(v), len(f), 'parts', len(n), 'box', v.min(0).round(3), v.max(0).round(3))
        for j in np.argsort(-n)[:44]: x = v[f[c == j]].reshape(-1, 3); print('   ', j, n[j], x.min(0).round(3), x.max(0).round(3))
    np.savez(P / 'work/head/src.npz', **o)
