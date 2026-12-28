"""shape3.py: second review (merged_2.md), shape and weights, after the UV freeze. Reads the painted game mesh work/f2/body.npz and club.npz (softplaces.py), which stays the ground of all maps (tx_*.py), and writes the mesh that is exported and measured:
work/f2/body3.npz, club3.npz (points, weights, triangles, and the UVs per triangle corner) and work/body.npz, club.npz (clay, clips, gates). Points move, some triangles go, few new ones take their picture from places already painted. mm, bind pose."""
from tx import *
from meshops import loops
import scipy.sparse as sp
from scipy.interpolate import PchipInterpolator as Pch
g = dict(np.load(F2 / 'body.npz')); v = g['v'].astype(float) * 1000; f = g['f'].astype(int); pt = g['part'].astype('U16'); lin = np.load(F2 / 'lining.npy'); v0 = v.copy()
Wt = np.zeros((len(v), len(NAMES))); [np.add.at(Wt, (np.arange(len(v)), g['j'][:, b].astype(int)), g['w'][:, b]) for b in range(4)]
UV = np.full((len(f), 3, 2), np.nan); SH = np.zeros(len(f), int)
for k, n in enumerate(('Head', 'Body')):
    u = np.load(F2 / f'uv_{n}.npz'); q = u['uv']
    if n == 'Body': from tx_export import unfold; q = unfold(dict(v=g['v'], f=g['f']), u)
    UV[u['fid']] = q; SH[u['fid']] = k
assert np.isfinite(UV).all()
has = lambda *n: np.isin(pt, n); LEGP = ('Seat', 'L trouser', 'R trouser'); q0 = np.unique(np.round(v, 2), axis=0, return_inverse=True)[1].ravel()
def nrm(p, f_): return vnormals(p, f_)
def key(x, a, b): return Pch(a, b)(np.clip(x, a[0], a[-1]))
# ------------------------------------------------------------------------------------------ right shin: narrow from the front, flesh behind the bones
SHIN = has('Knee', 'Shreds', 'Ankle', 'Shins'); x, y, z = v.T; a_, b_ = JP('R_Calf', 'R_Foot'); ax_x = np.interp(z, [b_[2], a_[2]], [b_[0], a_[0]]); m = SHIN & (z < 545)
def shin(p, bone):
    p = p.copy(); x, y, z = p.T; cx = np.interp(z, [90, 150, 260, 420, 520], [-88, -88, -84, -87, -88]); kx = key(z, [85, 118, 150, 200, 260, 330, 400, 460, 540], [1, .97, .90, .78, .72, .74, .82, .90, 1]); fr = np.interp(z, [90, 260, 480], [-22, -26, -30])
    nb = noise(np.c_[z * 0 + 40, z * 0, z], 1 / 46, 911, 2); ky = key(z, [95, 125, 165, 215, 270, 330, 385, 430, 520], [1, 1.16, 1.36, 1.58, 1.70, 1.52, 1.05, .92, 1]) * (1 + .13 * nb * ss(120, 170, z) * ss(400, 340, z)); d = y - fr
    if bone: kx = 1 - (1 - kx) * .75; ky = 1.
    return np.c_[cx + (x - cx) * kx, fr + d * np.where(d > 0, ky, 1.), z]
v[m & ~has('Shins') & (z < 330) & (z > 120), 1] = np.minimum(y, 34 + 5 * noise(v, 1 / 30, 77, 2))[m & ~has('Shins') & (z < 330) & (z > 120)]; mf = m & ~has('Shins'); mb = m & has('Shins'); v[mf] = shin(v[mf], False)
# the bones: round shafts instead of boards; each ring keeps its middle
for c, r in ((-1, 0), (1, 0)): pass
fb = np.flatnonzero(has('Shins')[f].all(1)); lab = sp.csgraph.connected_components(sp.coo_matrix((np.ones(3 * len(fb)), (q0[f[fb]].ravel(), q0[f[fb]][:, [1, 2, 0]].ravel())), (q0.max() + 1,) * 2), directed=False)[1]
for l in np.unique(lab[q0[f[fb]]]):
    i = np.flatnonzero(has('Shins') & (lab[q0] == l)); p = v[i]; A0, A1 = p[p[:, 2] < p[:, 2].min() + 25].mean(0), p[p[:, 2] > p[:, 2].max() - 60].mean(0); u = unit(A1 - A0); t = (p - A0) @ u; o = np.argsort(t); c = A0 + t[:, None] * u; w = np.exp(-((t[:, None] - t[None]) / 22) ** 2); cc = (w[:, :, None] * (p - c)[None]).sum(1) / w.sum(1)[:, None]; d = p - c - cc; r = np.linalg.norm(d, axis=1); R = np.median(r); big = R > 9
    tgt = (10.5 if big else 6.0) * (1 + .10 * np.sin(t / 31 + l)); rn = np.where(r > .35 * R, .25 * r * tgt / np.maximum(R, 1) + .75 * tgt, r * tgt / np.maximum(R, 1)); keep = ss(18, 45, t - t.min()) * ss(0, 40, t.max() - t); rn = r * (1 - keep) * tgt / R + rn * keep; q = c + cc + d / np.maximum(r, 1e-6)[:, None] * rn[:, None]; v[i] = shin(q, True); print('bone', 'main' if big else 'thin', 'radius', R.round(1), '->', np.median(rn).round(1))
