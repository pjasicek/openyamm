"""partdiff.py <level 1-3> <name=model.glb> ... [step=2]: which part the player sees, against LOD0, on every step-th frame of every clip from eight sides: rays half a shown pixel apart. `through` = a part that is not hair shows inside hair (scalp, collar, breastplate),
or skin, hands, straps and so on lie under another part than on LOD0. Counts connected spots of a pixel or more (four rays) that are no thin line along a border (they survive an erosion by one ray)."""
import sys; from pathlib import Path; from collections import Counter; import numpy as np; from scipy import ndimage; from multiprocessing import get_context
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]; from glblib import Glb; from nb import Tree; P = Path(__file__).resolve().parents[2]
l = sys.argv[1]; o = dict(a.split('=', 1) for a in sys.argv[2:]); step = int(o.pop('step', 2)); H = {'1': .0025, '2': .0066, '3': .0165}[l]; q0 = np.load(P / 'work/frozen/geo_Body.npz'); q1 = np.load(P / 'work/frozen/geo_Head.npz'); PN = np.array([str(x).split('.')[0] for x in np.load(P / 'work/frozen/rig.npz')['parts']]); fam = np.concatenate([PN[q0['part']], PN[q1['part']]]); FAM = sorted(set(fam)); near = {'LimbStuds': 'Boot', 'Bosses': 'Pauldron', 'Rings': 'Legs', 'Buckle': 'Girdle', 'Sole': 'Boot'}
def read(g, k):
    m = next(m for m in g.d['meshes'] if m['name'].endswith(f'_LOD{k}') or (k == '0' and m is g.d['meshes'][0])); F, off, PR = [], 0, []
    for p in m['primitives']: a = p['attributes']; X = g.acc(a['POSITION']).astype(float); PR.append((X, g.acc(a['JOINTS_0']).astype(int), g.acc(a['WEIGHTS_0']).astype(float))); F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + off); off += len(X)
    return np.concatenate(F), *(np.concatenate(x) for x in zip(*PR))
G = {n: Glb(p) for n, p in o.items()}; g0 = next(iter(G.values())); M0 = read(g0, '0'); at = {}
for f, n in zip(M0[0], fam): [at.setdefault(tuple(M0[1][i].round(5)), set()).add(n) for i in f]
def label(F, X):
    r = []
    for f in F: s = [at.get(tuple(X[i].round(5)), {'Shoulder'}) for i in f]; c = Counter(x for y in s for x in y); r.append(c.most_common(1)[0][0])
    return np.array([FAM.index(near.get(x, x)) for x in r])
MS = {'0': (*M0, np.array([FAM.index(near.get(x, x)) for x in fam]))}
nB = len(q0['f'])
for n, g in G.items():      # names that begin with fit: the source face of every triangle as lods.py wrote it (moved corners are no corners of LOD0)
    F, X, J, w = read(g, l)
    if n.startswith('fit'): T = np.load(P / f'work/lod/LOD{l}_all.npy'); assert len(T) == len(F); L = MS['0'][4][T[:, 4] + nB * (T[:, 0] == 1)]
    else: L = label(F, X)
    MS[n] = (F, X, J, w, L)
def job(j):
    an, s = j; S = g0.pose(g0.frame(an, s))[0]; out = []; PO = {}
    for n, (F, X, J, w, L) in MS.items(): V = np.einsum('vk,vkab,vb->va', w, S[J][:, :, :3], np.c_[X, np.ones(len(X))]); PO[n] = (V, F, np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), L)
    for az in range(0, 360, 45):
        z, e = np.radians(az), np.radians(5); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); v_ = np.cross(u, D); V = PO['0'][0]; U, Q = V @ u, V @ v_; gx, gy = np.meshgrid(np.arange(U.min(), U.max(), H), np.arange(Q.min(), Q.max(), H)); O = gx.reshape(-1, 1) * u + gy.reshape(-1, 1) * v_ + D * ((V @ D).min() - .1); I = {}
        for n, (V, F, N, L) in PO.items(): k = np.flatnonzero(N @ D < 0); t, i, _u = Tree(V, F[k]).rays(O, D, 9.); I[n] = np.where(i >= 0, L[k[i]], -1).reshape(gx.shape)
        a = I['0']
        for n in PO:
            if n == '0': continue
            b = I[n]
            e_ = ndimage.binary_fill_holes(b >= 0) & (b < 0) & (a >= 0); lab, c = ndimage.label(e_)      # a gap in the figure that LOD0 does not have
            for k in range(1, c + 1):
                r = lab == k
                if r.sum() >= 2: out.append((n, FAM[Counter(a[r].tolist()).most_common(1)[0][0]], 'GAP', int(r.sum()), an, round(s, 3), az))
            for y in np.unique(b[(a != b) & (a >= 0) & (b >= 0)]):
                m = (b == y) & (a != b) & (a >= 0); core = ndimage.binary_erosion(m) if l == '1' else m; lab, c = ndimage.label(m)
                for k in np.unique(lab[core & (lab > 0)]):
                    r = lab == k
                    if r.sum() >= 4: out.append((n, FAM[Counter(a[r].tolist()).most_common(1)[0][0]], FAM[y], int(r.sum()), an, round(s, 3), az))
    return out
jobs = [(x['name'], float(s)) for x in g0.d['animations'] for s in (np.unique(np.concatenate([g0.acc(q['input']).ravel() for q in x['samplers']]).round(4))[::step] if x['name'] != 'Dead' else [0.])]
with get_context('fork').Pool(8) as pool: R = [x for r in pool.map(job, jobs, 2) for x in r]
for n in G:
    c = Counter(); big = {}
    for x in R:
        if x[0] == n: c[x[1:3]] += x[3]; big[x[1:3]] = max(big.get(x[1:3], (0,)), x[3:])
    print(f'LOD{l} {n}: rays that show another part than LOD0 {sum(c.values())}; through hair', sum(v for k, v in c.items() if k[0] == 'Hair'), 'over skin', sum(v for k, v in c.items() if k[0] == 'Skin')); print('   ', '; '.join(f'{a}->{b} {v} (largest {big[a, b]})' for (a, b), v in c.most_common(12)), '| gaps', [(a, v, big[a, b]) for (a, b), v in c.most_common() if b == 'GAP'][:7], '| hair', [(b, v) for (a, b), v in c.most_common() if a == 'Hair'][:5], Counter(x[6] for x in R if x[0] == n and x[1] == 'Hair').most_common(4), flush=True)
