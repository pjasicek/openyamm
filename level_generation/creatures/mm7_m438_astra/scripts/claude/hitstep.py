"""hitstep.py <in.glb> <out.glb>: Hit, balance. The blow throws him back over both nailed soles (centre of mass 3 to 4 cm behind the heels); now his left foot steps back, catches him and comes home, as the sprite lifts that foot
(frames na, nd). Trunk, arms and head stay as they were; only the left leg is solved again."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import *
from blow import patch, rx, rz, ease, names, J, offset, leg, align, unit
src, dst = sys.argv[1:3]; BACK, LIFT, OUT = .235, .055, .03
g = G('', src); t, m = g.world('Hit'); M = np.stack([m[g.n[k]['name']] for k in g.j['skins'][0]['joints']], 1); r = C @ M[:, :, :3, :3] @ C.T; p = M[:, :, :3, 3] @ C.T; r /= np.linalg.norm(r, axis=2, keepdims=True)
f = np.arange(len(t), dtype=float); a, b = ease(f, 3, 8), ease(f, 14, 20); s = a - b; up = np.sin(np.pi * a) + np.sin(np.pi * b); T0 = p[:, J('L_Foot')].copy(); worst = 0
for i in range(len(t)):
    if s[i] == 0 and up[i] < 1e-6: continue
    F = rx(14 * up[i]) if (rx(14.) @ np.array([0, -1., 0]))[2] < 0 else rx(-14 * up[i]); ft = p[i, J('L_Foot')] + np.array([OUT * s[i], BACK * s[i], LIFT * up[i]]); th = p[i, J('L_Thigh')]; d = ft - th; L = np.linalg.norm(d); worst = max(worst, L)
    if L > .836: ft[2] += L - .836; d = ft - th
    kn = leg(th, d, 9); old = r[i].copy()
    for n, v in (('Thigh', kn - th), ('Calf', ft - kn)): r[i, J('L_' + n)] = rz(9) @ align(rz(-9) @ unit(v))
    for n in ('Foot', 'Toe0'): r[i, J('L_' + n)] = F @ old[J('L_' + n)]
    p[i, J('L_Calf')] = kn; p[i, J('L_Foot')] = ft; p[i, J('L_Toe0')] = ft + r[i, J('L_Foot')] @ offset[J('L_Toe0')]
    if i in (3, 4, len(t) - 5): print('frame', i, 'change of thigh, calf (deg)', [round(float(np.degrees(np.arccos(np.clip((np.trace(old[J('L_' + n)].T @ r[i, J('L_' + n)]) - 1) / 2, -1, 1)))), 1) for n in ('Thigh', 'Calf')])
patch(src, dst, 'Hit', p, r); print('longest leg', round(worst, 3), 'of .839; step back', BACK)
