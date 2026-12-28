"""leadg_flips.py <model.glb> [degrees=60]: every bone that turns more than <degrees> in the world from one key to the
next, and more than that against its parent. A foot, hand or finger that turns half round in one frame shows up here."""
import sys, numpy as np, pygltflib
g = pygltflib.GLTF2().load(sys.argv[1]); b = g.binary_blob(); lim = float(sys.argv[2]) if len(sys.argv) > 2 else 60.
def acc(i):
    a = g.accessors[i]; v = g.bufferViews[a.bufferView]; n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a.type]
    if a.componentType != 5126: raise SystemExit('component type %s not handled' % a.componentType)
    s = v.byteStride or 4*n; o = (v.byteOffset or 0) + (a.byteOffset or 0)
    return np.stack([np.frombuffer(b, np.float32, n, o + k*s) for k in range(a.count)])
def mul(x, y):
    ax, ay, az, aw = x.T; bx, by, bz, bw = y.T
    return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz], 1)
par = {c: i for i, n in enumerate(g.nodes) for c in (n.children or [])}
joints = sorted({j for s in g.skins for j in s.joints}); bad = 0
for an in g.animations:
    rot = {c.target.node: acc(an.samplers[c.sampler].output) for c in an.channels if c.target.path == 'rotation'}
    if not rot: continue
    N = max(len(v) for v in rot.values()); world = {}
    def loc(n):
        r = rot.get(n)
        if r is None or len(r) < N: r = np.repeat((r[:1] if r is not None else np.array([g.nodes[n].rotation or [0, 0, 0, 1.]])), N, 0)
        return r / np.linalg.norm(r, axis=1, keepdims=True)
    def wor(n):
        if n not in world: world[n] = loc(n) if n not in par else mul(wor(par[n]), loc(n))
        return world[n]
    for j in joints:
        for kind, q in (('world', wor(j)), ('parent', loc(j))):
            d = 2*np.degrees(np.arccos(np.clip(np.abs((q[:-1]*q[1:]).sum(1)), 0, 1)))
            hit = [(int(t), int(round(d[t]))) for t in np.where(d > lim)[0]]
            if hit: bad += 1; print(f'{an.name:9s} {g.nodes[j].name:28s} {kind:6s} (from frame, degrees) {hit}')
print('clips', len(g.animations), 'bones', len(joints), 'lines over %g degrees:' % lim, bad)
