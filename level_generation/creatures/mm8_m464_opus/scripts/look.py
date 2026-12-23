"""look.py <out.png>: head turned as the game turns it (neck and head share the turn, claude_shared/look_check.py), seen from where she looks and from behind; prints how deep collar and jaw, nape hair and collar meet, and the back faces."""
import sys
from anim import *
from geo import view
from PIL import Image, ImageDraw
d = np.load(P / 'work/clips.npz'); R0, r0 = d['Standing|R'][:1], d['Standing|p'][:1, 0]; HD = F[BASE[F[:, 0]] == 'Head']; HA = F[np.isin(BASE[F[:, 0]], ('Hair', 'Locks'))]; CF = F[BASE[F[:, 0]] == 'Collar']; CV = np.nonzero((BASE == 'Collar') & (r.V[:, 2] > np.where(r.V[:, 1] > 0, 1.412, 1.40)))[0]; JAW = np.nonzero((BASE == 'Head') & (r.V[:, 2] > 1.455))[0]; TIP = np.nonzero(np.isin(BASE, ('Hair', 'Locks')))[0]; rows = [[], []]
JF = F[np.isin(BASE[F[:, 0]], ('Collar', 'Jacket'))]
for yaw, pitch in ((0, 0), (35, 0), (-35, 0), (60, 0), (-60, 0), (60, -20), (-60, -20), (45, -20), (-45, -20), (0, -20), (0, 35), (60, 25), (-60, 25)):
    q = (Ro.from_rotvec([0, 0, math.radians(yaw)]) * Ro.from_rotvec([-math.radians(pitch), 0, 0])).as_rotvec() / 2; S = Ro.from_rotvec(q).as_matrix(); R = R0.copy(); R[0, ix['B_Neck']] = S @ R0[0, ix['B_Neck']]; R[0, ix['B_Head']] = S @ S @ R0[0, ix['B_Head']]; p = r.fk(R, r0); X = r.skin(R, p)[0]
    def dp(idx, f, lim): T = Tree(X, f); dd, i, c, _, n = T.near(X[idx], lim); so = ((X[idx] - c) * n).sum(1); return round(1000 * float(np.where((i < 0) | (so > 0), 0, dd).max()), 1)
    print((yaw, pitch), 'collar in neck/jaw mm', dp(CV, HD, .02), 'jaw in collar/jacket', dp(JAW, JF, .012), 'hair in collar', dp(TIP, CF, .006))
    for k, az in enumerate((yaw, yaw + 160)): im = Image.fromarray((np.clip(view(X, F, r.g['col'][r.g['part']], az, 0 if k == 0 else 12, p[0, ix['B_Head']] + [0, 0, .02], .36, 420, cull=True), 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 4), f'{yaw},{pitch}', fill=(255, 235, 140)); rows[k].append(np.asarray(im))
rr = [np.concatenate(x, 1) for x in rows]; Image.fromarray(np.concatenate(rr)).save(P / sys.argv[1])
