"""stance_glb.py <finished.glb> <out.glb>: puts the rig (joint places), the clips and the hip, waist and strap weights of work/rig.npz and work/clips.npz into a finished GLB with all its LODs and
shadow meshes. Shapes, normals, UVs, triangles, materials and pictures stay the same bytes (checked at the end), so LODs that were accepted need no new reduction."""
import hashlib, json, os, struct, subprocess, sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from pathlib import Path; import numpy as np; import hips; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; KS = 92.8 / 110; CT = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def load(p): b = open(p, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def raw(d, B, i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); assert 'byteStride' not in v and 'sparse' not in a; return B[o:o + a['count'] * K[a['type']] * np.dtype(CT[a['componentType']]).itemsize]
def arr(d, B, i): a = d['accessors'][i]; return np.frombuffer(raw(d, B, i), CT[a['componentType']]).reshape(a['count'], -1)
class Out:
    def __init__(s, d): s.b = bytearray(); s.d = d; s.v = []; s.a = []
    def view(s, x): s.b.extend(b'\0' * (-len(s.b) % 4)); s.v.append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(x))); s.b.extend(x); return len(s.v) - 1
    def acc(s, x, like): a = {k: v for k, v in like.items() if k not in ('bufferView', 'byteOffset')}; a['bufferView'] = s.view(x); s.a.append(a); return len(s.a) - 1
    def write(s, p):
        s.b.extend(b'\0' * (-len(s.b) % 4)); s.d.update(accessors=s.a, bufferViews=s.v, buffers=[dict(byteLength=len(s.b))]); j = json.dumps(s.d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        t = Path(str(p) + '.tmp'); t.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.b), 0x004E4942) + s.b); os.replace(t, p)
src, out = sys.argv[1:3]; d, B = load(src); tmp = P / 'work/tmp/stance_rig.glb'; subprocess.run([sys.executable, str(P / 'scripts/export.py'), str(tmp)], check=True, stdout=subprocess.DEVNULL, env={**os.environ, 'NOLINE': '1'}); e, E = load(tmp)
g = dict(np.load(P / 'work/rig.npz')); b = dict(np.load(P / 'work/rig_before_hips.npz')); names = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(names)}; J = len(names); pn = np.array([str(x) for x in g['parts']])[g['part']]
assert [d['nodes'][j]['name'] for j in d['skins'][0]['joints']] == names == [e['nodes'][j]['name'] for j in e['skins'][0]['joints']]
rv = g['v']; tree = cKDTree(rv); T = g['f']; strapF = T[pn[T[:, 0]] == 'Baldric']; vestF = T[pn[T[:, 0]] == 'Vest']
def near(p, F):
    A, X, Y = (rv[F[:, k]] for k in range(3)); s = np.array([[a, c, 1 - a - c] for a in np.linspace(0, 1, 9) for c in np.linspace(0, 1, 9) if a + c <= 1.0001]); q = np.einsum('kc,tcj->tkj', s, np.stack([A, X, Y], 1)).reshape(-1, 3); return cKDTree(q).query(p)[0]
def weights(prim):
    at = prim['attributes']; q = arr(d, B, at['POSITION']).astype(float) / KS; v = np.c_[q[:, 0], -q[:, 2], q[:, 1]]; sets = [k for k in (0, 1) if f'JOINTS_{k}' in at]; jj = np.concatenate([arr(d, B, at[f'JOINTS_{k}']) for k in sets], 1).astype(int); ww = np.concatenate([arr(d, B, at[f'WEIGHTS_{k}']) for k in sets], 1).astype(float)
    w = np.zeros((len(v), J)); np.add.at(w, (np.arange(len(v))[:, None], jj), ww); w0 = w.copy(); w = hips.waist(v, hips.crease(v, w, ix), ix); ds, dv = near(v, strapF), near(v, vestF); m = np.flatnonzero((ds < .004) & (dv > ds + .001) & (w[:, [ix['B_Pelvis'], ix['B_Spine'], ix['B_Spine1'], ix['B_L_Clavicle'], ix['B_R_Clavicle'], ix['B_Neck']]].sum(1) > .5))
    if len(m): w[m] = hips.vest_weights(v[m], rv, g['w'], vestF)
    for a, c in enumerate(tree.query_ball_point(v, 2e-5)):   # a vertex of the full mesh takes its weights from the rig
        if c: c = min(c, key=lambda c: np.abs(b['w'][c] - w0[a]).max()); w[a] = g['w'][c] if np.abs(b['w'][c] - w0[a]).max() < .02 else w[a]
    ch = np.abs(w - w0).max(1) > 1e-6; n = 4 * len(sets); top = np.argsort(-w, 1)[:, :n]; x = np.take_along_axis(w, top, 1); x[x < .004] = 0; x /= x.sum(1)[:, None]; top[x == 0] = 0; jn, wn = jj.copy(), ww.copy(); jn[ch], wn[ch] = top[ch], x[ch]
    r = np.zeros_like(w); np.add.at(r, (np.arange(len(v))[:, None], jn), wn); return {**{f'JOINTS_{k}': jn[:, 4 * i:4 * i + 4].astype('u1') for i, k in enumerate(sets)}, **{f'WEIGHTS_{k}': wn[:, 4 * i:4 * i + 4].astype('<f4') for i, k in enumerate(sets)}}, int(ch.sum()), len(m), v, r
