"""Quick check of an exported creature GLB, before it is cooked: check_glb.py <glb> [...]. Run it with claude_shared/gltf_venv/bin/python or any
python3 with numpy. Seconds per file. FAIL lines must be fixed (the engine refuses or draws them wrong), LOOK lines need a look.
Written after the Astra review of 2026-12-22 found zero-length normals in a textured LOD0."""
import json, struct, sys, numpy as np
T = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}; K = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16); fail = 0
for path in sys.argv[1:]:
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = K[a['type']]
        return np.ndarray((a['count'], k), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).copy()
    def say(level, text):
        global fail
        fail += level == 'FAIL'; print(f'  {level} {text}')
    print(path)
    for m in d['meshes']:
        tris = 0
        for k, p in enumerate(m['primitives']):
            q = p['attributes']; P = acc(q['POSITION']); F = acc(p['indices']).reshape(-1, 3).astype(int); tris += len(F); w = f"{m['name']}[{k}]"
            if not np.isfinite(P).all(): say('FAIL', f'{w}: positions that are not numbers')
            if 'NORMAL' in q:
                l = np.linalg.norm(acc(q['NORMAL']), axis=1); bad = np.flatnonzero(~np.isfinite(l) | (abs(l - 1) > .02))
                if len(bad): say('FAIL', f'{w}: {len(bad)} normals not of length 1, vertices {bad[:6].tolist()} at {P[bad[:2]].round(3).tolist()}')
            if 'TEXCOORD_0' in q and not np.isfinite(acc(q['TEXCOORD_0'])).all(): say('FAIL', f'{w}: UVs that are not numbers')
            if 'WEIGHTS_0' in q:
                g = sum((lambda x: x / (255 if x.max() > 1.5 else 1))(acc(q[k]).astype(float)).sum(1) for k in q if k.startswith('WEIGHTS_')); e = abs(g - 1) > .001
                if e.any(): say('FAIL', f'{w}: {int(e.sum())} vertices whose weights do not add up to 1')
            pos = np.unique(P.round(6), axis=0, return_inverse=True)[1].reshape(-1)[F]
            deg = (pos[:, 0] == pos[:, 1]) | (pos[:, 1] == pos[:, 2]) | (pos[:, 0] == pos[:, 2])
            if deg.any(): say('LOOK', f'{w}: {int(deg.sum())} triangles without area')
            roll = np.array([np.roll(t, -t.argmin()) for t in pos]); dup = len(roll) - len(np.unique(roll, axis=0))
            if dup: say('LOOK', f'{w}: {dup} faces doubled with the same winding (flicker); a lining has the opposite one and is not counted')
            par = np.arange(pos.max() + 1)
            def find(x):
                while par[x] != x: par[x] = par[par[x]]; x = par[x]
                return x
            for t in pos: r = find(t[0]); par[find(t[1])] = r; par[find(t[2])] = r
            c = np.unique([find(t[0]) for t in pos], return_counts=True); small = [int(x) for x in c[1] if x < 4]
            if small and 'LOD' not in m['name']: say('LOOK', f'{w}: {len(small)} loose fragments of 1-3 triangles')
        print(f"  {m['name']}: {tris} triangles, {len(m['primitives'])} primitives")
    A = d.get('animations', []); print('  clips:', ', '.join(f"{x['name']} {max(float(acc(s['input']).max()) for s in x['samplers']):.2f}s" for x in A) or 'none')
print('RESULT', f'{fail} FAIL' if fail else 'no FAIL'); sys.exit(bool(fail))
