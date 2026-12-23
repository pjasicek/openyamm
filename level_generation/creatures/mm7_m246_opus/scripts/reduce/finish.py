"""finish.py <cand.glb> <unseen.npz> <out.glb> [shadow=1,2,3,3]: takes out the triangles no picture of any clip shows (unseen.py; a triangle of the closed skin only if all its neighbours are unseen too, a lining triangle at once),
and gives each level the shadow shape of a lower one: `shadow` names, for LOD0..3, the level whose shadow mesh is used ('=' keeps the present one). New shadow meshes are tucked inside LOD0 like the wave's other models do it."""
import copy, json, sys; from pathlib import Path; import numpy as np
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[2] / 'lod_repair_claude/scripts')]; import glb; from splice_lods import tuck_shadow, MARGIN
src, un, out = sys.argv[1:4]; sh = next((a[7:].split(',') for a in sys.argv if a.startswith('shadow=')), ['=', '=', '=', '=']); d, B = glb.load(src); U = np.load(un); N = json.loads((Path(__import__('os').environ.get('REDUCE_PROJECT', H.parents[1])) / 'work/reduce/config.json').read_text())['node']; M = {m['name']: m for m in d['meshes']}; name = [N, N + '_LOD1', N + '_LOD2', N + '_LOD3']
for l in range(4):
    pr = M[name[l]]['primitives']
    if f'{l}_0' not in U.files: continue
    X = [glb.acc(d, B, p['attributes']['POSITION']) for p in pr]; T = [glb.acc(d, B, p['indices']).reshape(-1, 3).astype(int) for p in pr]; o = np.cumsum([0] + [len(x) for x in X]); w = np.unique(np.concatenate(X).round(5), axis=0, return_inverse=True)[1].reshape(-1); F = np.concatenate([t + a for t, a in zip(T, o)]); q = w[F]; n = np.concatenate([U[f'{l}_{i}'] for i in range(len(pr))]); assert len(n) == len(F)
    roll = lambda t: [tuple(np.roll(x, -x.argmin())) for x in t]; have = {}; [have.setdefault(x, i) for i, x in enumerate(roll(q))]; lining = np.array([have.get(x, i) < i for i, x in enumerate(roll(q[:, ::-1]))]); vis = np.zeros(w.max() + 1, bool); vis[q[(n > 0) & ~lining].ravel()] = True; drop = (n == 0) & (lining | ~vis[q].any(1)); k = 0
    for p, t, x in zip(pr, T, X):
        c = ~drop[k:k + len(t)]; k += len(t); g, inv = np.unique(t[c], return_inverse=True); old = p['attributes']; p['attributes'] = {}
        for s, i in old.items(): a = d['accessors'][i]; p['attributes'][s] = glb.add(d, B, glb.acc(d, B, i)[g], a['componentType'], a['type'], s == 'POSITION'); [d['accessors'][-1].update(normalized=True) for _ in [0] if a.get('normalized')]
        p['indices'] = glb.add(d, B, inv.reshape(-1)[:, None], 5123, 'SCALAR')
    print(name[l], len(F), '->', int((~drop).sum()), 'lining out', int((drop & lining).sum()), 'other', int((drop & ~lining).sum()))
old = {i: copy.deepcopy(M[name[i] + '_Shadow']['primitives']) for i in range(4)}; tuck = {}
for l, s in enumerate(sh):
    if s == '=': continue
    if '@' in s:      # 3@<glb>: the shadow mesh of another result
        s, f = s.split('@'); e, E = glb.load(f); q = copy.deepcopy(next(x for x in e['meshes'] if x['name'] == name[int(s)] + '_Shadow')['primitives']); old[int(s)] = q
        for p in q: p['attributes'] = {k: glb.add(d, B, glb.acc(e, E, i), e['accessors'][i]['componentType'], e['accessors'][i]['type'], k == 'POSITION') for k, i in p['attributes'].items()}; p['indices'] = glb.add(d, B, glb.acc(e, E, p['indices']), 5123, 'SCALAR')
    s = int(s); m = {'primitives': copy.deepcopy(old[s])}; tuck_shadow(d, B, m, M[N], max(1, min(3, s))); M[name[l] + '_Shadow']['primitives'] = m['primitives']
print({k: v for k, v in glb.counts(d).items()})
# leave out what nothing refers to
use = sorted({i for m in d['meshes'] for p in m['primitives'] for i in [*p['attributes'].values(), p['indices']]} | {k['inverseBindMatrices'] for k in d['skins']} | {i for a in d['animations'] for s in a['samplers'] for i in (s['input'], s['output'])}); new = {a: i for i, a in enumerate(use)}; views = sorted({d['accessors'][a]['bufferView'] for a in use} | {i['bufferView'] for i in d['images']}); nv, C = {}, bytearray()
for v in views: x = d['bufferViews'][v]; C.extend(b'\0' * (-len(C) % 4)); b = B[x.get('byteOffset', 0):x.get('byteOffset', 0) + x['byteLength']]; nv[v] = dict(x, byteOffset=len(C)); C.extend(b)
at = {v: i for i, v in enumerate(views)}; d['bufferViews'] = [nv[v] for v in views]; d['accessors'] = [dict(d['accessors'][a], bufferView=at[d['accessors'][a]['bufferView']]) for a in use]
for i in d['images']: i['bufferView'] = at[i['bufferView']]
for m in d['meshes']:
    for p in m['primitives']: p['attributes'] = {k: new[v] for k, v in p['attributes'].items()}; p['indices'] = new[p['indices']]
for k in d['skins']: k['inverseBindMatrices'] = new[k['inverseBindMatrices']]
for a in d['animations']:
    for s in a['samplers']: s['input'], s['output'] = new[s['input']], new[s['output']]
glb.save(out, d, C); print(out, len(C))
