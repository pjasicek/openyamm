"""Angle round the arm, lean and length of each webbing spine so that in Standing it points as on the sprite (front and side picture, native pixels)."""
from geo import *
import rt, parts
from scipy.optimize import least_squares
r = rt.Rig('work/rig.npz'); C = np.load(P / 'work/clips.npz'); R = C['Standing|R'][0]; A = R @ r.BR.transpose(0, 2, 1)
WANT = {1: (12, 16, -5), 2: (21, 23, -23), 3: (12, 3, -16)}      # outwards, back, up
for k, w in WANT.items():
    ln0 = np.linalg.norm(w) * .008735
    for s, sd in (('L', 1), ('R', -1)):
        J = r.ix[f"B_{s}_" + {1: 'UpperArmTwist', 2: 'UpperArm', 3: 'ForearmTwist'}[k]]; d = un(np.array(w, float) * [sd, 1, 1]) @ A[J]; W_ = parts.Web(sd); t0 = parts.SP[k][0]; bend = parts.SP[k][4]
        def f(x):
            parts.SP[k] = (t0, x[0], x[1], ln0, bend, .01); i = [q[0] for q in parts.LINE].index(t0); parts.LINE[i] = (t0, x[0]); c = W_.curve(np.array([t0, t0]), np.array([0, ln0])); return un(c[1] - c[0]) - d
        b = min((least_squares(f, [a0, .3]) for a0 in (140, 180, 220)), key=lambda q: q.cost); print(k, s, 'angle', b.x[0].round(1), 'lean', b.x[1].round(2), 'left over', round(math.degrees(np.linalg.norm(b.fun)), 1), 'deg, length', round(ln0, 3))
