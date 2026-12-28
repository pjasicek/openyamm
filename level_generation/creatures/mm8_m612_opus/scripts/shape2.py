"""shape2.py: the changes of shape after panel 1 (P10 to P15): small smooth moves of vertices on the mesh of panel 1 (work/panel1_keep/rig.npz), figures in shape2.json. UVs, triangles and joints stay.
Writes work/rig.npz, work/frozen/rig.npz and the normals and positions in work/frozen/geo_*.npz (old normals turned by the change of the surface, so the baked normal map still fits)."""
import json, shutil, sys
from rt import *
from geo import edges, smooth, vnorm
from kit import between
K = P / 'work/panel1_keep'
for w in ('Body', 'Head'):
    if not (K / f'geo_{w}.npz').exists(): shutil.copy2(P / f'work/frozen/geo_{w}.npz', K / f'geo_{w}.npz')
S = json.loads((P / 'scripts/shape2.json').read_text()); r = Rig('work/panel1_keep/rig.npz'); V0, W, F = r.V.copy(), r.W.copy(), r.F; ix = r.ix; J = {n: r.Bp[i] for n, i in ix.items()}; part = np.array(r.PN)[r.part]; skin = part == 'Skin'; V = V0.copy()
line = lambda x, K_: np.interp(x, *np.array(K_, float).T)
def soft(x, K_):
    from scipy.interpolate import PchipInterpolator; K_ = np.array(K_, float); return PchipInterpolator(*K_.T)(np.clip(x, K_[0, 0], K_[-1, 0]))
hump = lambda x, a: ss(a[0], a[1], x) * ss(a[3], a[2], x)
grp = lambda *t: W[:, [i for n, i in ix.items() if any(x in n for x in t)]].sum(1)
armw = grp('UpperArm', 'Forearm', 'Hand', 'Finger'); legw = {q: grp(f'{q}_Thigh', f'{q}_Calf', f'{q}_Foot', f'{q}_Toe') for q in 'LR'}; tailw = grp('Tail'); clv = grp('Clavicle')
# P10 trunk: the flanks go out, front and back stay
z = V0[:, 2]; half = np.interp(z, [.8, .95, 1.1, 1.2, 1.3], [.165, .135, .150, .17, .19]); m = skin * (1 - armw) * (1 - tailw) * (1 - ss(.0, .9, legw['L'] + legw['R']) * ss(.86, .74, z)); V[:, 0] += np.sign(V0[:, 0]) * soft(z, S['trunk']) * ss(.15, .95, np.abs(V0[:, 0]) / half) * m
# P11 wrists, P12 legs: round the bones
def along(p, a, b): d = b - a; L = np.linalg.norm(d); return (p - a) @ d / L ** 2, d / L
for q, k in (('L', 1), ('R', -1)):
    own = skin & (V0[:, 0] * k > 0); a, b = J[f'B_{q}_Forearm'], J[f'B_{q}_Hand']; u, d = along(V0, a, b); e = V0 - a - np.outer((V0 - a) @ d, d); near = ss(.095, .07, np.linalg.norm(e, axis=1)) * own * ss(.2, .7, grp(f'{q}_Forearm', f'{q}_Hand')); w = S['wrist']; V += e * ((w['k'] * hump(u, w['at']) + w['fore'] * hump(u, [.02, .2, .45, .8])) * near)[:, None]
    h, kn, an = J[f'B_{q}_Thigh'], J[f'B_{q}_Calf'], J[f'B_{q}_Foot']; z = V0[:, 2]; u = np.where(z > kn[2], (h[2] - z) / (h[2] - kn[2]), 1 + (kn[2] - z) / (kn[2] - an[2])); c = np.array([np.interp(u, [0, 1, 2], [h[i], kn[i], an[i]]) for i in range(3)]).T; lw = legw[q] * own; x, y = V0[:, 0] - c[:, 0], V0[:, 1] - c[:, 1]
    t = S['thigh']; V[:, 0] += x * t['front'] * hump(u, t['at']) * lw; V[:, 1] += y * t['side'] * hump(u, t['at']) * lw
    s = skin & (lw > .5); lo, hi = [np.array([np.quantile(V0[s & (np.abs(u - g) < .05), 1], p_) for g in np.linspace(0, 2, 41)]) for p_ in (.02, .98)]; g = np.linspace(0, 2, 41); y0, y1 = np.interp(u, g, gaussian_filter1d(lo, 1)), np.interp(u, g, gaussian_filter1d(hi, 1)); dep = y1 - y0; f = np.clip((V0[:, 1] - y0) / dep, 0, 1); k_, bk = soft(u, S['leg_side']), soft(u, S['leg_back']); V[:, 1] += dep * k_ * (f - (1 - bk)) * lw
    t = S['ankle_front']; V[:, 0] += x * t['k'] * hump(u, t['at']) * lw
