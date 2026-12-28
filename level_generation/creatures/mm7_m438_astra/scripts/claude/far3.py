"""far3.py [--shape-only]: LOD1 to LOD3 and the four shadow meshes of the zombie, and LOD1 to LOD3 of the severed forearm, all from the near model (body3.npz, club3.npz).
Every open edge is closed first: tears, hems and waist of the trousers get lids (clothgate.py's idea), the turned-in lining and the skin patches behind the tears go; a far level can then never show a hole. One collapse over the whole body with more weight on head,
hands and joints; what is smaller than a pixel at a level is left out and painted onto the surface below. Weights and normals come from the nearest point of the same piece of the near model; colour, cloth mask and gloss are read there too (own small sheet per level).
Shadow meshes lie 2 mm inside. Output work/far/*.npz and textures_claude/Far*.png; tx_export.py puts them into the files."""
import sys; A_ = sys.argv[1:]; sys.argv = sys.argv[:1]
from strip import *
from bvh import Tree
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.ndimage import map_coordinates
from collections import Counter
from PIL import Image
for lib in ('meshlab', 'xatlas'): sys.path.extend(map(str, (P.parent / 'claude_shared' / (lib + '_venv') / 'lib').glob('python*/site-packages')))
import pymeshlab as ml, xatlas
import clothgate as cg
from tx import F2, raster
OUTD = W / 'far'; OUTD.mkdir(exist_ok=True); TX = P / 'textures_claude'
def weld(v, f): q = np.unique(np.round(v, 2), axis=0, return_inverse=True)[1].ravel(); p = np.zeros((q.max() + 1, 3)); p[q] = v; t = q[f]; ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2]); return p, t, ok
def comps(f, n): return connected_components(coo_matrix((np.ones(3 * len(f)), (f.ravel(), np.roll(f, -1, 1).ravel())), (n, n)), False)[1]
def closed(v, f):
    """closed1 until nothing is open: strands that cross a tear make edges that branch."""
    al = np.zeros((0, 3), int)
    for _ in range(8):
        a = closed1(v, np.vstack([f, al]))
        if not len(a): break
        al = np.vstack([al, a])
    return al
def closed1(v, f):
    """Closes every open edge loop with triangles; returns the added ones."""
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); s = set(map(tuple, e.tolist())); nx = {}
    for a, b in e.tolist():
        if (b, a) not in s: nx.setdefault(b, []).append(a)          # walked the other way round
    add = []
    while nx:
        a = next(iter(nx)); lp = [a]
        while True:
            c = nx.get(lp[-1])
            if not c: break
            b = c.pop()
            if not c: del nx[lp[-1]]
            if b in lp: lp = lp[lp.index(b):]; break
            lp.append(b)
        if len(lp) < 3: continue
        X = v[lp]; n_ = sum(np.cross(X[i], X[(i + 1) % len(X)]) for i in range(len(X))); n_ = n_ / max(np.linalg.norm(n_), 1e-9); u = unit(np.cross(n_, [1., .2, .1])[None])[0]; w = np.cross(n_, u); add += [[lp[i] for i in t] for t in cg.ear(np.c_[X @ u, X @ w])]
    return np.array(add, int).reshape(-1, 3)
def qem(v, f, target, q):
    ms = ml.MeshSet(); ms.add_mesh(ml.Mesh(v, f, v_scalar_array=q.astype(float))); ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target), qualitythr=.3, preservenormal=True, preservetopology=True, optimalplacement=True, planarquadric=True, planarweight=.002, qualityweight=True); m = ms.current_mesh(); return m.vertex_matrix(), m.face_matrix().astype(int)
def low_ring(s, k, step):
    """The belt as a tube with three corners, every step-th section, a little thicker so that it keeps its width."""
    r = np.flatnonzero(s.pt == 'Rope').reshape(-1, 5); X = s.v[r][::step]; c = X.mean(1, keepdims=True); X = c + (X[:, [0, 2, 3]] - c) * (1.3 if step < 3 else 1.9); m = len(X); f = []
    for i in range(m):
        for a in range(3): A, B, C_, D = i * 3 + a, i * 3 + (a + 1) % 3, (i + 1) % m * 3 + (a + 1) % 3, (i + 1) % m * 3 + a; f += [[A, B, C_], [A, C_, D]]
    v = X.reshape(-1, 3); f = np.array(f); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); o = v[f].mean(1) - np.repeat(c[:, 0], 6, 0)
    return v, f if (fn * o).sum() > 0 else f[:, ::-1].copy()
