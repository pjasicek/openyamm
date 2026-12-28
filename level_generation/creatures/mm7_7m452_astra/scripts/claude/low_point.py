"""low_point.py <clips>: lowest point (mm) of body and billhook in every clip, the part it belongs to, and how far the higher of both soles hangs over the floor"""
from solve import *
from kit import Rig, clips
b, w = Rig(P / 'work/claude/rig.npz'), Rig(P / 'work/claude/bill.npz'); tag = np.empty(len(b.v), object); tag[b.f.ravel()] = np.repeat(b.tag, 3); q = clips(sys.argv[1])
for c, (r, p) in q.items():
    lo, wl, who = [], [], []
    for i in range(len(r)): v = b.skin(r[i], p[i]); k = v[:, 2].argmin(); lo.append(v[k, 2] * 1e3); who.append(tag[k]); wl.append((w.v @ r[i, IX['Sword']].T + p[i, IX['Sword']])[:, 2].min() * 1e3)
    lo, wl = A(lo), A(wl); i = lo.argmin(); print(f'{c:9s} body {lo.min():6.1f} at {i} {who[i]:8s} highest low {lo.max():6.1f} at {lo.argmax()} | billhook {wl.min():6.1f} at {wl.argmin()} | last frame body {lo[-1]:.1f} {who[-1]}, billhook {wl[-1]:.1f}')
    if c == 'Death' and '-v' in sys.argv: print(lo.round(0).astype(int).tolist(), who)