# ------------------------------------------------------------------------------------------ torn right arm: broad from the front, flat from the side, cut 6 to 7 sprite pixels higher
ARM = has('R arm', 'Stump', 'Stump splinters'); i = np.flatnonzero(ARM); l, a, d, n = arm_axis(v[i]); A = JP('R_UpperArm'); u = unit(JP('R_Forearm') - A)[0]; bone = pt[i] == 'Stump splinters'; w = ss(1420, 1330, v[i][:, 2]) * 0 + ss(35, 120, l)
ga = key(l, [60, 130, 200, 250, 300, 345, 380], [1, 1.10, 1.17, 1.22, 1.34, 1.36, 1.30]); gd = key(l, [40, 110, 180, 250, 300, 380], [1, .84, .76, .78, .92, .96]); up = 56 * key(l, [70, 190, 290], [0, .55, 1.])
ca = np.interp(l, [0, 100, 250, 330], [0, 1, 3, 3]); a2, d2 = np.where(bone, a, ca + (a - ca) * ga), np.where(bone, d, d * gd); v[i] = v[i] + ((a2 - a) * w)[:, None] * n + ((d2 - d) * w)[:, None] * [0, 1, 0] - (up * w)[:, None] * u
l1, a1, d1, _ = arm_axis(v[i]); fl_ = ~bone                       # outline from the front without corners: both edges follow their own slow curve
q_ = np.arange(20, 300, 10.); W1 = np.array([[np.quantile(np.r_[a1[fl_ & (np.abs(l1 - q) < 16)], 0], z_) for z_ in (.02, .98)] for q in q_]); from scipy.ndimage import gaussian_filter1d as gf1; Wt_ = gf1(W1, 3.2, axis=0, mode='nearest')
lo, hi, lo2, hi2 = (np.interp(l1, q_, c_) for c_ in (W1[:, 0], W1[:, 1], Wt_[:, 0], Wt_[:, 1])); r_ = np.where(a1 > 0, hi2 / np.maximum(hi, 5), lo2 / np.minimum(lo, -5)).clip(.80, 1.25); k_ = fl_ * ss(30, 80, l1) * ss(300, 262, l1); v[i] += ((a1 * (r_ - 1)) * k_)[:, None] * n
fs = np.flatnonzero((pt[f] == 'Stump splinters').all(1)); lab = sp.csgraph.connected_components(sp.coo_matrix((np.ones(3 * len(fs)), (q0[f[fs]].ravel(), q0[f[fs]][:, [1, 2, 0]].ravel())), (q0.max() + 1,) * 2), directed=False)[1]
for k, c in enumerate(sorted(np.unique(lab[q0[f[fs]]]), key=lambda c: v[has('Stump splinters') & (lab[q0] == c)][:, 1].mean())):          # the two bones spread from the front
    j = np.flatnonzero(has('Stump splinters') & (lab[q0] == c)); l1 = (v[j] - A[0]) @ u; t = np.clip((l1 - l1.min()) / np.ptp(l1), 0, 1); v[j] += ((1 if k == 0 else -1) * (6 + 17 * t))[:, None] * n
# ------------------------------------------------------------------------------------------ ribs: lie on the wound, both ends in it
ff = np.flatnonzero(np.isin(pt[f], ('Flank',)).any(1) & ~has('Ribs')[f].any(1)); T = Tree(v, f[ff]); fr_ = np.flatnonzero((pt[f] == 'Ribs').all(1)); lab = sp.csgraph.connected_components(sp.coo_matrix((np.ones(3 * len(fr_)), (q0[f[fr_]].ravel(), q0[f[fr_]][:, [1, 2, 0]].ravel())), (q0.max() + 1,) * 2), directed=False)[1]
fnv = nrm(v, f[ff])
for c in np.unique(lab[q0[f[fr_]]]):
    j = np.flatnonzero(has('Ribs') & (lab[q0] == c)); p = v[j]; m0 = p.mean(0); _, _, vt = np.linalg.svd(p - m0); t = (p - m0) @ vt[0]; t = (t - t.min()) / np.ptp(t); L_ = np.linalg.norm(np.ptp(p, 0)); W_ = np.exp(-((t[:, None] - t[None]) * L_ / 9) ** 2); cen = (W_[:, :, None] * p[None]).sum(1) / W_.sum(1)[:, None]
    dd, fi, cp, bw, _ = T.near(cen, 90); nn = unit((fnv[f[ff][fi]] * bw[:, :, None]).sum(1)); h = ((cen - cp) * nn).sum(1); nn = (W_[:, :, None] * nn[None]).sum(1); nn = unit(nn); h = (W_ * h[None]).sum(1) / W_.sum(1); e = np.minimum(t, 1 - t) * L_; tg = -7.5 + 11.5 * ss(3, 30, e); v[j] = p + ((tg - h)[:, None] * nn); r = v[j] - (cen + (tg - h)[:, None] * nn); print('rib', len(j), 'height over the wound, middle, before', h[e > .3 * L_].mean().round(1), 'ends', h[e < 6].mean().round(1), '-> middle', tg.max().round(1))
