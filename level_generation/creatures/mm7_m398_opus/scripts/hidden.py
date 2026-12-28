"""hidden.py: which triangles of ribs nobody can really see (from fewer than MIN of all directions a camera can take, black lining behind them): rays from three points of each into 400 directions, blocked only by the front sides of what is rigid with it (plate, lining, rims, ribs), so the
answer holds in every clip. Reads work/rig.npz made by `rig.py all` -> work/hidden.npz."""
from geo import *
z = np.load(P / 'work/rig.npz', allow_pickle=True); V, F = z['v'].astype('f4'), z['f']; pn = z['parts'][z['part'][F[:, 0]]]; st = lambda *a: np.array([str(x).startswith(a) for x in pn]); SETS = ((('Cuirass', 'Lining.cuirass', 'Rim.neck', 'Rim.arm', 'Rim.waist', 'Bone.ribs', 'Bone.breast'), ('Bone.ribs', 'Bone.breast'), .050), (('Breeches', 'Lining.breeches'), ('Lining.breeches',), .032))      # what blocks, what is tested, least share of views
hide = np.zeros(len(F), bool)
for BL, TS, MIN in SETS:
  blk = np.where(st(*BL))[0]; tst = np.where(st(*TS))[0]
  A, B, C = V[F[blk]].transpose(1, 0, 2); e1, e2 = B - A, C - A; nb = np.cross(e1, e2); i = np.arange(400) + .5; ph = np.arccos(1 - 2 * i / 400); th = math.pi * (1 + 5 ** .5) * i; D = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)].astype('f4'); D = D[(D[:, 2] > -.80) & (D[:, 2] < .93)]; share = np.ones(len(F))
  Pv = [np.cross(d, e2) for d in D]; De = [(p * e1).sum(1) for p in Pv]
  for t in tst:
      a, b, c = V[F[t]]; n = np.cross(b - a, c - a); n = n / (np.linalg.norm(n) + 1e-12); O = np.array([a * .8 + b * .1 + c * .1, a * .1 + b * .8 + c * .1, a * .1 + b * .1 + c * .8, (a + b + c) / 3]) + n * .0006; seen = 0.
      for k in np.where(D @ n > .02)[0]:
          ok = nb @ D[k] > 0; ok &= blk != t; q = np.where(ok)[0]; iv = 1 / np.where(np.abs(De[k][q]) < 1e-12, 1e-12, De[k][q])
          for o in O:
              T = o - A[q]; u = (T * Pv[k][q]).sum(1) * iv; Q = np.cross(T, e1[q]); v = (Q @ D[k]) * iv; w = (Q * e2[q]).sum(1) * iv
              if not ((u >= 0) & (v >= 0) & (u + v <= 1) & (w > 1e-5)).any(): seen += .25
      share[t] = seen / len(D); hide[t] = share[t] < MIN
  print(TS, 'share of views', np.percentile(share[tst], [5, 25, 50, 75, 95]).round(3), 'hidden', int(hide[tst].sum()), 'of', len(tst))
np.savez(P / 'work/hidden.npz', hide=hide); print('left', int((~hide).sum()), 'of', len(F))
