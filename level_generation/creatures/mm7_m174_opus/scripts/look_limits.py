"""look_limits.py yaw:pitch ...: head (mask, rim, skin) against the mantle at the corners of these look limits, every clip; prints frames with crossing edges and the most edges at once. For choosing max_yaw_degrees and max_pitch_degrees."""
import sys, multiprocessing; A = sys.argv[1:]; sys.argv = ['x']
import numpy as np, fast, look_gate as lg; from contact import G
def one(j):
    c, y, p = j; n = []
    for f in range(0, G.n(c), 3 if c in ('Standing', 'Fidget') else 1):
        X = G.mesh(c, f, (y, p)); n.append(sum(int(np.asarray(fast.pierce(X, lg.ED['head'], X, lg.MF[s])).sum()) + int(np.asarray(fast.pierce(X, lg.ME[s], X, lg.HD)).sum()) for s in 'LR'))
    n = np.array(n); return c, y, p, int((n > 0).sum()), int(n.max()), len(n)
if __name__ == '__main__':
    with multiprocessing.get_context('fork').Pool(6) as pool:
        for a in A:
            Y, Q = map(float, a.split(':')); J = [(c, y, p) for c in ('Standing', 'Walking', 'Running', 'Attack', 'Cast', 'Fidget', 'Hit') for y in (0, Y, -Y) for p in (0, Q, -Q)]; r = [x for x in pool.imap(one, J) if x[3]]
            print(f'yaw {Y:g} pitch {Q:g}:', 'clean' if not r else '; '.join(f'{c} ({y:g},{p:g}) {k} of {m} frames, most {e} edges' for c, y, p, k, e, m in r), flush=True)