# ------------------------------------------------------------------------------------------ neck by the sprite's rows (27 px: 16.5, 29: 23.4, 31: 36.5); crown round; headband's upper edge on the scalp
NK = has('Skull', 'Torso', 'L arm', 'R arm'); x, y, z = v.T; w = NK * np.where(z < 1524, bell(z, 1524, 13), bell(z, 1524, 27)) * ss(1592, 1566, z) * (np.abs(x) < 110) * ss(-78, -48, y); v[:, 0] = x * (1 - .165 * w); x, y, z = v.T; s_ = np.abs(x); w = NK * ss(55, 95, s_) * ss(200, 125, s_) * ss(1425, 1470, z) * ss(1535, 1505, z) * ss(-80, -45, y); v[:, 2] = z + 7 * w; v[:, 0] += np.sign(x) * 3 * w * ss(135, 95, s_)
# headband: the topmost row of its outer side goes down to the scalp, all round
bd = np.flatnonzero(has('Band')); sk = f[(pt[f] == 'Skull').all(1)]; TS = Tree(v, sk); d_, i_, c_, w_, _ = TS.near(v[bd], 60); ns = unit((nrm(v, sk)[sk[i_]] * w_[:, :, None]).sum(1)); o_ = ((v[bd] - c_) * ns).sum(1); an = np.degrees(np.arctan2(v[bd][:, 0] + 2, -(v[bd][:, 1] + 18))); out_ = (o_ > .3) & (o_ < 9.5); top_ = np.zeros(len(bd), bool); s2 = np.zeros(len(bd), bool)
ps = np.unique(np.round(v[bd], 2), axis=0, return_inverse=True)[1].ravel()
for k in np.flatnonzero(out_):
    near = out_ & (np.abs((an - an[k] + 180) % 360 - 180) < 6.5); zz_ = np.unique(np.round(v[bd][near][:, 2])); hi_ = zz_.max(); top_[k] = v[bd[k], 2] > hi_ - 4.5
top_ = np.isin(ps, ps[top_]); print('headband: points of the upper edge', len(np.unique(ps[top_])), 'stood off', o_[top_].mean().round(1), 'mm'); v[bd[top_]] = (c_ + ns * 1.7)[top_]; mid_ = out_ & ~top_; v[bd[mid_]] -= ns[mid_] * np.maximum(o_[mid_] - 4.2, 0)[:, None] * .8
# outer upper tooth: its root goes up into the gum
te = np.flatnonzero(has('Teeth') & (v[:, 0] > 14) & (v[:, 2] > 1553) & (v[:, 1] < -80)); print('outer tooth', len(te), v[te].min(0).round(), v[te].max(0).round()) if len(te) else print('no outer tooth')
if len(te): zc_ = (v[te][:, 2].min() + v[te][:, 2].max()) / 2; v[te, 2] += 4.5 * (v[te][:, 2] > zc_); v[te, 1] += 1.0 * (v[te][:, 2] > zc_)
# ------------------------------------------------------------------------------------------ left trouser leg: calf and hem flatter from the side
LT = has('L trouser') & (v[:, 2] < 470); x, y, z = v.T; c = np.interp(z, [80, 200, 330, 470], [8, 6, 4, 4]); k = 1 - key(z, [80, 130, 200, 330, 470], [.09, .12, .135, .10, 0]); v[LT, 1] = (c + (y - c) * k)[LT]
# ------------------------------------------------------------------------------------------ raised left arm: no hollow between shoulder and biceps, biceps lower; sculpted in the pose (Attack 0.43 s) and carried back through the skinning
from strip import mats, BIND; tA, MA, _ = mats(G('', W / 'cand/raised.glb'), 'Attack'); AM = np.einsum('ij,jkl->ikl', Wt, MA[int(np.abs(tA - .433).argmin())]); vp = np.einsum('ikl,il->ik', AM[:, :3, :3], v) + AM[:, :3, 3]; jp = lambda n: (MA[int(np.abs(tA - .433).argmin())][NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000, 1])[:3]
a, b = jp('L_UpperArm'), jp('L_Forearm'); u = unit(((b - a) * [1, 0, 1])[None])[0]; up_ = np.array([-u[2], 0, u[0]]); t = (vp - a) @ u; h = (vp - a) @ up_; sel = has('L arm', 'Torso') & (np.abs(h) < 110) & (t > -45) & (np.abs((vp - a) @ np.cross(u, up_)) < 95); q_ = np.arange(-30, 260, 10.); top0 = np.array([h[sel & (np.abs(t - q) < 13)].max() for q in q_]); tgt = np.interp(q_, [-30, 0, 60, 110, 160, 200, 260], [top0[0], 44, 40, 40, 46, 49, 50]); tgt = np.where(q_ < 0, top0, tgt); dl = gf1(np.clip((tgt - top0) * .8, -10, 17) * ss(-10, 30, q_) * ss(262, 225, q_), 1.2); print('raised arm: top before', dict(zip(q_[::3].astype(int).tolist(), top0[::3].round().tolist())), 'moved by', dl[::3].round(1).tolist())
w = sel * ss(-15, 34, h) * np.interp(t, q_, dl, 0, 0); wq = np.zeros(q0.max() + 1); np.maximum.at(wq, q0, w); wm = np.zeros(q0.max() + 1); np.minimum.at(wm, q0, w); w = (wq + wm)[q0]; v += np.linalg.solve(AM[:, :3, :3], (w[:, None] * up_)[:, :, None])[:, :, 0]
# ------------------------------------------------------------------------------------------ left forearm: as slim over the wrist when it is turned as when it hangs
FA = has('L arm', 'Palm'); a, b = JP('L_Forearm', 'L_Hand'); u = unit((b - a)[None])[0]; t = (v - a) @ u / np.linalg.norm(b - a); i = np.flatnonzero(FA & (t > .35) & (t < 1.12)); p = v[i]; tt = t[i]; W_ = np.exp(-((tt[:, None] - tt[None]) / .045) ** 2); c = (W_[:, :, None] * p[None]).sum(1) / W_.sum(1)[:, None]; d = p - c; d = d - (d @ u)[:, None] * u; print('wrist: extents before', end=' ')
for q in (.55, .7, .84, .95):
    k = np.abs(tt - q) < .05; e, V_ = np.linalg.eigh(np.cov(d[k].T)); s = [np.ptp(d[k] @ V_[:, 1]), np.ptp(d[k] @ V_[:, 2])]; print(q, np.round(s, 0), end='; ')