o = Out(d); seen = {}
def keep(i): seen.setdefault(i, None); seen[i] = seen[i] if seen[i] is not None else o.acc(raw(d, B, i), d['accessors'][i]); return seen[i]
for m in d['meshes']:
    for p in m['primitives']:
        W, n, ns, v, r = weights(p); line = f"{m['name']}: {len(v)} vertices, weights changed {n}, strap {ns}"
        if m['name'] == 'M246': k, i = tree.query(v); same = np.array([min(np.abs(g['w'][c] - r[a]).max() for c in tree.query_ball_point(v[a], 1e-5)) if k[a] < 1e-5 else 9 for a in range(len(v))]); line += f'; against rig.npz: largest difference {same.max():.3f}, over .02 on {(same > .02).sum()}'
        print(line); p['attributes'] = {a: o.acc(W[a].tobytes(), d['accessors'][i]) if a in W else keep(i) for a, i in p['attributes'].items()}; p['indices'] = keep(p['indices'])
for a in d['images']: v = d['bufferViews'][a['bufferView']]; a['bufferView'] = o.view(B[v.get('byteOffset', 0):][:v['byteLength']])
s = d['skins'][0]; s['inverseBindMatrices'] = o.acc(raw(e, E, e['skins'][0]['inverseBindMatrices']), e['accessors'][e['skins'][0]['inverseBindMatrices']]); en = {n['name']: n for n in e['nodes']}
for j in s['joints']: q = en[d['nodes'][j]['name']]; d['nodes'][j].update(translation=q['translation'], rotation=q['rotation'])
nid = {n['name']: i for i, n in enumerate(d['nodes'])}; order = [a['name'] for a in d['animations']]; ea = {a['name']: a for a in e['animations']}; assert set(order) == set(ea); d['animations'] = []
for k in order:
    a = ea[k]; mp = {}; f = lambda i: mp.setdefault(i, None) if mp.get(i) is not None else mp.__setitem__(i, o.acc(raw(e, E, i), e['accessors'][i])) or mp[i]
    d['animations'].append(dict(name=k, samplers=[dict(input=f(x['input']), output=f(x['output']), interpolation=x['interpolation']) for x in a['samplers']], channels=[dict(sampler=c['sampler'], target=dict(node=nid[e['nodes'][c['target']['node']]['name']], path=c['target']['path'])) for c in a['channels']]))
o.write(out); d0, B0 = load(src); d1, B1 = load(out); h = lambda x: hashlib.md5(x).hexdigest(); n = 0
for a, b_ in zip(d0['meshes'], d1['meshes']):
    for p, q in zip(a['primitives'], b_['primitives']):
        for t in ('POSITION', 'NORMAL', 'TEXCOORD_0'): assert raw(d0, B0, p['attributes'][t]) == raw(d1, B1, q['attributes'][t]), (a['name'], t)
        assert raw(d0, B0, p['indices']) == raw(d1, B1, q['indices']) and p.get('extensions') == q.get('extensions'); n += 1
for a, b_ in zip(d0['images'], d1['images']): x, y = d0['bufferViews'][a['bufferView']], d1['bufferViews'][b_['bufferView']]; assert B0[x.get('byteOffset', 0):][:x['byteLength']] == B1[y['byteOffset']:][:y['byteLength']]
assert d0['materials'] == d1['materials']; print('SAME BYTES: shapes, normals, UVs, triangles of', n, 'primitives,', len(d1['images']), 'pictures, materials;', out, h(open(out, 'rb').read()))
