"""LOD0 from work/frozen with the maps of work/maps: export.py [out.glb, default work/lod0_base.glb]. Body node `Soldier` with the materials M222 (body, cloth tiers) and M222Head (hair tiers), 61 joints and the scimitar's joint `Sword`
under the right hand, nine clips with their real seconds."""
import sys
from scipy.spatial.transform import Rotation
from glbw import *
from film import sword_frame as spear_frame
P = Path(__file__).resolve().parents[1]; NAME = dict(stand='Standing', walk='Walking', run='Running', sprint='Sprint', attack='Attack', hit='Hit', fidget='Fidget', death='Death', dead='Dead'); nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
def quat(M): q = Rotation.from_matrix(M).as_quat(); s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1; q[1:] *= np.cumprod(s)[:, None]; return q
def build(out, maps=P / 'work/maps'):
    g = np.load(P / 'work/frozen/rig.npz'); c = dict(np.load(P / 'work/frozen/clips.npz')); N = [str(x) for x in g['joints']]; hand = N.index('B_R_Hand'); names = N + ['Sword']; par = [int(x) for x in g['parent']] + [hand]; J = len(names); Rb = np.tile(np.eye(3), (J, 1, 1)); Hb = np.vstack([g['head'], g['head'][hand]]); G = Glb(); d = G.d; turn = lambda R: np.einsum('ab,...bc,dc->...ad', C, R, C)
    def local(R, p):
        lr, lp = R.copy(), p.copy()
        for j in range(J):
            if par[j] >= 0: k = par[j]; lr[:, j] = np.einsum('fba,fbc->fac', R[:, k], R[:, j]); lp[:, j] = np.einsum('fba,fb->fa', R[:, k], p[:, j] - p[:, k])
        return lr, lp
    lr, lp = local(Rb[None], (Hb @ C.T)[None])
    for j in range(J): d['nodes'].append(dict(name=names[j], translation=lp[0, j].tolist(), rotation=[0, 0, 0, 1.]))
    for j in range(J):
        ch = [k for k in range(J) if par[k] == j]
        if ch: d['nodes'][j]['children'] = ch
    ib = np.tile(np.eye(4), (J, 1, 1)); ib[:, :3, 3] = -(Hb @ C.T); d['skins'].append(dict(name='SoldierRig', joints=list(range(J)), skeleton=0, inverseBindMatrices=G.acc(ib.transpose(0, 2, 1).reshape(J, 16), 'MAT4'))); pr = []; q = {s: np.load(P / f'work/frozen/geo_{s}.npz') for s in ('Body', 'Head')}
    for mat, s, stem in (('M222', 'Body', 'm222'), ('M222Head', 'Head', 'm222_head')):
        m = np.ones(len(q[s]['f']), bool); pr.append(G.prim(g['V'], q[s]['f'][m], q[s]['n'][m], q[s]['uv'][m] * [1, -1] + [0, 1], G.mat(mat, maps, stem), g['W'])); print(mat, int(m.sum()), 'triangles', d['accessors'][pr[-1]['attributes']['POSITION']]['count'], 'vertices')
    b = len(d['nodes']); d['meshes'].append(dict(name='Soldier', primitives=pr)); d['nodes'].append(dict(name='Soldier', mesh=0, skin=0)); d['nodes'].append(dict(name='SoldierRoot', children=[0, b])); d['scenes'].append(dict(name='Scene', nodes=[b + 1]))
    for k, name in NAME.items():
        n = len(c[k + '|t']); sf = [spear_frame(c, k, f) for f in range(n)]; R = np.concatenate([c[k + '|R'], np.array([m for _, m in sf])[:, None]], 1); p = np.concatenate([c[k + '|p'], np.array([o for o, _ in sf])[:, None]], 1); r, t = local(turn(R), p @ C.T); T = G.acc(c[k + '|t'], 'SCALAR', mm=True); a = dict(name=name, channels=[], samplers=[])
        for j in range(J):
            for path, val, typ in (('rotation', quat(r[:, j]), 'VEC4'), ('translation', t[:, j], 'VEC3')):
                if path == 'translation' and j and names[j] != 'Sword' and np.abs(val - lp[0, j]).max() < 2e-5: continue
                a['samplers'].append(dict(input=T, output=G.acc(val, typ), interpolation='LINEAR')); a['channels'].append(dict(sampler=len(a['samplers']) - 1, target=dict(node=j, path=path)))
        d['animations'].append(a); print(name, n, 'frames', round(float(c[k + '|t'][-1]), 3), 's')
    if out: G.write(out)
    return G
def skeleton_glb(): """rig and clips without a mesh, for lods.py"""; G = build(None); G.d['meshes'] = [dict(name='Soldier', primitives=[])]; return G
if __name__ == '__main__': build(Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/lod0_base.glb')
