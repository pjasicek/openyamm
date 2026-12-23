"""Step 3b: all clips on his own rig. Accepted stand, gaits and fidget come from the installed model (same movement on the new body); the claw blow, the hit and the death from
the donor library by movement relative to the stand. Skirt, apron and fins are solved per frame against the legs, the body and the floor. -> work/clips.npz, work/mesh_clips.npz"""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter1d, minimum_filter1d
sys.path.insert(0, str(Path(__file__).parent)); from rt import *
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); V, W, F, pos, par = g['v'], g['w'], g['f'], g['pos'], g['parent']; N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; NJ = len(N); PT = np.array([str(x) for x in g['parts']])[g['part']]; EYE = np.repeat(np.eye(3)[None], NJ, 0)
DC = __import__('json').loads((P / 'work/donor_clips.json').read_text())   # the donors' own clip names by role; not in git
rx = lambda a, d: Ro.from_rotvec(np.outer(np.radians(np.atleast_1d(d)), a)).as_matrix(); X, Y, Z = np.eye(3)
ROLE = dict(pelvis='B_Pelvis', s1='B_Spine', s3='B_Spine1', neck='B_Neck', head='B_Head', **{f'{s}{k}': f'B_{s}_{v}' for s in 'LR' for k, v in dict(cl='Clavicle', ua='UpperArm', fa='Forearm', ha='Hand', th='Thigh', ca='Calf', fo='Foot').items()})
D = {k: dict(np.load(P / f'work/don_{k}.npz')) for k in ('old', 'GOBLIN', 'LIZARDWARRIOR')}; o = D['old']; o['Bind|R'], o['Bind|p'] = o['bind_R'][None], o['bind_p'][None]; o['Bind|t'] = np.zeros(1); DON['oldb'] = (OLD, 'Bind')
def unhold(d, c):
    """Keys that snap ahead and then hold: one key at the middle time, then a light smoothing."""
    R, p, t = d[c + '|R'], d[c + '|p'], d[c + '|t']; v = np.linalg.norm(np.diff(p, axis=0), axis=2).mean(1); v = v / v.max(); keep, tt = [], []; i = 0
    while i < len(t):
        if i < len(t) - 1 and v[i] < .02 and i > 0 and v[i - 1] > .1: keep.append(i); tt.append((t[i] + t[i + 1]) / 2 if i + 1 < len(t) - 1 else t[-1]); i += 2
        else: keep.append(i); tt.append(t[i]); i += 1
    n = len(t); q = np.stack([Slerp(tt, Ro.from_matrix(R[keep][:, j]))(t).as_matrix() for j in range(R.shape[1])], 1); x = np.stack([np.interp(t, tt, p[keep][:, j, k]) for j in range(p.shape[1]) for k in range(3)], 1).reshape(n, -1, 3); q = gaussian_filter1d(q, .8, axis=0, mode='nearest'); u, _, w = np.linalg.svd(q); d[c + '|R'] = u @ w; d[c + '|p'] = gaussian_filter1d(x, .8, axis=0, mode='nearest')
unhold(D['GOBLIN'], DC['attack'])
def bridge(d, c, js, a, b):
    """The source clip has a broken stretch: joints js go straight from key a to key b."""
    nm = [str(x) for x in d['names']]; R, p, t = d[c + '|R'].copy(), d[c + '|p'].copy(), d[c + '|t']; k = np.arange(a + 1, b); h = nm.index('Hips')
    for j in js: j = nm.index(j); R[k, j] = Slerp([t[a], t[b]], Ro.from_matrix(R[[a, b], j]))(t[k]).as_matrix(); u = ((t[k] - t[a]) / (t[b] - t[a]))[:, None]; p[k, j] = p[k, h] + (p[a, j] - p[a, h]) * (1 - u) + (p[b, j] - p[b, h]) * u
    d[c + '|R'], d[c + '|p'] = R, p
bridge(o, 'Sprint', ('RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase'), 8, 12)
T0 = Target(N, par, EYE, pos, ROLE, EYE, pos); part = lambda *a: np.isin(PT, [x for x in np.unique(PT) if x.split('.')[0].split('_')[0] in a]); FOOT = (W[:, [ix[f'B_{s}_{x}'] for s in 'LR' for x in ('Foot', 'Toe0')]].sum(1) > .6); mesh = lambda R, p, m=slice(None): skin(V[m], W[m], EYE, pos, R, p)
AX = {}; import json
for k, d in json.loads((P / 'work/digits.json').read_text()).items():
    if not k.startswith('Toe'): d = np.array(d); f, s = k.split('_'); AX[f'B_{s}_{f}'] = unit(np.cross(d[1] - d[0], d[3] - d[1]))
def local(R, p, over):
    """Set local rotations (from bind) of joints without a role, then re-chain."""
    for i in T0.order:
        pa = par[i]
        if pa < 0: continue
        if N[i] in over: R[:, i] = R[:, pa] @ over[N[i]]
        elif i not in set(T0.r.values()) and 'Twist' not in N[i]: R[:, i] = R[:, pa]
        if pa > 0: p[:, i] = p[:, pa] + np.einsum('nij,j->ni', R[:, pa], pos[i] - pos[pa])      # the pelvis keeps its own travel
def twists(R):
    """The elbow stays a hinge; the roll of the forearm sits in the twist joint and the hand, that of the upper arm below the shoulder."""
    for s in 'LR':
        cl, ua, ut, fa, ft, ha = (ix[f'B_{s}_{x}'] for x in ('Clavicle', 'UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist', 'Hand')); ref = unit(pos[ha] - pos[fa]); dr = np.einsum('nij,j->ni', R[:, fa], ref); full = R[:, fa].copy(); mn = between(np.einsum('nij,j->ni', R[:, ua], ref), dr) @ R[:, ua]; R[:, ft] = slerp(mn, full, np.full(len(R), .55)); R[:, fa] = mn
        ref = unit(pos[fa] - pos[ua]); dr = np.einsum('nij,j->ni', R[:, ua], ref); mn = between(np.einsum('nij,j->ni', R[:, cl], ref), dr) @ R[:, cl]; R[:, ut] = slerp(R[:, ua], mn, np.full(len(R), .8))
