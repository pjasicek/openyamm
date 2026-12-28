"""Gate, panel 2 point 21: area of breeches in front of the coat, seen from outside, in the finished GLB; every frame of every clip, limit 0 cm2. through.py <glb> [clips]
Points every 8 mm on the breeches; a probe straight inwards from each (to 45 mm) meets the coat's outer layer, and no belt or other coat lies over the point. STEP=3 takes every third frame, BY=1 prints each."""
import os, sys
os.environ['OMP_NUM_THREADS'] = os.environ['OPENBLAS_NUM_THREADS'] = '1'
from multiprocessing import Pool
import numpy as np
from scipy.spatial import cKDTree
from glbpose import load
STEP = int(os.environ.get('STEP', 1))
def sampler(T, step):                                       # fixed barycentric points on each triangle
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; I, B, A = [], [], []
    for i, t in enumerate(T):
        n = max(1, int(np.ceil(max(np.linalg.norm(t[k] - t[k - 1]) for k in range(3)) / step))); q = [((3 * x + 1 + d) / (3 * n), (3 * y + 1 + d) / (3 * n)) for x in range(n) for y in range(n - x) for d in ((0, 1) if x + y < n - 1 else (0,))]; q = np.array(q); I += [i] * len(q); B.append(np.c_[1 - q.sum(1), q]); A += [a[i] / len(q)] * len(q)
    return np.array(I), np.concatenate(B), np.array(A)
def put(v, f, I, B): return np.einsum('nk,nka->na', B, v[f[I]])
def normals(v, f): n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-15)
def main():
    m = load(sys.argv[1]); fb, fc, fo = m.fs('Breeches'), m.fs('Coat'), m.fs('Belt.band', 'Buckle.belt', 'Coat'); r = m.rest; key = {}; w = np.array([key.setdefault(tuple(x), len(key)) for x in np.round(r, 5)]); e = np.sort(np.concatenate([w[fc][:, [0, 1]], w[fc][:, [1, 2]], w[fc][:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); pos = np.array(list(key)); E = pos[u[c == 1]]; k = np.linspace(0, 1, 12); E = (E[:, :1] * (1 - k)[None, :, None] + E[:, 1:] * k[None, :, None]).reshape(-1, 3)
    low = lambda f, z: f[r[f][:, :, 2].min(1) < z]; hi = lambda f: f[r[f][:, :, 2].max(1) > .80]; fb, fc, fo = hi(fb), low(fc, 1.25), low(fo, 1.25); fc = fc[(normals(r, fc) * (r[fc].mean(1) - [0, .03, 0]) * [1, 1, 0]).sum(1) > 0]; I, B, A = sampler(r[fb], .008); J, C, _ = sampler(r[fc], .007); K, D, _ = sampler(r[fo], .004); edge = cKDTree(E).query(put(r, fc, J, C))[0] < .007; top = put(r, fb, I, B)[:, 2] > .80; I, B, A = I[top], B[top], A[top]; side = np.where(normals(r, fb)[I][:, 0] * 0 + put(r, fb, I, B)[:, 0] > 0, 'L', 'R'); z = put(r, fb, I, B); bad = 0
    clips = sys.argv[2:] or m.names
    if len(clips) > 1:
        with Pool(8) as p: r_ = p.starmap(one, [(sys.argv[1], c) for c in clips])
        print(''.join(x for x, _ in r_), end=''); print('GATE', 'ok' if not sum(n for _, n in r_) else 'FAILED'); return
    for clip in clips:
        out = []
        for f in range(0, 1 if clip == 'Dead' else m.length(clip) + 1, STEP):
            v = m.pose(clip, f)[0]; b, nb = put(v, fb, I, B), normals(v, fb)[I]; q, nq = put(v, fc, J, C), normals(v, fc)[J]; T = cKDTree(q, balanced_tree=False, compact_nodes=False); d, i = T.query(b, distance_upper_bound=.045); ok = np.isfinite(d); i = np.where(ok, i, 0); s0 = np.nonzero(ok & (((b - q[i]) * nq[i]).sum(1) > 0))[0]; h = np.zeros(len(b))          # candidates, then a probe straight inwards from each: does it meet the coat's outside?
            for a in np.arange(.002, .046, .004):
                if not len(s0): break
                g = b[s0] - nb[s0] * a; dd, ii = T.query(g, distance_upper_bound=.012); fin = np.isfinite(dd); ii = np.where(fin, ii, 0); off = ((g - q[ii]) * nq[ii]).sum(1); hit = fin & (np.abs(off) < .0025) & (np.sqrt(np.maximum(dd ** 2 - off ** 2, 0)) < .0045) & ((nq[ii] * nb[s0]).sum(1) > .3); h[s0[hit]] = a + 1e-6; s0 = s0[~hit]
            x = h > 0
            if x.any(): o = put(v, fo, K, D); no = normals(v, fo)[K]; t = cKDTree(o, balanced_tree=False, compact_nodes=False); s = np.nonzero(x)[0]; cov = np.zeros(len(s), bool)
            if x.any():
                for a in np.arange(.003, .05, .003): dd, ii = t.query(b[s] + nb[s] * a); cov |= (dd < .005) & ((no[ii] * nb[s]).sum(1) > 0)
                x[s[cov]] = False
            out.append((A[x].sum() * 1e4, h[x].max() * 1000 if x.any() else 0, *(A[x & (side == s_)].sum() * 1e4 for s_ in 'LR'), z[x].mean(0).round(2).tolist() if x.any() else None))
        a = np.array([o[0] for o in out]); k = int(a.argmax()); n = int((a > .02).sum()); bad += n; print(f'{clip:9s} cm2 by frame', a.round(1).tolist()) if os.environ.get('BY') else None; print(f'{clip:9s} frames with breeches in front of the coat {n:2d} of {len(a)}, most {a[k]:.1f} cm2 at f{k * STEP} (left {out[k][2]:.1f}, right {out[k][3]:.1f}), up to {max(o[1] for o in out):.0f} mm out, rest place {out[k][4]}', 'ok' if n == 0 else 'FAIL', flush=True)
    print('GATE', 'ok' if not bad else 'FAILED')
def one(g, c): import subprocess; q = subprocess.run([sys.executable, __file__, g, c], capture_output=True, text=True); t = [l for l in q.stdout.splitlines() if ' frame' in l]; return ''.join(x + '\n' for x in t) or q.stderr[-600:], int('FAIL' in q.stdout or not t)
if __name__ == '__main__': main()
