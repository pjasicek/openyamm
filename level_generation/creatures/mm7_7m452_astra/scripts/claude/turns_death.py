"""turns_death.py: turns.py with Death included. turns.py <clips>: the game turns the head to 45 deg yaw and 25 deg pitch (half in the neck, half in the head). At the four corners in every living clip:
how deep head, ears and topknot go into fleece, doublet and arms, and how near the billhook comes to them (mm)"""
from solve import *
from kit import Rig, clips
from geo import Tree
from itertools import product
b = Rig(P / 'work/claude/rig.npz'); h = np.load(P / 'work/claude/bill_high.npz'); bv = np.vstack([h[m + '|v'][::9] for m in ('Haft', 'Blade', 'Iron')]); hw = b.w[:, [IX['B_Head'], IX['HairRoot'], IX['HairTip']]].sum(1); hd = hw > .9; nk = b.w[:, IX['B_Neck']] > .02
tag = np.empty(len(b.v), object); tag[b.f.ravel()] = np.repeat(b.tag, 3); FB = b.f[(hw[b.f].max(1) < .01) & ~nk[b.f].any(1)]; TB = b.tag[(hw[b.f].max(1) < .01) & ~nk[b.f].any(1)]; lock = tag == 'Lock'; HF = b.f[hd[b.f].all(1) & ~np.isin(b.tag, ['Lock'])]
ARM = [b.f[(b.w[b.f][:, :, [q for n, q in IX.items() if n.startswith(f'B_{k}_') and any(z in n for z in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]].sum(2).min(1) > .5) & np.isin(b.tag, ['Skin', 'Cuff' + k])] for k in 'LR']; WOOL = {'Fleece' + k: b.f[b.tag == 'Fleece' + k] for k in 'LR'}; e_ = [np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1) for f in WOOL.values()]; print('open edges of the fleece', [int((np.unique(q, axis=0, return_counts=True)[1] == 1).sum()) for q in e_])
def inside(pt, T):
    """winding number: really inside the arm? the side of the nearest face alone misjudges points at its open ends"""
    a, b_, c = [T[None, :, k] - pt[:, None] for k in range(3)]; la, lb, lc = [np.linalg.norm(x, axis=2) for x in (a, b_, c)]; num = np.einsum('ijk,ijk->ij', a, np.cross(b_, c)); den = la * lb * lc + (a * b_).sum(2) * lc + (b_ * c).sum(2) * la + (c * a).sum(2) * lb; return np.abs(np.arctan2(num, den).sum(1) / (2 * np.pi)) > .5
for c, (r, p) in clips(sys.argv[1]).items():
    if c == 'Dead' or (len(sys.argv) > 2 and sys.argv[2] not in ('all', c)): continue
    res = []
    for yaw, pit in product(*(eval(sys.argv[3]) if len(sys.argv) > 3 else ((45, -45), (25, -25)))):
        E = Ro.from_rotvec(Ro.from_euler('ZX', [yaw, pit], degrees=True).as_rotvec() / 2).as_matrix(); w = [0, '', 0]; wl = [0, '', 0]; wb = [9, 0]
        for i in range(0, len(r), 2):
            R, q = r[i].copy(), p[i].copy()
            for j0, js in (('B_Neck', ('B_Neck', 'B_Head', 'HairRoot', 'HairTip')), ('B_Head', ('B_Head', 'HairRoot', 'HairTip'))):
                o = q[IX[j0]].copy()
                for j in js: q[IX[j]] = o + E @ (q[IX[j]] - o); R[IX[j]] = E @ R[IX[j]]
            v = b.skin(R, q); T = Tree(v, FB)
            for sel, x in ((hd & ~lock, w), (lock, wl)):
                s = v[sel]; d, k, cl, _, n = T.near(s, .06); dp = np.where(d < .055, -((s - cl) * n).sum(1), 0); dp = np.where(np.abs(dp) > .7 * d, dp, 0); hot = np.flatnonzero((dp > .001) & np.isin(TB[k], ['Skin', 'CuffL', 'CuffR'])); dp[hot] *= (inside(s[hot], v[ARM[0]]) | inside(s[hot], v[ARM[1]])) if len(hot) else 1; hot = np.flatnonzero((dp > .001) & np.isin(TB[k], list(WOOL))); dp[hot] *= np.any([inside(s[hot], v[WOOL[q]]) for q in WOOL], 0) if len(hot) else 1; m = dp.argmax()
                if dp[m] > x[0]: x[:] = [dp[m], TB[k[m]], i]
            H = Tree(v, HF); d, k, cl, _, n = H.near(bv @ r[i, IX['Sword']].T + p[i, IX['Sword']], .3); s = ((bv @ r[i, IX['Sword']].T + p[i, IX['Sword']] - cl) * n).sum(1); g = np.where((s < 0) & (np.abs(s) > .7 * d), s, d); hb_ = np.flatnonzero(g < 0); g = np.where(d < .299, g, .3); g[hb_] = np.where(inside((bv @ r[i, IX['Sword']].T + p[i, IX['Sword']])[hb_], v[HF]), g[hb_], d[hb_]) if len(hb_) else g[hb_]; g = g.min()
            if g < wb[0]: wb = [g, i]
        res.append(f'{yaw:+d}/{pit:+d}: head {w[0] * 1e3:.0f} {w[1]}@{w[2]}, topknot {wl[0] * 1e3:.0f} {wl[1]}@{wl[2]}, billhook off head {wb[0] * 1e3:.0f}@{wb[1]}')
    print(f'{c:9s}', ' | '.join(res), flush=True)
