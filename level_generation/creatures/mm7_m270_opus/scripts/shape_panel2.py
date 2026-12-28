"""Panel round 2, shape: points 13, 14, 17 (no daylight at one-sided edges), 16 (jaw uprights), 18 (left sleeve). Always starts from work/accepted_panel2, so running it twice changes nothing; then skirt_shape.py ->
blade_weights.py skirt -> motion_round.sh -> paint_panel2.py -> export.py. UVs of everything that stays are kept. New faces use the points of the edge they close (same splits, same weights): nothing can open between them.
Triangles come from where nobody can look: neck bones inside the collar, the hub of the skirt's lining, the hem strip's odd points, and faces that not one of 4080 pictures shows (work/tmp/seen_before.npy)."""
import sys, math
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.argv = sys.argv[:1]; sys.path.insert(0, str(P / 'scripts')); A = P / 'work/accepted_panel2'; import skel; from skel import J; import shape_panel1 as S1; SK = skel.SK; ss, unit, tris, turn = S1.ss, S1.unit, S1.tris, S1.turn; bd = S1.dd['body']; T2, T3 = S1.dd['T2'], S1.dd['T3']
g = dict(np.load(A / 'rig.npz', allow_pickle=True)); geo = {w: dict(np.load(A / f'geo_{w}.npz', allow_pickle=True)) for w in ('Head', 'Body')}; PN = [str(x) for x in g['parts']]; NM = [str(x) for x in g['names']]; V, W, part, F = g['v'].copy(), g['w'].copy(), g['part'].copy(), g['f'].copy(); mat = g['mat'].copy(); I = lambda n: np.nonzero(part == PN.index(n))[0]; touched = set(); new = []; fp = part[F[:, 0]]; gone = np.zeros(len(F), bool)
hd, jw = NM.index('B_Head'), NM.index('B_Jaw')
# ---- triangles that nobody can see
seen = np.load(P / 'work/tmp/seen_before.npy'); sf = np.zeros(len(F), int); o = 0
for w in ('Body', 'Head'): n = len(geo[w]['f']); sf[geo[w]['fid']] = seen[o:o + n]; o += n
for n in ('Neck.v2', 'Neck.v3', 'Neck.v4', 'Neck.v5'): gone |= fp == PN.index(n)
for n in ('Neck.v6', 'Core', 'Blade.L', 'Blade.R', 'NeckPad'): gone |= (fp == PN.index(n)) & (sf == 0)
# ---- 13, 14: gold edges are half pipes, open towards the plate: a dark underside between their two long edges
def under(n, name, closed, lab):
    i = I(n).reshape(-1, 5); k = len(i); a = np.arange(k if closed else k - 1); b = (a + 1) % k; q = np.stack([i[a, 0], i[b, 0], i[b, 4], i[a, 4]], 1); f = tris(q); x = V[f]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); hump = np.concatenate([(V[i[a, 2]] + V[i[b, 2]]) / 2] * 2); fl = (nn * (hump - x.mean(1))).sum(1) > 0; uv = lab
    if name.startswith('Under.wing'):          # the wing's rim is seen from its open side against the sky: a solid gold bar, in the paint of the pipe's own lower edge; the undersides of the arches are dark
        q_ = geo['Body']; m_ = q_['part'] == PN.index(n); fc = [dict(zip(map(int, t), u)) for t, u in zip(q_['f'][m_], q_['uv'][m_])]; uv = []
        for t in range(len(f)):
            x_ = t % len(a); w4 = {}; [w4.update(c) for c in fc if {int(i[a[x_], 0]), int(i[b[x_], 1])} <= set(c) or {int(i[a[x_], 1]), int(i[b[x_], 0])} <= set(c)]; P4 = {int(i[a[x_], 0]): w4[int(i[a[x_], 0])], int(i[b[x_], 0]): w4[int(i[b[x_], 0])], int(i[a[x_], 4]): w4[int(i[a[x_], 1])], int(i[b[x_], 4]): w4[int(i[b[x_], 1])]}; uv.append([P4[int(v)] for v in f[t]])
        uv = np.array(uv); uv = np.where(fl[:, None, None], uv[:, ::-1], uv)
    new.append((name, None, np.where(fl[:, None], f[:, ::-1], f), lab, uv, True)); print(name, len(f))
