"""lods.py [level ...]: work/lod0.glb -> export/mm8_m460.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; the frozen seams leave LOD2 and LOD3 no room, so these collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_textures.py, apply_bake.py). Settings: LV, LIGHT. Then LOD0 itself goes from 11,986 to LIGHT0 triangles (reduce/lod0.py). LOD_NEW=0 gives the heavier levels of before 25 Dec 2026 and LOD0 whole. Given level names are collapsed again (else those whose triangle lists are missing), the file is always written."""
import copy, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; W_ = P / ('work/tmp/trial' if (P / 'work/tmp/TRIAL').exists() else 'work'); FZ = W_ / 'frozen'; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image; from scipy.spatial import cKDTree
NEW = os.environ.get('LOD_NEW', '1') != '0'; LIGHT = 'LOD1=3400,LOD2=1450,LOD3=880,S0=1200,S1=1000,S2=600,S3=350'; LIGHT0 = 10800; LIGHT_KEEP = 'LOD2:Eye,Collar,CollarRim;LOD3:Eye,Hair'      # approved 25 Dec 2026
NODE = 'Cleric'; W = Path(os.environ.get('LOD_DIR', W_ / 'lod')); OUT = Path(os.environ.get('LOD_OUT', (P / 'export' if W_.name == 'work' else W_) / 'mm8_m460.glb')); SRC = Path(os.environ.get('LOD_SRC', W_ / 'lod0.glb')); W.mkdir(parents=True, exist_ok=True)
g = np.load(FZ / 'rig.npz'); PN = np.array([str(x) for x in g['parts']]); lab, cen, lit = [], [], []
for w in ('Body', 'Head'):                                 # the order of LOD0's primitives and their triangles (export.py)
    q = np.load(W_ / f'geo_{w}.npz'); ao = np.asarray(Image.open(W_ / f'{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); is_ = lambda *n: np.any([np.char.startswith(lab.astype(str), x) for x in n], 0); x, y, z = cen.T
hidden = (lit < .05) & ((is_('Skin') & (z < 1.50)) | (is_('Foot') & (z > .15)))      # skin under the top and the shins; the linings, the hems and the collar's inside stay
SEEN = np.load(P / 'work/reduce/seen.npz') if NEW else None; share = SEEN['frames'] / SEEN['pictures'] if SEEN is not None else np.ones(len(lab)); assert SEEN is None or (len(share) == len(lab))
if SEEN is not None: hidden |= (share < .01) & (SEEN['most'] < 40) & (is_('Skin') & (z < 1.28) & ((np.abs(x) > .145) | (y > .02)) | is_('Foot') & (z > .06)) | is_('Skin') & (z < 1.23) & (np.abs(x) < .19) & ((np.abs(x) > .145) | (y > .02))      # far levels: what LOD0 itself shows in under 1 % of the pictures (seen.py)
PUFF = {'LOD2': (.003, .004), 'LOD3': (.008, .007)}      # far levels: skirt and top this far out: flat faces between LOD0's points lie inside its round shape
TUCK = {'LOD2': (.010, .88), 'LOD3': (.016, .80)}      # far levels: skin points that are seldom seen go this deep below the cloth, feet shrink by this factor, else the coarse robe cuts through them
def weights(far):
    """is_('Top') also takes TopIn, is_('Skirt') SkirtIn, is_('Collar') CollarRim: the finer one is set after the wider one"""
    w = np.ones(len(lab)); w[is_('Skin')] = 3; w[is_('Skin') & (y < -.07) & (z > 1.55) & (np.abs(x) < .06)] = 14; w[is_('Eye')] = 300; w[is_('Brow')] = 6; w[is_('Hair')] = 2; w[is_('Hair') & (y < -.05) & (z < 1.60)] = 4; w[is_('Hand')] = 5; w[is_('Skirt')] = 2; w[is_('SkirtIn', 'TopIn')] = .25; w[is_('Collar')] = 3; w[is_('CollarRim')] = 6; w[is_('Cuff', 'Belt')] = 2.5; w[is_('Band', 'LongCream', 'ShortCream', 'ShortRed')] = 4; w[is_('Stones')] = 2
    if far: w[is_('Skin')] *= 2; w[is_('Eye')] = 40000; w[is_('Brow')] = 400; w[is_('Hair')] = 4; w[is_('Hair') & (y < -.05) & (z < 1.60)] = 10; w[is_('Hand')] = 9; w[is_('CollarRim')] = 9; w[is_('Cuff')] = 16; w[is_('Top') & ~is_('TopIn') & (y < -.02) & (np.abs(x) < .15)] = 14; w[is_('Skirt') & ~is_('SkirtIn')] = 3; w[is_('Belt')] = 10; w[is_('Top') & ~is_('TopIn') & (y < -.02) & (np.abs(x) < .15)] = 30
    if far and SEEN is not None: w[is_('Collar') & ~is_('CollarRim')] = 14; w[is_('Hair') & (z > 1.60)] = 7; w[is_('Top') & (np.abs(x) > .11) & (z > 1.10) & (z < 1.46)] = 16      # the armhole's edge, or the trunk shows beside it
    w[(lit < .10) & ~is_('SkirtIn', 'TopIn')] *= .15; return w
SH = ('Eye', 'Brow', 'Stones', 'Tab', 'ShortCream', 'ShortRed', 'TopIn', 'SkirtIn')
FRONT = ('Band', 'Tab', 'LongCream', 'ShortCream', 'ShortRed')      # LOD2 and LOD3: clean flat strips from chosen rows of LOD0's own grid (strips), never collapsed
if SEEN is not None: hidden &= ~(is_('Skin') & (np.abs(x) < .15) & (y < .02) & (z < 1.45))      # the chest stays whole behind the neckline: a coarse neckline moves and showed the gap
LV = {'LOD1': (4900, False, ()), 'LOD2': (2200, True, FRONT + ('Stones',)), 'LOD3': (1300, True, FRONT + ('Stones',)), 'S0': (1600, True, SH), 'S1': (1250, True, SH), 'S2': (850, True, SH + ('Belt',)), 'S3': (500, True, SH + ('Belt', 'Band', 'LongCream'))}
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
BASE = {k: v[0] for k, v in LV.items()}; KEEP = {q.split(':')[0]: q.split(':')[1].split(',') for q in filter(None, os.environ.get('LOD_KEEP', LIGHT_KEEP if NEW else '').split(';'))}      # LOD_KEEP=LOD2:Hand,Cuff;LOD3:Hand: these parts take the triangles of work/lod_heavy (the levels LOD_NEW=0 gives), only the rest is collapsed; the parts share no corners, so no border opens
fam_ = np.array([str(n).split('.')[0] for n in lab]); nB = len(np.load(W_ / 'geo_Body.npz')['f'])
def kept(k): q_ = np.load(W_ / f'lod_heavy/{k}.npz'); T = q_[max(q_.files, key=lambda n_: int(n_.split('_')[1]))]; return T[np.isin(fam_[T[:, 4] + nB * (T[:, 0] == 1)], KEEP[k])]
for q in filter(None, ((LIGHT if NEW else '') + ',' + os.environ.get('LOD_SET', '')).split(',')): k, n = q.split('='); LV[k] = (int(n), *LV[k][1:])      # LOD_SET=LOD3=1000,S3=400: other budgets, for the reduction
soft = lambda k: np.where(is_('Skirt') & (z < .13), 3 if k == 'LOD1' else np.where(is_('SkirtIn'), 60, 12), 1)      # the hem keeps its line over the feet, outside and lining alike (is_('Skirt') takes both)
gb, gh = (np.load(W_ / f'geo_{w}.npz') for w in ('Body', 'Head')); sk_ = [q['v'][np.unique(q['f'][q['part'] == list(PN).index('Skin')])] for q in (gb, gh)]; sh_ = np.array([p for p in np.unique(sk_[1].round(6), axis=0) if np.abs(sk_[0] - p).max(1).min() < 1e-5]); c_ = sh_.mean(0); sh_ = sh_[np.argsort(np.arctan2(sh_[:, 1] - c_[1], sh_[:, 0] - c_[0]))]; print('neck line', len(sh_), 'shared points')
HX, HS = [0, 2, 1], np.array([1, 1, -1]); STEP = {'LOD1': 1, 'LOD2': 2, 'LOD3': 3}; hold = lambda k: sh_[::STEP.get(k, 4)][:, HX] * HS      # head and body collapse apart from each other: both keep the same points of the neck line
a = Glb(SRC); M = a.d['meshes']; base = next(m for m in M if m['name'] == NODE)
ROWS = {'LOD2': {'Band': (0, 2, 4, 6, 7), 'Tab': (0, 1, 2), 'LongCream': (0, 2, 4, 6), 'ShortCream': (0, 1, 3), 'ShortRed': (0, 2, 4)}, 'LOD3': {'Band': (0, 2, 4, 7), 'Tab': (0, 2), 'LongCream': (0, 3, 6), 'ShortCream': (0, 3), 'ShortRed': (0, 4)}}; LIFT = {'LOD2': dict(ShortRed=.001, Band=.002, LongCream=.004, ShortCream=.004, Tab=.005), 'LOD3': dict(ShortRed=.003, Band=.005, LongCream=.008, ShortCream=.008, Tab=.010)}
GRID = {'LOD2': (23, (0, 2, 5, 7, 9, 12)), 'LOD3': (13, (0, 3, 5, 8, 12))}      # far levels: columns of the robe (its outer folds only) and rows from the belt (0) to the hem (12) of LOD0's own 13 x 46 grid
if SEEN is not None: LV.update({k: (LV[k][0], True, FRONT + ('Stones', 'Skirt')) for k in GRID})
def robe(k):
    """The robe of a far level and its lining: chosen rows and columns, hem closed. A collapse left the hem jagged, with open notches that showed the feet. The columns are the outer end of each fold, so the plain faces between them cover what the folds covered."""
    v = g['v']; pp = np.char.split(PN[g['part']].astype(str), '.'); pp = np.array([q[0] for q in pp]); S = v[pp == 'Skirt'].reshape(13, 46, 3); SI = v[pp == 'SkirtIn']; top = SI[:46]; tip = SI[-1]; n, rows = GRID[k]; r = np.linalg.norm(S[8:, :, :2] - S[8:, :, :2].mean(1, keepdims=True), axis=2).mean(0); out_ = [i for i in range(46) if r[i] >= max(r[i - 1], r[(i + 1) % 46])]; want = list(out_)
    d = lambda i, j: np.linalg.norm(S[12, i] - S[12, j])
    while len(want) > n: q = min(range(len(want)), key=lambda q: max(np.linalg.norm(np.cross(S[r_, want[q]] - S[r_, want[q - 1]], S[r_, want[(q + 1) % len(want)]] - S[r_, want[q - 1]])) / max(np.linalg.norm(S[r_, want[(q + 1) % len(want)]] - S[r_, want[q - 1]]), 1e-9) for r_ in (0, 6, 12)) + .15 * d(want[q - 1], want[(q + 1) % len(want)])); want.pop(q)
    while len(want) < n: gaps = [(d(want[q], want[(q + 1) % len(want)]), q) for q in range(len(want))]; gaps = [(x_, q) for x_, q in gaps if (want[(q + 1) % len(want)] - want[q]) % 46 > 1]; q = max(gaps)[1]; want.insert(q + 1, (want[q] + ((want[(q + 1) % len(want)] - want[q]) % 46) // 2) % 46)
    I = a.acc(base['primitives'][0]['indices']).reshape(-1, 3).astype(int); B2 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); X = a.acc(base['primitives'][0]['attributes']['POSITION']) @ B2; N = a.acc(base['primitives'][0]['attributes']['NORMAL']) @ B2; pick = {}
    for f_ in ('Skirt', 'SkirtIn'): c = np.unique(I[fam_[:nB] == f_]); pick[f_] = (c, X[c], N[c], int(np.flatnonzero(fam_[:nB] == f_)[0]))
    def face(f_, t, way):
        c, XX, NN, src = pick[f_]; fn = np.cross(t[1] - t[0], t[2] - t[0]); fn = fn / max(np.linalg.norm(fn), 1e-12)
        if fn @ way < 0: t = [t[0], t[2], t[1]]; fn = -fn
        o_ = []
        for x_ in t: i_ = np.flatnonzero(np.abs(XX - x_).max(1) < 3e-5); assert len(i_), (f_, x_); o_.append(c[i_[(NN[i_] @ fn).argmax()]])
        return (0, *o_, src)
    mid = S.mean((0, 1)); T = []
    for q in range(n):
        i, j = want[q], want[(q + 1) % n]; o_ = (S[6, i] + S[6, j]) / 2 - S[6].mean(0); o_[2] = 0
        for r0, r1 in zip(rows, rows[1:]):
            A_, B_, C_, D_ = S[r0, i], S[r1, i], S[r1, j], S[r0, j]; T += [face('Skirt', t, o_) for t in (((A_, B_, C_), (A_, C_, D_)) if np.linalg.norm(A_ - C_) <= np.linalg.norm(B_ - D_) else ((A_, B_, D_), (B_, C_, D_)))]
        A_, B_, C_, D_ = top[i], SI[92 + i], SI[92 + j], top[j]; T += [face('SkirtIn', t, -o_) for t in ((A_, B_, C_), (A_, C_, D_))] + [face('SkirtIn', (A_, D_, tip), np.array([0, 0, -1.]))]
    return np.array(T, int)
def strips(k):
    """The front cloth of a far level: left and right edge of chosen rows of each strip's outer face, the tip in the middle; triangles over LOD0's own points and, per point, how far it is lifted off the skirt."""
    if k not in ROWS: return np.zeros((0, 5), int), {}
    q = np.load(W_ / 'geo_Body.npz'); v, f = q['v'], q['f']; n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; I = a.acc(base['primitives'][0]['indices']).reshape(-1, 3).astype(int); X = a.acc(base['primitives'][0]['attributes']['POSITION']) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); out, lift = [], {}
    for name in sorted({x for x in lab[:nB].astype(str) if x.split('.')[0] in FRONT}):
        fam = name.split('.')[0]; fs = np.flatnonzero((lab[:nB] == name) & (n[:, 1] < -.6)); u = np.unique(I[fs]); p = X[u]; _, one = np.unique(p.round(5), axis=0, return_index=True); u, p = u[one], p[one]; mid = fam in ('Band', 'Tab'); xs = np.zeros(len(u)) if mid else None
        if mid: L_, R_ = (sorted(np.flatnonzero(s * p[:, 0] > .008), key=lambda i: -p[i, 2]) for s in (-1, 1)); c = np.flatnonzero(np.abs(p[:, 0]) < .008); tip = min(c, key=lambda i: (round(p[i, 2], 2), p[i, 1]))
        else:      # three points a row, rows by the distance along the strip: the lowest third of |x| of each row is the inner edge
            o = np.argsort(-p[:, 2]); top = o[:3]; g_ = len(u) // 3; ax = p[o[-3:]].mean(0) - p[top].mean(0); ax /= np.linalg.norm(ax); al = (p - p[top].mean(0)) @ ax; o = np.argsort(al).reshape(g_, 3); o = np.array([r[np.argsort(p[r, 0])] for r in o]); L_, R_, tip = o[:, 0], o[:, 2], None
        rows = [i for i in ROWS[k][fam] if i < len(L_)]; T = []
        for i, j in zip(rows, rows[1:]): T += [(L_[i], L_[j], R_[j]), (L_[i], R_[j], R_[i])]
        if tip is not None: T.append((L_[rows[-1]], tip, R_[rows[-1]]))
        for t in T: m = np.cross(p[t[1]] - p[t[0]], p[t[2]] - p[t[0]]); t = t if m[1] < 0 else (t[0], t[2], t[1]); out.append((0, u[t[0]], u[t[1]], u[t[2]], fs[0])); lift.update({int(u[i]): LIFT[k][fam] for i in t})
    return np.vstack([np.array(out, int), robe(k)]) if SEEN is not None and k in GRID else np.array(out, int), lift
X0 = a.acc(base['primitives'][0]['attributes']['POSITION']); LIFTED = {k: (cKDTree(X0[list(s)]), np.array(list(s.values()))) for k in ROWS for s in (strips(k)[1],)}
redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]; job = {}
for k in redo:
    n, far, gone = LV[k]; n -= len(kept(k)) if k in KEEP else 0; n -= len(strips(k)[0]); dr = np.isin(fam_, KEEP.get(k, [])) | (hidden if far or k in KEEP else np.zeros(len(lab), bool)) | (is_(*gone) if gone else False); np.savez(W / f'{k}_w.npz', w=weights(far) * (soft(k) if k[0] == 'L' else 1), lock=np.zeros(len(lab), bool), drop=dr, free=np.zeros(len(lab), bool), hold=hold(k)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
assert not any(j.wait() for j in job.values())
for k in KEEP:
    if k in redo: t = np.load(W / f'{k}.npz')[f'tris_{LV[k][0] - len(kept(k)) - len(strips(k)[0])}']; np.savez_compressed(W / f'{k}.npz', **{f'tris_{LV[k][0] - len(strips(k)[0])}': np.vstack([t, kept(k)])}); print(k, 'kept', len(kept(k)), 'collapsed', len(t))
made = {}
for k in LV:
    st_, lift = strips(k); T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0] - len(st_)}'].copy(); T = np.vstack([T, st_]) if len(st_) else T; pr = []
    for i, p in enumerate(base['primitives']):             # the other points of the line move onto the nearest kept one, on both sides alike
        X = a.acc(p['attributes']['POSITION']); K = hold(k); A_ = sh_[:, HX] * HS; near = np.abs(X[:, None] - A_[None]).max(2); on = near.min(1) < 2e-5; to = {}
        for j in np.flatnonzero(on):
            q = K[np.linalg.norm(K - X[j], axis=1).argmin()]; o = np.flatnonzero(np.abs(X - q).max(1) < 2e-5)
            if len(o): to[j] = o[np.linalg.norm(a.acc(p['attributes']['TEXCOORD_0'])[o] - a.acc(p['attributes']['TEXCOORD_0'])[j], axis=1).argmin()] if j not in o else j
        r = T[:, 0] == i; T[r, 1:4] = [[to.get(x, x) for x in t] for t in T[r, 1:4]]
    x_ = [a.acc(p['attributes']['POSITION']).round(5) for p in base['primitives']]; T = np.array([t for t in T if len({tuple(x_[t[0]][j]) for j in t[1:4]}) == 3])
    for i, p in enumerate(base['primitives']):
        F = T[T[:, 0] == i][:, 1:4]
        if not len(F): continue
        u, ix = np.unique(F, return_inverse=True); q = {**copy.deepcopy({s: v for s, v in p.items() if s not in ('attributes', 'indices')}), 'attributes': {s: a.add(a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in p['attributes'].items()}}; q['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123); pr.append(q)
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = np.concatenate([lab[T[:, 4] + 0 * T[:, 0]][T[:, 0] == i] if i == 0 else lab[(np.load(W_ / 'geo_Body.npz')['f'].shape[0]) + T[T[:, 0] == i][:, 4]] for i in range(2)]); fam = np.array([str(n).split('.')[0].split('_')[0] for n in f]); print(k, len(T), dict(zip(*[v.tolist() for v in np.unique(fam, return_counts=True)])))
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sh = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S1', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')):
    m = merge_shadow(a.d, B, dict(made[k], name=name)); sh.append(len(M)); M.append(m)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