def shift(R, p, z): p[:, 1:, 2] += np.asarray(z).reshape(-1, 1)
LEG = []
for s in 'LR':
    for a, b in (('Thigh', 'Calf'), ('Calf', 'Foot')):
        A, B = pos[ix[f'B_{s}_{a}']], pos[ix[f'B_{s}_{b}']]; m = part('Skin') & (W[:, ix[f'B_{s}_{a}']] > .5); d = B - A; L = np.linalg.norm(d); u = (V[m] - A) @ d / L ** 2; r = np.linalg.norm(V[m] - A - u[:, None] * d, axis=1); q = np.linspace(0, 1, 9); prof = [np.percentile(r[np.abs(u - x) < .10], 92) if (np.abs(u - x) < .10).sum() > 3 else np.nan for x in q]; prof = np.array(prof); ok = ~np.isnan(prof); prof = np.interp(q, q[ok], prof[ok]); LEG.append((ix[f'B_{s}_{a}'], A, d, L, q, prof))
def leg_pen(x, R, p, f, mar):
    """How deep points x (...,3) are inside the legs of frame f."""
    w = np.zeros(x.shape[:-1])
    for j, A, d, L, q, prof in LEG: a = p[f, j]; dd = R[f, j] @ d; u = (x - a) @ dd / L ** 2; r = np.linalg.norm(x - a - np.clip(u, 0, 1)[..., None] * dd, axis=-1); w = np.maximum(w, np.interp(np.clip(u, 0, 1), q, prof) + mar - r)
    return w
SKJ = [n for n in N if n.startswith('Skirt')]; APJ = ['Apron1', 'Apron2', 'Apron3']; PIV = {n: pos[ix[n]] for n in SKJ + APJ}; OUT = {n: unit((pos[ix[n]] - [0, .035, 0]) * [1, 1, 0]) for n in SKJ}; OUT.update({q: -Y for q in APJ}); SM, AM = part('Skirt'), part('Apron')
def cloth(R, p, loop):
    """Angle of every skirt panel and the apron: as near to hanging as the legs and the floor allow."""
    pe = ix['B_Pelvis']; n = len(R); G = np.arange(-14, 112, 2.); th = {}; al = np.degrees
    def solve(name, m, h, base, mar, floor=None, pj=pe, inner=None, G=np.arange(-14, 112, 2.), free=False):
        own_ = np.maximum(leg_pen(V[m], EYE[None], pos[None], 0, mar), 0); d = OUT[name]; a = np.cross(-Z, d); Q = rx(a, G); rel = V[m] - PIV[name]; x0 = V[m][None] + (np.einsum('gij,vj->gvi', Q, rel) - rel) * h[None, :, None]; res = np.zeros(n)
        for f in range(n):
            x = x0 if inner is None else inner(x0, f, name); x = np.einsum('ij,gvj->gvi', R[f, pj], x - pos[pj]) + p[f, pj]; gr = R[f, pj].T @ -Z; hang = np.clip(al(np.arctan2(gr @ d, max(gr @ -Z, .15))) * (1 if free else .65) + base, -95 if free else -12, 80); hang = al(np.arctan2(gr @ d, gr @ -Z)) if free else hang; hang = np.clip(hang, -100, 80); pen = np.maximum(leg_pen(x, R, p, f, mar) - own_, 0) + 2 * np.maximum(0, .006 - x[..., 2]); pen = np.maximum(pen, 0); c = pen.max(1) * 1000 * 5 + pen.mean(1) * 1000 * 5 + np.abs(G - hang) * .55 
            if floor is not None: c = c + 8 * np.maximum(0, floor[f] - G)
            c = c + 1e4 * (G > (110 if name[:6] == 'SkirtF' or name[0] == 'A' else 78 if name[:6] == 'SkirtS' else 62) * (1 if loop else 3)); res[f] = G[c.argmin()]
        md = 'wrap' if loop else 'nearest'; return gaussian_filter1d(res if free else maximum_filter1d(res, 3, mode=md), 1.1, mode=md)
    tot = W[:, [ix[q] for q in SKJ]].sum(1)
    for q in SKJ: m = SM & (W[:, ix[q]] > .30); th[q] = solve(q, m, tot[m], 0, .013)
    fl = np.maximum(np.minimum(th['SkirtF_L'], th['SkirtF_R']), .5 * (th['SkirtF_L'] + th['SkirtF_R'])) ; m = AM & (V[:, 2] > .85); th['Apron1'] = solve('Apron1', m, (1 - W[m][:, ix['B_Pelvis']]), 0, .016, floor=fl + 1)
    R, p, pj, GA, sofar = R.copy(), p.copy(), pe, np.arange(-100, 112, 2.), 0
    for q, nx in (('Apron1', 'Apron2'), ('Apron2', 'Apron3')):      # each length hangs from the end of the one above
        j = ix[q]; p[:, j] = p[:, pj] + np.einsum('nij,j->ni', R[:, pj], pos[j] - pos[pj]); R[:, j] = R[:, pj] @ rx(np.cross(-Z, -Y), th[q]); m = AM & (W[:, ix[nx]] > .4); sofar = sofar + th[q]; th[nx] = solve(nx, m, W[m][:, ix[nx]], 0, .016, pj=j, G=GA, free=True, floor=-8 - sofar); pj = j      # never behind the front of the hips
    return th
