"""lods.py [level ...]: work/lod0.glb -> work/lod/lods.glb (final.sh makes the game file of it) with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 without its turned copies (work/lod_src.glb) by qem.py: each corner stays a
vertex of LOD0 with its own normal and weights; then the triangles whose LOD0 origin is seen from behind (cover.py) get their turned copy again. LOD1 keeps LOD0's UVs and textures; LOD2 and LOD3 collapse without regard to
UVs and get a small atlas of their own, filled from what one sees of LOD0 from outside (transfer_own.py): the necklace lies as paint on the chest, the band of LOD3 on the arm. Settings: LV, weights(). Given level names are collapsed again (else those whose lists are missing), the file is always written."""
import copy, json, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image
NODE = 'Natm'; W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); W.mkdir(parents=True, exist_ok=True); OUT = Path(os.environ.get('LOD_OUT', W / 'lods.glb')); SRC = P / 'work/lod0.glb'; QS = P / 'work/lod_src.glb'
g = np.load(P / 'work/frozen/rig_cover.npz'); Q = {w: np.load(P / f'work/frozen/geo_{w}.npz') for w in ('Body', 'Head')}; lab, cen, lit = [], [], []
for w, q in Q.items():
    ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(q['lab'].astype('U20')); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); nB = len(Q['Body']['f']); fam = np.array([x.split('.')[0] for x in lab]); is_ = lambda *n: np.isin(fam, n); x, y, z = cen.T
row = np.full(len(g['f']), -1); row[Q['Body']['fid']] = np.arange(nB); cov = np.zeros(len(lab), bool); cov[row[g['cover']]] = True; inn = np.concatenate([q['inn'] for q in Q.values()]).astype(bool)
hj = [i for i, n in enumerate(g['names']) if '_Hand' in str(n) or 'Finger' in str(n)]; hand = np.concatenate([g['w'][q['f']][:, :, hj].sum(2).mean(1) for q in Q.values()]) > .5; face = is_('Head') & (y < -.045) & (z > 1.44)
hidden = (lit < .05) & is_('Torso', 'Leg', 'Arm', 'Foot')
CP = np.concatenate([q['v'][q['f']].mean(1) for q in Q.values()]); tip = np.zeros(len(lab), bool)      # the lower third of every single feather, tuft and flap
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
_v = np.concatenate([Q['Body']['f'], Q['Head']['f'] + len(Q['Body']['v'])]); _e = np.r_[_v[:, [0, 1]], _v[:, [1, 2]]]; _c = connected_components(coo_matrix((np.ones(len(_e)), _e.T), (_v.max() + 1,) * 2), directed=False)[1][_v[:, 0]]
for c_ in np.unique(_c[is_('Cape', 'HipFur', 'Legging', 'LoinF', 'LoinB')]): k_ = np.flatnonzero(_c == c_); tip[k_[CP[k_, 2] < CP[k_, 2].min() + .33 * np.ptp(CP[k_, 2])]] = True
REG = dict(FACE=face, HAND=hand, TIP=tip & is_('Cape'), CROWN=is_('Head') & (z > 1.60), JAW=is_('Head') & (z < 1.50), ARMPIT=is_('Torso', 'Arm') & (np.abs(x) > .11) & (np.abs(x) < .27) & (z > 1.12) & (z < 1.36), SHOULDER=is_('Torso', 'Arm') & (np.abs(x) > .11) & (z >= 1.36), HEM=tip & is_('LoinF', 'LoinB'), CROTCH=is_('Torso', 'Leg') & (np.abs(x) < .12) & (z < .95))
CFG = json.loads(Path(os.environ.get('LOD_JSON', P / 'scripts/reduce/final.json')).read_text())      # the installed levels are the default: {level: {n: triangles, parts: {part or region: weight}, seen: hidden skin seen in more pixels than this stays}}
def weights(far):
    w = np.ones(len(lab)); w[hand] = 4; w[is_('Head')] = 2.5; w[face] = 6; w[is_('Eye')] = 25; w[is_('Foot')] = 1.6; w[is_('Collar', 'Cape')] = 1.6; w[is_('Legging', 'HipFur')] = 1.4; w[is_('Necklace', 'NecklaceCord')] = .5; w[is_('HipBead', 'HipCord')] = .6
    if far: w[face] = 14; w[is_('Eye')] = 60; w[hand] = 9; w[is_('Head') & ~face] = 5; w[is_('Collar')] = 2.5; w[is_('Cape')] = 2.2; w[is_('Legging', 'HipFur')] = 2.; w[is_('LoinF', 'LoinB') & ~inn] = 1.6; w[is_('ArmBand')] = 2
    w[(lit < .10) & ~is_('Head')] *= .2; w[inn] *= .4; w[is_('CapeUnder')] *= .3; return w
