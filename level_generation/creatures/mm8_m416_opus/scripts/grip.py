"""Closes her two hands on the real crossbow and writes scripts/grip.json: the crossbow's place in the right fist (constant in every clip), the left hand's place on the fore-stock (for the shot) and the
finger angles. The palm is slid on until it touches, then every finger closes until it lies on the wood; nothing goes in. Needs work/rig.npz (hands and skeleton only). grip.py [R|L]"""
import sys, os, itertools, json
import attach, rt
from attach import *
from scipy.spatial.transform import Rotation as Ro
r = rt.Rig('work/rig.npz'); ix = r.ix; PN = np.array([str(x) for x in r.g['parts']]); PT = PN[r.g['part']]; F = r.g['f']; OUT = P / 'scripts/grip.json'; J = json.loads(OUT.read_text()) if OUT.exists() else {}
cv, cf, _, _ = attach.crossbow(); XT = Tree(cv, cf)
def hand(s):
    part = 'Arm.R' if s == 'R' else 'Glove'; H = ix[f'B_{s}_Hand']; R, p = r.BR[H], r.Bp[H]; k = np.nonzero((PT == part) & (np.linalg.norm(r.V - p, axis=1) < .24) & (r.W[:, [i for i, n in enumerate(r.NM) if n.startswith((f'B_{s}_Hand', f'B_{s}_Finger'))]].sum(1) > .35))[0]; f = F[np.isin(F, k).all(1)]
    fw = np.stack([sum(r.W[:, ix[f'B_{s}_Finger{i}{j}']] for j in (1, 2, 3) if f'B_{s}_Finger{i}{j}' in ix) for i in range(1, 6)], 1); return dict(s=s, H=H, R=R, p=p, k=k, f=f, fw=fw)
DIP = .65
def pose(h, ang, th=(0, 0, 0)):
    """hand points (vertices and face centres) in the hand's axes for finger angles ang (5,2) degrees and a turn of the thumb's base"""
    s = h['s']; R = r.BR[None].copy(); c = np.radians(ang)
    for k in range(5):
        for j in range(2 if k == 0 else 3):
            i = ix[f'B_{s}_Finger{k + 1}{j + 1}']; g = 1 if k == 0 else np.sign(r.BR[i][:, 1] @ r.BR[ix[f'B_{s}_Finger31']][:, 1]); base = R[:, r.par[i]] @ r.BR[r.par[i]].T @ r.BR[i]; q = Ro.from_rotvec([0, g * (c[k, j] if j < 2 else DIP * max(c[k, 1], 0)), 0]).as_matrix()
            if k == 0 and j == 0: q = Ro.from_rotvec(np.radians(th)).as_matrix() @ q
            R[:, i] = base @ q
    X = r.skin(R, r.fk(R, r.Bp[0][None]), h['k'])[0]; return (X - h['p']) @ h['R']