print()
k = np.abs(tt - .84) < .08; e, V_ = np.linalg.eigh(np.cov(d[k].T)); mj = V_[:, 2]; s1, s2 = np.ptp(d[k] @ V_[:, 1]), np.ptp(d[k] @ V_[:, 2]); sq = key(tt, [.40, .60, .74, .86, .95, 1.03, 1.12], [1, .95, .84, .74, .76, .90, 1]); v[i] = p + (d @ mj * (sq - 1))[:, None] * mj
# ------------------------------------------------------------------------------------------ loops of flesh across the bones: cut, the ends hang
alive = np.ones(len(f), bool); LOOPS = [([9391, 9367, 9354, 9387, 9362], [((-60, -20, 380), (-73, -41, 322)), ((-105, -28, 350), (-104, -36, 306))]), ([9165, 9188, 9178, 9185, 9184, 9182, 9190], [((-76, -22, 252), (-85, -36, 212))])]; ltip = []
for ks, tips in LOOPS:
    alive[ks] = False; ed = {}; [ed.__setitem__((q0[f[k][a]], q0[f[k][(a + 1) % 3]]), (k, a)) for k in ks for a in range(3)]; bd = [x for x in ed.items() if (x[0][1], x[0][0]) not in ed]
    for near, tip in tips:
        e_ = [x for x in bd if np.argmin([np.linalg.norm(v0[f[x[1][0]][x[1][1]]] - np.array(n_)) for n_, _ in tips]) == [t[0] for t in tips].index(near)]; ltip.append((e_, np.array(tip, float)))