SH = ('Eye', 'NecklaceCord', 'Necklace', 'ArmBand', 'HipBead', 'HipCord', 'TasselA', 'TasselB', 'CapeUnder')
LV = {'LOD1': (4900, False, ()), 'LOD2': (2250, True, ('NecklaceCord', 'Necklace', 'HipBead')), 'LOD3': (1200, True, ('NecklaceCord', 'Necklace', 'ArmBand', 'HipBead', 'HipCord', 'TasselA', 'TasselB')), 'S0': (1600, True, SH), 'S1': (1250, True, SH), 'S2': (850, True, SH), 'S3': (500, True, SH)}
for k, q in CFG.items(): LV[k] = (int(q['n']), *LV[k][1:])
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
BACK = {'LOD1': cov, 'LOD2': cov, 'LOD3': cov & is_('Legging', 'HipFur', 'Collar')}      # which triangles get their turned copy
def back(k, T): m = BACK[k][T[:, 4] + nB * (T[:, 0] == 1)] if k in BACK else np.zeros(len(T), bool); return m
def seen(k): f_ = P / f'work/frozen/seen_{k}.npz'; return (np.load(f_)['n'] > CFG[k]['seen'])[np.r_[:nB, len(np.load(f_)['n']) - len(lab) + nB:len(np.load(f_)['n'])]] if CFG.get(k, {}).get('seen') is not None else np.zeros(len(lab), bool)      # skin that shows in some clip stays (scripts/reduce/seen.py)
CF = W / 'config.json'; was = json.loads(CF.read_text()) if CF.exists() else {}      # a list made with other numbers than CFG is made again
redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists() or was.get(k) != CFG.get(k)]; job = {}; print('COLLAPSE', redo or 'nothing, lists fit', flush=True)
for k in redo:
    n, far, gone = LV[k]; w_ = weights(far)
    for a_, b_ in CFG.get(k, {}).get('parts', {}).items(): w_[REG[a_] if a_ in REG else is_(a_)] *= b_
    np.savez(W / f'{k}_w.npz', w=w_, lock=np.zeros(len(lab), bool), drop=((hidden & ~seen(k)) if far else np.zeros(len(lab), bool)) | (is_(*gone) if gone else False), free=np.zeros(len(lab), bool)); tg = ','.join(str(int(n * q)) for q in np.arange(CFG.get(k, {}).get('low', .80), 1.001, .005)) if k in BACK else str(n)
    job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(QS), NODE, str(W / f'{k}.npz'), tg, '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
assert not any(j.wait() for j in job.values()); CF.write_text(json.dumps(CFG))
def pick(k): q = np.load(W / f'{k}.npz'); c = [q[f] for f in q.files if f.startswith('tris_')]; sh_ = CFG.get(k, {}).get('sheet'); cape = lambda t: np.isin(fam[t[:, 4] + nB * (t[:, 0] == 1)], ('Cape', 'CapeUnder')); size = lambda t: len(t) + int(back(k, t).sum()) if not sh_ else int((~cape(t)).sum() + (back(k, t) & ~cape(t)).sum()) + 4 * (sh_[0] - 1) * (sh_[1] - 1); ok = [t for t in c if size(t) <= LV[k][0] + 4]; return max(ok, key=size) if ok else min(c, key=size)
a = Glb(SRC); M = a.d['meshes']; base = next(m for m in M if m['name'] == NODE); made, LT = {}, {}
for q in (a.d['accessors'][p['attributes']['POSITION']]['count'] for p in base['primitives']): print('LOD0 vertices', q)
def upright(p, F, lim=.35):
    """corner normals of a far level: a corner whose normal looks away from its triangle takes the best normal of the same place, else the mean of the triangles round it"""
    V, N = a.acc(p['attributes']['POSITION']), a.acc(p['attributes']['NORMAL']); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.linalg.norm(fn, axis=1, keepdims=True); fu = fn / np.maximum(A, 1e-12); C = N[F].astype(float); bad = (C * fu[:, None]).sum(2) < lim
    _, w = np.unique(V.round(5), axis=0, return_inverse=True); w = w.ravel(); same = {}; [same.setdefault(x, []).append(i) for i, x in enumerate(w)]; ring = {}
    for t, f in enumerate(F): [ring.setdefault(w[i], []).append(t) for i in f]
    for t, c in np.argwhere(bad):
        i = w[F[t, c]]; m = N[same[i]] @ fu[t]; j = int(np.argmax(m))
        if m[j] > lim: C[t, c] = N[same[i][j]]; continue
        r = [x for x in ring[i] if fu[x] @ fu[t] > .3]; s = (fn[r]).sum(0); C[t, c] = s / max(np.linalg.norm(s), 1e-12)
    return C, int(bad.sum())
