"""line.py <in.glb> <out.glb>: adds the lining to every drawn LOD after the reductions (the LOD tools weld and tear triangles that lie on each other): a reversed twin, normals
turned, for each triangle that covers a place lined in work/lining.npz. Shadow meshes stay as they are."""
import json, struct, sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; b = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); g = np.load(P / 'work/rig.npz'); L = np.load(P / 'work/lining.npz')['tri']; KS = 92.8 / 110; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); T = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def acc(i): a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = K[a['type']]; return np.ndarray((a['count'], k), t, bytes(B), v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
def add(x, like, mm=False):
    B.extend(b'\0' * (-len(B) % 4)); a = d['accessors'][like]; x = np.ascontiguousarray(x, T[a['componentType']]); d['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=x.nbytes)); B.extend(x.tobytes()); q = {k: a[k] for k in ('componentType', 'type', 'normalized') if k in a}; q |= dict(bufferView=len(d['bufferViews']) - 1, count=len(x))
    if mm: q |= dict(min=x.min(0).tolist(), max=x.max(0).tolist())
    d['accessors'].append(q); return len(d['accessors']) - 1
r = np.random.default_rng(0); W = r.dirichlet([1, 1, 1], 24); W = np.r_[W, [[1 / 3] * 3]]; un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); V = (g['v'] * KS) @ C.T; F0 = V[g['f']]; S = np.einsum('kc,fcx->fkx', W, F0); N0 = un(np.cross(F0[:, 1] - F0[:, 0], F0[:, 2] - F0[:, 0])); flag = np.zeros(len(F0), bool); flag[L] = 1; tree = cKDTree(np.c_[S.reshape(-1, 3), np.repeat(N0, len(W), 0) * .02])
part = np.array([str(x) for x in g['parts']])[g['part']][g['f'][:, 0]]; plate = np.array([(x.startswith(('Pauldron', 'Lame', 'Vambrace', 'Greave', 'Boot', 'Sleeve', 'Belt')) or x == 'Baldric') and 'spikes' not in x for x in part])      # far LODs: thin plates are lined whole
for m in d['meshes']:
    if 'Shadow' in m['name']: continue
    tot = tw = 0
    for p in m['primitives']:
        at = p['attributes']; X = acc(at['POSITION']).astype(float); I = acc(p['indices']).reshape(-1, 3).astype(int); t = X[I];
        nn = un(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); q = np.einsum('kc,fcx->fkx', W[-13:], t); _, ix = tree.query(np.c_[q.reshape(-1, 3), np.repeat(nn, 13, 0) * .02]); pick = flag[ix // len(W)].reshape(-1, 13).mean(1) > (.5 if m['name'] == 'M246' else .34);
        if m['name'][-1] in '23': pick |= plate[ix // len(W)].reshape(-1, 13).mean(1) > .5
        if m['name'][-1] in '23':      # the few locks of the far plume stand open; the feet are closed all round and need no lining
            near = lambda k: np.array([x.startswith(k) for x in part])[ix // len(W)].reshape(-1, 13).mean(1) > .5
            if m['name'][-1] == '3': pick |= near('Plume')
            pick &= ~(near(('Boot', 'Sole')) & (t[:, :, 1].max(1) < .13))
        wd = np.unique(X.round(5), axis=0, return_inverse=True)[1].reshape(-1)[I]; roll = lambda w: [tuple(np.roll(x, -x.argmin())) for x in w]; have = set(roll(wd)); pick &= np.array([x not in have for x in roll(wd[:, ::-1])])      # already back to back
        J = I[pick]; tot += len(I); tw += len(J)
        if not len(J): continue
        u, inv = np.unique(J, return_inverse=True); inv = inv.reshape(-1, 3)[:, ::-1] + len(X); new = {}
        for k, i in at.items(): x = acc(i); y = x[u]; y = -y if k == 'NORMAL' else y * np.array([1, 1, 1, -1]) if k == 'TANGENT' else y; new[k] = add(np.r_[x, y], i, k == 'POSITION')
        a = d['accessors'][p['indices']]; big = len(X) + len(u) > 65535; a = dict(a); p['attributes'] = new; idx = np.r_[I, inv].reshape(-1, 1)
        if big and a['componentType'] == 5123: d['accessors'].append(dict(componentType=5125, type='SCALAR')); p['indices'] = add(idx, len(d['accessors']) - 1)
        else: p['indices'] = add(idx, p['indices'])
    print(m['name'], tot, '+ lining', tw, '=', tot + tw)
B.extend(b'\0' * (-len(B) % 4)); d['buffers'][0]['byteLength'] = len(B); j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(sys.argv[2], 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + B)