for s in 'LR': under(f'Trim.wing.{s}', f'Under.wing.{s}', True, 'Body')
under('Trim.arch1', 'Under.arch1', False, 'Body'); under('Trim.arch2', 'Under.arch2', True, 'Body')
# the second tier reaches further back under the back plate, so the flank stays closed when he bends
i = I('Tier.two').reshape(19, 4); zb = V[i][:, 0, 2]
for c, k in ((0, -1), (18, 1)): V[i[c]] = np.concatenate([bd(S1.dd['T1'], np.array([k * math.radians(t)]), np.array([z]), -.0030) for t, z in ((110, zb[c]), (116, 1.075), (121, 1.125), (123, 1.178))])
for c, k in ((1, -1), (17, 1)): V[i[c]] = bd(S1.dd['T1'], np.full(4, k * math.radians(96)), np.array([zb[c], 1.066, 1.104, 1.141]), .0004)
c1, c0 = NM.index('B_Spine1'), NM.index('B_Spine')
for c in (0, 1, 17, 18):
    for r, w in ((2, .5), (3, 1.)): W[i[c, r]] = 0; W[i[c, r], c1], W[i[c, r], c0] = w, 1 - w          # its top goes with the chest, like the plate it closes against
touched.add('Tier.two')
for sd in 'LR': i = I(f'Strap.{sd}').reshape(5, 2); V[i[0]] += [0, .003, -.012]; V[i[4]] += [0, -.003, -.010]; touched.add(f'Strap.{sd}')          # tucked under the front and back plate
# the belt closes against the waist: its top row goes in under the last plate and moves with it
i = I('Belt').reshape(22, 7)[:, 0]; x = V[i]; a = np.arctan2(x[:, 0], .012 - x[:, 1]); t3 = I('Tier.three').reshape(18, 3); w3 = W[t3].reshape(18, 3, -1); V[i] = bd(T3, a, x[:, 2] - .002, -.004); touched.add('Belt'); print('belt top was off the waist by mm', (np.linalg.norm((x - V[i])[:, :2], axis=1) * 1000).round(0).astype(int).tolist(), 'weights of the waist', {NM[j]: w3[:, 0, j].max().round(2) for j in np.nonzero(w3[:, 0].max(0))[0]}, 'belt', {NM[j]: W[i][:, j].max().round(2) for j in np.nonzero(W[i].max(0))[0]})
# the free side edges of the back plate, seen from the front past the flank: their inner side is silver too
q_ = geo['Body']; i = I('Plate.back').reshape(15, 7); e = set(map(int, i[[0, 1, 13, 14]][:, :4].ravel())); m_ = np.array([set(map(int, t)) <= e for t in q_['f']]) & (q_['part'] == PN.index('Plate.back')); m_ &= np.array([len({int(v) for v in t} & set(map(int, i[[0, 14]].ravel()))) > 0 for t in q_['f']]); new.append(('Under.plate', None, q_['f'][m_][:, ::-1], 'Body', q_['uv'][m_][:, ::-1], True)); print('Under.plate', int(m_.sum()))
# the buckle's open back
i = I('Knot.disc').reshape(12, 4)[:, 0]; f = np.array([(i[0], i[a], i[a + 1]) for a in range(1, 11)]); x = V[f]; f = np.where((np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])[:, 1] < 0)[:, None], f[:, ::-1], f); new.append(('Under.knot', None, f, None, 'Body', True))
def strip(n, cols, flipto):
    """closing strip n between an outer row (every point) and the lining's row (every second one); cols: strip points (k, 2), outer points, lining points; keeps the strip's UVs"""
    E, O, L, ring = cols; V[E[:, 0]] = V[O]; W[E[:, 0]] = W[O]; V[E[::2, 1]] = V[L]; W[E[::2, 1]] = W[L]; m = len(E); k = np.arange(0, m if ring else m - 1, 2); o0, o1, o2, l0, l2 = E[k, 0], E[k + 1, 0], E[(k + 2) % m, 0], E[k, 1], E[(k + 2) % m, 1]; f = np.concatenate([np.stack(x, 1) for x in ((o0, o1, l0), (o1, l2, l0), (o1, o2, l2))]); x = V[f]; nn = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); f = f if (nn * flipto(x.mean(1))).sum() > 0 else f[:, ::-1]
    w = next(w for w in geo if (geo[w]['part'] == PN.index(n)).any()); q = geo[w]; m_ = q['part'] == PN.index(n); at = {}; [at.setdefault(int(v), u) for v, u in zip(q['f'][m_].ravel(), q['uv'][m_].reshape(-1, 2))]; new.append((n, None, f, w, np.array([[at[int(v)] for v in t] for t in f]), True)); print(n, len(f))