fk = np.unique(np.array([f'{n}|{int(i)}' for n, i in zip(fam, inn)] + [f'{n}|b' for n in np.unique(fam)]), return_inverse=True); fam2 = fk[1][:len(lab)]; fb = {n: fk[1][len(lab) + i] for i, n in enumerate(np.unique(fam))}; famb = np.array([fb[n] for n in fam])      # part and side; the turned copies are a side of their own
lf = np.array([str(x).split('|') for x in fk[0]]); OVER = {'Torso': ('Torso', 'Necklace', 'NecklaceCord'), 'Arm': ('Arm', 'ArmBand'), 'CapeUnder': ('Cape', 'Collar'), 'Cape': ('Cape', 'Collar')}
see = np.array([[b[0] in OVER.get(a[0], (a[0],)) and b[1] != 'b' for b in lf] for a in lf])      # which parts of LOD0 may cover a part of a far level, seen from outside
cid = row[g['cover']]; LB = dict(see=see, dim=np.array([.72 if x[0].startswith('Necklace') else 1. for x in lf]), l0_0=np.r_[fam2[:nB], famb[cid]], l0_1=fam2[nB:], lit_0=np.r_[lit[:nB], lit[cid]], lit_1=lit[nB:])
def sheet(p, cols=8, rows=5):
    """the cape of LOD3 (and of the reduced LOD2): one closed sheet through the outermost feather points, tips along the hem, the lining as its inner side through the points nearest the back, joined along the rim, so that no daylight shows between cape and back from the side (a hundred triangles cannot carry single feathers)"""
    V = a.acc(p['attributes']['POSITION']); F0 = a.acc(p['indices']).ravel().reshape(-1, 3).astype(int)[:nB]; o = np.where((fam[:nB] == 'Cape') & ~inn[:nB])[0]; u = np.where((fam[:nB] == 'CapeUnder'))[0]; i = np.unique(F0[o]); X, Z, B_ = V[i, 0], V[i, 1], -V[i, 2]; top, bot = np.percentile(Z, 97), np.percentile(Z, 6); G_ = np.zeros((rows, cols), int); used = set(); I_ = G_.copy(); n_ = np.unique(F0[np.r_[o, u]]); inner = set(range(1, cols - 1))
    for r in range(rows):
        h = top + (bot - top) * r / (rows - 1); m = np.abs(Z - h) < .07; x0, x1 = np.percentile(X[m], [2, 98])
        for c in range(cols):
            tx = x0 + (x1 - x0) * c / (cols - 1); th = h + (.035 if c % 2 else -.03) * (r == rows - 1); s = np.hypot(X - tx, (Z - th) * .8) - .35 * (B_ - np.interp(tx, [x0, 0, x1], [B_[m].min(), np.median(B_[m]), B_[m].min()])).clip(-.05, .05) * (r < rows - 1); s[[j for j, q in enumerate(i) if q in used]] = 9; j = int(np.argmin(s)); G_[r, c] = I_[r, c] = i[j]; used.add(i[j])
            if c in inner and r < rows - 1: d_ = np.hypot(V[n_, 0] - V[i[j], 0], V[n_, 1] - V[i[j], 1]); I_[r, c] = n_[np.argmin(-V[n_, 2] + 9 * (d_ > .035) + d_ * .3)]
    grid = lambda G_: np.array([t for r in range(rows - 1) for c in range(cols - 1) for t in ((G_[r, c], G_[r + 1, c], G_[r + 1, c + 1]), (G_[r, c], G_[r + 1, c + 1], G_[r, c + 1]))]); q, qi = grid(G_), grid(I_); fn = np.cross(V[q[:, 1]] - V[q[:, 0]], V[q[:, 2]] - V[q[:, 0]]); q, qi = (q[:, ::-1], qi[:, ::-1]) if fn[:, 2].sum() > 0 else (q, qi); w = V[q].mean(1); near = lambda s_: s_[np.argmin(((V[F0[s_]].mean(1)[None] - w[:, None]) ** 2).sum(2), 1)]
    return np.vstack([np.c_[np.zeros(len(q), int), q, near(o)], np.c_[np.zeros(len(q), int), qi[:, ::-1], near(u)]])
