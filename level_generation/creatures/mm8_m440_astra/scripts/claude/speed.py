"""speed.py: speed of hands and club in the Attack (m/s), and the slowest moment of the whole figure after the hit (a frozen pose reads as a stop)."""
from fit import *
for role, t, p, r in clips():
    if role != 'Attack': continue
    dt = np.diff(t); mid = (t[1:] + t[:-1]) / 2; v = lambda a: np.linalg.norm(np.diff(a, axis=0), axis=1) / dt
    for s in 'RL': h = v(p[:, J.index(f'B_{s}_Hand')]); print(f'hand {s}: peak {h.max():.1f} m/s at {mid[h.argmax()]:.3f} s, at the hit {np.interp(.955, mid, h):.1f}, .1 s later {np.interp(1.055, mid, h):.1f}')
    al = np.max([v(p[:, J.index(n)]) for n in ('B_Head', 'B_R_Hand', 'B_L_Hand', 'B_Pelvis', 'B_Spine2')], 0); k = (mid > .955) & (mid < t[-1] - .05); i = np.flatnonzero(k)[al[k].argmin()]; print(f'stillest moment after the hit: {al[i]:.2f} m/s at {mid[i]:.2f} s'); st = k & (al < .15); print('time under 0.15 m/s after the hit: %.2f s' % (st.sum() * np.median(dt)))
    print('fastest joint of head, hands, hips and chest every .05 s from the hit:', [round(float(np.interp(x, mid, al)), 2) for x in np.arange(.955, t[-1], .05)])
