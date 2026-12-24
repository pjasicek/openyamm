"""shadow.py <in.glb> <out.glb>: four light shadow meshes for the body from the merged LOD0 shadow mesh. Pieces that make no outline go (GONE), the rest collapses by ../mm8_m656_opus/scripts/qem.py over poses of all clips
(each corner stays a vertex of LOD0 with its own weights), then corners step inwards until no point of the new surface lies outside LOD0's (tuck). Nothing else in the file changes. Work files: work/reduce/shadow/."""
import copy, json, os, subprocess, sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
P = Path(__file__).resolve().parents[2]; Q = P.parent / 'mm8_m656_opus/scripts'; W = P / 'work/reduce/shadow'; sys.path[:0] = [str(P.parents[2] / 'tools'), str(P.parent / 'lod_repair_claude/scripts'), str(Q)]
from build_actor_lods import append_accessor, read_glb, write_glb; from splice_lods import compact; from skin import load, acc
src, out = sys.argv[1:3]; N = 'PirateCrossbowwoman'; NAMES = [N + x + '_Shadow' for x in ('', '_LOD1', '_LOD2', '_LOD3')]; LV = dict(S0=2000, S1=1300, S2=850, S3=500)
for q in filter(None, os.environ.get('LV', '').split(',')): k, n = q.split('='); LV[k] = int(n)
d, B = load(src); M = {m['name']: m for m in d['meshes']}; p = M[NAMES[0]]['primitives'][0]; X = acc(d, B, p['attributes']['POSITION']).astype(float); F = acc(d, B, p['indices']).reshape(-1, 3).astype(int); assert len(M[NAMES[0]]['primitives']) == 1
g = np.load(P / 'work/final.npz'); K = 1.8453 / g['v'][:int(g['body']), 2].max(); v, f = g['v'] * K, g['f'][g['f'][:, 0] < int(g['body'])]; names = np.array([str(x) for x in g['parts']])[g['part'][f[:, 0]]]; c = v[f].mean(1); c = np.c_[c[:, 0], c[:, 2], -c[:, 1]]; dist, i = cKDTree(c).query(X[F].mean(1)); print('labels within mm', round(dist.max() * 1000, 3)); lab = names[i]; fam = np.array([x.split('.')[0] for x in lab])
GONE = ('Eye', 'Placket', 'Strap', 'ShoeBuckle', 'Buckle', 'Belt', 'GloveStrap', 'Knot', 'Lapel', 'Temple'); base = np.isin(fam, GONE) | np.char.startswith(fam, 'Button') | np.char.endswith(lab, 'lining')
w = np.ones(len(F)); [w.__setitem__(fam == k, x) for k, x in dict(Hair=2.5, Strand=5, Bandanna=2, ScarfKnot=8, ScarfTail=60, Glove=4, Tail=40, Shoe=1.5, Heel=2, Head=2, Midriff=.5, Sash=.8, Collar=2).items()]; w[(fam == 'Arm') & (X[F].mean(1)[:, 1] > 1.5) & False] = 4
hand = X[F].mean(1); jr = np.linalg.norm(hand - hand[(lab == 'Arm.R')][np.argmin(hand[lab == 'Arm.R'][:, 1])], axis=1); w[(lab == 'Arm.R') & (jr < .16)] = 4
job = {}
for k, n in LV.items():
    if (W / f'{k}.npz').exists() and f'tris_{n}' in np.load(W / f'{k}.npz').files: continue
    dr = base | (np.isin(fam, ('Strand', 'Sole', 'Collar', 'ScarfKnot') if k == 'S3' else ('Collar', 'ScarfKnot') if k == 'S2' else ())); np.savez(W / f'{k}_w.npz', w=w, lock=np.zeros(len(F), bool), drop=dr, free=np.zeros(len(F), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(Q / 'qem.py'), src, NAMES[0], str(W / f'{k}.npz'), str(n), '--weights', str(W / f'{k}_w.npz'), '--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'}, stdout=open(W / f'{k}.log', 'w'), stderr=subprocess.STDOUT)
bad = [k for k, j in job.items() if j.wait()]; assert not bad, bad
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)
fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); keep = ~base & (np.linalg.norm(fn, axis=1) > 1e-10); S = np.random.default_rng(1).dirichlet((1, 1, 1), 12); ps = np.einsum('sk,fkc->fsc', S, X[F[keep]]).reshape(-1, 3); ns = np.repeat(unit(fn[keep]), 12, 0); lb = np.repeat(lab[keep], 12); T = {n: (cKDTree(ps[lb == n]), np.flatnonzero(lb == n)) for n in np.unique(lab[keep])}
G = np.concatenate([np.eye(3), np.random.default_rng(2).dirichlet((1, 1, 1), 16)])
def outside(x, l, n):      # how far each point lies in front of the old surface of its own piece (nearest samples that look the same way), and that surface's normal
    r = np.zeros(len(x)); m_ = np.zeros((len(x), 3))
    for k in np.unique(l):
        t, ids = T[k]; m = np.flatnonzero(l == k); dd, j = t.query(x[m], 24); s = ids[j]; dd = np.where(np.einsum('pkc,pc->pk', ns[s], n[m]) > .2, dd, 9.); s = s[np.arange(len(m)), dd.argmin(1)]; ok = dd.min(1) < 9; r[m] = np.where(ok, np.einsum('pc,pc->p', x[m] - ps[s], ns[s]), 0); m_[m] = ns[s]
    return r, m_
