"""Closes what is left open, on every LOD: a ray that meets a back face first and nothing in front of it within 25 mm looks through the model (opus_wave/see_through.py,
same poses and directions, some more of them). Each such back face gets a turned copy of itself, same place, texture and weights, opposite normal; the game culls back faces,
so the two never fight. Only faces hit more than a few times.  
blender -b -P cover.py -- <in.glb> find LOD0 (one process per LOD, writes <in>.LOD0.json), then python3 cover.py -- <in.glb> <out.glb>"""
import sys, json, struct, math, collections, hashlib, numpy as np
from pathlib import Path
a = sys.argv[sys.argv.index('--') + 1:]; b = open(a[0], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); GEO = hashlib.md5(b''.join(json.dumps([{k_: v_ for k_, v_ in d['accessors'][i].items() if k_ != 'bufferView'} for p in m['primitives'] for i in (p['indices'], *p['attributes'].values())]).encode() + b''.join(bytes(B[d['bufferViews'][d['accessors'][i]['bufferView']].get('byteOffset', 0):][:d['bufferViews'][d['accessors'][i]['bufferView']]['byteLength']]) for p in m['primitives'] for i in (p['indices'], p['attributes']['POSITION'], p['attributes']['WEIGHTS_0'])) for m in d['meshes'])).hexdigest(); LIMIT = 11990; import os; CAP = {**dict(LOD1=5950, LOD2=2700, LOD3=1650), **json.loads(os.environ.get('LOD_CAP') or '{}')}; FIND = a[2] if a[1] == 'find' else None
if FIND: from mathutils.bvhtree import BVHTree
T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def acc(i):
    q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]
    return np.ndarray((q['count'], k), t, bytes(B), v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
def put(i, x):                                             # a new accessor like number i, with the data x
    q = {k: v for k, v in d['accessors'][i].items() if k not in ('byteOffset', 'min', 'max', 'sparse')}; v = {k: w for k, w in d['bufferViews'][d['accessors'][i]['bufferView']].items() if k == 'target'}
    if q['componentType'] == 5123 and x.max() > 65535 and q['type'] == 'SCALAR': q['componentType'] = 5125
    x = x.astype(T[q['componentType']]); B.extend(b'\0' * (-len(B) % 4)); v.update(buffer=0, byteOffset=len(B)); w = K[q['type']] * x.dtype.itemsize
    if w % 4 and q['type'] != 'SCALAR': x = np.concatenate([x, np.zeros((len(x), (4 - w % 4) // x.dtype.itemsize), x.dtype)], 1); v['byteStride'] = w + 4 - w % 4
    B.extend(x.tobytes()); v['byteLength'] = x.nbytes; d['bufferViews'].append(v); q.update(bufferView=len(d['bufferViews']) - 1, count=len(x)); y = x[:, :K[q['type']]]
    if 'min' in d['accessors'][i]: q.update(min=[float(c) if x.dtype.kind == 'f' else int(c) for c in y.min(0)], max=[float(c) if x.dtype.kind == 'f' else int(c) for c in y.max(0)])
    d['accessors'].append(q); return len(d['accessors']) - 1
def qm(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
par = {c: i for i, x in enumerate(d['nodes']) for c in x.get('children', [])}; sk = d['skins'][0]; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
def turn(yaw, pitch): y, p = math.radians(yaw) / 2, math.radians(pitch) / 2; return np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]) @ np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
def pose(an, t, look=None):
    """look = (yaw, pitch): the head turned as the game does it, half on the neck and half on the head"""
    L = {i: [np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float)] for i, x in enumerate(d['nodes'])}
    for c in an['channels']:
        s = an['samplers'][c['sampler']]; ti = CA.setdefault(s['input'], None) if s['input'] in CA else CA.setdefault(s['input'], acc(s['input'])[:, 0]); v = CA[s['output']] if s['output'] in CA else CA.setdefault(s['output'], acc(s['output'])); k = min(np.searchsorted(ti, t - 1e-4), len(ti) - 1); p = c['target']['path']
        if p in ('translation', 'rotation'): L[c['target']['node']][p == 'rotation'] = v[k].astype(float)
    M = {}
    def w(i):
        if i not in M:
            m = np.eye(4); m[:3, :3] = qm(L[i][1]); m[:3, 3] = L[i][0]; M[i] = w(par[i]) @ m if i in par else m
            if look and d['nodes'][i].get('name') in ('B_Neck', 'B_Head'): R = turn(*look); M[i][:3, :3] = R @ M[i][:3, :3]
        return M[i]
    return np.array([w(j) for j in sk['joints']]) @ IB
CA = {}; POSE = [] if not FIND else [(x['name'], pose(x, max(acc(s['input'])[-1, 0] for s in x['samplers']) * k)) for x in d['animations'] for k in ((.25, .75) if any(q in x['name'] for q in ('Stand', 'Walk', 'Run')) else (0, .2, .35, .5, .65, .8, 1))]
if FIND: POSE += [(f'{x["name"]} look {q}', pose(x, acc(x['samplers'][0]['input'])[-1, 0] * .5, q)) for x in d['animations'] if x['name'] in ('Standing', 'Cast', 'Walking') for q in ((50, 0), (-50, 0), (35, 25), (-35, 25), (50, -12), (-50, -12))]
DIR = [(r, e) for e in (-25, 15) for r in range(0, 360, 30)] + [(0, -60), (0, 60), (180, -60), (180, 60)]; shared = {}
for m in d['meshes']:
    lod = m['name'].split('_')[-1] if '_LOD' in m['name'] else 'LOD0'
    if 'hadow' in m['name'] or FIND not in (None, lod): continue
    P, F, J, W, o, own = [], [], [], [], 0, []
    for k, p in enumerate(m['primitives']):
        q = p['attributes']; v = acc(q['POSITION']); f = acc(p['indices']).reshape(-1, 3).astype(int); P.append(v); F.append(f + o); J.append(acc(q['JOINTS_0'])); w = acc(q['WEIGHTS_0']).astype(float); W.append(w / w.sum(1)[:, None]); own += [(k, i) for i in range(len(f))]; o += len(v)
    P, F, J, W = map(np.concatenate, (P, F, J, W))
    if FIND:                                               # white hair over dark cloth: a back face of the hair counts unless more hair lies right behind it
        g0 = np.load(Path(__file__).resolve().parents[1] / 'work/final.npz'); c0 = g0['v'][g0['f']]; c0 = np.concatenate([np.einsum('fkc,k->fc', c0, k_) for k_ in ((1/3, 1/3, 1/3), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7))]); from mathutils.kdtree import KDTree; kt = KDTree(len(c0)); [kt.insert((x_[0], x_[2], -x_[1]), i_) for i_, x_ in enumerate(c0)]; kt.balance(); pn = [str(x_) for x_ in g0['parts']]; HAIR = np.array([pn[g0['part'][g0['f'][kt.find(q_)[1] % len(g0['f']), 0]]] in ('Hair', 'Locks') for q_ in P[F].mean(1)]); print('hair faces', HAIR.sum())
    hit = collections.Counter(); X0 = np.c_[P, np.ones(len(P))]; rays = 0
    for name, M in POSE:
        X = np.einsum('vk,vkab,vb->va', W, M[J][:, :, :3], X0); tr = BVHTree.FromPolygons(X.tolist(), F.tolist()); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
        for az, el in DIR:
            z, e = math.radians(az), math.radians(el); D = -np.array([math.sin(z) * math.cos(e), math.sin(e), math.cos(z) * math.cos(e)]); u = np.cross(D, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(u, D); U, V, s0 = X @ u, X @ w, (X @ D).min() - .1
            for x in np.arange(U.min(), U.max(), .015):
                for y in np.arange(V.min(), V.max(), .015):
                    h = tr.ray_cast(u * x + w * y + D * s0, D); rays += 1
                    if h[2] is None or fn[h[2]] @ D <= 0 or any(fn[q[2]] @ D < 0 for q in tr.find_nearest_range(h[0], .001)): continue
                    dist, f0, ok = h[3], h[2], False; d0 = dist; O = u * x + w * y + D * s0
                    for _ in range(8):
                        h = tr.ray_cast(O + D * (dist + 1e-4), D)
                        if h[2] is None: break
                        dist += h[3] + 1e-4
                        if fn[h[2]] @ D <= 0: ok = dist - d0 < .025 and (HAIR[h[2]] or not HAIR[f0]); break
                    if not ok: hit[f0] += 1
    if FIND: print('FIND', m['name'], 'rays', rays, 'through', sum(hit.values()), 'back faces', len(hit), flush=True); Path(f'{a[0]}.{lod}.json').write_text(json.dumps(dict(geo=GEO, hit=[[int(f), c] for f, c in hit.most_common()]))); continue
    if lod == 'LOD0' and os.environ.get('LOD_CAP') and not Path(f'{a[0]}.{lod}.json').exists(): continue      # a trial: LOD0 comes from the installed file
    hit = json.loads(Path(f'{a[0]}.{lod}.json').read_text()); assert hit['geo'] == GEO, f'{lod}: the open faces belong to another lods.glb (the second machine may read an old copy), run find again'; hit = hit['hit']; pick = [f for f, c in hit if c >= dict(LOD0=2, LOD1=3, LOD2=8, LOD3=12)[lod]]; pick = pick[:max(0, LIMIT - len(F))] if m['name'].count('LOD') == 0 else pick[:max(0, CAP[lod] - len(F))]; print('COVER', m['name'], 'triangles', len(F), 'back faces', len(hit), 'covered', len(pick), flush=True)
    for k, p in enumerate(m['primitives']):
        idx = [own[f][1] for f in pick if own[f][0] == k]
        if not idx: continue
        f = acc(p['indices']).reshape(-1, 3).astype(int); vs, inv = np.unique(f[idx], return_inverse=True); nv = d['accessors'][p['attributes']['POSITION']]['count']; new = {}
        for key, i in p['attributes'].items():
            key_ = (i, tuple(idx)); x = acc(i); y = x[vs].copy()
            if key == 'NORMAL': y = -y
            if key == 'TANGENT': y[:, 3] = -y[:, 3]
            new[key] = shared.setdefault(key_, None) or put(i, np.concatenate([x, y]))
        p['attributes'] = new; p['indices'] = put(p['indices'], np.concatenate([f, inv.reshape(-1, 3)[:, ::-1] + nv]).reshape(-1, 1))
if FIND: sys.exit()
B.extend(b'\0' * (-len(B) % 4)); d['buffers'][0]['byteLength'] = len(B); j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(a[1], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B); print('WROTE', a[1])