LG = {s: part('Skin') & (W[:, [ix[f'B_{s}_{x}'] for x in ('Thigh', 'Calf', 'Foot', 'Toe0')]].sum(1) > .7) for s in 'LR'}; LF = np.isin(F, np.flatnonzero(LG['L'] | LG['R'])).all(1); CLO = np.flatnonzero(SM | AM); BC_ = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [1, 4, 4], [4, 1, 4], [4, 4, 1]], float); BC_ /= BC_.sum(1)[:, None]
def inside(M):
    """How deep each cloth point lies in the real leg surface (metres, .007 of air wanted)."""
    tr = M[F[LF]]; n = unit(np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])); c = np.einsum('kc,tcj->tkj', BC_, tr).reshape(-1, 3); n = np.repeat(n, len(BC_), 0); x = M[CLO]; d, i = cKDTree(c).query(x); sd = ((x - c[i]) * n[i]).sum(1); return np.where(d < .09, np.maximum(0, .007 - sd), 0), n[i]
def refine(R, p, th, loop, its=10, cap=40):
    """The panels turn until the real mesh of the cloth clears the real legs and the floor: every contact pushes along its own normal, so a panel may also turn inwards. Every frame keeps its
    best pass, and no panel is pushed further than cap from the solved angle."""
    md = 'wrap' if loop else 'nearest'; rest = inside(V)[0]; J_ = SKJ + APJ; worst = []; n = len(R); base = {k: th[k].copy() for k in J_}; best = np.full(n, 9.); keep = {k: th[k].copy() for k in J_}; where = [None] * n
    for it in range(2 * its):                             # first along the contact normals, then once more from the start with outward pushes only
        if it == its:
            if best.max() < .004: break
            worst.append('outwards'); th = {k: base[k].copy() for k in J_}
        r, q = R.copy(), p.copy(); local(r, q, {k: rx(np.cross(-Z, OUT[k]), a) for k, a in th.items()}); M = mesh(r, q); need = {k: np.zeros(n) for k in J_}; mx = np.zeros(n)
        for f in range(n):
            x = M[f][CLO]; dp, nn = inside(M[f]); dp = np.maximum(0, dp - rest); fl = np.maximum(0, .003 - x[:, 2]); pen = np.maximum(dp, fl); nn = np.where((fl > dp)[:, None], Z, nn); mx[f] = pen.max(); score = pen.max() + .0004 * np.mean([abs(th[k][f] - base[k][f]) for k in J_])
            if score < best[f]:
                best[f] = score; i = pen.argmax(); where[f] = (f, round(mx[f] * 1000), str(PT[CLO[i]]), V[CLO[i]].round(2).tolist(), N[W[CLO[i]].argmax()], int((pen > .003).sum()))
                for k in J_: keep[k][f] = th[k][f]
            for k in J_:
                w = W[CLO, ix[k]]; g_ = (w > .2) & (pen > .0005)
                if not g_.any(): continue
                ax = r[f, par[ix[k]]] @ np.cross(-Z, OUT[k]); d = (np.cross(ax, x[g_] - q[f, ix[k]]) * nn[g_]).sum(1) * w[g_]; s = pen[g_] * np.sign(d) * (np.abs(d) > .02) / np.maximum(np.abs(d), .04); j = (pen[g_] * (np.abs(d) > .02)).argmax(); need[k][f] = np.degrees(abs(s[j]) if it >= its and nn[g_][j][2] < .999 else s[j])
        worst.append(round(mx.max() * 1000))
        if mx.max() < .004: keep = {k: th[k].copy() for k in J_}; best[:] = mx      # a pass that clears every frame is taken whole
        if mx.max() < .0015 or it == 2 * its - 1: break
        for k in J_: up_, dn = (gaussian_filter1d(maximum_filter1d(np.maximum(e * need[k], 0), 3, mode=md), .8, mode=md) for e in (1, -1)); th[k] = np.clip(th[k] + np.clip(up_ - dn, -10, 10), base[k] - cap, base[k] + cap)
    LM = np.flatnonzero(LG['L'] | LG['R'] | SM | AM); back = np.full(len(V), 0); back[LM] = np.arange(len(LM))
    def depth(f, a):                                       # deepest contact of one frame with the angles a
        r, q = R[f:f + 1].copy(), p[f:f + 1].copy(); local(r, q, {k: rx(np.cross(-Z, OUT[k]), a[k]) for k in J_}); M = np.zeros((len(V), 3)); M[LM] = mesh(r, q, LM)[0]; return np.maximum(np.maximum(0, inside(M)[0] - rest), np.maximum(0, .003 - M[CLO][:, 2])).max()
    hard = [f for f in range(n) if best[f] > .006]
    for f in hard:                                         # contacts that push both ways: search the angles one after the other
        a = {k: keep[k][f] for k in J_}; cost = lambda a: depth(f, a) + .00012 * np.mean([abs(a[k] - .5 * (keep[k][f - 1] + keep[k][(f + 1) % n])) for k in J_]) + .0001 * np.mean([abs(a[k] - base[k][f]) for k in J_]); c0 = cost(a)
        for step in (24, 12, 6, 3):
            for k in J_:
                for e in (-3, -2, -1, 1, 2, 3):
                    b_ = {**a, k: a[k] + e * step}
                    if abs(b_[k] - base[k][f]) < 75:
                        c = cost(b_)
                        if c < c0 - 1e-5: a, c0 = b_, c
        for k in J_: keep[k][f] = a[k]
    th = dict(th); th.update({k: gaussian_filter1d(keep[k], .6, mode=md) for k in J_}); end = [round(1000 * depth(f, {k: th[k][f] for k in J_})) for f in range(n)]; print('   cloth in the legs or floor mm, pass by pass', worst, 'searched', hard, 'left over', {f: e for f, e in enumerate(end) if e > 3}); return th