for c in (['unwrap_lods.py', built, NODE, bake, '2:512,3:512'], ['transfer_textures.py', built, NODE, bake], ['apply_bake.py', built, NODE, bake, tmp, '2,3']): subprocess.run([py, F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
def raise_strips():      # after the textures are filled: the strips stand off the coarse skirt, not at the belt, which lies over their upper ends
    b = Glb(tmp); B_ = bytearray(b.B)
    for k in ROWS:
        K, h = LIFTED[k]; m = next(m for m in b.d['meshes'] if m['name'] == f'{NODE}_{k}')
        for p in m['primitives'][:1]:
            c = b.d['accessors'][p['attributes']['POSITION']]; v = b.d['bufferViews'][c['bufferView']]; X = b.acc(p['attributes']['POSITION']).astype('f4').copy(); d, i = K.query(X); on = d < 2e-5; X[on, 2] += (h[i] * np.clip((1.080 - X[:, 1]) / .05, 0, 1))[on]; assert v.get('byteStride', 12) == 12; o = v.get('byteOffset', 0) + c.get('byteOffset', 0); B_[o:o + X.nbytes] = X.tobytes(); c['min'], c['max'] = X.min(0).tolist(), X.max(0).tolist(); print(k, 'front cloth lifted at', int(on.sum()), 'points')
    write_glb(tmp, b.d, bytes(B_))
def tuck():
    b = Glb(tmp); B_ = bytearray(b.B); p0 = base['primitives']; pts = []
    for i, p in enumerate(p0):
        X = a.acc(p['attributes']['POSITION']); N = a.acc(p['attributes']['NORMAL']); I = a.acc(p['indices']).reshape(-1, 3).astype(int); o = 0 if i == 0 else nB; u, pl = np.unique(X.round(5), axis=0, return_inverse=True); pl = pl.ravel(); s = np.zeros(len(u)); np.maximum.at(s, pl[I].ravel(), np.repeat(share[o:o + len(I)], 3)); f = np.full(len(X), '', object); f[I.ravel()] = np.repeat(fam_[o:o + len(I)], 3); m = np.zeros_like(u); np.add.at(m, pl, N); m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]; 
        mv = {}
        for n_, fd in (('Skirt', lambda y: np.clip((1.06 - y) / .10, 0, 1)), ('Top', lambda y: np.clip((y - 1.06) / .05, 0, 1))):      # every corner at a place of the outer cloth moves alike, the lining's too; none at the belt
            F_ = I[fam_[o:o + len(I)] == n_]; m2 = np.zeros_like(u)
            if len(F_): fn = np.cross(X[F_[:, 1]] - X[F_[:, 0]], X[F_[:, 2]] - X[F_[:, 0]]); [np.add.at(m2, pl[F_[:, i_]], fn) for i_ in range(3)]; l_ = np.linalg.norm(m2, axis=1); mv[n_] = (m2 / np.maximum(l_, 1e-12)[:, None] * fd(u[:, 1])[:, None])[pl]
        if 'Skirt' in mv: sk = np.unique(I[fam_[o:o + len(I)] == 'Skirt']); li = np.unique(I[fam_[o:o + len(I)] == 'SkirtIn']); li = li[X[li, 1] < .10]; mv['Skirt'][li] = mv['Skirt'][sk[cKDTree(X[sk]).query(X[li])[1]]]      # the lining lies 1.3 mm inside: its hem goes along
        pts.append((X, N, f, s[pl], m[pl], mv))
    for k, (dp, sc) in TUCK.items():
        m = next(m for m in b.d['meshes'] if m['name'] == f'{NODE}_{k}')
        for i, p in enumerate(m['primitives'][:2]):
            c = b.d['accessors'][p['attributes']['POSITION']]; v = b.d['bufferViews'][c['bufferView']]; X = b.acc(p['attributes']['POSITION']).astype('f4').copy(); N = b.acc(p['attributes']['NORMAL']); Q = pts[i]; j = cKDTree(np.c_[Q[0] * 100, Q[1]]).query(np.c_[X * 100, N])[1]; fm, sh = Q[2][j], Q[3][j]
            q = (fm == 'Skin') & (((sh < .03) & (X[:, 1] < 1.28) & ((np.abs(X[:, 0]) > .145) | (X[:, 2] < -.02))) | ((X[:, 1] < 1.28) & (np.abs(X[:, 0]) < .185) & ((np.abs(X[:, 0]) > .145) | (X[:, 2] < -.02)))); q |= (i == 1) & (fm == 'Skin') & (sh < .10) & (X[:, 1] > 1.56) & ((np.abs(X[:, 0]) > .062) | (X[:, 2] < .02)); X[q] -= (dp * Q[4][j])[q]; X += sum((h_ * Q[5][n_][j] for n_, h_ in zip(('Skirt', 'Top'), PUFF[k]) if n_ in Q[5]), np.zeros_like(X)).astype('f4'); st_ = np.isin(fm, FRONT); X[st_, 2] += PUFF[k][0] * np.clip((1.06 - X[st_, 1]) / .10, 0, 1); ft = fm == 'Foot'
            for s in (-1, 1):
                e = ft & (X[:, 0] * s > 0)
                if e.any(): mid = (X[e].min(0) + X[e].max(0)) / 2; X[e, 0] = mid[0] + (X[e, 0] - mid[0]) * sc; X[e, 2] = mid[2] + (X[e, 2] - mid[2]) * (sc + 1) / 2
            assert v.get('byteStride', 12) == 12; o = v.get('byteOffset', 0) + c.get('byteOffset', 0); B_[o:o + X.nbytes] = X.tobytes(); c['min'], c['max'] = X.min(0).tolist(), X.max(0).tolist(); print(k, 'skin points tucked', int(q.sum()), 'foot points', int(ft.sum()))
    write_glb(tmp, b.d, bytes(B_))
raise_strips()
if SEEN is not None: tuck()
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(W / 'full.glb' if NEW else OUT)], check=True)
if NEW: subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/reduce/lod0.py'), str(W / 'full.glb'), str(OUT), str(LIGHT0)], check=True)
print('WROTE', OUT)
