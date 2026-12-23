"""poses.py <glb> <out.glb> <spec.json>: adds constant clips P_<name> (one frozen frame of a clip each) to a copy, for bench.py. spec: {name: [clip, second]}; second "wide" = the frame in
which the joints reach furthest, "mid"/"end" = half / last. The clips stay out of every deliverable."""
import json, struct, sys; from pathlib import Path; import numpy as np
raw = Path(sys.argv[1]).read_bytes(); n = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20 + n]); b = bytearray(raw[28 + n:]); NC = dict(SCALAR=1, VEC3=3, VEC4=4, MAT4=16)
def read(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and 'byteStride' not in v; return np.frombuffer(bytes(b[v.get('byteOffset', 0) + a.get('byteOffset', 0):][:a['count'] * NC[a['type']] * 4]), '<f4').reshape(-1, NC[a['type']]).copy()
def add(x, ty):
    b.extend(bytes(-len(b) % 4)); x = np.asarray(x, '<f4'); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=x.nbytes)); b.extend(x.tobytes()); doc['accessors'].append(dict(bufferView=len(doc['bufferViews']) - 1, componentType=5126, count=len(x), type=ty, min=x.min(0).tolist(), max=x.max(0).tolist())); return len(doc['accessors']) - 1
def qm(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
par = {c: i for i, x in enumerate(doc['nodes']) for c in x.get('children', [])}; cache = {}
def rd(i):
    if i not in cache: cache[i] = read(i)
    return cache[i]
def reach(an, t):
    L = {i: [np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float)] for i, x in enumerate(doc['nodes'])}
    for c in an['channels']:
        s = an['samplers'][c['sampler']]; ti = rd(s['input'])[:, 0]; v = rd(s['output']); p = c['target']['path']
        if p in ('translation', 'rotation'): L[c['target']['node']][p == 'rotation'] = v[min(np.searchsorted(ti, t - 1e-4), len(ti) - 1)].astype(float)
    M = {}
    def w(i):
        if i not in M: m = np.eye(4); m[:3, :3] = qm(L[i][1]); m[:3, 3] = L[i][0]; M[i] = w(par[i]) @ m if i in par else m
        return M[i]
    q = np.array([w(j)[:3, 3] for j in doc['skins'][0]['joints']]); return np.linalg.norm(q[:, [0, 2]].max(0) - q[:, [0, 2]].min(0))
A = {a['name']: a for a in doc['animations']}; time = add([[0.], [1.]], 'SCALAR')
for name, (clip, sec) in json.loads(Path(sys.argv[3]).read_text()).items():
    an = A[clip]; T = rd(an['samplers'][0]['input'])[:, 0]; end = T[-1]
    if sec == 'wide': sec = float(T[np.argmax([reach(an, t) for t in T])])
    sec = {'mid': end / 2, 'end': end}.get(sec, sec); out = []
    for s in an['samplers']: t, x = rd(s['input'])[:, 0], rd(s['output']); q = x[min(np.searchsorted(t, sec - 1e-4), len(x) - 1)]; out.append(dict(input=time, output=add([q, q], doc['accessors'][s['output']]['type']), interpolation='LINEAR'))
    doc['animations'].append(dict(name='P_' + name, samplers=out, channels=json.loads(json.dumps(an['channels'])))); print(name, clip, round(float(sec), 3), 'of', round(float(end), 3))
b.extend(bytes(-len(b) % 4)); doc['buffers'][0]['byteLength'] = len(b); j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
Path(sys.argv[2]).write_bytes(struct.pack('<III', 0x46546c67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4e4f534a) + j + struct.pack('<II', len(b), 0x4e4942) + b)