# P13 tail: a flat section, thicker towards the arrow
A_ = np.array([J[f'B_Tail{i}'] for i in range(1, 11)]); A_ = np.vstack([A_, A_[-1] + (A_[-1] - A_[-2])]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A_, axis=0), axis=1))]; best = np.full(len(V), 9.); s_, e_ = np.zeros(len(V)), np.zeros((len(V), 3)); tg = np.zeros((len(V), 3))
for i in range(10):
    d = A_[i + 1] - A_[i]; n = np.linalg.norm(d); t_ = np.clip((V0 - A_[i]) @ d / n ** 2, 0, 1); e = V0 - A_[i] - t_[:, None] * d; D = np.linalg.norm(e, axis=1); k = D < best; best[k], s_[k], e_[k], tg[k] = D[k], (L[i] + t_ * n)[k], e[k], d / n
T = S['tail']; on = skin * ss(.35, .95, tailw) * ss(.05, .20, s_); en = soft(s_ / L[-2], T['end']); ex = e_ * [1, 0, 0]; V += ex * ((T['side'] + en) * on)[:, None] + (e_ - ex) * ((T['deep'] * (1 - en / .62) + en) * on)[:, None]
# P14 elbow: the ledge is evened out, the girth stays
_, wi = np.unique(np.round(V0 * 1e5).astype(int), axis=0, return_inverse=True); wi = wi.ravel(); nw = wi.max() + 1; cnt = np.bincount(wi, minlength=nw); FS = wi[F[skin[F].all(1)]]; ed = edges(FS); we = lambda x: np.stack([np.bincount(wi, x[:, i], nw) for i in range(x.shape[1])], 1) / cnt[:, None]; X = we(V); el = S['elbow']; W1 = we(W)
for q in 'LR':
    a, b, c = J[f'B_{q}_UpperArm'], J[f'B_{q}_Forearm'], J[f'B_{q}_Hand']; ax = unit(c - a); x = (we(V0) - b) @ ax; R_ = lambda Y: np.linalg.norm(np.cross(Y - b, ax), axis=1); g = ss(el['at'][0], el['at'][0] + .045, x) * ss(el['at'][1], el['at'][1] - .05, x) * (np.linalg.norm(we(V0) - b, axis=1) < .16) * (np.bincount(wi, skin, nw) > 0); X1 = X.copy()
    for _ in range(el['n']): Y = smooth(X1, ed, 1, .5); Y = smooth(Y, ed, 1, -.45); X1 = X1 * (1 - g[:, None]) + Y * g[:, None]      # Taubin: rings go, girth stays
    NN = vnorm(X, FS); X1 = X + NN * np.clip(((X1 - X) * NN).sum(1), -.009, .009)[:, None]      # only in and out, the paint does not slide
    print('elbow', q, 'moved mm', round(float(np.linalg.norm(X1 - X, axis=1).max() * 1000), 1)); X = X1; Y = W1.copy()
    for _ in range(el['w']): Z = smooth(Y, ed, 1, .5); Y = Y * (1 - g[:, None]) + Z * g[:, None]
    W1 = Y
