"""Small GLB reader and writer for the reduction tools: accessors, one-pose clips, LOD grafts."""
import copy, json, struct; import numpy as np
T = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16); C = {'f': 5126}
def qm(q):
    q = q / np.linalg.norm(q, axis=-1, keepdims=True); x, y, z, w = np.moveaxis(q, -1, 0); return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
class Glb:
    def __init__(s, path): b = open(path, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; s.d = json.loads(b[20:20 + n]); s.b = bytearray(b[28 + n:]); s.d.setdefault('images', [])
    def acc(s, i):
        q = s.d['accessors'][i]; v = s.d['bufferViews'][q['bufferView']]; t = np.dtype(T[q['componentType']]); k = K[q['type']]; o = v.get('byteOffset', 0) + q.get('byteOffset', 0); st = v.get('byteStride', t.itemsize * k); return np.ndarray((q['count'], k), t, bytes(s.b[o:o + st * q['count'] + 16]).ljust(st * q['count'] + 16, b'\0'), 0, (st, t.itemsize)).copy()
    def view(s, raw): s.b.extend(b'\0' * (-len(s.b) % 4)); s.d['bufferViews'].append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(raw))); s.b.extend(raw); return len(s.d['bufferViews']) - 1
    def add(s, x, typ, ct=5126, mm=False):
        x = np.asarray(x).astype(T[ct]); x = x.reshape(len(x), -1); q = dict(componentType=ct, count=len(x), type=typ)
        if mm: q.update(min=x.min(0).tolist(), max=x.max(0).tolist())
        w = x.shape[1] * x.dtype.itemsize; pad = -w % 4 if typ != 'SCALAR' else 0; raw = np.concatenate([x.view('u1').reshape(len(x), -1), np.zeros((len(x), pad), 'u1')], 1).tobytes(); v = s.view(raw)
        if pad: s.d['bufferViews'][v]['byteStride'] = w + pad
        q['bufferView'] = v; s.d['accessors'].append(q); return len(s.d['accessors']) - 1
    def save(s, path):
        s.b.extend(b'\0' * (-len(s.b) % 4)); s.d['buffers'][0]['byteLength'] = len(s.b); j = json.dumps(s.d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(s.b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(s.b), b'BIN\0') + s.b)
    def node(s): return next(x for x in s.d['nodes'] if 'mesh' in x and 'skin' in x)
    def base(s): return s.d['meshes'][s.node()['mesh']]
    def lod(s, k, shadow=False): e = s.base()['extras']; return s.d['meshes'][e['openyamm_shadow_lods'][k] if shadow else ([s.node()['mesh']] + e['openyamm_lods'])[k]]
    def tris(s, k, shadow=False): return sum(s.d['accessors'][p['indices']]['count'] // 3 for p in s.lod(k, shadow)['primitives'])
    def geo(s, mesh):
        """positions, triangles, joints, weights, primitive and triangle number of every face, of one mesh"""
        P, F, J, W, own, o = [], [], [], [], [], 0
        for k, p in enumerate(mesh['primitives']):
            q = p['attributes']; v = s.acc(q['POSITION']); f = s.acc(p['indices']).reshape(-1, 3).astype(int); w = s.acc(q['WEIGHTS_0']).astype(float); P.append(v); F.append(f + o); J.append(s.acc(q['JOINTS_0']).astype(int)); W.append(w / w.sum(1)[:, None]); own += [(k, i) for i in range(len(f))]; o += len(v)
        return *map(np.concatenate, (P, F, J, W)), np.array(own)
    def pose(s, clip, t):
        """joint matrices times inverse bind of a clip at second t"""
        an = next(x for x in s.d['animations'] if x['name'] == clip); N = s.d['nodes']; L = [[np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float)] for x in N]; par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; sk = s.d['skins'][0]; M = {}
        for c in an['channels']:
            q = an['samplers'][c['sampler']]; ti = s.acc(q['input'])[:, 0]; k = min(np.searchsorted(ti, t - 1e-4), len(ti) - 1); p = c['target']['path']
            if p in ('translation', 'rotation'): L[c['target']['node']][p == 'rotation'] = s.acc(q['output'])[k].astype(float)
        def w(i):
            if i not in M: m = np.eye(4); m[:3, :3] = qm(L[i][1]); m[:3, 3] = L[i][0]; M[i] = w(par[i]) @ m if i in par else m
            return M[i]
        return np.array([w(j) for j in sk['joints']]) @ s.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    def end(s, clip): an = next(x for x in s.d['animations'] if x['name'] == clip); return max(float(s.acc(q['input']).max()) for q in an['samplers'])
    def freeze(s, clip, sec, name):
        """adds a one-pose clip; returns the diameter of the engine's bounds in that pose (modelPoseBounds: boxes of the vertices of each joint)"""
        sec = s.end(clip) * -sec if sec < 0 else sec; an = next(x for x in s.d['animations'] if x['name'] == clip); tm = s.add([[0.], [1.]], 'SCALAR', mm=True); sm = []
        for q in an['samplers']: t = s.acc(q['input'])[:, 0]; x = s.acc(q['output']); y = x[min(np.searchsorted(t, sec - 1e-4), len(x) - 1)]; sm.append(dict(input=tm, output=s.add([y, y], s.d['accessors'][q['output']]['type']), interpolation='LINEAR'))
        s.d['animations'].append(dict(name=name, samplers=sm, channels=copy.deepcopy(an['channels']))); M = s.pose(clip, sec); P, F, J, W, _ = s.geo(s.base()); lo, hi = np.full(3, 9e9), np.full(3, -9e9)
        for j in range(len(M)):
            v = P[((J == j) & (W > 0)).any(1)]
            if len(v): a, b = v.min(0), v.max(0); q = np.array([[(a, b)[i >> k & 1][k] for k in range(3)] for i in range(8)]) @ M[j][:3, :3].T + M[j][:3, 3]; lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
        return float(np.linalg.norm(hi - lo))
    def only_shadow(s, k): e = s.base()['extras']; e['openyamm_shadow_lods'] = [e['openyamm_shadow_lods'][k]] * 4
    def name(s, i): return s.d['materials'][i]['name']
    def take(s, o, k, shadow=False, frm=None, colour=False):
        """level k of Glb o replaces this one's: geometry, and the materials of its own with their maps (LOD2-3); shadow: the shadow copy"""
        src, dst = o.lod(k if frm is None else frm, shadow and not colour), s.lod(k, shadow); mats = {s.name(i): i for i in range(len(s.d['materials']))}; done = {}
        def copy_acc(i):
            q = o.d['accessors'][i]; return s.add(o.acc(i), q['type'], q['componentType'], 'min' in q)
        def tex(t):
            if t is None: return None
            r = copy.deepcopy(o.d['textures'][t['index']]); im = o.d['images'][r['source']]; v = o.d['bufferViews'][im['bufferView']]; key = ('im', r['source'])
            if key not in done: b = v.get('byteOffset', 0); s.d['images'].append(dict(im, bufferView=s.view(bytes(o.b[b:b + v['byteLength']])))); done[key] = len(s.d['images']) - 1
            r['source'] = done[key]; s.d['textures'].append(r); return dict(t, index=len(s.d['textures']) - 1)
        def walk(x):
            if isinstance(x, dict): return tex(x) if 'index' in x else {a: walk(b) for a, b in x.items()}
            return [walk(y) for y in x] if isinstance(x, list) else x
        def mat(i):
            n = o.name(i)
            if i not in done:
                if n.endswith(f'LOD{k}'): j = mats.get(n, len(s.d['materials'])); s.d['materials'][j:j + 1] = [walk(copy.deepcopy(o.d['materials'][i]))]; done[i] = j
                else: done[i] = mats[n]
            return done[i]
        out = []
        for p in src['primitives']:
            q = dict(copy.deepcopy(p), attributes={a: copy_acc(i) for a, i in p['attributes'].items()}, indices=copy_acc(p['indices']), material=mats[o.name(p['material'])] if shadow else mat(p['material'])); e = q.get('extensions', {}).get('KHR_materials_variants')
            for m in e['mappings'] if e else []: m['material'] = mats[o.name(m['material'])] if shadow else mat(m['material'])
            out.append(q)
        dst['primitives'] = out
    def merged(s, o, m, k):
        """shadow level k from the colour mesh of level m of Glb o: one primitive, without the turned copies"""
        ps = o.lod(m)['primitives']; dst = s.lod(k, True)['primitives'][0]; key = list(dst['attributes']); A = {a: np.concatenate([o.acc(p['attributes'][a]) for p in ps]) for a in key}; F = []; n = 0
        for p in ps: F.append(o.acc(p['indices']).reshape(-1, 3).astype(int) + n); n += o.d['accessors'][p['attributes']['POSITION']]['count']
        F = np.concatenate(F); _, T_ = np.unique(np.round(A['POSITION'], 6), axis=0, return_inverse=True); q = np.sort(T_.ravel()[F], 1); _, first = np.unique(q, axis=0, return_index=True); F = F[np.sort(first)]; vs, inv = np.unique(F, return_inverse=True)
        dst['attributes'] = {a: s.add(A[a][vs], o.d['accessors'][ps[0]['attributes'][a]]['type'], o.d['accessors'][ps[0]['attributes'][a]]['componentType'], a == 'POSITION') for a in key}; dst['indices'] = s.add(inv.reshape(-1, 1), 'SCALAR', 5123)
    def compact(s):
        """drops maps, accessors and bytes nothing points at"""
        d = s.d
        def refs(x, key, out):
            if isinstance(x, dict):
                for a, b in x.items():
                    if key(a, x): out.append((x, a))
                    else: refs(b, key, out)
            elif isinstance(x, list): [refs(y, key, out) for y in x]
            return out
        def keep(name, holders):
            used = sorted({h[a] for h, a in holders}); new = {u: i for i, u in enumerate(used)}; d[name] = [d[name][u] for u in used]
            for h, a in holders: h[a] = new[h[a]]
        def region(x, out):          # texture references anywhere in a material, extras included
            if isinstance(x, dict):
                if 'index' in x and set(x) <= {'index', 'texCoord', 'scale', 'strength', 'extensions'}: out.append((x, 'index'))
                else: [region(y, out) for y in x.values()]
            elif isinstance(x, list): [region(y, out) for y in x]
            return out
        ex = [m for m in d['materials']]; keep('textures', region(ex, [])); keep('images', [(t, 'source') for t in d['textures']])
        h = [(p, 'indices') for m in d['meshes'] for p in m['primitives']] + [(p['attributes'], a) for m in d['meshes'] for p in m['primitives'] for a in p['attributes']] + [(q, a) for x in d['animations'] for q in x['samplers'] for a in ('input', 'output')] + [(k, 'inverseBindMatrices') for k in d['skins']]; keep('accessors', h); old = s.b; s.b = bytearray(); new = {}
        for x in d['accessors'] + d['images']:
            v = x['bufferView']
            if v not in new: w = d['bufferViews'][v]; o = w.get('byteOffset', 0); s.b.extend(b'\0' * (-len(s.b) % 4)); new[v] = (len(new), dict(w, byteOffset=len(s.b))); s.b.extend(old[o:o + w['byteLength']])
            x['bufferView'] = new[v][0]
        d['bufferViews'] = [v for _, v in sorted(new.values(), key=lambda q: q[0])]
