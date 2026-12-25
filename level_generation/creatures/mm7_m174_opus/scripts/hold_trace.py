"""hold_trace.py <clip> <side> [name ...]: median and most speed (mm per frame, against the chest) of one mantle half per frame beside the arm's, and the lag of the cloth behind the arm.
name = folder in work/ with raw cloth_<clip>.npy."""
import sys, numpy as np, sim
c, s = sys.argv[1], sys.argv[2]; R, p = sim.CL[c + '|R'].astype(float), sim.CL[c + '|p'].astype(float); ch = sim.NM.index('B_Chest'); loc = lambda X: np.einsum('fba,fnb->fna', R[:, ch], X - p[:, ch][:, None])
cut = np.cumsum([0] + [sum(map(len, sim.IDS[k])) for k in sim.ORDER]); h = (cut[3] - cut[2]) // 2; sl = slice(cut[2], cut[2] + h) if s == 'L' else slice(cut[2] + h, cut[3])
arm = [i for i, n in enumerate(sim.NM) if n.endswith('_' + s) and any(k in n for k in ('Forearm', 'LowerArm', 'Hand'))] or [i for i, n in enumerate(sim.NM) if s in n and ('Fore' in n or 'Hand' in n)]
A = np.linalg.norm(np.diff(loc(p[:, arm]), axis=0), axis=2).max(1) * 1000; print('joints', [sim.NM[i] for i in arm][:4]); print('arm      ', ' '.join(f'{v:3.0f}' for v in A))
for n in sys.argv[3:]:
    d = np.diff(loc(np.load(sim.P / f'work/{n}/cloth_{c}.npy')[:, sl].astype(float)), axis=0); v = np.linalg.norm(d, axis=2) * 1000; b = ((d[1:] * d[:-1]).sum(2) < 0) & (np.minimum(v[1:], v[:-1]) > 3); q = np.percentile(v, 90, 1); lag = max(range(-6, 10), key=lambda L: np.corrcoef(A[max(0, -L):len(A) - max(0, L)], q[max(0, L):len(q) + min(0, L)])[0, 1])
    print(f'{n:9s}', ' '.join(f'{x:3.0f}' for x in np.median(v, 1)), f'\n     most', ' '.join(f'{x:3.0f}' for x in v.max(1)), f'\n     turn back worst {b.mean(1).max() * 100:.0f} % mean {b.mean() * 100:.1f} %, lag {lag} frames')