gone |= fp == PN.index('CoifEdge'); E, C, L = I('CoifEdge'), I('Coif').reshape(21, 9), I('CoifIn').reshape(11, 5)
# hem: the strip inside the edge hangs on the lining's own 30 points (its 30 points between them did not follow the lining's edges: up to 9 mm daylight)
EC, LC = E, L; E, L, O = I('SkirtEdge').reshape(60, 2), I('SkirtIn').reshape(30, 4), I('Skirt').reshape(60, 10); gone |= fp == PN.index('SkirtEdge'); strip('SkirtEdge', (E, O[:, 9], L[:, 3], True), lambda x: np.tile([0, 0, -1.], (len(x), 1)))
# the lining's closed top: one point instead of a ring of 0.3 mm
h = L[:, 0]; k = np.isin(F, h).sum(1); gone |= k == 2; F = np.where(np.isin(F, h), h[0], F)
# ---- 17: the coif goes up under the crown band, a dark lid closes the crown, the cap of mail comes down to it
CC, C = C, np.concatenate([I('Coif'), I('CoifIn'), I('CoifEdge')]); x = V[C]; r = np.hypot(x[:, 0], x[:, 1]); a = np.degrees(np.arctan2(np.abs(x[:, 0]), -x[:, 1])); u = ss(1.502, 1.532, x[:, 2]) * (.45 + .55 * ss(62, 85, a)); top = I('Coif').reshape(21, 9)[:, 0]; ta = np.arctan2(V[top][:, 0], V[top][:, 1]); tr = np.hypot(*V[top][:, :2].T); od = np.argsort(ta); d = .0990 - np.interp(np.arctan2(x[:, 0], x[:, 1]), ta[od], tr[od]); V[C, :2] += x[:, :2] / r[:, None] * (d * u)[:, None]; V[C, 2] += .006 * ss(1.515, 1.532, x[:, 2]); touched |= {'Coif', 'CoifIn', 'CoifEdge'}
for e, o, l in ((EC[:18], CC[0], LC[0]), (EC[18:36], CC[20], LC[10])): strip('CoifEdge', (e.reshape(9, 2), o, l, False), lambda x: np.tile([0, -1., 0], (len(x), 1)))
strip('CoifEdge', (EC[36:].reshape(21, 2), CC[:, 8], LC[:, 4], False), lambda x: np.tile([0, 0, -1.], (len(x), 1)))
i = I('Dome')[:36].reshape(12, 3)[:, 2]; x = V[i]; r = np.hypot(x[:, 0], x[:, 1]); V[i] = np.c_[x[:, :2] / r[:, None] * .1036, np.full(12, 1.5545)]; touched.add('Dome')
i = I('Crown.in').reshape(24, 2); lid = np.c_[V[i[:, 0]][:, :2] * .9985, np.full(24, 1.5530)]; f = np.array([(0, a, a + 1) for a in range(1, 23)]); f, _ = turn(lid, f, lid.mean(0) + [0, 0, 1]); new.append(('Under.crown', lid, f, {'B_Head': 1.}, 'Head', True))
# ---- 16: rising branches of the jaw: broad at the corner, narrow and bent in the middle, a rounded joint behind the cheekbone at the jaw's own axis
RAM = np.array([(.0478, -.0170, -.0810, .0118, .0072), (.0513, -.0128, -.0690, .0140, .0072), (.0546, -.0092, -.0530, .0112, .0055), (.0562, -.0066, -.0330, .0086, .0046), (.0588, -.0058, -.0130, .0076, .0046), (.0610, -.0062, .0010, .0082, .0054), (.0618, -.0066, .0090, .0052, .0036)]); TIP = np.array([.0618, -.0068, .0122]); bx = S1.bx
for s, k in (('L', 1), ('R', -1)):
    gone |= fp == PN.index(f'Jaw.ramus.{s}'); v, n, m = S1.loft(RAM[:, :3], RAM[:, 3], RAM[:, 4], (0, 1, 0)); v = np.vstack([v, TIP]); j, i = np.meshgrid(np.arange(m), np.arange(n - 1)); i, j = i.ravel(), j.ravel(); q = np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], 1); f = np.vstack([tris(q), [((n - 1) * m + a, (n - 1) * m + (a + 1) % m, n * m) for a in range(m)]]); cen = np.r_[np.concatenate([(RAM[i, :3] + RAM[i + 1, :3]) / 2] * 2), np.tile(RAM[-1, :3] - [0, 0, .004], (m, 1))]; f2, fl = turn(v, f, cen)
    per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(v[:-1].reshape(n, m, 3), -1, 1) - v[:-1].reshape(n, m, 3), axis=2).max(0))]; hgt = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([RAM[:, :3], TIP]), axis=0), axis=1))]; (x0, y0), (x1, y1) = bx[s]; pad = 8; sc = min((x1 - x0 - 2 * pad) / per[-1], (y1 - y0 - 2 * pad) / hgt[-1]); U = lambda a, h: np.stack([x0 + pad + per[a] * sc, y0 + pad + hgt[h] * sc], -1) / 1024; uq = np.stack([U(j, i), U(j + 1, i), U(j + 1, i + 1), U(j, i + 1)], 1); jj = np.arange(m); mid = np.stack([x0 + pad + (per[jj] + per[jj + 1]) / 2 * sc, np.full(m, y0 + pad + hgt[-1] * sc)], -1) / 1024; ft = np.concatenate([uq[:, [0, 1, 2]], uq[:, [0, 2, 3]], np.stack([U(jj, np.full(m, n - 1)), U(jj + 1, np.full(m, n - 1)), mid], 1)]); ft = np.where(fl[:, None, None], ft[:, ::-1], ft)
    if k < 0: v = v * [-1, 1, 1]; f2 = f2[:, ::-1]; ft = ft[:, ::-1]
    new.append((f'Jaw.ramus.{s}', v + SK, f2, {'B_Jaw': 1.}, ft, False)); print('ramus', s, len(f2))
