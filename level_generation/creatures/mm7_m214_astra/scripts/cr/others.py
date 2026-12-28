"""Changes of the clips besides the shot: Hit - the blow pushes the hips back and down over the planted feet, the knees give and push her up again. Length and trunk unchanged.
others.py -> work/cr/clips.npz (Hit from clips0.npz)."""
from reik import *
import sys; sys.path.insert(0, str(P / 'scripts')); from motion import keys
c = dict(np.load(P / 'work/cr/clips0.npz')); f0 = P / 'work/cr/clips.npz'; d = dict(np.load(f0)); R, p = c['Hit|R'].copy(), c['Hit|p'].copy(); n = len(R); f = np.arange(n, dtype=float); p0 = p.copy()
g = np.c_[keys(f, [(0, 0), (4, -.010), (9, -.006), (18, 0)]), keys(f, [(0, 0), (2, .010), (5, .052), (8, .046), (13, .012), (18, 0)]), keys(f, [(0, 0), (2, -.006), (5, -.040), (8, -.046), (12, -.018), (18, 0)])]
leg = [ix[f'B_{s}_{x}'] for s in 'LR' for x in ('Foot', 'Toe0') if f'B_{s}_{x}' in ix]; k = [i for i in range(len(NM)) if i not in leg]; p[:, k] += g[:, None]
for s in 'LR':
    a, b, e = (ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot')); fw = p0[:, b] - .5 * (p0[:, a] + p0[:, e]); fw = np.where(np.linalg.norm(fw, axis=1)[:, None] > .02, fw, [0, -.03, 0]); p[:, b] = .5 * (p[:, a] + p[:, e]) + fw; print(s, 'reach mm', round(1000 * limb(R, p, s, 'leg').max(), 1), 'knee lowest m', p[:, b, 2].min().round(3))
r = helpers(R, p); L = max(abs(np.linalg.norm(p[:, i] - p[:, PAR[i]], axis=1) - np.linalg.norm(pos[i] - pos[PAR[i]])).max() for i in range(len(NM)) if PAR[i] >= 0 and not NM[i].startswith(('Bow', 'Arrow', 'Socket'))); print('bone error mm', round(1000 * L, 2), 'end against Standing mm', round(1000 * float(np.abs(p[-1] - p0[-1]).max()), 3))
d |= {'Hit|R': R, 'Hit|p': p}
# Standing: one breath per loop - chest opens, shoulders rise, the head keeps looking ahead. Before, chest and hips only shifted together by 12 mm
R, p = c['Standing|R'].copy(), c['Standing|p'].copy(); n = len(R); b = (1 - np.cos(2 * np.pi * np.arange(n) / (n - 1))) / 2; b = b ** .85
def below(j): return [i for i in range(len(NM)) if (lambda q: any(q(i)))(lambda i: (lambda ch: (k == j for k in ch))(chain(i)))]
def chain(i):
    r = [i]
    while PAR[r[-1]] >= 0: r.append(PAR[r[-1]])
    return r
def turn(j, axis, deg):
    kids = below(ix[j]); t = np.radians(deg) * b; co, si = np.cos(t), np.sin(t); Q = np.tile(np.eye(3), (n, 1, 1)); u, v = [(1, 2), (2, 0), (0, 1)][axis]; Q[:, u, u] = co; Q[:, v, v] = co; Q[:, u, v] = -si; Q[:, v, u] = si; o = p[:, ix[j]].copy()
    for i in kids: R[:, i] = Q @ R[:, i]; p[:, i] = o + np.einsum('nab,nb->na', Q, p[:, i] - o)
turn('B_Spine', 0, -.6); turn('B_Spine1', 0, -1.2); turn('B_Neck', 0, 1.6); turn('B_L_Clavicle', 1, -1.8); turn('B_R_Clavicle', 1, 1.8)
q = c['Standing|p']; print('Standing: moved mm', {k: (1000 * np.abs(p[:, ix[k]] - q[:, ix[k]]).max(0)).round(1).tolist() for k in ('B_L_UpperArm', 'B_Head', 'B_L_Hand', 'Bow', 'B_L_Foot')}, 'loop', float(np.abs(p[-1] - p[0]).max()))
d |= {'Standing|R': R, 'Standing|p': p}; np.savez(f0, **d)