d_ = np.linalg.norm(v - np.array([-41, 14, 584.]), axis=1); k = np.flatnonzero((pt == 'Knee') & (d_ < 55)); t_ = (9 * ss(55, 22, d_[k]))[:, None]; v[k] += unit(np.c_[-88 - v[k, 0], -v[k, 1], np.zeros(len(k))]) * t_; print('knee flesh set back', len(k))          # it came 2 to 6 mm through the inner back of the right trouser leg in the bends
# the ankle above the hem hung on the foot alone, the cloth around it on the shin: on the corpse its open end came out through the trouser leg
k = np.flatnonzero(np.isin(pt, ['L heel', 'L foot']) & (v[:, 2] > 84)); t_ = ss(84, 124, v[k, 2])[:, None]; e_ = np.zeros((1, len(NAMES))); e_[0, NAMES.index('L_Calf')] = 1; Wt[k] = Wt[k] * (1 - t_) + e_ * t_; print('ankle points hung on the shin', len(k))
# ------------------------------------------------------------------------------------------ skin behind the tears: a small patch in each opening instead of tubes
wo = np.flatnonzero((pt[f] == 'Wounds').all(1)); leg = np.isin(pt[f], LEGP).all(1); OUTC = np.flatnonzero(leg & ~lin); lw = [a for a in loops(q0[f[leg]])]; rep = np.zeros(q0.max() + 1, int); rep[q0[::-1]] = np.arange(len(v))[::-1]
nv, nw, npt, nf, nuv, nsh = [], [], [], [], [], []; crown_n = []; base = len(v); CT = Tree(v, f[OUTC])
# the turned-in lining of the tears had weights of its own and stood wider than the tear: in the bent knee it came out over whole cloth. Now every inner point hangs behind its own piece of the tear's edge, with that edge's weights
gout = np.isin(np.arange(q0.max() + 1), q0[f[OUTC]]); lt = q0[f[leg & lin]]; hung = 0
for lp in lw:
    P3 = v[rep[lp]]; ext = np.ptp(P3, 0); mid = P3.mean(0)
    if ext[0] > 75 and ext[2] < 40 or len(lp) > 20: continue
    new = {}
    for a in lp:
        if gout[a]: continue
        nb_ = np.unique(lt[(lt == a).any(1)]); nb_ = nb_[gout[nb_]]
        if not len(nb_): print('lining point without an edge', v[rep[a]].round()); continue
        e_ = v[rep[nb_]].mean(0); ax = np.array([np.sign(mid[0]) * 88., 4., e_[2]]); to = mid - e_; new[a] = (e_ + unit((ax - e_)[None])[0] * 6 + to * min(.3, 5 / max(np.linalg.norm(to), 1e-6)), Wt[rep[nb_]].mean(0))
    for a, (x_, w_) in new.items(): k = np.flatnonzero(q0 == a); v[k] = x_; Wt[k] = w_; hung += 1
k = np.flatnonzero(np.isin(q0, np.setdiff1d(np.unique(q0[f[leg & lin]]), np.unique(q0[f[OUTC]]))) & (np.linalg.norm(v - np.array([102, 57, 123.]), axis=1) < 32)); v[k] += unit(np.c_[88 - v[k, 0], -v[k, 1], np.zeros(len(k))]) * 5; print('hem lining at the back of the left ankle set back', len(k))
print('lining points hung anew', hung); CT = Tree(v, f[OUTC])
def cloth_w(p): d, i, c, w, _ = CT.near(p, 400); t = f[OUTC][i]; return (Wt[t] * w[:, :, None]).sum(1), c, unit(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]))
def ear(P2):
    """Triangles of a simple polygon in the plane."""
    ix = list(range(len(P2))); out = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); s = np.sign(sum(P2[i][0] * P2[(i + 1) % len(P2)][1] - P2[(i + 1) % len(P2)][0] * P2[i][1] for i in range(len(P2))))
    while len(ix) > 3:
        best = None
        for k in range(len(ix)):
            a, b, c = ix[k - 1], ix[k], ix[(k + 1) % len(ix)]; A, B, C_ = P2[a], P2[b], P2[c]; q = s * cr(A, B, C_)
            if q <= 1e-9 or any(s * cr(A, B, P2[o]) >= 0 and s * cr(B, C_, P2[o]) >= 0 and s * cr(C_, A, P2[o]) >= 0 for o in ix if o not in (a, b, c)): continue
            e = np.linalg.norm(P2[a] - P2[c]); best = min(best or (1e9, 0), (e, k))
        k = best[1] if best else 0; out.append((ix[k - 1], ix[k], ix[(k + 1) % len(ix)])); ix.pop(k)
    return out + [tuple(ix)]
ctr = v0[f[wo]].mean(1); old = {1: wo[ctr[:, 0] > 0], -1: wo[ctr[:, 0] < 0]}; nh = 0
def paint_from(P3, sd):
    """UVs for new points: from the painted skin that lay here, one chart, by a plane fit."""
    t = old[sd]; t = t[SH[t] == 1]; kk = np.unique(np.round(UV[t].reshape(-1, 2), 6), axis=0, return_inverse=True)[1].reshape(-1, 3); lb = sp.csgraph.connected_components(sp.coo_matrix((np.ones(3 * len(kk)), (kk.ravel(), kk[:, [1, 2, 0]].ravel())), (kk.max() + 1,) * 2), directed=False)[1][kk[:, 0]]; c = P3.mean(0); dc = np.linalg.norm(v0[f[t]].mean(1) - c, axis=1); s = {q: np.sum(np.exp(-(dc[lb == q] / 40) ** 2)) for q in np.unique(lb)}; q = max(s, key=s.get); k = np.flatnonzero(lb == q); X = v0[f[t[k]]].reshape(-1, 3) - c; Y = UV[t[k]].reshape(-1, 2); w = np.exp(-(np.linalg.norm(X, axis=1) / 45) ** 2) + 1e-6; M = np.c_[X, np.ones(len(X))]; S = np.linalg.lstsq(np.vstack([M * w[:, None], .02 * np.eye(4)[:3]]), np.vstack([Y * w[:, None], np.zeros((3, 2))]), rcond=None)[0]; r = np.c_[P3 - c, np.ones(len(P3))] @ S; lo, hi = Y.min(0) + 2 / 2048, Y.max(0) - 2 / 2048; return r, bool(((r > lo) & (r < hi)).all())
