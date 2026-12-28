"""forearm_turn.py <glb>...: largest turn of each forearm and shin (parent joint to child joint, world space, relative to the hip) per 1/60 s in every clip.
A flipping elbow shows as a peak far above the neighbours; mm6_dwa1 has about 16 (Running) and 12 degrees (Sprint)."""
import json, struct, sys
import numpy as np
from pathlib import Path

def load(p):
    d = Path(p).read_bytes(); n = struct.unpack('<I', d[12:16])[0]; return json.loads(d[20:20+n]), d[28+n:]
def acc(j, b, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]
    t = {5126: 'f4', 5122: 'i2', 5120: 'i1', 5123: 'u2', 5121: 'u1'}[a['componentType']]; c = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    o = v.get('byteOffset', 0) + a.get('byteOffset', 0); w = np.dtype(t).itemsize * c; s = v.get('byteStride', w)
    r = np.stack([np.frombuffer(b, '<' + t, c, o + k * s) for k in range(a['count'])]).astype(float)
    return r / np.iinfo(t).max if a.get('normalized') else r
def mat(t, q, s):
    x, y, z, w = q / np.linalg.norm(q); m = np.eye(4)
    m[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]) * s
    m[:3, 3] = t; return m
def pick(names, *keys):
    for k in keys:
        for i, n in names.items():
            if n.lower().replace('.', '_') == k.lower(): return i
for p in sys.argv[1:]:
    j, b = load(p); N = j['nodes']; names = {i: n.get('name', '') for i, n in enumerate(N)}; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
    seg = {}
    for s in 'LR':
        for lab, a, c in (('arm', 'ForeArm', 'Hand'), ('arm', 'Forearm', 'Hand'), ('arm', 'LowerArm', 'Hand'), ('leg', 'Calf', 'Foot'), ('leg', 'Shin', 'Foot')):
            x, y = pick(names, f'B_{s}_{a}', f'{a}_{s}', f'{s}_{a}'), pick(names, f'B_{s}_{c}', f'{c}_{s}', f'{s}_{c}')
            if x is not None and y is not None: seg[f'{s} {lab}'] = (x, y)
    print(Path(p).name, {k: (names[x], names[y]) for k, (x, y) in seg.items()} or 'no joints found: ' + ' '.join(n for n in names.values() if n.startswith('B_'))[:900])
    if not seg: continue
    for an in j.get('animations', []):
        ch = {}; T = 0
        for c in an['channels']:
            if 'node' not in c['target']: continue
            s = an['samplers'][c['sampler']]; t = acc(j, b, s['input'])[:, 0]; ch[c['target']['node'], c['target']['path']] = (t, acc(j, b, s['output'])); T = max(T, t[-1])
        ts = np.arange(0, T + 1e-6, 1/60); pos = {k: [] for k in seg}
        for t in ts:
            memo = {}
            def val(i, path, d):
                if (i, path) not in ch: return np.array(N[i].get(path, d), float)
                tt, v = ch[i, path]; k = int(np.clip(np.searchsorted(tt, t, 'right') - 1, 0, max(len(tt) - 2, 0)))
                if len(tt) == 1: return v[0]
                f = np.clip((t - tt[k]) / (tt[k+1] - tt[k]), 0, 1); e = v[k+1]
                if path == 'rotation' and v[k] @ e < 0: e = -e
                return v[k] * (1 - f) + e * f
            def world(i):
                if i not in memo:
                    m = mat(val(i, 'translation', [0, 0, 0]), val(i, 'rotation', [0, 0, 0, 1]), val(i, 'scale', [1, 1, 1])); memo[i] = world(par[i]) @ m if i in par else m
                return memo[i]
            for k, (x, y) in seg.items():
                d = world(y)[:3, 3] - world(x)[:3, 3]; pos[k].append(d / np.linalg.norm(d))
        o = []
        for k, v in pos.items():
            v = np.array(v)
            if len(v) < 2: continue
            a = np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))); o.append(f'{k} {a.max():5.1f} at {ts[a.argmax()]:.2f}')
        print(f"  {an['name']:10s}", ' | '.join(o))
