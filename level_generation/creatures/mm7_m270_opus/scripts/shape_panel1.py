"""After the freeze, panel round 1: repairs of the shape (points 1, 5, 9, 11, 12, 14, 15 of review/panel1/panel.md). Always starts from work/accepted_panel1, so running it twice changes nothing; the skirt (2, 4, 8)
comes after it (skirt_shape.py). UVs of everything that stays are kept. The cheek panels give way to the rising branch of the jaw (their place in the atlas), a dark sheet far back closes the inside of the skull.
New: joint Eyes (a child of the head) with two self-lit discs, hidden in the skull; a dark return under the breastplate's lower rim. Writes work/rig.npz and work/frozen/{rig,geo_Head,geo_Body}.npz."""
import sys, math, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.argv = sys.argv[:1]; sys.path.insert(0, str(P / 'scripts')); A = P / 'work/accepted_panel1'; import skel; from skel import J; SK = skel.SK
g = dict(np.load(A / 'rig.npz', allow_pickle=True)); geo = {w: dict(np.load(A / f'geo_{w}.npz', allow_pickle=True)) for w in ('Head', 'Body')}; PN = [str(x) for x in g['parts']]; V, W, part = g['v'].copy(), g['w'].copy(), g['part'].copy(); touched = set(); I = lambda n: np.nonzero(part == PN.index(n))[0]
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
src = (P / 'scripts/parts.py').read_text()
def shapes(s, *fn): d = dict(__file__=str(P / 'scripts/parts.py'), __name__='shape'); exec(compile(s, 'parts', 'exec'), d); d['out'].clear(); [d[f]() for f in fn]; return {k: v[0] for k, v in d['out'].items()}, d
def swap(s, *ab):
    for a, b in ab: assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
    return s
def move(n, S0, S1, tol=1e-6):
    for side, m in (('L', [1, 1, 1]), ('R', [-1, 1, 1])): i = I(n[:-1] + side); assert np.abs(V[i] - S0[n] * m).max() < tol, n; V[i] = S1[n] * m; touched.add(n[:-1] + side)
# 5 the wings are 14 % less deep from front to back; 14 their inner sheet ends inside the gold rim
S0, dd = shapes(src, 'trims', 'wing'); S1, _ = shapes(swap(src, ("LEFT = np.array([1, 1, 1.])", "LEFT = np.array([1, 1, 1.]); AO[:, 1] = .020 + (AO[:, 1] - .020) * .86"), ("J = S - N * (.0040 if HI else .0105 * np.clip(t / .5, 0, 1))", "J = S - N * (.0040 if HI else .0105 * np.clip(t / .5, 0, 1) - .0085 * np.clip(t / .5 - 1, 0, 1))")), 'trims', 'wing')
for n in ('Wing.L', 'WingIn.L', 'Trim.wing.L'): move(n, S0, S1)
# ... and give way to the arm: the inner lip stays on the breastplate, the outer rim goes with the joint Wing, which now turns about the shoulder (pose.py wings())
_n = [str(x) for x in g['names']]
for s, k in (('L', 1), ('R', -1)):
    j, c = _n.index(f'B_{s}_Wing'), _n.index('B_Spine1'); g['pos'][j] = np.array([k * .212, .012, 1.262])
    for n, t in ((f'Wing.{s}', np.tile([0, .5, 1.], 22)), (f'WingIn.{s}', np.tile([0, 1.], 22)), (f'Trim.wing.{s}', np.ones(110))): i = I(n); W[i] = 0; W[i, j] = t; W[i, c] = 1 - t
# 9 bracers: an even taper, wrists stay; sleeves fuller above the elbow
S0, _ = shapes(src, 'cuff'); S1, _ = shapes(swap(src, ("(.22, .0520, .0505, .023), (.42, .0430, .0420, .006), (.66, .0385, .0385, 0), (.84, .0385, .0385, 0)", "(.22, .0585, .0560, .023), (.42, .0560, .0535, .008), (.66, .0525, .0505, 0), (.84, .0470, .0460, 0)")), 'cuff')
for n in ('Cuff.L', 'CuffIn.L', 'Trim.elbow.L', 'Trim.wrist.L'): move(n, S0, S1)
for s, k in (('L', 1), ('R', -1)):
    a, b = J['shoulder'] * [k, 1, 1], J['elbow'] * [k, 1, 1]; ln = np.linalg.norm(b - a); d = (b - a) / ln
    for n in (f'Sleeve.{s}', f'SleeveIn.{s}', f'SleeveEdge.{s}'): i = I(n); t = (V[i] - a) @ d; c = a + np.outer(t, d); V[i] = c + (V[i] - c) * (1 + .20 * ss(.30, .62, t / ln))[:, None]; touched.add(n)
