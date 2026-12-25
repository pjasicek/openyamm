"""blade_cloth.py [clips file]: does the drawn blade cut the sash, blouse or skirt? Length (mm) of the blade's centre line, edge and back beyond each crossing, a quarter frame apart, frames 20 to 33 of Attack"""
import sys; A = sys.argv[1:]; sys.argv[1:] = []
from anim import *
import knife as KN
d = np.load(A[0] if A else P / 'work/clips.npz'); r.V = r.V + np.load(P / 'work/shape_fix.npz')['d']; B = KN.parts(False)['Blade'][0]; KR, Kp, R, p = (d['Attack|' + k] for k in ('KR', 'Kp', 'R', 'p')); xs = np.linspace(B[:, 0].min(), B[:, 0].max(), 13)
L = [np.array([[x, (g(B[np.abs(B[:, 0] - x) < .012][:, 1])), 0] for x in xs]) for g in (np.min, np.max, np.mean)]; X = r.skin(R, p)
for part in (['Sash'], ['Blouse', 'Coins'], ['Skirt', 'Waistband'], ['Arm']):
    T0_ = F[np.isin(BASE[F[:, 0]], part) & (PT[F[:, 0]] != 'Arm.R')]; o = []
    for h in np.arange(20, 33.01, .25):
        f = min(int(h), 37); u = h - f; K = mix(KR[f:f+1], KR[f+1], np.array([u]))[0]; q = Kp[f] * (1 - u) + Kp[f+1] * u; T = (X[f] * (1 - u) + X[f+1] * u)[T0_]; a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; m = 0
        for l in L:
            W_ = l @ K.T + q
            for i in range(len(W_) - 1):
                D = W_[i+1] - W_[i]; hh = np.cross(D, e2); k = (e1 * hh).sum(1); k = np.where(abs(k) < 1e-14, 1e-14, k); s = W_[i] - a; uu = (s * hh).sum(1) / k; Q = np.cross(s, e1); v = (Q @ D) / k; t = (e2 * Q).sum(1) / k
                if ((uu >= 0) & (v >= 0) & (uu + v <= 1) & (t >= 0) & (t <= 1)).any(): m = max(m, 1000 * (xs[-1] - xs[i])); break
        if m: o.append((float(h), round(float(m))))
    print(part, 'blade crosses it at (frame, mm from the crossing to the tip):', o)
