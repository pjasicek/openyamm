"""patchfix.py: the patches behind the tears, in the bends of the gaits and the fall: every ray of clothgate.py that meets a patch in front of whole cloth pushes the inner points of that triangle towards the bone (line hip, knee, ankle), in the pose, and the push goes back through the skinning. Until no ray hits; the best round is kept. Changes only positions of patch points and of the inner edge of the turned-in lining they hang on, never of the outer cloth (body.npz, body3.npz) and prints how far they went."""
import sys; from pathlib import Path; sys.argv = ['clothgate.py', str(Path(__file__).resolve().parents[2] / 'work/cand/raised.glb'), str(Path(__file__).resolve().parents[2] / 'work/body.npz')]
import clothgate as cg; from clothgate import *; from concurrent.futures import ProcessPoolExecutor
def work(a):
    X, c, t = a; cg.V[:] = X; cg.LOG = []; cg.T0.clear(); cg.E0.clear(); g = G('', cg.GL_); ts, M, _ = mats(g, c); k = int(np.clip(np.searchsorted(ts, t, 'right') - 1, 0, len(ts) - 2)); u = min(max((t - ts[k]) / (ts[k + 1] - ts[k]), 0), 1); m = M[k] * (1 - u) + M[k + 1] * u; frame(m); return m, cg.LOG
if __name__ == '__main__':
    g = G('', cg.GL_); T_ = [(c, t) for c in ('Sprint', 'Jog', 'Walk2', 'Attack', 'Hit', 'Death') for t in np.arange(0, mats(g, c)[0][-1] + 1e-6, 1 / (120 if c in ('Sprint', 'Jog', 'Death') else 60))]; X = V.copy(); wound = (pt == 'Wounds'); fw = np.flatnonzero(wound[F].all(1)); q = np.unique(np.round(X, 2), axis=0, return_inverse=True)[1].ravel(); e = np.sort(np.vstack([q[F[fw]][:, a] for a in ([0, 1], [1, 2], [2, 0])]), 1); u, n = np.unique(e, axis=0, return_counts=True); rim = np.isin(q, u[n == 1]); onc = np.isin(q, q[F[OUT]]); free = np.isin(q, q[wound]) & (wound | (np.isin(np.arange(len(q)), F[LEG & lin]) & ~onc)); LIM = np.where(onc, 0., 30.); print('patch points', wound.sum(), 'free', free.sum())
    act = T_; best = None; keep = set()
    with ProcessPoolExecutor(8) as ex:
        for r in range(36):
            mv = np.zeros_like(X); n = 0; bad = []; worst = 0; other = {}
            for (c, t), (m, log) in zip(act, ex.map(work, [(X, c, t) for c, t in act], chunksize=4)):
                if any(not cg.SKIN[l_[0]] for l_ in log): bad.append((c, t))
                log = [l_ for l_ in log if not cg.SKIN[l_[0]]]          # feet and flesh are not this script's business
                n += len(log); A4 = np.einsum('ij,jkl->ikl', WD, m); A = A4[:, :3, :3]; J = [np.array([(m[NAMES.index(s_ + j_)] @ np.r_[BIND['p'][NAMES.index(s_ + j_)] * 1000, 1])[:3] for j_ in ('Thigh', 'Calf', 'Foot')]) for s_ in ('L_', 'R_')]
                for tri, b, d, z in log:
                    worst = max(worst, z); hit = False
                    for a in range(3):
                        i = F[tri, a]
                        if free[i] and b[a] > .12: x = A[i] @ X[i] + A4[i, :3, 3]; jj = J[0 if V[i, 0] > 0 else 1]; to = min((a_ + (b_ - a_) * np.clip((x - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1) - x for a_, b_ in zip(jj, jj[1:])), key=lambda y_: y_ @ y_); p = np.linalg.solve(A[i], unit(to[None])[0] * min(.6 * z + .6, 3.) * (1. if r < 6 else .25 + .2 * (r % 3))); hit = True; mv[i] = p if p @ p > mv[i] @ mv[i] else mv[i]
                    if not hit: other[tri] = other.get(tri, 0) + 1
            print(f'round {r}: {len(act)} poses, {n} hits, deepest {worst:.1f} mm, hits without a free point {other}', flush=True)
            if len(act) == len(T_) or not best or n < best[0]: best = (n, X.copy()) if not best or n < best[0] else best
            if not n:
                if len(act) == len(T_): break
                act = T_; continue
            if not np.abs(mv).sum(): break          # nothing left that a free point could mend
            s = {}
            for i in np.flatnonzero(np.abs(mv).sum(1)): s[q[i]] = mv[i] if q[i] not in s or mv[i] @ mv[i] > s[q[i]] @ s[q[i]] else s[q[i]]          # points at the same place move together
            for i in np.flatnonzero(free): X[i] += s.get(q[i], 0); o_ = X[i] - V[i]; X[i] = V[i] + o_ * min(1., LIM[i] / max(np.linalg.norm(o_), 1e-9))
            keep |= set(bad); act = [a for a in T_ if a in keep]
    X = best[1]; print('kept: the round with', best[0], 'hits'); d = np.linalg.norm(X - V, axis=1); print('moved', int((d > 0).sum()), 'points, most', d.max().round(1), 'mm')
    for n_ in (W / 'body.npz', F2 / 'body3.npz'): z = dict(np.load(n_)); z['v'] = (X / 1000).astype('f4'); np.savez(n_, **z)