SB = Sheet('Body', 2048); from scipy import ndimage as ndi; MF = {}
for n_ in ('Knee', 'Stump', 'Flank'): I_ = np.zeros((2048, 2048), bool); k = (SB.part == n_) & ~SB.lin; I_[SB.y[k], SB.x[k]] = True; t_ = np.flatnonzero((pt[f] == n_).all(1) & (SH == 1)); c_ = np.cross(v0[f[t_][:, 1]] - v0[f[t_][:, 0]], v0[f[t_][:, 2]] - v0[f[t_][:, 0]]); e_ = (UV[t_][:, 1:] - UV[t_][:, :1]) * 2048; MF[n_] = (ndi.distance_transform_edt(ndi.binary_closing(I_, iterations=2)), np.sqrt(np.abs(np.linalg.det(e_)).sum() / np.linalg.norm(c_, axis=1).sum()))
used = np.zeros((2048, 2048), bool); from PIL import Image as Im_; LUM_ = ndi.gaussian_filter(np.asarray(Im_.open(P / 'textures_claude/Body_Base.png').convert('L').resize((2048, 2048)), float) / 255, 6)          # skin behind a tear lies in the shade: a dark place of the flesh picture
def flesh_uv(P2):
    """Places the outline of a patch (mm, plane) on painted torn flesh, one chart, true size (or down to 70 %), away from the places other patches took."""
    c = P2.mean(0); g_ = np.array([[a, b] for a in np.linspace(0, 1, 9) for b in np.linspace(0, 1, 9)]); q = P2 - c; best = None; rnd = np.random.default_rng(len(P2)); inner = np.vstack([q * s_ for s_ in (1, .75, .5, .25)])
    for shr in (1., .85, .7, .55):
        for n_, (D, dens) in MF.items():
            yy, xx = np.nonzero(D > 14)
            if not len(yy): continue
            for i in rnd.choice(len(yy), min(700, len(yy)), replace=False):
                for th in np.radians(range(0, 360, 30)):
                    R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]); u = inner @ R.T * dens * shr + [xx[i], yy[i]]; ix = u.round().astype(int)
                    if (ix < 3).any() or (ix > 2044).any() or D[ix[:, 1], ix[:, 0]].min() < 3: continue
                    sc = used[ix[:, 1], ix[:, 0]].mean() + max(0., LUM_[ix[:, 1], ix[:, 0]].max() - .24) * 4; best = min(best or (9, None), (sc, (n_, xx[i], yy[i], th, dens * shr)), key=lambda b: b[0])
                    if sc == 0: break
                if best and best[0] == 0: break
            if best and best[0] == 0: break
        if best: break
    n_, x_, y_, th, dn = best[1]; R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]); u = q @ R.T * dn + [x_, y_]; ix = (inner @ R.T * dn + [x_, y_]).round().astype(int); m_ = np.zeros_like(used); m_[ix[:, 1], ix[:, 0]] = True; used[:] |= ndi.binary_dilation(m_, iterations=12); return (u + .5) / 2048, f'{n_} at {dn:.2f} px/mm'
def add(P3, W3, F3, U3, name, sheet=1):
    b = base + sum(map(len, nv)); nv.append(P3); nw.append(W3); npt.append(np.full(len(P3), name)); nf.append(np.asarray(F3) + b); nuv.append(U3[np.asarray(F3)] if len(U3) == len(P3) else U3); nsh.append(np.full(len(F3), sheet))
for e_, tip in ltip:          # the ends of the cut loops run out into points that hang
    tip = shin(tip[None], False)[0]
    for (_, (k, a)) in e_: i, j_ = f[k][a], f[k][(a + 1) % 3]; b_ = f[k][(a + 2) % 3]; add(np.array([v[i], v[j_], tip]), Wt[[i, j_, b_]], [(0, 1, 2)], UV[k][[a, (a + 1) % 3, (a + 2) % 3]][None], 'Shreds', SH[k])
