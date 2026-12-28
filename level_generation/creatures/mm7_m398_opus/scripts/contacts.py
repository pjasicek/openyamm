"""contacts.py <key,...>: donor gaits on his body: loop seconds, and per 1/16 of the loop the lowest point of each boot (cm over the lowest of the clip) and its fore-aft place (cm)."""
import sys; from motion import *
for k in sys.argv[1].split(','):
    c = load(k); T = c['t'][-1]; R, root = sample(c, np.linspace(0, T, 17)); p = fk(R, root); print(k, 'loop', round(float(T), 3), 'root travel', (root[-1] - root[0]).round(3), 'stride by feet', round(float(np.ptp(p[:, ix['B_L_Toe0'], 1] - root[:, 1]) * 2), 2))
    A = {s: skin(R, p, isp('Boot.' + s)) for s in 'LR'}; lo = min(a[..., 2].min() for a in A.values())
    for s in 'LR': print('  ', s, 'low', ' '.join(f'{x * 100:4.0f}' for x in A[s][..., 2].min(1) - lo)); print('   ', 'y  ', ' '.join(f'{-x * 100:4.0f}' for x in (p[:, ix[f'B_{s}_Toe0'], 1] - root[:, 1])))
