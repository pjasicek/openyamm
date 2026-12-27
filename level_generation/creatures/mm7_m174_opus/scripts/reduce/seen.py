"""seen.py: for every triangle of LOD0 the pixels (3 mm) a camera ever gets of it: every 2nd frame of all clips, 12 directions round at 6 heights (35 degrees from below to 80 from above), back faces not drawn, head straight and turned to its limits -> work/reduce/seen.npz"""
import ctypes, multiprocessing, sys; from pathlib import Path
P = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(P / 'scripts')); sys.argv = ['x']
import numpy as np; from contact import G
L = ctypes.CDLL(str(P / 'work/reduce/ras.so')); d = np.ctypeslib.ndpointer(np.float64, flags='C'); L.ras.argtypes = [ctypes.c_int, d, d, ctypes.c_int, ctypes.c_int, np.ctypeslib.ndpointer(np.float32, flags='C'), np.ctypeslib.ndpointer(np.int32, flags='C')]
ri = np.concatenate([np.load(P / f'work/frozen/geo_{w}.npz')['ri'] for w in ('Body', 'Head')]); PX = .003
def one(j):
    c, f, look = j; X = G.mesh(c, f, look)[ri]; n = np.zeros(len(ri), int)
    for el in (-35, -15, 5, 25, 50, 80):
        for az in range(0, 360, 30):
            a, e = np.radians(az + (el % 7) * 4), np.radians(el); t = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); u = np.cross(t, r); q = np.stack([X @ r, X @ u], -1) / PX; q -= q.min((0, 1)) - 2; w, h = (int(v) + 3 for v in q.max((0, 1))); D = np.full(w * h, -9., np.float32); I = np.full(w * h, -1, np.int32); L.ras(len(q), np.ascontiguousarray(q.reshape(-1, 6)), np.ascontiguousarray(X @ t), w, h, D, I); n += np.bincount(I[I >= 0], minlength=len(ri))
    return n
if __name__ == '__main__':
    J = [(c, f, k) for c in ('Attack', 'Cast', 'Dead', 'Death', 'Fidget', 'Hit', 'Running', 'Standing', 'Walking') for i, f in enumerate(range(0, G.n(c), 2)) for k in ([(0, 0)] if c in ('Dead', 'Death') else [(0, 0), ((30, 8), (-30, 8), (30, -8), (-30, -8))[i % 4]])]
    with multiprocessing.get_context('fork').Pool(6) as pool: n = np.sum(list(pool.imap_unordered(one, J, 4)), 0)
    lab = np.load(P / 'work/lod/labels.npz'); g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); pt = np.concatenate([PN[np.load(P / f'work/frozen/geo_{w}.npz')['part']] for w in ('Body', 'Head')]); np.savez(P / 'work/reduce/seen.npz', n=n, part=pt); print(len(J), 'poses')
    for p in PN: m = pt == p; print(f'{p:9s} {m.sum():5d} never {(n[m] == 0).sum():4d} under 20 px {(n[m] < 20).sum():4d}') if m.any() else None
    print('never', (n == 0).sum(), 'of', len(n))