for lp in lw:
    P3 = v[rep[lp]]; ext = np.ptp(P3, 0); mid = P3.mean(0)
    if ext[0] > 75 and ext[2] < 40 or len(lp) > 20: continue
    sd = 1 if mid[0] > 0 else -1; axis = np.c_[np.full(len(P3), 88. * sd), np.full(len(P3), 4.), P3[:, 2]]; inw = unit(axis - P3); iw = unit(inw.mean(0)); e2 = unit(np.cross(iw, [0, 0, 1.])); two = np.c_[P3 @ e2, P3[:, 2]]; c2 = two.mean(0); zt = np.array([(two[:, 0] - c2[0]) @ (two[:, 1] - c2[1]) / max(((two[:, 1] - c2[1]) ** 2).sum(), 1)]); line = c2[0] + zt * (two[:, 1] - c2[1])
    half = np.abs(two[:, 0] - line); mv = np.minimum(half * .45, 9); R1 = P3 + (np.sign(line - two[:, 0]) * mv)[:, None] * e2 + inw * (7. if ext[2] > 120 and sd > 0 else 4.); zc = mid[2]; R1[:, 2] += np.clip(zc - P3[:, 2], -5, 5); W0 = Wt[rep[lp]]; n_ = len(lp); tri = [(i, (i + 1) % n_, n_ + (i + 1) % n_) for i in range(n_)] + [(i, n_ + (i + 1) % n_, n_ + i) for i in range(n_)]; cap = [(n_ + a, n_ + b, n_ + c) for a, b, c in ear(np.c_[R1 @ e2, R1[:, 2]])]; PP = np.vstack([P3, R1]); F3 = np.array(tri + cap)
    nn = np.cross(PP[F3[:, 1]] - PP[F3[:, 0]], PP[F3[:, 2]] - PP[F3[:, 0]]); capn = nn[len(tri):].sum(0)
    if capn @ iw > 0: F3[len(tri):] = F3[len(tri):, ::-1]
    # walls look into the opening
    cc = PP[F3[:len(tri)]].mean(1); bad = (nn[:len(tri)] * (mid - iw * 12 - cc)).sum(1) < 0; F3[:len(tri)][bad] = F3[:len(tri)][bad][:, ::-1]
    U, ok = flesh_uv(np.c_[PP @ e2, PP[:, 2]]); add(PP, np.vstack([W0, W0]), F3, U, 'Wounds'); nh += 1; print('tear at', mid.round().astype(int).tolist(), 'size', ext.round().astype(int).tolist(), 'patch', len(F3), 'triangles, picture', ok)
# what is left of the tubes: a sleeve above the ankle and one above the torn knee, closed against the cloth, with the cloth's weights
for sd, top in ((1, 210), (-1, 650)):
    t = old[sd]; zt = v0[f[t]][:, :, 2]; keep = zt.max(1) < top; alive[t[~keep]] = False; ring = np.unique(f[t[keep]][zt[keep] > top - 6]); _, j = np.unique(q0[ring], return_index=True); ring = ring[j]; an = np.arctan2(v[ring, 1] - 4, (v[ring, 0] - 88 * sd)); ring = ring[np.argsort(an)]
    if sd < 0: k = np.unique(f[t[keep]]); w_, c, n1 = cloth_w(v[k]); Wt[k] = w_; h = ((v[k] - c) * n1).sum(1); push = np.minimum(-9 - h, 0); v[k] += push[:, None] * n1
    P3 = v[ring]; w_, c, n1 = cloth_w(P3); hi = np.vstack([P3, c - n1 * 2.5 + [0, 0, 6]]); n_ = len(ring); F3 = np.array([(i, (i + 1) % n_, n_ + (i + 1) % n_) for i in range(n_)] + [(i, n_ + (i + 1) % n_, n_ + i) for i in range(n_)]); nn = np.cross(hi[F3[:, 1]] - hi[F3[:, 0]], hi[F3[:, 2]] - hi[F3[:, 0]]); F3[nn[:, 2] > 0] = F3[nn[:, 2] > 0][:, ::-1]; U = np.repeat(UV[t[keep]][:1].mean(1), len(hi), 0) + np.random.default_rng(1).uniform(-1, 1, (len(hi), 2)) / 2048; add(hi, np.vstack([Wt[ring], w_]), F3, U, 'Wounds')
# ------------------------------------------------------------------------------------------ crown: long edges of the scalp get a middle point on the round surface
qh = np.unique(np.round(v, 2), axis=0, return_inverse=True)[1].ravel(); sc = np.flatnonzero(alive & (pt[f] == 'Skull').all(1) & (v[f][:, :, 2].max(1) > 1700)); na = nrm(v[np.unique(qh, return_index=True)[1]], qh[f[alive & (pt[f] == 'Skull').all(1)]]); E = {}
for k in sc:
    for a in range(3): e = tuple(sorted((qh[f[k][a]], qh[f[k][(a + 1) % 3]]))); E.setdefault(e, []).append(k)