TR = part('Tunic', 'Scarf', 'Skin', 'Ruff', 'Rings', 'Bind'); FT = np.isin(F, np.flatnonzero(TR)).all(1)
FB = {'L': (0., 0.), 'R': (0., 0.)}                        # the fins' rest: raised off the shoulders of the hunched stand (set from the stand below)
def fins(R, p, base, loop, search, wf=1):
    """Splay (outwards about the head's vertical) and lift of each fin; the smallest that keeps it out of the body and the floor."""
    n = len(R); out = {}
    for s, k in (('L', 1), ('R', -1)):
        sp, li = np.array(base[0], float) + FB[s][0], np.array(base[1], float) + FB[s][1]
        if search:
            m = part('Fin', 'FinSpine', 'FinRib') & (V[:, 0] * k > 0); piv = pos[ix[f'B_{s}_Fin1']]; h = W[m][:, [ix[f'B_{s}_Fin1'], ix[f'B_{s}_Fin2']]].sum(1); gs = [(a, b) for a in (range(-20, 111, 10) if search == 2 else range(-10, 61, 10)) for b in (range(-60, 121, 10) if search == 2 else range(-20, 61, 10))]; Q = np.array([(Ro.from_rotvec(Z * k * np.radians(-a)) * Ro.from_rotvec(X * np.radians(b))).as_matrix() for a, b in gs]); rel = V[m] - piv; x0 = V[m][None] + (np.einsum('gij,vj->gvi', Q, rel) - rel) * h[None, :, None]; hd = ix['B_Head']; A, B = [], []
            for f in range(n):
                x = np.einsum('ij,gvj->gvi', R[f, hd], x0 - pos[hd]) + p[f, hd]; M = mesh(R[f:f + 1], p[f:f + 1])[0]; tr = M[F[FT]]; c = tr.mean(1); nn = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); nn = unit(nn); _, i = cKDTree(c).query(x.reshape(-1, 3)); dd = ((x.reshape(-1, 3) - c[i]) * nn[i]).sum(1).reshape(x.shape[:2]); far = np.linalg.norm(x.reshape(-1, 3) - c[i], axis=1).reshape(x.shape[:2]); w = (h > .6); pen = np.maximum(0, .007 - dd) * (far < .07) * w + 3 * np.maximum(0, .006 - x[..., 2]); cost = pen.max(1) * 4000 + pen.mean(1) * 8000 + np.array([abs(a - sp[f]) + abs(b - li[f]) for a, b in gs]) * .4; q = gs[cost.argmin()]; A.append(q[0]); B.append(q[1])
            md = 'wrap' if loop else 'nearest'; sp, li = gaussian_filter1d(np.array(A, float), 1.3, mode=md), gaussian_filter1d(np.array(B, float), 1.3, mode=md); sp, li = FB[s][0] + (sp - FB[s][0]) * wf, FB[s][1] + (li - FB[s][1]) * wf
        Q = lambda a, b: (Ro.from_rotvec(np.outer(np.radians(-a) * k, Z)) * Ro.from_rotvec(np.outer(np.radians(b), X))).as_matrix(); lag = lambda x: np.interp(np.arange(n) - 2, np.arange(n), x) if not loop else np.roll(x, 2); out[f'B_{s}_Fin1'] = Q(sp, li); out[f'B_{s}_Fin2'] = Q(.45 * (lag(sp) - sp), .45 * (lag(li) - li) + (.35 * np.maximum(li - FB[s][1], 0) if search else 0)); out[f'_{s}'] = (sp, li)
    return out
OUTC = {}; MESH = {'f': F, 'col': np.zeros(len(V), int), 'pal': g['pal']}; vm = np.zeros(len(V), int); vm[F.ravel()] = np.repeat(g['mat'], 3); MESH['col'] = vm; EXTRA = {}
def finish(name, R, p, t, loop=False, curl=0., jaw=0., fin=(0, 0), search=False, ends=True):
    n = len(R); R[:, 0] = np.eye(3); p[:, 0] = 0; bc = lambda x: np.broadcast_to(np.asarray(x, float), (n,)).copy(); twists(R); over = {'B_Jaw': rx(X, bc(jaw))}; c = bc(curl)
    for q, a in AX.items(): over[q + '1'] = rx(a, c * (.55 if 'Thumb' in q else .8)); over[q + '2'] = rx(a, c * (.6 if 'Thumb' in q else 1.1))
    for s in 'LR':                                         # toes stay flat when the heel lifts
        fo = R[:, ix[f'B_{s}_Foot']]; fw = np.einsum('nij,j->ni', fo, unit((pos[ix[f'B_{s}_Toe0']] - pos[ix[f'B_{s}_Foot']]) * [1, 1, 0])); pit = np.degrees(np.arcsin(np.clip(-fw[:, 2], -1, 1))); tz = p[:, ix[f'B_{s}_Foot'], 2] + np.einsum('nij,j->ni', fo, pos[ix[f'B_{s}_Toe0']] - pos[ix[f'B_{s}_Foot']])[:, 2]; k = ss(.13, .05, tz) * (R[:, ix['B_Pelvis']][:, 2, 2] > .6); d = unit((pos[ix[f'B_{s}_Toe0']] - pos[ix[f'B_{s}_Foot']]) * [1, 1, 0]); a = np.cross(d, Z); over[f'B_{s}_Toe0'] = rx(a, gaussian_filter1d(np.clip(pit, 0, 50) * k, 1.5, mode='wrap' if loop else 'nearest'))
    local(R, p, over); th = cloth(R, p, loop); w = np.ones(n) if loop or 'Standing' not in EXTRA or not ends else ss(0, .07, t) * (1 - ss(t[-1] - .18, t[-1], t)); w0 = w if ends is True else ss(0, .07, t); st = EXTRA.get('Standing')
    if st is not None and not loop: w = w0; th = {k: v * w + st[k] * (1 - w) for k, v in th.items()}
    if name != 'Standing': th = refine(R, p, th, loop)
    if name == 'Standing': EXTRA['Standing'] = {k: float(v.mean()) for k, v in th.items()}; th = {k: v * 0 + v.mean() for k, v in th.items()}
    for q, a in th.items(): over[q] = rx(np.cross(-Z, OUT[q]), a)
    fi = fins(R, p, (bc(fin[0]), bc(fin[1])), loop, search, w0 if st is not None and not loop else 1); over.update({k: v for k, v in fi.items() if k[0] == 'B'}); local(R, p, over); OUTC[name + '|R'], OUTC[name + '|p'], OUTC[name + '|t'] = R, p, t; M = mesh(R, p).astype('f4'); MESH[name] = M; body = ~part('Skirt', 'Apron', 'Fin', 'FinSpine', 'FinRib', 'Fringe'); z = M[:, body, 2].min(1) * 1000; all_ = M[..., 2].min(1) * 1000
    for lab, arr in (('anything', all_), ('body', z)):
        if arr.min() < -4: f_ = arr.argmin(); q_ = M[f_, :, 2] < -.004; print('   under the floor,', lab, 'frames', np.flatnonzero(arr < -4).tolist(), 'worst', f_, {str(a): int(b) for a, b in zip(*np.unique(PT[q_], return_counts=True))}, 'joints', sorted({N[i] for i in W[q_].argmax(1)}))
    print(f'{name}: {n} f {t[-1]:.2f} s; lowest body mm {z.min():.0f}..{z.max():.0f}, anything {all_.min():.0f}; skirt', {k: f'{v.min():.0f}..{v.max():.0f}' for k, v in th.items()}, 'fins', [f'{np.min(fi[q][0]):.0f}..{np.max(fi[q][0]):.0f}/{np.min(fi[q][1]):.0f}..{np.max(fi[q][1]):.0f}' for q in ('_L', '_R')], flush=True)
