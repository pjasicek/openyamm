"""work/c/M440.npz + rig + clips -> export/c/mm8_m440.glb (flat palette colours, no paint) and the club, for viewer and gates. Far levels are added when work/c/M440_LOD*.npz exist."""
import json, sys
from fit import *
from glblib import Glb
pal = json.loads((P / 'work/colors.json').read_text()); pal['Cord'] = '4e3122'; OUT = P / 'export/c'; OUT.mkdir(parents=True, exist_ok=True); cloth = np.load(P / 'work/c/cloth.npz')
def materials(d, grey):
    for k, val in pal.items(): c = [(x / 255) ** 2.2 for x in bytes.fromhex(val)] if not grey else [.30, .30, .30]; d['materials'].append(dict(name=k, pbrMetallicRoughness=dict(baseColorFactor=c + [1.], metallicFactor=0, roughnessFactor=.67)))
def mesh(g, d, name, q, skin):
    m = dict(name=name, primitives=[])
    for mat in np.unique(q['mat']):
        f = q['f'][q['mat'] == mat]; i, f = np.unique(f.ravel(), return_inverse=True); at = dict(POSITION=g.add(q['v'][i], 'VEC3', mm=True), NORMAL=g.add(unit(q['n'][i]), 'VEC3'))
        if skin: at.update(JOINTS_0=g.add(q['j'][i], 'VEC4', 5123), WEIGHTS_0=g.add(q['w'][i], 'VEC4'))
        m['primitives'].append(dict(attributes=at, indices=g.add(f, 'SCALAR', 5123 if len(i) < 65000 else 5125), material=list(pal).index(str(mat))))
    d['meshes'].append(m); return m
def build(src, out, prop=False, grey=False, anim=True):
    g = Glb.__new__(Glb); g.B = bytearray(); g.d = d = dict(asset={'version': '2.0'}, scenes=[{'nodes': [0] if prop else [0, 1]}], scene=0, nodes=[{'name': 'Club' if prop else 'M440', 'mesh': 0}], accessors=[], bufferViews=[], buffers=[{}], meshes=[], materials=[]); materials(d, grey)
    if not prop:
        bind = np.tile(np.eye(4), (len(J), 1, 1)); bind[:, :3, :3] = BINDR; bind[:, :3, 3] = BINDP; d['nodes'][0]['skin'] = 0
        for i, k in enumerate(J):
            m = bind[i] if not parent[k] else np.linalg.inv(bind[J.index(parent[k])]) @ bind[i]; node = dict(name=k, translation=m[:3, 3].tolist(), rotation=Rot.from_matrix(m[:3, :3]).as_quat().tolist()); kids = [j + 1 for j, x in enumerate(J) if parent[x] == k]
            if kids: node['children'] = kids
            d['nodes'].append(node)
        d['skins'] = [dict(joints=list(range(1, 1 + len(J))), skeleton=1, inverseBindMatrices=g.add(np.linalg.inv(bind).transpose(0, 2, 1), 'MAT4'))]; d['animations'] = []
        for role, t, p, r in clips() if anim else []:
            an = dict(name=role, samplers=[], channels=[]); d['animations'].append(an); tm = g.add(t, 'SCALAR', mm=True)
            def channel(i, path, val): an['channels'].append(dict(sampler=len(an['samplers']), target=dict(node=i + 1, path=path))); an['samplers'].append(dict(input=tm, output=g.add(val, 'VEC' + str(val.shape[1])), interpolation='LINEAR'))
            def quat(rel): q = Rot.from_matrix(rel).as_quat(); q[1:] *= np.cumprod(np.where((q[1:] * q[:-1]).sum(1) < 0, -1, 1))[:, None]; return q
            channel(0, 'translation', p[:, 0])
            for i, k in enumerate(J):
                if k.startswith('Skirt_'):
                    sh = k[6]; a = 'Death' if role == 'Dead' else role; n = [x for x in J if x.startswith('Skirt_' + sh)].index(k); q, T = cloth[f'{a}|{sh}|p'][:, n] / 1000, cloth[f'{a}|{sh}|r'][:, n]
                    if role == 'Dead': q, T = np.repeat(q[-1:], len(t), 0), np.repeat(T[-1:], len(t), 0)
                    channel(i, 'translation', q - rest['B_Pelvis']); channel(i, 'rotation', quat(T)); continue
                channel(i, 'rotation', quat(r[:, i] if not parent[k] else r[:, J.index(parent[k])].transpose(0, 2, 1) @ r[:, i]))
    label = 'Club' if prop else 'M440'; levels = [src] + [src.with_name(src.stem + s + '.npz') for s in ('_LOD1', '_LOD2', '_LOD3')]
    for s, f in zip(('', '_LOD1', '_LOD2', '_LOD3'), levels):
        if not f.exists(): continue
        q = dict(np.load(f)); 
        if 'vb' in q: q['v'] = q['vb'] / 1000
        if 'n' not in q: a, b, c = q['v'][q['f']].transpose(1, 0, 2); n = np.cross(b - a, c - a); q['n'] = np.zeros_like(q['v']); [np.add.at(q['n'], q['f'][:, k], n) for k in range(3)]
        mesh(g, d, label + s, q, not prop)
    if len(d['meshes']) > 1 and 'extras' not in d['meshes'][0]: d['meshes'][0]['extras'] = {'openyamm_lods': list(range(1, len(d['meshes'])))}
    g.write(out); print(out, 'joints', len(J), 'clips', len(d.get('animations', [])), 'meshes', len(d['meshes']))
if __name__ == '__main__': build(P / 'work/c/Club.npz', OUT / 'mm8_m440_club.glb', True); build(P / 'work/c/M440.npz', OUT / 'mm8_m440.glb')