for k in LV:
    T = pick(k)
    if k == 'LOD3' or 'sheet' in CFG.get(k, {}): T = T[~np.isin(fam[T[:, 4] + nB * (T[:, 0] == 1)], ('Cape', 'CapeUnder'))]; T = np.vstack([T, sheet(base['primitives'][0], *CFG.get(k, {}).get('sheet', (8, 5))).astype(T.dtype)])
    bk = back(k, T); pr = []
    for i, p in enumerate(base['primitives']):
        m = T[:, 0] == i; F = T[m][:, 1:4]
        if not len(F): continue
        cn, nb_ = upright(p, F, .1 if k == 'LOD1' else .35); o = T[m][:, 4] + nB * i; b = bk[m]; F2 = np.vstack([F, F[b][:, ::-1]]); cn = np.vstack([cn, -cn[b][:, ::-1]]); LT[k, i] = np.r_[fam2[o], famb[o[b]]]
        key, ix = np.unique(np.c_[F2.ravel(), cn.reshape(-1, 3).round(4)], axis=0, return_inverse=True); ix = ix.ravel(); u = key[:, 0].astype(int); un = key[:, 1:] / np.maximum(np.linalg.norm(key[:, 1:], axis=1, keepdims=True), 1e-9); q = {**copy.deepcopy({s: v for s, v in p.items() if s not in ('attributes', 'indices')}), 'attributes': {s: a.add(un.astype('f4') if s == 'NORMAL' else a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in p['attributes'].items()}}; q['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123); pr.append(q)
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = fam[T[:, 4] + nB * (T[:, 0] == 1)]; print(k, len(T), '+', int(bk.sum()), 'turned copies', dict(zip(*[v.tolist() for v in np.unique(f, return_counts=True)])))
if os.environ.get('LOD_ONLY'): sys.exit(0)
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sh = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S1', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')): m = merge_shadow(a.d, B, dict(made[k], name=name)); sh.append(len(M)); M.append(m)
LB |= {f'l{n_}_{i}': LT[k, i] for n_, k in ((1, 'LOD1'), (2, 'LOD2'), (3, 'LOD3')) for i in (0, 1)}; np.savez(W / 'labels.npz', **LB)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); os.environ.get('LOD_BUILT') and sys.exit(0); F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
E_ = {**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'}; KEEP = bool(os.environ.get('LOD_KEEP_BAKE'))      # LOD2 and LOD3 have not changed since the pictures in bake/ were made
if not KEEP: subprocess.run([py, F / 'scripts/unwrap_lods.py', built, NODE, bake, '2:1024,3:512'], check=True, env=E_)
assert KEEP or not any([j.wait() for j in [subprocess.Popen([py, P / 'scripts/transfer_own.py', built, NODE, bake, n], env=E_) for n in '23']]); subprocess.run([py, F / 'scripts/apply_bake.py', built, NODE, bake, tmp, '2,3'], check=True, env=E_)
def tidy(path):      # the cape sheet's neighbours may share a point: triangles without area and doubles go, with the points only they used (the pictures are not touched)
    a = Glb(path); n = 0
    for m in a.d['meshes']:
        if m['name'] not in (NODE + '_LOD2', NODE + '_LOD3'): continue
        for p in m['primitives']:
            F = a.acc(p['indices']).reshape(-1, 3).astype(int); X = a.acc(p['attributes']['POSITION']).astype(float); ok = np.linalg.norm(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]), axis=1) > 1e-9; seen_ = set()
            for i, t in enumerate(X[F].round(6)): r = min((tuple(np.roll(t, -j, 0).ravel()) for j in range(3))); ok[i] &= r not in seen_; seen_.add(r)
            if ok.all(): continue
            u, ix = np.unique(F[ok], return_inverse=True); n += int((~ok).sum())
            for s_, i in list(p['attributes'].items()): p['attributes'][s_] = a.add(a.acc(i)[u], a.d['accessors'][i]['type'], a.d['accessors'][i]['componentType'], s_ == 'POSITION')
            p['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123)
    B = compact(a.d, bytearray(a.B)); write_glb(path, a.d, bytes(B)); print('TIDY', n, 'triangles')
tidy(tmp)
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True); print('WROTE', OUT)
