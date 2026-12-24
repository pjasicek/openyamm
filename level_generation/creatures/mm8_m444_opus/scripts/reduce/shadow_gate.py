"""shadow_gate.py <name=glb> ...: what the light sees of the four shadow meshes. Over poses of all clips and 10 light directions at 2.5 mm a pixel: overlap (IoU) of the outline of each shadow mesh with the colour mesh of its own level, the share of the outline that sticks out of LOD0 by more than one pixel,
and the share of the body's lit surface over which the shadow mesh lies nearer to the light than the colour mesh by more than 6 and 15 mm (it would draw a spot there). Idea: mm7_m154_opus/scripts/reduce/light.py."""
import ctypes, subprocess, sys, numpy as np; from pathlib import Path; from multiprocessing import Pool; from scipy.ndimage import binary_dilation; sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb
P = Path(__file__).resolve().parents[2]; SO = P / 'work/reduce/build/ras.so'; SO.exists() or subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-o', str(SO), str(P.parent / 'mm8_m656_opus/scripts/reduce/ras.c'), '-lm'], check=True); R = ctypes.CDLL(str(SO)); pt = lambda a: a.ctypes.data_as(ctypes.c_void_p); N = 1100; S = 400.
def draw(q, z, F): D = np.full((N, N), -9, 'f4'); I = np.full((N, N), -1, 'i4'); t = np.ascontiguousarray(q[F].reshape(-1, 6), float); y = np.ascontiguousarray(z[F], float); R.ras(len(F), pt(t), pt(y), N, N, pt(D), pt(I)); return D
def faces(g, k):
    F = []; n = 0
    for p in g.d['meshes'][k]['primitives']: F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + n); n += len(g.acc(p['attributes']['POSITION']))
    return np.concatenate(F)
def one(a):
    n, f, c = a; g = Glb(f); I = {m['name']: i for i, m in enumerate(g.d['meshes'])}; r = {l: [] for l in range(4)}; col = [I['Smuggler' + s] for s in ('', '_LOD1', '_LOD2', '_LOD3')]; sh = g.d['meshes'][col[0]]['extras']['openyamm_shadow_lods']; F = {k: faces(g, k) for k in [*col, *sh]}
    for s in np.linspace(0, g.end(c), 4):
        T = g.pose(g.frame(c, s))[0]; V = {k: g.verts(k, T) for k in F}; m = V[col[0]].mean(0)
        for el in (25, 50):
            for az in range(0, 360, 72):
                e, w = np.radians(el), np.radians(az + 20); d = np.array([np.sin(w) * np.cos(e), np.sin(e), np.cos(w) * np.cos(e)]); u = np.array([np.cos(w), 0, -np.sin(w)]); v = np.cross(d, u); H = {k: draw(np.stack([(X - m) @ u, (X - m) @ v], 1) * S + N / 2, X @ d, F[k]) for k, X in V.items()}; full = binary_dilation(H[col[0]] > -9, iterations=1)
                for l in range(4): D0, D1 = H[col[l]], H[sh[l]]; a0, a1 = D0 > -9, D1 > -9; q = np.where(a0 & a1, D1 - D0, 0); r[l].append(((a0 & a1).sum() / (a0 | a1).sum(), (a1 & ~full).sum() / a0.sum(), (q > .006).sum() / a0.sum(), (q > .015).sum() / a0.sum()))
    return n, {l: (len(F[sh[l]]), 100 * np.array(x)) for l, x in r.items()}
if __name__ == '__main__':
    js = [(*a.split('=', 1), c['name']) for a in sys.argv[1:] for c in Glb(a.split('=', 1)[1]).d['animations'] if not c['name'].startswith('P_')]; out = {}
    with Pool(6) as p:
        for n, r in p.imap(one, js): [out.setdefault((l, n), []).append(x) for l, x in r.items()]
    for (l, n), x in sorted(out.items()): q = np.concatenate([y[1] for y in x]); print(f'S{l} {n}: {x[0][0]} triangles | IoU mean {q[:, 0].mean():.2f} worst {q[:, 0].min():.2f} | sticks out mean {q[:, 1].mean():.2f} worst {q[:, 1].max():.2f} | > 6 mm in front {q[:, 2].mean():.2f} (worst {q[:, 2].max():.2f}), > 15 mm {q[:, 3].mean():.2f} (worst {q[:, 3].max():.2f})')
