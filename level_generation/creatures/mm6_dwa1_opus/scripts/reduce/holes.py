"""holes.py <level> <name=glb> ... : EVERY frame of EVERY clip from 8 sides and from above and below, 5 mm a pixel, faces turned away not drawn (as the game).
  holes  pixels where a face turned away is nearest and no front face lies within 25 mm behind it: there one looks through the model
  gaps   pixels at least 3 pixels inside LOD0 where the level draws nothing
  wrong  pixels at least 3 pixels inside a part of LOD0 where the level shows another part (skirt through the belt, tunic through the yoke, skin beside the beard)
Per clip, with the worst frame; the parts of the wrong pixels (LOD0 shows > level shows). 'holes where LOD0 shows': the part of LOD0 at the hole pixels."""
import ctypes, os, subprocess, sys, numpy as np; from pathlib import Path; from collections import Counter; from multiprocessing import get_context
from scipy.ndimage import minimum_filter, maximum_filter; from scipy.spatial import cKDTree
S_ = Path(__file__).resolve().parent; P = S_.parents[1]; sys.path[:0] = [str(S_), str(S_.parent)]; from glblib import Glb; import geo
SO = P / 'work/reduce/build/ras.so'; SO.exists() or subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-o', str(SO), str(S_ / 'ras.c'), '-lm'], check=True); R = ctypes.CDLL(str(SO)); pt = lambda a: a.ctypes.data_as(ctypes.c_void_p)
W = 420; PX = 200.; VIEW = [(a, 10) for a in range(0, 360, 45)] + [(20, 60), (200, -35)]; lab = np.concatenate([np.array([str(x).split('.')[0] for x in geo.load(w)['part']]) for w in ('Body', 'Head')])
SAME = {'BandStud': 'Band', 'CollarStud': 'Collar', 'Bracer_top': 'Bracer', 'Bracer_low': 'Bracer', 'Buckle_pin': 'Belt', 'Buckle': 'Belt', 'Moustache': 'Beard', 'HairCap': 'Hair', 'HairRings': 'Hair', 'BootSole': 'Boot', 'Knob': 'Helm', 'Spike': 'Helm', 'Brow': 'Skin', 'Eye': 'Skin'}; lab = np.array([SAME.get(x, x) for x in lab]); NAMES, LID = np.unique(lab, return_inverse=True)
def key(t): n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); return np.c_[t.mean(1), .05 * n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]]
def mesh(g, name):
    i = next(i for i, m in enumerate(g.d['meshes']) if m['name'] == name); X, F, n = [], [], 0
    for p in g.d['meshes'][i]['primitives']: x = g.acc(p['attributes']['POSITION']).astype(float); X.append(x); F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + n); n += len(x)
    return i, np.concatenate(X), np.concatenate(F)
def draw(q, z, F):
    D = np.full((W, W), -9, 'f4'); I = np.full((W, W), -1, 'i4'); t = np.ascontiguousarray(q[F].reshape(-1, 6), float); y = np.ascontiguousarray(z[F], float); R.ras(len(F), pt(t), pt(y), W, W, pt(D), pt(I)); return D, I
def frame(a):
    f, l, c, k = a; global G
    if G[0] != f: G = (f, Glb(f)); g = G[1]; G += (mesh(REF, 'Dwarf'), mesh(g, f'Dwarf_LOD{l}' if l != '0' else 'Dwarf')); G += (LID[cKDTree(key(G[2][1][G[2][2]])).query(key(G[3][1][G[3][2]]))[1]],)
    g, (i0, _, F0), (i1, _, F1), L1 = G[1:]; S = g.pose(g.frame(c, k / 30))[0]; V0, V1 = REF.verts(i0, S), g.verts(i1, S); m = (V0.min(0) + V0.max(0)) / 2; out = []
    for az, el in VIEW:
        w, e = np.radians(az), np.radians(el); d = np.array([np.sin(w) * np.cos(e), np.sin(e), np.cos(w) * np.cos(e)]); u = np.cross([0, 1, 0], d); u /= np.linalg.norm(u); v = np.cross(d, u); p = lambda V: (np.stack([(V - m) @ u, (V - m) @ v], 1) * PX + W / 2, V @ d); q, z = p(V1); D, I = draw(q, z, F1); Db, _ = draw(q, z, F1[:, ::-1]); hole = (Db > -9) & (Db > D + .025); empty = I < 0; q, z = p(V0); D0, I0 = draw(q, z, F0); A = np.where(I0 >= 0, LID[I0], -1); B = np.where(I >= 0, L1[I], -1); hp = Counter(A[hole].tolist()); inside = (minimum_filter(A, 7) == maximum_filter(A, 7)) & (A >= 0); bad = inside & (B != A) & (B >= 0) & (maximum_filter((B == A).astype('u1'), 3) >= 0); gap = inside & empty; out.append((int(hole.sum()), int(bad.sum()), int((I >= 0).sum()), Counter(zip(A[bad].tolist(), B[bad].tolist())), hp, Counter(A[gap].tolist())))
    return c, k, out
G = (None,); REF = Glb(P / 'work/before_reduce/mm6_dwa1.glb')      # LOD0 with all its triangles: the part names go by its face numbers
if __name__ == '__main__':
    l = sys.argv[1]
    with get_context('fork').Pool(int(os.environ.get('N', 6))) as pool:
        for a in sys.argv[2:]:
            n, f = a.split('='); g = Glb(f); jobs = [(f, l, c['name'], k) for c in g.d['animations'] for k in range(round(g.end(c['name']) * 30) + 1)]; res = pool.map(frame, jobs, chunksize=8); H, B, T = Counter(), Counter(), 0; hq = Counter(); gq = Counter(); gc = Counter(); wh, wb, pr = {}, [], Counter()
            for c, k, o in res:
                h, b = sum(x[0] for x in o), sum(x[1] for x in o); H[c] += h; B[c] += b; T += sum(x[2] for x in o); [pr.update(x[3]) for x in o]; [hq.update(x[4]) for x in o]; [gq.update(x[5]) for x in o]; gc[c] += sum(sum(x[5].values()) for x in o); wh[c] = max(wh.get(c, (0,)), (h, k)); wb += [(x[1], c, k, i) for i, x in enumerate(o)]
            print(f'LOD{l} {n}: frames {len(jobs)}, holes {sum(H.values())} px = {100 * sum(H.values()) / T:.3f} % of the figure, wrong part {sum(B.values())} px = {100 * sum(B.values()) / T:.3f} %'); print('   holes ', {c: (H[c], 'worst frame', wh[c][1], wh[c][0]) for c in H}); print('   holes where LOD0 shows', {('nothing' if x < 0 else NAMES[x]): v for x, v in hq.most_common(12)}); print('   gaps (nothing at all, 3 pixels inside LOD0)', sum(gq.values()), dict(gc), {NAMES[x]: v for x, v in gq.most_common(8)}); print('   wrong ', dict(B), {f'{NAMES[x]}>{NAMES[y]}': v for (x, y), v in pr.most_common(9)}, 'worst', sorted(wb)[-3:][::-1], flush=True)