cut = {e for e, ks in E.items() if len(ks) == 2 and np.linalg.norm(v[f[ks[0]]][:, :].max(0) - v[f[ks[0]]].min(0)) > 0 and np.linalg.norm(np.subtract(*[v[np.flatnonzero(qh == e_)[0]] for e_ in e])) > 25}
for k in sc:
    t = f[k]; mids = {}
    P3, W3_, U3, C3 = list(v[t]), list(Wt[t]), list(UV[k]), [0, 1, 2]
    for a in range(3):
        b = (a + 1) % 3; e = tuple(sorted((qh[t[a]], qh[t[b]])))
        if e in cut: m_ = (v[t[a]] + v[t[b]]) / 2; pr = [m_ - ((m_ - v[t[c]]) @ na[qh[t[c]]]) * na[qh[t[c]]] for c in (a, b)]; mids[a] = len(P3); P3.append(m_ * .1 + (pr[0] + pr[1]) / 2 * .9); W3_.append((Wt[t[a]] + Wt[t[b]]) / 2); U3.append((UV[k][a] + UV[k][b]) / 2)
    if not mids: continue
    ring = [];
    for a in range(3): ring += [a] + ([mids[a]] if a in mids else [])
    if len(mids) == 3: F3 = [(0, mids[0], mids[2]), (1, mids[1], mids[0]), (2, mids[2], mids[1]), (mids[0], mids[1], mids[2])]
    elif len(mids) == 2: x_ = next(a for a in range(3) if a in mids and (a + 1) % 3 in mids); y_ = (x_ + 1) % 3; z_ = (x_ + 2) % 3; F3 = [(mids[x_], y_, mids[y_]), (mids[x_], mids[y_], z_), (mids[x_], z_, x_)]
    else: x_ = next(iter(mids)); F3 = [(x_, mids[x_], (x_ + 2) % 3), (mids[x_], (x_ + 1) % 3, (x_ + 2) % 3)]
    alive[k] = False; add(np.array(P3), np.array(W3_), F3, np.array(U3), 'Skull', SH[k]); crown_n.append(len(F3) - 1)
print('crown:', sum(crown_n), 'more triangles')
# ------------------------------------------------------------------------------------------ join
f3 = np.vstack([f[alive]] + nf); UV3 = np.vstack([UV[alive]] + nuv); SH3 = np.r_[SH[alive], np.concatenate(nsh)]; lin3 = np.r_[lin[alive], np.zeros(sum(map(len, nf)), bool)]; pt3 = np.concatenate([pt] + npt); v3 = np.vstack([v] + nv); W3 = np.vstack([Wt] + nw); col = np.vstack([g['c'], np.repeat(np.array([[.3, .1, .09]]), len(v3) - len(v), 0)])
n3 = np.vstack([g['n'].astype(float), np.zeros((len(v3) - base, 3))]); qa = np.unique(np.round(v0, 2), axis=0, return_inverse=True)[1].ravel(); uq = np.zeros((qa.max() + 1, 3)); uq[qa] = v0; a0 = nrm(uq, qa[f])[qa]; uq1 = np.zeros_like(uq); uq1[qa] = v; a1 = nrm(uq1, qa[f])[qa]; mv = np.linalg.norm(a1 - a0, axis=1) > 1e-4
def turn(a, b, w): c = np.cross(a, b); d = (a * b).sum(1)[:, None]; return unit(w * d + np.cross(c, w) + c * (c * w).sum(1)[:, None] / (1 + np.maximum(d, -.9)))
n3[:base][mv] = turn(a0[mv], a1[mv], unit(n3[:base][mv])); k = np.flatnonzero(has('Shins')); n3[k] = a1[k]; vn = vnormals(v3, f3); n3[base:] = vn[base:]; cr = np.flatnonzero((pt3 == 'Skull') & (v3[:, 2] > 1690)); qc = np.unique(np.round(v3[cr], 1), axis=0, return_inverse=True)[1].ravel(); ac = np.zeros((qc.max() + 1, 3)); fk_ = f3[(pt3[f3] == 'Skull').all(1)]; fn_ = np.cross(v3[fk_[:, 1]] - v3[fk_[:, 0]], v3[fk_[:, 2]] - v3[fk_[:, 0]]); lk = np.full(len(v3), -1); lk[cr] = qc
for a in range(3): k = lk[fk_[:, a]] >= 0; np.add.at(ac, lk[fk_[k, a]], fn_[k])
n3[cr] = unit(ac)[qc]
u, inv = np.unique(f3, return_inverse=True); f3 = inv.reshape(-1, 3); v3, W3, pt3, col, n3 = v3[u], W3[u], pt3[u], col[u], unit(n3[u]); j, w = four(W3)
out = dict(v=(v3 / 1000).astype('f4'), n=n3.astype('f4'), c=col.astype('f4'), f=f3.astype(g['f'].dtype), j=j.astype(g['j'].dtype), w=w.astype('f4'), part=pt3, uv=UV3, sheet=SH3, lin=lin3); np.savez(F2 / 'body3.npz', **out); np.savez(W / 'body.npz', **out); print('body', len(f), '->', len(f3), 'triangles; patches', nh)
c = dict(np.load(F2 / 'club.npz')); cu = np.load(F2 / 'uv_Club.npz'); cv = np.zeros((len(c['f']), 3, 2)); cv[cu['fid']] = cu['uv']; p = c['v'].astype(float) * 1000; r_ = 1 + .17 * ss(-70, -165, p[:, 1]) * ss(-262, -225, p[:, 1]); r_ = r_ + .17 * bell(p[:, 1], 41, 5) * (c['part'] == 'Club'); r_ = np.where(c['part'] == 'Elbow splinters', 1, r_); p[:, [0, 2]] *= r_[:, None]; c['v'] = (p / 1000).astype('f4'); c.update(uv=cv, sheet=np.full(len(c['f']), 2)); np.savez(F2 / 'club3.npz', **c); np.savez(W / 'club.npz', **c)
