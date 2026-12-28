"""clash.py <clips> [clip]: every frame: how deep the billhook goes into the body (hands left out), and how deep forearms and hands go into head and trunk or each other (mm)"""
from solve import *
from kit import Rig, clips
from geo import Tree, tri
b = Rig(P / 'work/claude/rig.npz'); h = np.load(P / 'work/claude/bill_high.npz'); bv = np.vstack([h[m + '|v'][::9] for m in ('Haft', 'Blade', 'Iron')]); jn = lambda *k: b.w[:, [i for m, i in IX.items() if any(q in m for q in k)]].sum(1)
hand = {k: jn(f'B_{k}_Hand', f'B_{k}_Finger') for k in 'LR'}; fore = {k: jn(f'B_{k}_Forearm') for k in 'LR'}; arm = {k: jn(f'B_{k}_Forearm', f'B_{k}_Hand', f'B_{k}_Finger') for k in 'LR'}; up = {k: jn(f'B_{k}_UpperArm') for k in 'LR'}
fm = lambda w, t=.5: w[b.f].min(1) > t; no_hand = ~(fm(hand['L'], .3) | fm(hand['R'], .3)); trunk = (sum(arm.values()) + sum(up.values()))[b.f].max(1) < .25; soft = np.isin(b.tag, ['FleeceL', 'FleeceR', 'Hem', 'Lock', 'Lining', 'Skirt'])
import skel; RB = skel.rest(); n_ = np.cross(b.v[b.f[:, 1]] - b.v[b.f[:, 0]], b.v[b.f[:, 2]] - b.v[b.f[:, 0]]); m_ = b.v[b.f].mean(1)      # the turned-in mouths of the bracers face their own arm: not an outer surface
for k in 'LR': e_, h_ = RB[IX[f'B_{k}_Forearm']], RB[IX[f'B_{k}_Hand']]; x_ = (h_ - e_) / np.linalg.norm(h_ - e_); q_ = m_ - e_; q_ = q_ - (q_ @ x_)[:, None] * x_; no_hand &= ~((b.tag == 'Cuff' + k) & ((n_ * q_).sum(1) < .3 * np.linalg.norm(n_, axis=1) * np.linalg.norm(q_, axis=1)))
nl = arm['L'][b.f].max(1) < .02; nr = arm['R'][b.f].max(1) < .02; keep = nl & nr; FT, TT = b.f[keep], b.tag[keep]; OKT = trunk[keep] & ~soft[keep] & ~((v0_ := b.v[FT].mean(1))[:, 2] < .72)
FA = b.f[(arm['R'][b.f].min(1) > .5)]; e_ = np.sort(np.vstack([FA[:, [0, 1]], FA[:, [1, 2]], FA[:, [2, 0]]]), 1); u_, n_ = np.unique(e_, axis=0, return_counts=True); rim = np.unique(u_[n_ == 1]); OKA = ~np.isin(FA, rim).any(1); e_ = np.sort(np.vstack([FT[:, [0, 1]], FT[:, [1, 2]], FT[:, [2, 0]]]), 1); u_, n_ = np.unique(e_, axis=0, return_counts=True); OKT &= ~np.isin(FT, np.unique(u_[n_ == 1])).any(1)
def inside(pt, T):
    """winding number: the side of the nearest face alone misjudges points near folds and open edges"""
    a, b_, c = [T[None, :, k] - pt[:, None] for k in range(3)]; la, lb, lc = [np.linalg.norm(x, axis=2) for x in (a, b_, c)]; num = np.einsum('ijk,ijk->ij', a, np.cross(b_, c)); den = la * lb * lc + (a * b_).sum(2) * lc + (b_ * c).sum(2) * la + (c * a).sum(2) * lb; return np.abs(np.arctan2(num, den).sum(1) / (2 * np.pi)) > .5
def deep(T, ok, q, shell):
    """points q under the outer faces of the posed body: the nearest face counts, and only when it belongs to the wanted parts"""
    d, i, c, _, n = T.near(q, .09); s = ((q - c) * n).sum(1); s = np.where((d < .085) & (np.abs(s) > .7 * d) & ok[i], -s, 0); hot = np.flatnonzero(s > .004); s[hot] *= inside(q[hot], shell) if len(hot) else 1; k = s.argmax(); return max(0, s[k]) * 1e3, i[k]
SH = b.f[~soft & ~np.isin(b.tag, ['Buckle', 'Belt', 'Ring', 'Root', 'Eye', 'StudL', 'StudR', 'SoleL', 'SoleR', 'CuffL', 'CuffR'])]; SH_ = SH[(arm['L'] + arm['R'])[SH].max(1) < .5]
if __name__ == '__main__':
    for c, (r, p) in clips(sys.argv[1]).items():
        if len(sys.argv) > 2 and c not in sys.argv[2:]: continue
        o = []
        for i in range(len(r)):
            v = b.skin(r[i], p[i]); w = bv @ r[i, IX['Sword']].T + p[i, IX['Sword']]; T0 = Tree(v, b.f); a, ia = deep(T0, no_hand & ~soft, w, v[SH]); x = [a, b.tag[ia]]; Tt = Tree(v, FT)
            for k in 'LR': d, j = deep(Tt, OKT, v[arm[k] > .8], v[SH_]); x += [d, TT[j]]
            d, j = deep(Tree(v, FA), OKA, v[arm['L'] > .8], v[FA]); x += [d]; o.append(x)
        D = A([[x[0], x[2], x[4], x[6]] for x in o]); m = D.argmax(0); print(f"{c:9s} billhook {D[m[0], 0]:5.1f} mm in {o[m[0]][1]} at {m[0]} | left arm {D[m[1], 1]:5.1f} in {o[m[1]][3]} at {m[1]} | right arm {D[m[2], 2]:5.1f} in {o[m[2]][5]} at {m[2]} | arm in arm {D[m[3], 3]:5.1f} at {m[3]}; frames over 5 mm: billhook {np.flatnonzero(D[:, 0] > 5).tolist()} L {np.flatnonzero(D[:, 1] > 5).tolist()} R {np.flatnonzero(D[:, 2] > 5).tolist()} arms {np.flatnonzero(D[:, 3] > 5).tolist()}")