def solve(s, M, off, slide, lim_a, lim_b, thumb, first=0., cost_t=None, quick=False):
    """M: crossbow axes in the hand (columns), off: a point of the crossbow (its own axes) to lie at `slide[0]` + d * slide[1] in the hand"""
    h = hand(s); k = h['k']; m = {v: i for i, v in enumerate(k)}; fc = np.array([[m[x] for x in t] for t in h['f']]); fw = h['fw'][k]; dst = lambda X, d: XT.signed((np.vstack([X, X[fc].mean(1)]) - slide[0] - d * slide[1]) @ M + off); lab = lambda w: np.r_[w, w[fc].mean(1)]
    ang = np.zeros((5, 2)); ang[1:] = -8; X = pose(h, ang); palm = lab((fw.sum(1) < .25).astype(float)) > .99; d = 0.
    for _ in range(40): d += ((float(os.environ.get('LG', .0025)) if s == 'L' else .0006) - dst(X, d)[palm].min()) * .7
    near = np.sort(dst(X, d)[palm])[:40].mean()
    if not quick: print(s, 'palm gap mm', round(1e3 * float(dst(X, d)[palm].min()), 2), 'moved', round(d * 1e3, 1))
    cl = {}; tot = 1e3 * near
    for q in ((2, 3, 4, 1) if s == 'L' else (1, 2, 3, 4)):
        sel = lab(fw[:, q]) > .45; tip = lab(r.W[k][:, ix[f'B_{s}_Finger{q + 1}3']]) > .5; one = sel & ~tip; best = (9e9,)
        for a in range(-30 if q == 1 and s == 'L' and not quick else lim_a[0], *lim_a[1:]):
            for b in range(*lim_b):
                ang[q] = a, b; D = dst(pose(h, ang), d); x = D[sel]; e = 1e3 * (np.sort(D[one])[:10].mean() + 1.5 * np.sort(D[tip])[:max(8, tip.sum() // 3)].mean()) + 60 * max(0, .0002 - x.min()) * 1e3 + .01 * abs(b - a * .8); 
                if q == 1 and s == 'L': e += 1.0 * (abs(a - ang[2][0]) + abs(b - ang[2][1]))
                if q > (2 if s == 'L' else 1): e += (.45 if s == 'L' else .035) * (abs(a - ang[q - 1][0]) + abs(b - ang[q - 1][1]))
                if e < best[0]: best = (e, a, b, x.min(), D[tip].min())
        ang[q] = best[1:3]; tot += best[0]; cl[q + 1] = (best[1:3], round(1e3 * float(best[3]), 1), round(1e3 * float(best[4]), 1))
    if quick: return tot, d
    sel = lab(fw[:, 0]) > .35; tip = lab(r.W[k][:, ix[f'B_{s}_Finger12']]) > .6; X0 = pose(h, ang); oth = X0[fw[:, 1:].sum(1) > .5]; from scipy.spatial import cKDTree; KT = cKDTree(oth); best = (9e9,)
    for t in itertools.product(*thumb):
        ang[0] = t[3:]; X = pose(h, ang, t[:3]); D = dst(X, d); x = D[sel]; g = KT.query(X[fw[:, 0] > .5])[0].min(); e = 1e3 * (.6 * np.sort(x)[:8].mean() + 1.2 * np.sort(D[tip])[:4].mean()) + 60e3 * max(0, .0002 - x.min()) + 40e3 * max(0, .0045 - g) + .03 * np.abs(t[:3]).sum() + .02 * abs(t[4] - 15) + (cost_t(X[fw[:, 0] > .6]) if cost_t else 0)
        if e < best[0]: best = (e, t, x.min(), D[tip].min(), g)
    ang[0] = best[1][3:]; print('  fingers (angles), gap mm, tip gap mm', cl, '\n  thumb', best[1], [round(1e3 * float(x), 1) for x in best[2:]]); p_h = slide[0] + d * slide[1] - M @ off
    J[s] = dict(p=p_h.tolist(), R=M.tolist(), curl=ang.tolist(), thumb=list(map(float, best[1][:3]))); return h
def frame(z, y): y = un(np.asarray(y, float)); z = un(z - y * (z @ y)); return np.c_[np.cross(y, z), y, z]
for s in (sys.argv[1:] or ["R", "L"]) if __name__ == "__main__" else ():
    h = hand(s); L_ = lambda n: (r.Bp[ix[n]] - h['p']) @ h['R']; kn = np.array([L_(f'B_{s}_Finger{i}1') for i in range(2, 6)]); e, m = np.array([-1., 0, 0]), np.array([0, 0, 1.]); pk = un((kn[3] - kn[0]) * [0, 1, 0]); print(s, 'knuckles', kn.round(3).tolist())
    if s == 'R':                                             # pistol grip: the handle runs from the first finger to the little one, a little diagonally
        def place(t, fe, ro, hs): t = math.radians(t); ax = un(pk * math.cos(t) - e * math.sin(t)); q = frame(e, ax); M = Ro.from_rotvec(e * math.radians(ro)).as_matrix() @ q @ frame(np.array([0, 0, 1.]), HA).T; return M, HC + HA * hs, (kn[0] * [1, 1, 0] - e * fe, m)
        GH = .053; A_l, B_l, TH = (0, 97, 6), (0, 115, 6), (range(-40, 61, 20), range(-60, 61, 20), range(-60, 61, 20), range(-20, 61, 20), range(0, 81, 20))
        all_ = sorted((solve(s, *place(t, fe, ro, GH), (0, 100, 9), (0, 118, 9), TH, quick=True) + ((t, fe, ro),) for t in (-9,) for fe in (.016, .024, .032, .040) for ro in (-10, 0, 10)), key=lambda x: x[0]); best = all_[0]; print(*[(round(float(x[0]), 1), x[2]) for x in all_[:8]]); solve(s, *place(*best[2], GH), A_l, B_l, TH)
    else:                                                    # the fore-stock lies in the palm, the fingers come up on her right side, the thumb on her left
        t = math.radians(float(os.environ.get("LT", 45))); x_ = un(e * math.cos(t) - pk * math.sin(t) * -1.); zc = un(-pk * math.cos(t) - e * -math.sin(t)); zc = un(-pk - m * (-pk @ m)); zc = un(zc * math.cos(t) + e * math.sin(t)); M = np.c_[np.cross(-m, zc), -m, zc] @ Ro.from_rotvec([0, 0, -math.radians(float(os.environ.get('LP', -33)))]).as_matrix(); at = kn[1] * [1, 1, 0] - e * .018
        solve(s, M, np.array([0, -.044, float(os.environ.get('LZ', .238))]), (at, m), (-18, 61, 6), (0, 67, 6), (range(-40, 61, 20), range(-60, 61, 20), range(-60, 61, 20), range(-20, 61, 20), range(0, 81, 20)))
if __name__ == "__main__": OUT.write_text(json.dumps(J, indent=1))