# the dark back of the mouth stands 14 mm further in: no corner of it in the light
i = I('Throat')[:18].reshape(3, 6); c = I('Throat')[18:20]; r = V[i] - SK; r[:, :3, 1] += np.array([.017, .015, .012])[:, None]; r[:, 3:, 1] += .004; r[0, :3, 0] *= .8; V[i] = r + SK; V[c] = V[i[[0, 2]]].mean(1); touched.add('Throat')
# ---- 18: the last band of the left sleeve a pixel narrower and rounded in
a, b = J['shoulder'], J['elbow']; ln = np.linalg.norm(b - a); d = (b - a) / ln
for n in ('Sleeve.L', 'SleeveIn.L', 'SleeveEdge.L'): i = I(n); t = (V[i] - a) @ d; c = a + np.outer(t, d); V[i] = c + (V[i] - c) * (1 - .18 * ss(.52, .82, t / ln))[:, None]; touched.add(n)
# ---------------------------------------------------------------- together
keep = ~gone; Fn, mt = [F[keep]], [mat[keep]]; fi = np.full(len(F), -1); fi[keep] = np.arange(keep.sum()); print('triangles taken away', int(gone.sum()))
spot = {}
for w, n in (('Body', 'Core'), ('Head', 'Throat')): q = geo[w]; kd = np.nonzero(q['part'] == PN.index(n))[0]; big = kd[np.argmax([abs(np.cross(u[1] - u[0], u[2] - u[0])) for u in q['uv'][kd]])]; spot[w] = q['uv'][big].mean(0)
hub = {int(x): int(h[0]) for x in h}
for w, q in geo.items():
    k = keep[q['fid']]
    for x in ('f', 'uv', 'n', 'part', 'lin', 'fid'): q[x] = q[x][k]
    q['f'] = np.where(np.isin(q['f'], h), h[0], q['f']); q['fid'] = fi[q['fid']]
for n, v, f, w, uv, lin in new:
    which = uv if isinstance(uv, str) else w if isinstance(w, str) else 'Head'
    if v is not None:
        o = len(V); V = np.vstack([V, v]); f = f + o; w_ = np.zeros((len(v), len(NM)))
        for a, b_ in w.items(): w_[:, NM.index(a)] = b_
        W = np.vstack([W, w_])
        if n not in PN: PN.append(n)
        part = np.r_[part, np.full(len(v), PN.index(n))]
    elif n not in PN: PN.append(n)
    if isinstance(uv, str): uv = np.tile(spot[which] + (np.array([(0, 0), (1, 0), (0, 1)]) - .33) * .003, (len(f), 1, 1))
    nf = sum(map(len, Fn)); Fn.append(f); mt.append(np.full(len(f), int(which == 'Head'))); q = geo[which]; x = V[f]; fn = unit(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])); q['f'] = np.vstack([q['f'], f]); q['uv'] = np.concatenate([q['uv'], uv]); q['n'] = np.concatenate([q['n'], np.repeat(fn[:, None], 3, 1)]); q['part'] = np.r_[q['part'], np.full(len(f), PN.index(n))]; q['lin'] = np.r_[q['lin'], np.full(len(f), lin)]; q['fid'] = np.r_[q['fid'], nf + np.arange(len(f))]; touched.add(n)
F = np.concatenate(Fn); g.update(v=V, w=W, part=part, f=F, mat=np.concatenate(mt), parts=np.array(PN))
if __name__ == '__main__':
    for w, q in geo.items(): q['v'] = V; q['ri'] = q['f']; q['parts'] = np.array(PN); assert np.array_equal(np.sort(F[q['fid']], 1), np.sort(q['f'], 1)), w; S1.normals(q, V, F, part, PN, [n for n in touched if not n.startswith('Under') and (q['part'] == PN.index(n)).any()])
    print('triangles', len(F), {w: len(q['f']) for w, q in geo.items()}, 'points', len(V), 'used', len(np.unique(F))); assert len(F) <= 12000
    for f, z in (('work/rig.npz', g), ('work/frozen/rig.npz', g), ('work/frozen/geo_Head.npz', geo['Head']), ('work/frozen/geo_Body.npz', geo['Body'])): t = P / (f + '.new.npz'); np.savez_compressed(t, **z); t.replace(P / f)