# 11 boots: a broad toe box and a flat sole that stands on the floor
for s, k in (('L', 1), ('R', -1)):
    i = I(f'Shoe.{s}'); x, y, z = V[i].T; o = J['ankle'][0] * k; w = 1 - ss(.075, .150, z); toe = ss(.010, -.070, y); sx = 1 + w * (.12 + .10 * toe); lo = ss(.030, .010, z); x2 = o + (x - o) * (sx + .05 * lo); y2 = y + (-.006 * toe) * w - .004 * lo * toe; z2 = np.where(z < .012, .0004, z); V[i] = np.c_[x2, y2, z2]; touched.add(f'Shoe.{s}')
    print('shoe', s, 'width px of the bitmap', round(np.ptp(V[i][:, 0]) / skel.PX, 1), 'was', round(np.ptp(x) / skel.PX, 1), 'sole points', int((z < .012).sum()))
# 12 lower teeth stand in the jaw: roots down and back
i = I('Teeth.low').reshape(7, 3, 4)
for t in range(7): f = t in (2, 3, 4); V[i[t], 1] += .0062 if f else .0015; V[i[t][0], 2] -= .0085; V[i[t][0], 1] += .0020
touched.add('Teeth.low')
# 1 mouth: its black back lies behind the teeth and goes down with the jaw, so that the lower teeth show when he shouts
i = I('Throat')[:18].reshape(3, 6); c = I('Throat')[18:20]; r = V[i] - SK; r[:, [0, 1, 2], 1] = np.array([-.046, -.052, -.046]); r[2, :3, 1] = [-.040, -.046, -.040]; r[:, 3:, 1] = [-.014, -.006, -.014]; r[:, [3, 5], 0] = [-.040, .040]; V[i] = r + SK; V[c] = V[i[[0, 2]]].mean(1); hd, jw = [list(map(str, g['names'])).index(x) for x in ('B_Head', 'B_Jaw')]
for row, k in ((1, .35), (2, .9)): W[i[row]] = 0; W[i[row], hd] = 1 - k; W[i[row], jw] = k
W[c[1]] = 0; W[c[1], hd], W[c[1], jw] = .1, .9
# the open edge of the skull inside the coif: one line instead of saw teeth
f = g['f'][g['part'][g['f'][:, 0]] == PN.index('Skull')]; e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, n_ = np.unique(e, axis=0, return_counts=True); b = np.unique(u[n_ == 1]); b = b[V[b, 1] > -.032]; V[b, 1] = -.010; print('skull edge points', len(b)); touched.add('Skull')
# ---------------------------------------------------------------- new pieces
new = []          # name, vertices, faces, weights {joint: w}, uv per corner (or None), set, lining
def unit(x): return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
def loft(C, R1, R2, side):
    """open tube of four-sided sections: centres C, half widths R1 along side (front to back) and R2 across"""
    C = np.asarray(C, float); t = unit(np.gradient(C, axis=0)); a = np.tile(np.asarray(side, float), (len(C), 1)); a = unit(a - t * (a * t).sum(1)[:, None]); b = np.cross(t, a); q = [(-1, -.35), (-.55, 1), (.75, .9), (1, -.2), (.1, -1)]; S = np.stack([C + a * (R1[:, None] * x) + b * (R2[:, None] * y) for x, y in q], 1); n, m = len(C), len(q); return S.reshape(-1, 3), n, m
RAM = np.array([(.0490, -.0130, -.0850, .0165, .0088), (.0540, -.0135, -.0600, .0138, .0070), (.0588, -.0135, -.0330, .0115, .0058), (.0624, -.0120, -.0030, .0105, .0056)])          # the jaw's rising branch: narrow, from its corner up behind the cheekbone
bx = dict(L=((435, 515), (620, 828)), R=((604, 9), (789, 320)))          # the cheeks' old places in the head atlas
def tris(q): return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def turn(v, f, c): x = v[f]; s = (np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]) * (x.mean(1) - c)).sum(1) < 0; return np.where(s[:, None], f[:, ::-1], f), s
for s, k in (('L', 1), ('R', -1)):
    v, n, m = loft(RAM[:, :3], RAM[:, 3], RAM[:, 4], (0, 1, 0)); j, i = np.meshgrid(np.arange(m), np.arange(n - 1)); i, j = i.ravel(), j.ravel(); q = np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], 1); f = tris(q); o = RAM[:, :3].mean(0); cen = np.concatenate([(RAM[i, :3] + RAM[i + 1, :3]) / 2] * 2); f2, _ = turn(v, f, cen)
    per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(v.reshape(n, m, 3), -1, 1) - v.reshape(n, m, 3), axis=2).mean(0))]; hgt = np.r_[0, np.cumsum(np.linalg.norm(np.diff(RAM[:, :3], axis=0), axis=1))]; (x0, y0), (x1, y1) = bx[s]; pad = 8; sc = min((x1 - x0 - 2 * pad) / per[-1], (y1 - y0 - 2 * pad) / hgt[-1]); U = lambda a, h, wrap: np.stack([x0 + pad + per[np.where(wrap, a % m + m * ((a % m == 0) & (a > 0)), a)] * sc, y0 + pad + hgt[h] * sc], -1) / 1024
    cu = {}; uvq = np.stack([np.stack([U(j, i, False), U(j + 1, i, False), U(j + 1, i + 1, False), U(j, i + 1, False)], 1)], 0)[0]; ft = np.concatenate([uvq[:, [0, 1, 2]], uvq[:, [0, 2, 3]]]); fl = np.array([list(a) != list(b_) for a, b_ in zip(f, f2)]); ft = np.where(fl[:, None, None], ft[:, ::-1], ft)
    if k < 0: v = v * [-1, 1, 1]; f2 = f2[:, ::-1]; ft = ft[:, ::-1]
    new.append((f'Jaw.ramus.{s}', v + SK, f2, {'B_Jaw': 1.}, ft, 'Head', False)); print('ramus', s, len(f2), 'px per m', round(sc))
