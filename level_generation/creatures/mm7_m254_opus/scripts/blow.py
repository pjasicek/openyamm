"""The blow in numbers (the review tools of opus_wave want a weapon; here the fists are it): blow.py [clip] [hit seconds]. x his left, y ahead of him, z up. Per frame: fists, speed, wrist, clearance to head, horns and chest; when hips, chest, arm and fist peak; weight between the feet; knees over feet."""
import sys
from posed import *
from nb import Tree
clip = sys.argv[1] if len(sys.argv) > 1 else 'Attack'; hit = float(sys.argv[2]) if len(sys.argv) > 2 else .80; c = np.load(sys.argv[3] if len(sys.argv) > 3 else P / 'work/clips.npz'); R, p = c[clip + '|R'], c[clip + '|p']; n = len(R); t = np.arange(n) / 30; M = np.array([1, -1, 1.]); fist = {}; X_ = skin(R, p)
for s in 'LR': m = isp('Hand.' + s); fist[s] = X_[:, m].mean(1) * M
rad = float(np.linalg.norm(V[isp('Hand.R')] - V[isp('Hand.R')].mean(0), axis=1).mean()); T_ = FC[np.isin(part[FC[:, 0]], [i for i, a in enumerate(PARTS) if a.startswith(('Head', 'Crown', 'Horn', 'Socket', 'Trunk', 'Collar'))])]; u, i = np.unique(T_, return_inverse=True); clear = {s: [] for s in 'LR'}
for f in range(n):
    tr = Tree(X_[f][u], i.reshape(-1, 3))
    for s in 'LR': clear[s].append(tr.near(X_[f][isp('Hand.' + s)])[2].min())
sp = {s: np.r_[0, np.linalg.norm(np.diff(fist[s], axis=0), axis=1) * 30] for s in 'LR'}; ang = lambda j: np.r_[0, np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, ix[j]], R[1:, ix[j]])).magnitude()) * 30]
hips = np.r_[0, np.linalg.norm(np.diff(p[:, 0], axis=0), axis=1) * 30]; chest, arm = ang('B_Spine2'), .5 * (ang('B_L_UpperArm') + ang('B_R_UpperArm')); f_ = np.einsum('nij,j->ni', fr(R, ix['B_Head']), -Y); look = np.degrees(np.arctan2(f_[:, 0], -f_[:, 1])); pit = np.degrees(np.arcsin(f_[:, 2]))
com = np.array([(x @ np.ones(1) if False else x.mean(0)) for x in X_]) * M; fL, fR = (p[:, ix[f'B_{s}_Foot']] * M for s in 'LR'); wt = (com[:, 1] - fR[:, 1]) / (fL[:, 1] - fR[:, 1])
print('  f    t  | L fist left ahead up   m/s | R fist left ahead up   m/s | wrist L  R | clear cm L    R | head yaw pitch | hips m/s  chest  arm deg/s | weight on the front foot')
for f in range(n): print('%3d %.2f%s| %5.2f %5.2f %5.2f %5.1f | %5.2f %5.2f %5.2f %5.1f | %3.0f %3.0f | %5.1f %5.1f | %4.0f %4.0f | %4.2f %5.0f %5.0f | %.2f' % (f, t[f], '*' if abs(t[f] - hit) < .01 else ' ', *fist['L'][f], sp['L'][f], *fist['R'][f], sp['R'][f], bend(R, 'L')[f], bend(R, 'R')[f], clear['L'][f] * 100, clear['R'][f] * 100, look[f], pit[f], hips[f], chest[f], arm[f], wt[f]))
w = (t > hit - .24) & (t < hit + .16); pk = lambda x: t[w][x[w].argmax()]
def sub(x): i = np.flatnonzero(w)[x[w].argmax()]; a, b, d = x[i - 1], x[i], x[min(i + 1, n - 1)]; return round(float(t[i] + (a - d) / (2 * (a - 2 * b + d) + 1e-9) / 30), 3)
print('peaks: hips %s chest %s arm %s fist %s s; fist top %.1f m/s' % (sub(hips), sub(chest), sub(arm), sub(.5 * (sp['L'] + sp['R'])), max(sp['L'].max(), sp['R'].max())))
q = (t > .15) & (t < 1.3); s_ = np.maximum(sp['L'], sp['R']); still = (s_ < .35) & q; print('frames with still fists between .15 and 1.3 s:', np.flatnonzero(still).tolist())
for s, k in (('L', 1), ('R', -1)):
    kn, fo, to = (p[:, ix[f'B_{s}_{x}']] * M for x in ('Calf', 'Foot', 'Toe0')); d = to - fo; e = kn - fo; a = np.degrees(np.arctan2(e[:, 0], e[:, 1]) - np.arctan2(d[:, 0], d[:, 1])); z = np.linalg.norm(e[:, :2], axis=1) > .08; print(s, 'knee against the foot, degrees', a[z].min().round().astype(int) if z.any() else None, a[z].max().round().astype(int) if z.any() else None)