def vnorm(v, f): n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); o = np.zeros_like(v); [np.add.at(o, f[:, a], n) for a in range(3)]; return unit(o)
SM = {0: 'Head', 1: 'Body', 2: 'Arm'}; TEX = {(k, m): np.asarray(Image.open(TX / f'{n}_{m}.png').convert('RGB' if m != 'Mask' else 'L'), float) for k, n in SM.items() for m in ('Base', 'Mask', 'ORM') if (TX / f'{n}_{m}.png').exists()}
class Near:
    def __init__(s, g, extra=None):
        s.v = g['v'].astype(float) * 1000; s.f = g['f'].astype(int); s.n = unit(g['n'].astype(float)); s.uv = g['uv']; s.sh = g['sheet']; s.pt = g['part'].astype(str); s.lin = g['lin'] if 'lin' in g else np.zeros(len(s.f), bool); s.W = np.zeros((len(s.v), len(NAMES))); [np.add.at(s.W, (np.arange(len(s.v)), g['j'][:, a].astype(int)), g['w'][:, a]) for a in range(g['j'].shape[1])]
        pf = s.pt[s.f[:, 0]]; keep = np.flatnonzero(~s.lin & (pf != 'Wounds')); p, t, ok = weld(s.v, s.f[keep]); s.src = keep[ok]; s.p, s.t = p, t[ok]; add = closed(s.p, s.t); s.lid = np.r_[np.zeros(len(s.t), bool), np.ones(len(add), bool)]; s.T = np.vstack([s.t, add]); s.c = comps(s.T, len(p)); s.fc = s.c[s.T[:, 0]]; s.name = {k: Counter(pf[s.src[s.fc[:len(s.src)] == k]].tolist()).most_common(1)[0][0] for k in np.unique(s.fc)}; s.parts = {k: set(pf[s.src[s.fc[:len(s.src)] == k]].tolist()) for k in s.name}; s.dark = np.flatnonzero(s.lin | (pf == 'Wounds')); print('pieces', len(s.name), 'triangles', len(s.t), 'lids', len(add), Counter(s.name.values()))
    def level(s, target, drop, wq, uvsize, name, inset=0., tube=0):
        kc = [k for k in s.name if not drop(s.name[k])]; ring = [k for k in kc if s.name[k] == 'Rope'] if tube else []; m = np.isin(s.fc, [k for k in kc if k not in ring]); u, inv = np.unique(s.T[m], return_inverse=True); vn_ = np.empty(len(s.p), 'U16'); vn_[s.T.ravel()] = np.repeat([s.name[k] for k in s.fc], 3); q_ = wq(s.p[u]) * np.where(vn_[u] == 'Knot', 2.2, np.where(np.isin(vn_[u], ['Stump splinters', 'Shins']), 1.8, 1)); TB = [low_ring(s, k, tube) for k in ring]; v, f = qem(s.p[u], inv.reshape(-1, 3), target - sum(len(b_[1]) for b_ in TB), q_);
        for b_ in TB: f = np.vstack([f, b_[1] + len(v)]); v = np.vstack([v, b_[0]])
        c = comps(f, len(v)); own = np.zeros(len(f), int); J = np.zeros((len(v), len(NAMES))); N = np.zeros((len(v), 3)); lab = np.zeros(len(v), 'U16'); trees = {k: Tree(s.p, s.T[s.fc == k]) for k in kc}; full = Tree(s.v, s.f[s.src])
        for k_ in np.unique(c[f[:, 0]]):
            vi = np.flatnonzero(c == k_); d = {k: trees[k].near(v[vi], 200.)[0].mean() for k in kc}; k = min(d, key=d.get); own[c[f[:, 0]] == k_] = k; sf = s.src[s.fc[:len(s.src)] == k]; d_, i, _, w, _ = Tree(s.v, s.f[sf]).near(v[vi], 400.); t = s.f[sf][i]; J[vi] = (s.W[t] * w[:, :, None]).sum(1); N[vi] = unit((s.n[t] * w[:, :, None]).sum(1)); lab[vi] = s.pt[t[np.arange(len(t)), w.argmax(1)]]
        gn = vnorm(v, f); N = np.where(((N * gn).sum(1) > 0)[:, None], N * .69 + gn * .31, gn); N = unit(N)
        if inset: v = v - gn * inset
        o = np.argsort(-J, 1)[:, :4]; w = np.take_along_axis(J, o, 1); w = w / np.maximum(w.sum(1, keepdims=True), 1e-9); g = dict(v=(v / 1000).astype('f4'), n=N.astype('f4'), f=f, j=o, w=w.astype('f4'), part=lab); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ed = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); cnt = np.unique(ed, axis=0, return_counts=True)[1]
        print(f'{name:12s} {len(f):5d} triangles, pieces {len(np.unique(own))}, open edges {int((cnt == 1).sum())}, flat triangles {int((np.linalg.norm(fn, axis=1) < 1e-3).sum())}', flush=True)
        if uvsize:
            at = xatlas.Atlas(); at.add_mesh(v.astype('f4'), f.astype('u4')); po = xatlas.PackOptions(); po.resolution = uvsize; po.padding = 3; po.rotate_charts = True; po.bruteForce = True; at.generate(pack_options=po); vi, ix, uv = at[0]; assert np.array_equal(vi[ix], f); g['uv'] = uv[ix]; s.paint(g, v, own, gn, set(s.name) - set(kc), trees, uvsize, name)
        np.savez(OUTD / f'{name}.npz', **g); return g
    def paint(s, g, v, own, gn, gone, trees, S, name):
        f = g['f']; K = 2; uv = g['uv'] * S * K; q = np.c_[uv.reshape(-1, 2), np.ones(len(f) * 3)]; idx, bc, _ = raster(q, np.arange(len(q)).reshape(-1, 3), S * K, True); y, x = np.nonzero(idx >= 0); t = idx[y, x]; b = bc[y, x].astype(float); X = np.einsum('ij,ijk->ik', b, v[f[t]]); NN = unit(np.einsum('ij,ijk->ik', b, gn[f[t]])); face = np.full(len(X), -1); bw = np.zeros((len(X), 3))
        for k in np.unique(own):
            i = np.flatnonzero(own[t] == k); tf = np.flatnonzero(s.fc == k); _, h, cp, _, _ = trees[k].near(X[i], 400.); li = s.lid[tf[h]]; sf = s.src[s.fc[:len(s.src)] == k]
            for m_, set_ in ((~li, sf), (li, s.dark if len(s.dark) else sf)):          # over a lid the look into the tear or the hem is painted
                if m_.any(): _, a, _, w, _ = Tree(s.v, s.f[set_]).near(X[i[m_]], 400.); face[i[m_]] = set_[a]; bw[i[m_]] = w
        if gone:          # what is left out is painted onto the surface below it
            sf = s.src[np.isin(s.fc[:len(s.src)], list(gone))]; d, a, cp, w, _ = Tree(s.v, s.f[sf]).near(X + NN * 5, 60.); ok = (d < 16) & (((cp - X) * NN).sum(1) > -6); lat = np.linalg.norm((cp - X) - ((cp - X) * NN).sum(1)[:, None] * NN, axis=1); ok &= lat < 2.5; face[ok] = sf[a[ok]]; bw[ok] = w[ok]
        UV = (s.uv[face] * bw[:, :, None]).sum(1); sh = s.sh[face]
        for m in ('Base', 'Mask', 'ORM'):
            if not any((k, m) in TEX for k in np.unique(sh)): continue
            ch = 1 if m == 'Mask' else 3; im = np.zeros((S * K, S * K, ch)); wt = np.zeros((S * K, S * K))
            for k in np.unique(sh):
                T = TEX[k, m]; T = T[..., None] if T.ndim == 2 else T; r = sh == k; fac = max(1, T.shape[0] // 2048); T = T[:T.shape[0] // fac * fac, :T.shape[1] // fac * fac].reshape(T.shape[0] // fac, fac, T.shape[1] // fac, fac, -1).mean((1, 3)); xy = np.array([UV[r, 1], UV[r, 0]]) * T.shape[0] - .5
                for c in range(ch): im[y[r], x[r], c] = map_coordinates(T[..., c], xy, order=1, mode='nearest')
            wt[y, x] = 1; a = im.reshape(S, K, S, K, ch).sum((1, 3)); w = wt.reshape(S, K, S, K).sum((1, 3)); from scipy import ndimage as ndi; hit = w > 0; a = a / np.maximum(w, 1)[..., None]; ii = ndi.distance_transform_edt(~hit, return_distances=False, return_indices=True); Image.fromarray(a[ii[0], ii[1]].round().clip(0, 255).astype('u1').squeeze()).save(TX / f'{name}_{m}.png')
if __name__ == '__main__':
    b = Near(dict(np.load(F2 / 'body3.npz'))); JP = {n: BIND['p'][NAMES.index(n)] * 1000 for n in ('L_Calf', 'R_Calf', 'L_Forearm', 'L_Hand', 'L_UpperArm', 'R_UpperArm', 'L_Thigh', 'R_Thigh')}; JP.update(**{f'i{a}{b}': np.array([x_, 0, z_]) for a, (x_, z_) in enumerate(((-28, 730.), (-40, 640.), (-45, 580.))) for b in range(3)}, ir=np.array([-40, 0, 680.]), il=np.array([40, 0, 680.]), cr=np.array([0, 0, 790.]), st=BIND['p'][NAMES.index('R_Forearm')] * 1000, s2=BIND['p'][NAMES.index('R_Forearm')] * 1000)
    def wq(hd, ha, jo):
        def q(p):
            r = np.ones(len(p)); r += hd * (p[:, 2] > 1500); r += ha * (np.linalg.norm(p - JP['L_Hand'], axis=1) < 200); [r.__iadd__(jo * (np.linalg.norm(p - x, axis=1) < 100)) for x in JP.values()]; return r
        return q
    S = '--shape-only' in A_; no1 = ('Teeth',); no2 = no3 = ('Teeth', 'Eye', 'Ribs', 'Tendons')
    b.level(3600, lambda n: False, wq(1.6, 2.4, .5), 0 if S else 1024, 'FarBody1'); b.level(1500, lambda n: n in no2, wq(1.6, 1.6, .5), 0 if S else 512, 'FarBody2', tube=2); b.level(900, lambda n: n in no3, wq(1.5, .9, .4), 0 if S else 256, 'FarBody3', tube=3)
    for i, t in enumerate((1200, 1000, 600, 350)): b.level(t, lambda n: n in ('Teeth', 'Eye', 'Ribs', 'Tendons', 'Knot', 'Rope') or (i > 1 and n in ('Stump splinters',)), wq(.8, .6, .5), 0, f'Shadow{i}', 2.)
    c = dict(np.load(F2 / 'club3.npz')); x = np.load(F2 / 'collar.npz'); y_ = x['v'][:, 1:2] * 1000; ss_ = lambda a, b_, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b_ - a), 0, 1)); xv = x['v'] * np.where([1, 0, 1], 1 + .17 * ss_(-70, -165, y_) * ss_(-262, -225, y_), 1); n0 = len(c['v']); m = len(xv)
    k_ = dict(v=np.vstack([c['v'], xv]), n=np.vstack([c['n'], x['n']]), f=np.vstack([c['f'], x['f'] + n0]), uv=np.concatenate([c['uv'], x['uv'][x['f']]]), sheet=np.full(len(c['f']) + len(x['f']), 2), part=np.r_[c['part'], np.full(m, 'Club')], j=np.vstack([c['j'], np.zeros((m, c['j'].shape[1]), int)]), w=np.vstack([c['w'], np.tile([1.] + [0.] * (c['w'].shape[1] - 1), (m, 1))]))
    a = Near(k_); [a.level(t, lambda n: False, lambda p: 1 + .8 * (np.abs(p[:, 1]) < 60), 0 if S else s_, f'FarArm{i}') for i, (t, s_) in enumerate(((520, 512), (270, 256), (136, 128)), 1)]