def ground(R, p, loop=False, mode='const'):
    twists(R.copy()); q = p.copy(); r = R.copy(); r[:, 0] = np.eye(3); q[:, 0] = 0; local(r, q, {}); z = mesh(r, q, FOOT)[..., 2].min(1); shift(R, p, -(z.min() if mode == 'const' else z)); return z
# --- the accepted clips on the new body
def own(c, dur=None, **k): R, p, t = retarget(T0, o, 'oldb', c, loop=True, dur=dur, close=0, arms=1.0, **k); return R, p, t
Rs, ps, ts = own('Standing'); z = ground(Rs, ps); print('stand floor', z.min().round(4), z.max().round(4)); LIFT = 0
HUNCH = json.loads((P / 'scripts/hunch.json').read_text())
def hunch(R, p, k=1.):
    """The sprite's posture: back bent, neck pushed forward out of the shoulders, the head level in front of the chest. Arms and legs keep their directions, positions follow the chain."""
    ax = unit(np.einsum('nij,j->ni', R[:, ix['B_Pelvis']], X))
    for q, d in HUNCH.items(): R[:, ix[q]] = Ro.from_rotvec(ax * np.radians(np.broadcast_to(d * k, len(R)))[:, None]).as_matrix() @ R[:, ix[q]]
    for i in T0.order:
        if par[i] > 0: p[:, i] = p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], pos[i] - pos[par[i]])
def unhunch(R, p, k):
    """Takes the stand's hunch out of a clip that was built on it (a body falling limp): every bone back about its own carried side axis."""
    for q, d in HUNCH.items(): i = ix[q]; a = np.einsum('nij,j->ni', R[:, i], SR[i].T @ X); R[:, i] = Ro.from_rotvec(a * np.radians(-d * k)[:, None]).as_matrix() @ R[:, i]
    for i in T0.order:
        if par[i] > 0: p[:, i] = p[:, par[i]] + np.einsum('nij,j->ni', R[:, par[i]], pos[i] - pos[par[i]])
def neck_up(R, p, a, b=0, ax=None):
    """The new head is longer than the old one: raise the look a little (neck, head), positions follow."""
    for q, d in (('B_Neck', a), ('B_Head', a + b)): i = ix[q]; a_ = unit(np.einsum('nij,j->ni', R[:, ix['B_Spine1']], X)) if ax is None else np.repeat(ax[None], len(R), 0); R[:, i] = Ro.from_rotvec(a_ * np.radians(-d)).as_matrix() @ R[:, i]      # the gaits: about a still axis, the chest turns 50 deg in Run and made the head wobble
def knee_cap(R, p, free=66., top=88.):
    """The old gaits throw the thigh up into the belly (119 deg in Run, one key of 152 in Sprint). Above free it eases towards top; the shin keeps its direction."""
    pe = ix['B_Pelvis']; mx = []
    for s in 'LR':
        th_, ca = ix[f'B_{s}_Thigh'], ix[f'B_{s}_Calf']; js = [i for i, n in enumerate(N) if n.startswith(f'B_{s}_') and any(x in n for x in ('Calf', 'Foot', 'Toe'))]; q = np.einsum('nji,nj->ni', R[:, pe], p[:, ca] - p[:, th_]); a = np.degrees(np.arctan2(-q[:, 1], -q[:, 2])); over = np.maximum(a - free, 0); cut = gaussian_filter1d(over - (top - free) * np.tanh(over / (top - free)), .7, mode='wrap'); mx += [a.max().round(), (a - cut).max().round()]; ax = np.einsum('nij,j->ni', R[:, pe], X); B = Ro.from_rotvec(ax * np.radians(cut)[:, None]).as_matrix(); nw = p[:, th_] + np.einsum('nij,nj->ni', B, p[:, ca] - p[:, th_]); mv = nw - p[:, ca]; p[:, js] += mv[:, None]; R[:, th_] = B @ R[:, th_]
    print('thigh raise L before, after, R before, after', mx)