doc, binary = read_glb(Path(src)); binary = bytearray(binary); ids = {m['name']: i for i, m in enumerate(doc['meshes'])}
for k, name in zip(LV, NAMES):
    t = np.load(W / f'{k}.npz')[f'tris_{LV[k]}']; f = t[:, 1:4]; l = lab[t[:, 4]]; u, j = np.unique(f, return_inverse=True); f = j.reshape(-1, 3); x = X[u].copy(); nv = np.zeros_like(x); a = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); [np.add.at(nv, f[:, c], a) for c in range(3)]; nv = unit(nv); lp = np.repeat(l, len(G)); first = None; x0 = x.copy()
    def look(x): a = unit(np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]])); return [q.reshape(len(f), len(G), *q.shape[1:]) for q in outside(np.einsum('gk,fkc->fgc', G, x[f]).reshape(-1, 3), lp, np.repeat(a, len(G), 0))]
    best = (9e9, x)
    for step in range(60):
        e, m = look(x); first = e if first is None else first; z = np.maximum(e, 0); score = (z ** 2).sum(); best = min(best, (score, x), key=lambda q: q[0]); up = np.where(z > .0005, z, 0)[..., None, None] * m[:, :, None] * G[None, :, :, None]; dv = np.zeros_like(x); wt = np.zeros(len(x)); s = up.sum(1); q = (np.where(z > .0005, 1, 0)[..., None] * G[None] ** 2).sum(1)
        for c in range(3): np.add.at(dv, f[:, c], s[:, c]); np.add.at(wt, f[:, c], q[:, c])
        x = x - .8 * dv / np.maximum(wt, 1e-9)[:, None]; far = np.linalg.norm(x - x0, axis=1); x = x0 + (x - x0) * np.minimum(1, .015 / np.maximum(far, 1e-9))[:, None]
    x = best[1]; w_ = np.unique(x0.round(6), axis=0, return_inverse=True)[1].ravel(); wf = w_[f]; n_ = w_.max() + 1; ed = np.concatenate([wf[:, [0, 1]], wf[:, [1, 2]], wf[:, [2, 0]]]); cc = connected_components(coo_matrix((np.ones(len(ed)), ed.T), (n_, n_)))[1][wf[:, 0]]; go = np.zeros(len(f), bool); vol = lambda y, s: np.einsum('fc,fc->', y[f[s, 0]] - y[f[s, 0]].mean(0), np.cross(y[f[s, 1]] - y[f[s, 0]].mean(0), y[f[s, 2]] - y[f[s, 0]].mean(0))) / 6
    for q in np.unique(cc):      # a closed piece that the inward step turned inside out steps less far; one that the collapse has flattened goes
        s = np.flatnonzero(cc == q); e_ = np.sort(np.concatenate([wf[s][:, [0, 1]], wf[s][:, [1, 2]], wf[s][:, [2, 0]]]), 1)
        if (np.unique(e_, axis=0, return_counts=True)[1] != 2).any(): continue
        c_ = np.unique(f[s]); r_ = next((r for r in (1, .75, .5, .25, 0) if vol(np.where(np.isin(np.arange(len(x)), c_)[:, None], x0 + r * (x - x0), x), s) > 1e-7), None)
        if r_ is None: go[s] = True; print(k, 'flat piece dropped', len(s), l[s[0]])
        elif r_ < 1: x[c_] = x0[c_] + r_ * (x[c_] - x0[c_]); print(k, l[s[0]], len(s), 'steps in', r_)
    f, l = f[~go], l[~go]; ku, j = np.unique(f, return_inverse=True); f = j.reshape(-1, 3); x, x0, u = x[ku], x0[ku], u[ku]; lp = np.repeat(l, len(G)); nv = np.zeros_like(x); a = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); [np.add.at(nv, f[:, c], a) for c in range(3)]; nl = np.linalg.norm(nv, axis=1); on = acc(d, B, p['attributes']['NORMAL'])[u].astype(float); nv = np.where((nl > 1e-9)[:, None], nv, on); nv = unit(nv); e, _ = look(x); first = look(x0)[0]; print(k, len(f), 'corners', len(x), 'in front of LOD0, mm: worst', round(first.max() * 1000, 1), '->', round(e.max() * 1000, 1), 'over 2 mm %', round(100 * (first > .002).mean(), 2), '->', round(100 * (e > .002).mean(), 2), 'moved mm mean, max', (np.linalg.norm(x - x0, axis=1)[None] * 1000).mean().round(2), round(np.linalg.norm(x - x0, axis=1).max() * 1000, 1))
    def add(y, i=None, mm=False):
        o = dict(componentType=d['accessors'][i]['componentType'], type=d['accessors'][i]['type'], count=len(y)); o.update(normalized=True) if d['accessors'][i].get('normalized') else 0; o.update(min=y.min(0).tolist(), max=y.max(0).tolist()) if mm else 0; return append_accessor(doc, binary, o, np.ascontiguousarray(y).tobytes())
    a = p['attributes']; q = {s: copy.deepcopy(z) for s, z in p.items() if s not in ('attributes', 'indices')}; q['attributes'] = {s: add(x.astype('f4') if s == 'POSITION' else nv.astype('f4') if s == 'NORMAL' else acc(d, B, i)[u], i, s == 'POSITION') for s, i in a.items()}; q['indices'] = add(f.ravel().astype('u2' if d['accessors'][p['indices']]['componentType'] == 5123 else 'u4'), p['indices']); doc['meshes'][ids[name]]['primitives'] = [q]
write_glb(Path(out), doc, bytes(compact(doc, bytes(binary)))); print('wrote', out)
