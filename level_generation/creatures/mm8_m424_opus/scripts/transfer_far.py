"""lod_repair_claude/scripts/transfer_textures.py (same arguments): a far texel reads only LOD0 triangles of its own part, never the inner shell of thin cloth, and no surface that lies in deep shade."""
import struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import transfer_textures as t, farparts as p
ids = {n: i for i, n in enumerate(np.unique(p.fp))}; vb = np.empty(len(p.V), object); vb[p.F.ravel()] = np.repeat(p.fp, 3); vt = cKDTree(p.V[np.unique(p.F)]); vu = np.unique(p.F); HIDE = p.IN.copy()
# surfaces in deep shade at LOD0 (trousers inside the boot cuff, neck inside the collar, vest under the shoulder caps) come into view on the coarse shape: they must not lend their dark paint
dark = p.light() < np.where(np.isin(p.fp, ['Skin', 'Hair']), .35, .5)
for n in np.unique(p.fp):
    m = p.fp == n; k = m & dark & ~p.IN
    if n.startswith('Eye') or k.sum() > .6 * (m & ~p.IN).sum(): continue
    HIDE |= k; print('left out, dark', n, int(k.sum()), 'of', int(m.sum()))
# the cut edges of the stiff borders are grey and turned aside: on the coarse shape, whose border runs a few mm elsewhere, they gave grey blotches with a wrong normal
c_ = np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]]); n_ = c_ / np.maximum(np.linalg.norm(c_, axis=1, keepdims=True), 1e-12)
for n in ('Lapel', 'Skirt_band', 'Collar'):
    k = np.flatnonzero((p.fp == n) & ~p.IN); x_ = p.CEN[k]; m_ = np.stack([c_[k[j]].sum(0) for j in cKDTree(x_).query_ball_point(x_, .03)]); m_ /= np.linalg.norm(m_, axis=1, keepdims=True); e_ = k[(m_ * n_[k]).sum(1) < .6]; HIDE[e_] = True; print('left out, cut edge', n, len(e_), 'of', len(k))
w_ = np.random.default_rng(1).dirichlet([1, 1, 1], 40); s_ = lambda k: np.einsum('kc,fcx->fkx', w_, p.V[p.F[k]]); po = np.flatnonzero(np.char.startswith(p.fp.astype(str), 'Pocket')); tr = np.flatnonzero(p.fp == 'Trousers'); q_ = cKDTree(s_(po).reshape(-1, 3)).query(s_(tr).reshape(-1, 3))[0].reshape(len(tr), -1).min(1); HIDE[tr[q_ < .022]] = True; print('left out, trousers under the pocket', int((q_ < .022).sum()))      # its shade is baked into the cloth; LOD3 has no pocket
def pieces(positions, faces): return np.array([ids[x] for x in p.far(positions.astype(float), faces)]), np.array([ids[x] for x in vb[vu[vt.query(positions)[1]]]])
t.pieces = pieces; read = t.read_glb
def read_glb(path):
    d, b = read(path); b = bytearray(b); node = next(n for n in d['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n)
    for q in d['meshes'][node['mesh']]['primitives']:
        f = t.source_faces(d, b, q); keep = ~HIDE[p.label(t.floats(d, b, q['attributes']['POSITION']).astype(float), f)]; x = f[keep].astype('<u4').tobytes(); b.extend(b'\0' * (-len(b) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=len(x))); b.extend(x); d['accessors'].append(dict(bufferView=len(d['bufferViews']) - 1, componentType=5125, count=int(keep.sum()) * 3, type='SCALAR')); q['indices'] = len(d['accessors']) - 1; print('SOURCE triangles', len(f), '->', int(keep.sum()))
    return d, bytes(b)
# the shared search takes the nearest triangles of any garment and only then looks at the part: with the hidden and dark surfaces gone 6 % of the texels found none of their own. Here each texel searches its own part only
class Tree:
    kind = 0; faces = None; far = None; tri = None; at = 0
    def __init__(self, x):
        Tree.kind ^= 1; self.points = Tree.kind == 1; self.t = cKDTree(x)
        if not self.points: Tree.at = 0; self.sub = {n: (np.flatnonzero(Tree.faces == n), cKDTree(x[Tree.faces == n])) for n in np.unique(Tree.faces)}
    def query(self, q, k=1):
        if self.points: Tree.far = np.array([ids[v] for v in vb[vu[vt.query(q)[1]]]]); return self.t.query(q, k=k)
        part = Tree.far[Tree.tri[Tree.at:Tree.at + len(q)]]; Tree.at += len(q); assert len(part) == len(q); out = np.zeros((len(q), k), int)
        for n in np.unique(part):
            m = part == n
            if n not in self.sub: out[m] = self.t.query(q[m], k=k)[1]; print('NO SOURCE for part', n); continue
            i, tr = self.sub[n]; kk = min(k, len(i)); r = tr.query(q[m], k=kk)[1].reshape(m.sum(), kk); out[m] = i[np.pad(r, ((0, 0), (0, k - kk)), mode='edge')]
        return None, out
plain = t.pieces; ras = t.rasterize
def pieces2(x, f): r = plain(x, f); Tree.faces = r[0]; return r
def rasterize(*a): r = ras(*a); Tree.tri = r[0]; return r
t.pieces, t.rasterize, t.cKDTree = pieces2, rasterize, Tree
t.read_glb = read_glb; t.main()