UP = (5, 6); neck_up(Rs, ps, *UP); hunch(Rs, ps); CURL = 12
r_, q_ = Rs[:1].copy(), ps[:1].copy(); r_[:, 0] = np.eye(3); q_[:, 0] = 0; twists(r_); local(r_, q_, {}); FB = json.loads((P / 'scripts/hunch_fins.json').read_text()); print('fins at rest, splay and lift', FB['L'])
def arm_clear(R, p, s, name, top=48):
    """A raised hand passes in front of or below the longer head: the arm is lowered about the shoulder just enough, smoothly."""
    js = [i for i, n in enumerate(N) if n.startswith(f'B_{s}_') and any(x in n for x in ('UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb'))]; m = W[:, [i for i in js if 'UpperArm' not in N[i]]].sum(1) > .6; hd = part('Head', 'Fang', 'Tooth', 'Scarf'); fh = np.isin(F, np.flatnonzero(hd)).all(1); need = np.zeros(len(R)); i0 = ix[f'B_{s}_UpperArm']
    def put(f, a): ax = unit(np.cross(p[f, ix[f'B_{s}_Hand']] - p[f, i0], Z)); B = Ro.from_rotvec(-ax * np.radians(a)).as_matrix(); R[f, js] = B @ R[f, js]; p[f, js] = (p[f, js] - p[f, i0]) @ B.T + p[f, i0]
    for f in range(len(R)):
        R_, p_ = R[f].copy(), p[f].copy()
        for a in np.arange(0, top + 1, 3.):
            put(f, a); r, q = R[f:f + 1].copy(), p[f:f + 1].copy(); r[:, 0] = np.eye(3); q[:, 0] = 0; twists(r); local(r, q, {'B_Jaw': rx(X, np.array([12.]))}); M = mesh(r, q)[0]; tr = M[F[fh]]; c = tr.mean(1); nn = unit(np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])); d_, i = cKDTree(c).query(M[m]); g_ = ((M[m] - c[i]) * nn[i]).sum(1); R[f], p[f] = R_, p_; need[f] = a
            if not ((g_ < .012) & (d_ < .09)).any(): break
    b = gaussian_filter1d(maximum_filter1d(need, 5, mode='nearest'), 2.0, mode='nearest') * np.minimum(1, np.minimum(np.arange(len(R)), np.arange(len(R))[::-1]) / 4); print(f'{name} arm {s} lowered by deg', need.max(), 'in frames', np.flatnonzero(need > 0)[[0, -1]] if (need > 0).any() else '-')
    for f in range(len(R)): put(f, b[f])
finish('Standing', Rs, ps, ts, loop=True, curl=CURL, jaw=1.0 + 1.0 * np.sin(2 * np.pi * ts / ts[-1])); SR, Sp = OUTC['Standing|R'][0], OUTC['Standing|p'][0]
import os; ONLY = os.environ.get('ONLY', '').split(); exec((P / 'scripts/calm.py').read_text())
for c, cu, jw in [q for q in (('Walk', 12, 1), ('Run', 22, 4), ('Sprint', 22, 7)) if not ONLY or q[0] in ONLY]:
    R, p, t = own(c)
    for _ in range(0 if c == 'Walk' else 2): knee_cap(R, p)
    z = ground(R, p)
    if c == 'Walk': shift(R, p, -gaussian_filter1d(z - z.min(), 1.0, mode='wrap')); ground(R, p)      # a walking foot is always on the floor
    hz0 = p[:, 1, 2].copy()
    fl_ = np.maximum(z - z.min() - .004, 0); low_ = gaussian_filter1d(np.minimum(fl_, .036), 1.0, mode='wrap'); high_ = .55 * gaussian_filter1d(np.clip(minimum_filter1d(fl_, 3, mode='wrap') - .036, 0, .09), 1.4, mode='wrap'); shift(R, p, -np.minimum(low_ + high_, fl_ + .002) * (c != 'Walk'))      # standing feet on the floor, flight a little lower, no jerk
    if c == 'Sprint':                                      # the hip height runs smoothly; where that would sink a foot he is raised again
        hz = p[:, 1, 2]; d_ = gaussian_filter1d(hz, 1.0, mode='wrap') - hz; lo_ = z - z.min() + (p[:, 1, 2] - hz0) + d_; shift(R, p, d_ + gaussian_filter1d(maximum_filter1d(np.maximum(-lo_, 0), 3, mode='wrap'), 1.0, mode='wrap'))
    neck_up(R, p, *UP, ax=X); hunch(R, p, dict(Walk=1., Run=.8, Sprint=.6)[c]); R, p = calm(R, p, c); R, p, t1, t = R[:-1], p[:-1], t, t[:-1]; s = np.sin(4 * np.pi * t / t1[-1]); kw = dict(loop=True, curl=cu, jaw=jw, fin=(2 * s + (9 if c == 'Sprint' else 0), (3 if c == 'Walk' else 6) * s + (6 if c == 'Sprint' else 0)), search=True); sw = {'L': np.zeros(len(t)), 'R': np.zeros(len(t))}
    for it in range(3):                                    # arms swing past the skirt: turned a little outwards at the shoulder where they meet it
        r, q = R.copy(), p.copy()
        for k_, sg in (('L', 1), ('R', -1)):
            js = [i for i, n in enumerate(N) if n.startswith(f'B_{k_}_') and any(x in n for x in ('Arm', 'arm', 'Hand', 'Finger', 'Thumb'))]; o0 = q[:, ix[f'B_{k_}_UpperArm']].copy(); B = rx(Y, -sg * sw[k_]); q[:, js] = np.einsum('nij,nkj->nki', B, q[:, js] - o0[:, None]) + o0[:, None]; r[:, js] = np.einsum('nij,nkjl->nkil', B, r[:, js])
        finish(c, r, q, t, **kw)
        if it == 2: break
        tgt = part('Skirt', 'Apron', 'Belt', 'Tunic', 'Bind') | (part('Skin') & (W[:, [ix[f'B_{a}_Thigh'] for a in 'LR']].sum(1) > .5)); ft = np.isin(F, np.flatnonzero(tgt)).all(1)
        for k_, sg in (('L', 1), ('R', -1)):
            m = W[:, [i for i, n in enumerate(N) if n.startswith(f'B_{k_}_') and any(x in n for x in ('Forearm', 'Hand', 'Finger', 'Thumb'))]].sum(1) > .9; need = np.zeros(len(t))
            for f in range(len(t)):
                M = MESH[c][f]; tr = M[F[ft]]; ce = tr.mean(1); nn = unit(np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])); x = M[m]; piv = q[f, ix[f'B_{k_}_UpperArm']]; kd = cKDTree(ce)
                for a in range(0, 15, 2):
                    y = (x - piv) @ rx(Y, -sg * a)[0].T + piv; dd, i = kd.query(y); sd = ((y - ce[i]) * nn[i]).sum(1)
                    if not ((sd < .008) & (dd < .045)).any(): break
                need[f] = a
            sw[k_] = sw[k_] + gaussian_filter1d(maximum_filter1d(need, 3, mode='wrap'), 1.3, mode='wrap')
    print(c, 'arms outwards deg', {k_: v.max().round() for k_, v in sw.items()})
    for q_ in 'Rp': OUTC[f'{c}|{q_}'] = np.concatenate([OUTC[f'{c}|{q_}'], OUTC[f'{c}|{q_}'][:1]])      # solved without the doubled frame, so the filters see a true loop; the last frame is the first
    OUTC[c + '|t'] = t1; MESH[c] = np.concatenate([MESH[c], MESH[c][:1]])
