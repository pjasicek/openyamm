"""Diagnostic: components of each hand beyond increasing depth along the forearm (count, sizes, centroids in cm).
Args: -- <rig blend>"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fit_fingers.py')).read()
head = src.split('\nout = {}\n')[0]
exec(compile(head, 'fit_fingers_head', 'exec'))
for side in ('R', 'L'):
    wr = np.array(J[f'{side}_Hand']); fa = np.array(J[f'{side}_Forearm'])
    d = (wr - fa) / np.linalg.norm(wr - fa)
    hand = SKIN & (np.linalg.norm(co - wr, axis=1) < HAND_R) & ((co - wr) @ d > -0.01) & (np.sign(co[:, 0]) == np.sign(wr[0]))
    seed = int(np.argmin(np.where(hand, np.linalg.norm(co - (wr + d * 0.03), axis=1), 1e9)))
    keep = next(c for c in components(hand) if seed in set(c.tolist()))
    hand = np.zeros_like(hand); hand[keep] = True
    dep = (co - wr) @ d
    print('DIAG', side, 'max depth cm', round(float(dep[hand].max()) * 100, 1))
    for cut in np.arange(0.04, 0.36, 0.01):
        cs = [c for c in components(hand & (dep > cut)) if len(c) >= 5]
        print('DIAG', side, round(cut * 100), [(len(c), [round(float(x) * 100) for x in co[c].mean(0)]) for c in cs])
