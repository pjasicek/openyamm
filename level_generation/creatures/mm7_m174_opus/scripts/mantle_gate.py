"""The mantle's halves in motion against the stand (lead's rule, STOP A2): length of the front edge and area of each half within 10 %, no fold over 90 degrees between neighbouring faces.
mantle_gate.py [cloth|final] [clip ...]: 'cloth' reads the solver's points, 'final' the joints' result (work/clips.npz). Prints per clip and side the extremes with their frames."""
import sys; import numpy as np; import sim
kind = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ('cloth', 'final') else 'final'; want = [a for a in sys.argv[1:] if a not in ('cloth', 'final', '-v')]
gR, gC = int(sim.gR), int(sim.gC); m = gR * gC; ids = {s: sim.st0[f'Mantle.{s}'] + np.arange(m) for s in 'LR'}; loc = -np.ones(len(sim.V), int); loc[sim.ALL] = np.arange(len(sim.ALL))
def points(c, s):
    if kind == 'cloth': return np.load(sim.P / f'work/cloth_{c}.npy')[:, loc[ids[s]]].astype(float)
    q = np.load(sim.P / 'work/clips.npz'); r = np.load(sim.P / 'work/rig.npz') if (sim.P / 'work/rig.npz').exists() else None; return FINAL(q, r, c, ids[s])
def FINAL(q, r, c, i):
    W, V, BR, Bp = r['w'], r['v'], r['R'], r['pos']; R, p = q[c + '|R'], q[c + '|p']; A = np.einsum('njab,jcb->njac', R, BR); t = p - np.einsum('njab,jb->nja', A, Bp); return np.einsum('vj,njab,vb->nva', W[i], A, V[i], optimize=True) + np.einsum('vj,nja->nva', W[i], t, optimize=True)
r_, c_ = np.meshgrid(np.arange(gR - 1), np.arange(gC - 1), indexing='ij'); a = (r_ * gC + c_).ravel(); F = np.r_[np.c_[a, a + gC, a + gC + 1], np.c_[a, a + gC + 1, a + 1]]
E = {}
for k, t in enumerate(F):
    for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E.setdefault((min(x, y), max(x, y)), []).append(k)
E = np.array([v for v in E.values() if len(v) == 2])
def measure(X):
    e = X[:, np.arange(gR) * gC]; edge = np.linalg.norm(np.diff(e, axis=1), axis=2).sum(1); chord = np.linalg.norm(e[:, -1] - e[:, 0], axis=1); T = X[:, F]; n = np.cross(T[:, :, 1] - T[:, :, 0], T[:, :, 2] - T[:, :, 0]); A = np.linalg.norm(n, axis=2); n /= A[..., None] + 1e-12; f = np.degrees(np.arccos(np.clip((n[:, E[:, 0]] * n[:, E[:, 1]]).sum(2), -1, 1)))
    # area as the eye sees it: the hull the half spans, its three longest reaches
    return edge, chord, A.sum(1) / 2, f.max(1), (f > 60).sum(1)
if __name__ == '__main__':
    names = want or [k[:-2] for k in sim.CL if k.endswith('|R')]; base = {s: [x[0] for x in measure(points('Standing', s)[:1])] for s in 'LR'}; bad = 0
    for c in names:
        for s in 'LR':
            e, ch, A, f, n60 = measure(points(c, s)); b = base[s]; pc = lambda x, y: (x / y - 1) * 100; E_, A_, C_ = pc(e, b[0]), pc(A, b[2]), pc(ch, b[1]); ok = abs(E_).max() <= 10 and abs(A_).max() <= 10 and f.max() <= 90; bad += not ok
            if '-v' in sys.argv: k = int(f.argmax()); X = points(c, s)[k:k + 1]; T = X[:, F]; n = np.cross(T[:, :, 1] - T[:, :, 0], T[:, :, 2] - T[:, :, 0]); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12; w = np.degrees(np.arccos(np.clip((n[0, E[:, 0]] * n[0, E[:, 1]]).sum(1), -1, 1))); top = np.argsort(-w)[:6]; print('   row, column, deg', [(int(E[t, 0] % ((gR - 1) * (gC - 1)) // (gC - 1)), int(E[t, 0] % ((gR - 1) * (gC - 1)) % (gC - 1)), int(w[t])) for t in top])
            print(f'{c:9s} {s} front edge {E_.min():+5.1f} .. {E_.max():+5.1f} %   its straight reach {C_.min():+5.1f} % f{C_.argmin()}   area {A_.min():+5.1f} f{A_.argmin()} .. {A_.max():+5.1f} %   sharpest fold {f.max():4.0f} deg f{f.argmax()} (stand {b[3]:.0f}), edges over 60: {n60.max()}', '' if ok else '  <-- over')
    print('MANTLE GATE', kind, 'clean' if not bad else f'{bad} halves over')