if ONLY == ['Standing'] or (ONLY and 'Death' not in ONLY): np.savez(P / 'work/mesh_try.npz', **MESH); sys.exit()
# --- the rest relative to the new stand (roles only: hand, twist and cloth joints come from finish)
class S_(Target): pass
SR2 = SR.copy(); 
T = Target(N, par, EYE, pos, ROLE, SR2, Sp); T.lr = np.array([SR2[par[i]].T @ SR2[i] if par[i] >= 0 else SR2[i] for i in range(NJ)])
full = Rs[0]; 
def rel(don, c, **k): return retarget(T, D[don], don, c, **k)
def unroll(R):                                             # the stand pose was split into hinge and roll: give the forearm its roll back before finish splits it again
    for s in 'LR': R[:, ix[f'B_{s}_Forearm']] = R[:, ix[f'B_{s}_Hand']]
R, p, t = rel('GOBLIN', DC['attack'], planted=True, warp=[(0, 0), (.30, .30), (.42, .50), (1.0, 1.0333)]); unroll(R); pk = .383; wi = ss(.02, .26, t) * (1 - ss(.30, .42, t)); hk = ss(.28, .40, t) * (1 - ss(.55, .95, t)); finish('Attack', R, p, t, curl=CURL - 14 * wi + 18 * hk, jaw=1 + 22 * ss(.12, .34, t) * (1 - ss(.50, .85, t)), fin=(14 * ss(.1, .36, t) * (1 - ss(.5, .85, t)), 8 * hk), search=2)
R, p, t = rel('LIZARDWARRIOR', DC['hit'], planted=True, gain=dict(neck=.55, head=.55), dur=.70); unroll(R); q = ss(0, .10, t) * (1 - ss(.30, .66, t)); arm_clear(R, p, 'L', 'Hit'); arm_clear(R, p, 'R', 'Hit'); finish('Hit', R, p, t, curl=CURL - 14 * q, jaw=1 + 18 * q, fin=(-8 * q, -4 * q), search=True)
fR, fp, ft_ = own('Fidget', dur=1.6); ground(fR, fp); neck_up(fR, fp, *UP); hunch(fR, fp); w = ss(0, .22, ft_) * (1 - ss(1.35, 1.6, ft_))
for i in range(NJ): fR[:, i] = slerp(np.repeat(full[i][None], len(fR), 0), fR[:, i], w)
fp[:, 1] = ps[0, 1] * (1 - w[:, None]) + fp[:, 1] * w[:, None]
for i in T0.order:
    if par[i] > 0: fp[:, i] = fp[:, par[i]] + np.einsum('nij,j->ni', fR[:, par[i]], pos[i] - pos[par[i]])
arm_clear(fR, fp, 'R', 'Fidget'); finish('Fidget', fR, fp, ft_, curl=CURL + 8 * w, jaw=1 + 6 * w, search=True)
R, p, t = rel('LIZARDWARRIOR', DC['death'], out=False, warp=[(0, 0), (.50, .50), (.80, .62), (1.2, .66)]); unroll(R); unhunch(R, p, ss(.06, .5, t)); HEADJ = [ix[x] for x in ('B_Neck', 'B_Head', 'B_Jaw', 'B_L_Fin1', 'B_L_Fin2', 'B_R_Fin1', 'B_R_Fin2')]; trunk = part('Skin', 'Tunic', 'Belt') & (W[:, [i for i, n in enumerate(N) if any(x in n for x in ('arm', 'Arm', 'Hand', 'Finger', 'Thumb'))]].sum(1) < .3)
ALL = [i for i in range(1, NJ)]; wd = ss(.42, .75, t); ref_ = lambda f: (p[f, ix['B_Neck']] + p[f, ix['B_Spine1']]) / 2 - p[f, ix['B_Pelvis']]
def turn(f, js, piv, a, deg): B = Ro.from_rotvec(unit(a) * np.radians(deg)).as_matrix(); p[f, js] = (p[f, js] - piv) @ B.T + piv; R[f, js] = B @ R[f, js]
end = ref_(-1); up_ = np.degrees(np.arctan2(-end[2], np.linalg.norm(end[:2]))); print('death: hips above the shoulders by deg', up_.round())
for f in range(len(R)): d = ref_(f); a = np.cross(d, Z); turn(f, ALL, p[f, ix['B_Pelvis']].copy(), a if np.linalg.norm(a) > .02 else X, (up_ + 2) * wd[f])
def low_of(f, m): r, q = R[f:f + 1].copy(), p[f:f + 1].copy(); r[:, 0] = np.eye(3); q[:, 0] = 0; twists(r); local(r, q, {}); return mesh(r, q, m)[0, :, 2].min()
trunk &= W[:, HEADJ + [ix[f'B_{s}_{x}'] for s in 'LR' for x in ('Calf', 'Foot', 'Toe0')]].sum(1) < .2
feet_ = FOOT | trunk
for it in range(2): z = np.array([low_of(f, feet_) * (1 - wd[f]) + low_of(f, trunk) * wd[f] for f in range(len(R))]); s = -gaussian_filter1d(z, 1.0, mode='nearest'); shift(R, p, np.maximum(s, -z))
z = np.array([low_of(f, SM) for f in range(len(R))]); up = gaussian_filter1d(maximum_filter1d(np.maximum(-z, 0), 3), 1.5, mode='nearest') * 1.5 * (1 - ss(.55, .85, t)); shift(R, p, up + .013 * wd); print('death: raised for the skirt in the fall mm', (up.max() * 1000).round())
def chain_(s, keys): return [i for i, n in enumerate(N) if n.startswith(f'B_{s}_') and any(x in n for x in keys)]
hm = part('Head', 'Scarf') & (W[:, HEADJ].sum(1) > .6); nd = np.zeros(len(R)); na = []      # the head comes to rest on the floor, it does not carry the trunk
for f in range(len(R)):
    d = unit(p[f, ix['B_Head']] - p[f, ix['B_Neck']]); a = np.cross(d, Z); na.append(a if np.linalg.norm(a) > .15 else (na[-1] if na else X)); R_, p_ = R[f].copy(), p[f].copy()
    for q in np.arange(0, 91, 3.):
        turn(f, HEADJ, p_[ix['B_Neck']].copy(), na[-1], q); z = low_of(f, hm); R[f], p[f] = R_, p_
        if z > .002: break
    nd[f] = q