dark = geo['Head']; kd = np.nonzero(dark['part'] == PN.index('Throat'))[0]; big = kd[np.argmax([abs(np.cross(u[1] - u[0], u[2] - u[0])) for u in dark['uv'][kd]])]; cd = dark['uv'][big].mean(0); spot = lambda n, c: np.tile(c + (np.array([(0, 0), (1, 0), (0, 1)]) - .33) * .003, (n, 1, 1))
gx, gz = np.meshgrid([-.078, -.034, .034, .078], [.012, -.040, -.080, -.118]); v = np.stack([gx, .016 - .022 * (np.abs(gx) < .05) + .02 * (gz > 0), gz], -1).reshape(-1, 3) + SK; i, j = np.meshgrid(np.arange(3), np.arange(3), indexing='ij'); i, j = i.ravel(), j.ravel(); f, _ = turn(v, tris(np.stack([i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4], 1)), SK + [0, 5, 0]); new.append(('Throat.back', v, f, {'B_Head': 1.}, spot(len(f), cd), 'Head', True))
EYE = dict(at=(.0350, .020, .088), out=(0, -.0745, -.0705), r=.0165)          # place in the skull at rest (in the vault, under the crown), way of the joint to the sockets
v, f, uv = [], [], []
for k in (1, -1): o = len(v); m = 10; a = np.linspace(0, 2 * math.pi, m, endpoint=False); v += [(k * EYE['at'][0], EYE['at'][1] - .0075, EYE['at'][2])] + [(k * EYE['at'][0] + EYE['r'] * 1.05 * math.cos(x), EYE['at'][1], EYE['at'][2] + EYE['r'] * .92 * math.sin(x)) for x in a]; f += [(o, o + 1 + x, o + 1 + (x + 1) % m) for x in range(m)]; uv += [[(.5, .5), (.5 + .48 * math.cos(a[x]), .5 + .48 * math.sin(a[x])), (.5 + .48 * math.cos(a[(x + 1) % m]), .5 + .48 * math.sin(a[(x + 1) % m]))] for x in range(m)]
v = np.array(v) + SK; f = np.array(f); uv = np.array(uv); f2, fl = turn(v, f, SK + [0, 5, 0]); uv = np.where(fl[:, None, None], uv[:, ::-1], uv); new.append(('Eye', v, f2, {'Eyes': 1.}, uv, 'Head', False))
# 13 a dark return under the breastplate's rim, down to the plate below it
bd = dd['body']; th = np.linspace(-math.radians(97), math.radians(97), 16); z1 = dd['arch1'](th); lip = bd(dd['T1'], th, z1 + .002, -.001); ins = bd(dd['T2'], th, z1 + .011, -.0015); v = np.stack([lip, ins], 1).reshape(-1, 3); i = np.arange(15); f, _ = turn(v, tris(np.stack([i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1], 1)), v.mean(0) + [0, 0, 5]); bk = geo['Body']; kd = np.nonzero(bk['part'] == PN.index('Core'))[0]; big = kd[np.argmax([abs(np.cross(u[1] - u[0], u[2] - u[0])) for u in bk['uv'][kd]])]; new.append(('Tier.shelf1', v, f, None, spot(len(f), bk['uv'][big].mean(0)), 'Body', True)); SHELF = ss(1.10, 1.16, v[:, 2]), ss(1.09, 1.19, v[:, 2])
# ---------------------------------------------------------------- together again
names = [str(x) for x in g['names']]; names.append('Eyes'); W = np.c_[W, np.zeros(len(W))]; hR = g['R'][hd]; g['names'] = np.array(names); g['parent'] = np.r_[g['parent'], hd]; g['pos'] = np.vstack([g['pos'], SK + [0, EYE['at'][1], EYE['at'][2]]]); g['R'] = np.concatenate([g['R'], hR[None]])
gone = np.isin(part, [PN.index('Cheek.L'), PN.index('Cheek.R')]); core = part == PN.index('Core'); low = core & (V[:, 2] < 1.0); at = np.cumsum(~gone) - 1; at[gone] = -1; F = g['f']; keep = ~gone[F].any(1) & ~low[F].any(1); print('triangles taken away', int((~keep).sum())); V, W, part = V[~gone], W[~gone], part[~gone]; fi = np.full(len(F), -1); fi[keep] = np.arange(keep.sum()); Fn, mt = [at[F[keep]]], [g['mat'][keep]]
for w, q in geo.items():
    k = keep[q['fid']] & ~gone[q['f']].any(1)
    for x in ('f', 'uv', 'n', 'part', 'lin', 'fid'): q[x] = q[x][k]
    q['f'] = at[q['f']]; q['fid'] = fi[q['fid']]
