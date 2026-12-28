"""write(out, clips): GLB from work/claude/shape.npz; clips = {name: (times, Clip)}. Also <out>.tags.npy for the renderer. Own copy of the exporter of the Codex round, with the palette materials of the clay stage."""
from motion import *
from glblib import Glb
from ren import PAL
def write(out, clips, shape=W / 'shape.npz'):
    a = np.load(shape, allow_pickle=True); v, f, n, tags, mats = a['v'] * .001, a['f'], a['n'], a['tags'].astype(str), a['mats'].astype(str); bones = a['bones'].item(); names = list(bones); par = {k: q for k, (q, x) in bones.items()}; bind = {k: np.array(x, float) for k, (q, x) in bones.items()}; ix = {k: i for i, k in enumerate(names)}; j = np.zeros((len(v), 4), 'u2'); w = np.zeros((len(v), 4))
    for i, d in enumerate(a['w']):
        for t, (k, x) in enumerate(d.items()): j[i, t] = ix[k]; w[i, t] = x
    g = Glb.__new__(Glb); g.B = bytearray(); g.d = d = dict(asset=dict(version='2.0', generator='OpenYAMM / numpy'), buffers=[{}], accessors=[], bufferViews=[], scenes=[dict(nodes=[0, len(names)])], scene=0, nodes=[], meshes=[], materials=[], animations=[]); arm = []
    for k in names:
        arm.append(dict(name=k, translation=((bind[k] - bind.get(par[k], 0)) * .001).tolist()))
        if par[k]: arm[ix[par[k]]].setdefault('children', []).append(ix[k])
    ib = np.tile(np.eye(4), (len(names), 1, 1)); ib[:, 3, :3] = -np.array(list(bind.values())) * .001; d['skins'] = [dict(joints=list(range(len(names))), inverseBindMatrices=g.add(ib, 'MAT4'), skeleton=0)]; d['nodes'] = arm + [dict(name='Dwarf', mesh=0, skin=0)]; prim, order = [], []
    for m in [m for m in PAL if (mats == m).any()]:
        i = np.flatnonzero(mats == m); order.extend(i); q = f[mats[f[:, 0]] == m]; d['materials'].append(dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=[*((np.frombuffer(bytes.fromhex(PAL[m]), 'u1') / 255.) ** 2.2).tolist(), 1], metallicFactor=0, roughnessFactor=.84))); prim.append(dict(attributes=dict(POSITION=g.add(v[i], 'VEC3', mm=True), NORMAL=g.add(n[i], 'VEC3'), JOINTS_0=g.add(j[i], 'VEC4', 5123), WEIGHTS_0=g.add(w[i], 'VEC4')), material=len(d['materials']) - 1, indices=g.add(np.searchsorted(i, q).ravel(), 'SCALAR', 5123)))
    d['meshes'] = [dict(name='Dwarf', primitives=prim)]; np.save(str(out) + '.tags.npy', tags[order])
    for c, (t, C) in clips.items():
        ti = g.add(np.asarray(t, float)[:, None], 'SCALAR', mm=True); an = dict(name=c, samplers=[], channels=[])
        for i, k in enumerate(names):
            q = par[k]; R = T_(C.R[q]) @ C.R[k] if q else C.R[k]; x = np.einsum('nba,nb->na', C.R[q], C.p[k] - C.p[q]) if q else C.p[k]; r = Ro.from_matrix(R).as_quat()
            for u in range(1, len(r)):
                if r[u] @ r[u - 1] < 0: r[u] *= -1
            for key, arr, kind in (('rotation', r, 'VEC4'), ('translation', x * .001, 'VEC3')):
                if key == 'translation' and np.allclose(arr, arm[i]['translation'], atol=1e-6): continue
                an['channels'].append(dict(sampler=len(an['samplers']), target=dict(node=i, path=key))); an['samplers'].append(dict(input=ti, output=g.add(arr, kind), interpolation='LINEAR'))
        d['animations'].append(an)
    g.write(Path(out)); print(out, len(f), 'triangles', len(names), 'joints', list(clips), '' if len(f) <= 12000 else 'OVER THE LIMIT'); assert len(names) <= 110