Wn = W1[wi]; Wn[~skin] = W[~skin]; same = np.abs(Wn - W).max(1) < 1e-9; o4 = np.argsort(-Wn, 1)[:, :4]; Z = np.zeros_like(Wn); np.put_along_axis(Z, o4, np.take_along_axis(Wn, o4, 1), 1); Z[Z < .01] = 0; Z /= Z.sum(1)[:, None]; Z[same] = W[same]; W = Z
# the step shows only in the bent arm: evened out in bent poses, the mean correction goes back to the rest pose
cl = np.load(K / 'clips.npz'); W2 = we(W); PO = [('Standing', 0), ('Attack', 12), ('Attack', 34), ('Cast', 12), ('Cast', 24), ('Walking', 6), ('Walking', 18)]; TM = []
for c, k in PO: Rk, pk = cl[c + '|R'][k], cl[c + '|p'][k]; A = Rk @ r.BR.transpose(0, 2, 1); t = pk - np.einsum('jab,jb->ja', A, r.Bp); TM.append((np.einsum('vj,jab->vab', W2, A), W2 @ t))
gg = {}
for q in 'LR': a, b, c = J[f'B_{q}_UpperArm'], J[f'B_{q}_Forearm'], J[f'B_{q}_Hand']; ax = unit(c - a); Y0 = we(V0); x = (Y0 - b) @ ax; gg[q] = ss(-.085, -.045, x) * ss(.115, .070, x) * (np.linalg.norm(Y0 - b, axis=1) < .16) * (np.bincount(wi, skin, nw) > 0)
gb = np.maximum(gg['L'], gg['R'])[:, None]
for it in range(el['rounds']):
    dl = np.zeros_like(X)
    for A, t in TM:
        Y = np.einsum('vab,vb->va', A, X) + t; NN = vnorm(Y, FS); Q = Y.copy()
        for _ in range(3): Q = smooth(Q, ed, 1, .5)
        for _ in range(2): Q = smooth(Q, ed, 1, -.42)
        dl += np.linalg.solve(A, ((Q - Y) * el['slide'] + NN * ((Q - Y) * NN).sum(1)[:, None] * (1 - el['slide']))[..., None])[..., 0]
    X = X + dl / len(TM) * gb * .8
print('elbow in bent poses: moved mm', round(float((np.linalg.norm(X - we(V), axis=1) * gb[:, 0]).max() * 1000), 1)); V[skin] = X[wi][skin]
# a small fold in the mesh under each collarbone, seen as a tick at 1 m
X = we(V); Y0 = we(V0); gc = (ss(.026, .012, np.linalg.norm((np.abs(Y0) * [1, 0, 0] + Y0 * [0, 1, 1]) - [.127, -.053, 1.391], axis=1)) * (np.bincount(wi, skin, nw) > 0))[:, None]; X1 = X.copy()
for _ in range(8): X1 = X1 + (smooth(X1, ed, 1, .5) - X1) * gc
print('collarbone fold moved mm', round(float(np.linalg.norm(X1 - X, axis=1).max() * 1000), 1)); V[skin] = X1[wi][skin]
# parts that stand on the moved skin go with it (spikes, spurs)
from scipy.spatial import cKDTree
tr = cKDTree(V0[skin]); dv = (V - V0)[skin]
for n in r.PN:
    if n.startswith(('ElbowSpike', 'HeelSpur', 'ShoulderSpike', 'Spine')):
        k = np.flatnonzero(part == n); root = V0[k][:max(3, len(k) // 6)].mean(0); D, i = tr.query(root, 6); V[k] += dv[i].mean(0); print(n, 'moved mm', (dv[i].mean(0) * 1000).round(1))
# P15 eyes: the outer rim of the ball reaches under the lids
E = S['eye']
for q, k in (('L', 1), ('R', -1)):
    e = np.flatnonzero(part == f'Eye.{q}'); c = V0[e].mean(0); o = (V0[e, 0] - c[0]) * k; g = ss(.004, .018, o) * ss(-.158, -.1475, V0[e, 1]); V[e, 0] += k * E['out'] * g; V[e, 1] += E['back'] * g; g = ss(-.004, -.018, o) * ss(-.158, -.1475, V0[e, 1]); V[e, 0] -= k * E['in'] * g; V[e, 1] += E['in_back'] * g
if __name__ == '__main__':
    g = dict(np.load(K / 'rig.npz')); g['v'], g['w'] = V, W; np.savez_compressed(P / 'work/rig.npz', **g); shutil.copy2(P / 'work/rig.npz', P / 'work/frozen/rig.npz')
    def smn(X): n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); key = np.unique(np.c_[np.round(V0 * 2e4), r.part], axis=0, return_inverse=True)[1].ravel(); N = np.zeros((key.max() + 1, 3)); [np.add.at(N, key[F[:, i]], n) for i in range(3)]; return unit(N)[key]
    N0, N1 = smn(V0), smn(V)
    for w in ('Body', 'Head'): q = dict(np.load(K / f'geo_{w}.npz')); f = q['f']; q['n'] = unit(np.einsum('nkij,nkj->nki', between(N0[f], N1[f]), q['n'])); q['v'] = V; np.savez(P / f'work/frozen/geo_{w}.npz', **q)
    print('moved: max mm', round(float(np.linalg.norm(V - V0, axis=1).max() * 1000), 1), 'normals turned max', round(float(np.degrees(np.arccos(np.clip((N0 * N1).sum(1), -1, 1))).max()), 1)); from widths import table; c = np.load(P / 'work/clips.npz'); table(Rig(), c['Standing|R'][0], c['Standing|p'][0])