for n, v, f, w, uv, which, lin in new:
    o = len(V); V = np.vstack([V, v]); PN.append(n); part = np.r_[part, np.full(len(v), len(PN) - 1)]; w_ = np.zeros((len(v), len(names)))
    if w: [w_.__setitem__((slice(None), names.index(a)), b_) for a, b_ in w.items()]
    else: c = np.where(np.arange(len(v)) % 2 == 0, SHELF[0], SHELF[1]); w_[:, names.index('B_Spine')] = 1 - c; w_[:, names.index('B_Spine1')] = c
    W = np.vstack([W, w_]); nf = sum(map(len, Fn)); Fn.append(f + o); mt.append(np.full(len(f), int(which == 'Head'))); q = geo[which]; x = v[f]; fn = unit(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0])); q['f'] = np.vstack([q['f'], f + o]); q['uv'] = np.concatenate([q['uv'], uv]); q['n'] = np.concatenate([q['n'], np.repeat(fn[:, None], 3, 1)]); q['part'] = np.r_[q['part'], np.full(len(f), len(PN) - 1)]; q['lin'] = np.r_[q['lin'], np.full(len(f), lin)]; q['fid'] = np.r_[q['fid'], nf + np.arange(len(f))]; touched.add(n)
F = np.concatenate(Fn); g.update(v=V, w=W, part=part, f=F, mat=np.concatenate(mt), parts=np.array(PN))
def normals(q, V, F, part, PN, names_):
    """corner normals of these parts as uv.py makes them: smooth up to a limit inside a part"""
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fu = unit(fn); fp = part[F[:, 0]]; T = [PN.index(n) for n in names_]; pid = np.unique(np.c_[np.round(V * 2e4), part[:, None]], axis=0, return_inverse=True)[1].reshape(-1); at = {}
    for i in np.nonzero(np.isin(fp, T))[0]: [at.setdefault(pid[x], []).append(i) for x in F[i]]
    for r in np.nonzero(np.isin(q['part'], T))[0]:
        n = PN[q['part'][r]]; lim = .12 if n.startswith(('Hand', 'Bone', 'Blade', 'Sinew', 'Skull', 'Cheek', 'Jaw', 'Shoe', 'Neck', 'Trim', 'Pearl', 'Coif', 'Sleeve', 'Skirt', 'Dome', 'Throat.back', 'Eye')) else .5; i = q['fid'][r]
        for c in range(3): k = np.array(at[pid[q['f'][r, c]]]); k = k[fu[k] @ fu[i] > lim - 1e-6]; s = fn[k].sum(0) if len(k) else fn[i]; q['n'][r, c] = s / max(np.linalg.norm(s), 1e-15)
if __name__ == '__main__':
    for w, q in geo.items(): q['v'] = V; q['ri'] = q['f']; q['parts'] = np.array(PN); assert np.array_equal(np.sort(F[q['fid']], 1), np.sort(q['f'], 1)), w; normals(q, V, F, part, PN, [n for n in touched if (q['part'] == PN.index(n)).any()])
    (P / 'work/eyes.json').write_text(json.dumps(EYE)); print('triangles', len(F), {w: len(q['f']) for w, q in geo.items()}, 'points', len(V), 'joints', len(names))
    for f, z in (('work/rig.npz', g), ('work/frozen/rig.npz', g), ('work/frozen/geo_Head.npz', geo['Head']), ('work/frozen/geo_Body.npz', geo['Body'])): t = P / (f + '.new.npz'); np.savez_compressed(t, **z); t.replace(P / f)