nd = gaussian_filter1d(maximum_filter1d(nd, 3), 1.3, mode='nearest'); print('death head raised deg', nd.max().round(), 'end', nd[-1].round())
for f in range(len(R)): turn(f, HEADJ, p[f, ix['B_Neck']].copy(), na[f], nd[f])
roll = 48 * ss(.62, 1.0, t)                              # the long head falls to one side
for f in range(len(R)): turn(f, HEADJ, p[f, ix['B_Neck']].copy(), ref_(f), roll[f])
def raise_(f, js, i0, i1, a_): d = p[f, i1] - p[f, i0]; a = np.cross(unit(d), Z); turn(f, js, p[f, i0].copy(), a if np.linalg.norm(a) > .1 else X, a_)
for s in 'LR':                                             # every joint of a limb comes to rest at its own thickness above the floor: raised out of it at any time, lowered onto it at the end
    for keys, root, nxt, rad in ((('Thigh', 'Calf', 'Foot', 'Toe'), 'Thigh', 'Calf', .075), (('Calf', 'Foot', 'Toe'), 'Calf', 'Foot', .062), (('UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb'), 'UpperArm', 'Forearm', .050), (('Forearm', 'Hand', 'Finger', 'Thumb'), 'Forearm', 'Hand', .040)):
        js = chain_(s, keys); i0, i1 = ix[f'B_{s}_{root}'], ix[f'B_{s}_{nxt}']; d = p[:, i1] - p[:, i0]; L = np.linalg.norm(d, axis=1); cur = np.degrees(np.arcsin(np.clip(d[:, 2] / L, -1, 1))); tg = np.degrees(np.arcsin(np.clip((rad - p[:, i0, 2]) / L, -1, 1))); a_ = np.where(tg > cur, np.where(t > .12, tg - cur, 0), (tg - cur) * wd); a_ = np.where((tg > cur) & (t > .12), np.maximum(a_, gaussian_filter1d(a_, .8, mode='nearest')), gaussian_filter1d(a_, .8, mode='nearest')); print('death', s, root, 'deg', a_.min().round(), a_.max().round())
        for f in range(len(R)): raise_(f, js, i0, i1, a_[f])
        if root == 'Calf':                                 # the heel, not the ankle, touches the floor
            m = (W[:, chain_(s, ('Foot', 'Toe'))].sum(1) > .5) | (PT == f'Fringe.{s}'); z = np.array([low_of(f, m) for f in range(len(R))]); b = np.degrees(np.arcsin(np.clip((.002 - z) / L, 0, .6))) * (t > .12); b = np.maximum(b, gaussian_filter1d(maximum_filter1d(b, 3), 1.0, mode='nearest')) * ss(.12, .3, t); print('death', s, 'heel raised', b.max().round(), 'end', b[-1].round())
            for f in range(len(R)): raise_(f, js, i0, i1, b[f])
    js = chain_(s, ('Hand', 'Finger', 'Thumb')); i0 = ix[f'B_{s}_Hand']; i1 = ix[f'B_{s}_Finger21']; m = W[:, js].sum(1) > .9; b = np.zeros(len(R))
    for f in range(len(R)):
        R_, p_ = R[f].copy(), p[f].copy()
        for q in np.arange(0, 80, 4.):
            raise_(f, js, i0, i1, q); z = low_of(f, m); R[f], p[f] = R_, p_; b[f] = q
            if z > .002 or t[f] < .12: break
    b = gaussian_filter1d(maximum_filter1d(b, 3), 1.0, mode='nearest'); print('death', s, 'hand raised', b.max().round())
    for f in range(len(R)): raise_(f, js, i0, i1, b[f])
finish('Death', R, p, t, curl=CURL + 6 * ss(.5, 1, t / t[-1]), jaw=1 + 16 * ss(.05, .2, t) - 6 * ss(.7, 1, t / t[-1]), search=2, ends='start')
for k, a in (('R', 0), ('p', 0)): OUTC[f'Dead|{k}'] = np.repeat(OUTC[f'Death|{k}'][-1:], 2, 0)
OUTC['Dead|t'] = np.array([0, .125]); np.savez_compressed(P / 'work/clips.npz', **OUTC); np.savez(P / 'work/mesh_clips.npz', **MESH); h = OUTC['Attack|p'][:, ix['B_R_Hand']]; v = np.linalg.norm(np.diff(h, axis=0), axis=1) * 30; print('attack hand peak', v.max().round(1), 'at', (v.argmax() + .5) / 30)
