"""Clearance (mm) between the string at rest and the bow arm in stand, over roll, yaw and place of the bow: tune_carry.py"""
import io, contextlib, itertools
src = (__import__('pathlib').Path(__file__).parent / 'clips.py').read_text().split('# --- gaits')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
arm = isp('Mail.L') | isp('Hand.L') & (W[:, [HL]].sum(1) < .3); leg = isp('Tunic', 'Thighs', 'Boot')
from scipy.spatial import cKDTree
res = []; R0, r0 = stand()
for ROLL, OUT_X, FWD, PITCH in itertools.product((-.7, -.5, -.3, -.1, .1, .3, .5), (.17, .20, .23), (.05, .09), (26, 34)):
    R = R0[:1].copy(); carry(R, r0[:1], pitch=PITCH) if False else None
    R = np.repeat(R0[:1], 2, 0); rt = np.repeat(r0[:1], 2, 0); carry(R, rt, pitch=PITCH); R[:, BO] = R[:, HL] @ bow_in_hand; [R.__setitem__((slice(None), ix[k]), R[:, BO]) for k in ('BowTop', 'BowBottom', 'BowNock')]; ro = rolls(R); p = fk(R, rt); v = skin(R[:1], p[:1])[0]; B, G = R[0, BO], p[0, BO]
    s = G + np.array([[0, BRC, z] for z in np.linspace(-TIE, TIE, 160)]) @ B.T; bw = np.load(P / 'work/bow.npz')['v'] @ B.T + G; f = arm; d1 = cKDTree(np.concatenate([v[f], v[FC[f[FC].all(1)]].mean(1)])).query(s)[0].min(); d2 = min(cKDTree(np.concatenate([v[leg], v[FC[leg[FC].all(1)]].mean(1)])).query(np.concatenate([s, bw]))[0].min(), 1)
    k = p[0, ix['B_L_Forearm']]; w = p[0, HL]; q = np.linspace(0, 1, 60)[:, None] * (w - k) + k; i = np.unravel_index(np.linalg.norm(s[:, None] - q[None], axis=2).argmin(), (160, 60)); axd = np.linalg.norm(s[i[0]] - q[i[1]]) * 1000
    res.append((round(min(d1, .05) * 1000 + min(d2, .03) * 1000 - max(0, bend(R, 'L')[0] - 25) * .7, 1), round(d1 * 1000), round(axd), round(d2 * 1000), round(bend(R, 'L')[0]), ROLL, OUT_X, FWD, PITCH, ro['L'][2:]))
for r in sorted(res, key=lambda r: -r[0])[:16]: print(r)
print('now'); [print(r) for r in res if r[5] == .1 and r[6] == .2 and r[7] == .09]
