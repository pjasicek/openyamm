"""hands_beside.py <out.png>: the gripping hands of three accepted or own models in Standing, same scale relative to body height: dwarf mm6_dwa1, mm8_m456, this goblin"""
from geo import *
import importlib.util, sys
C = P.parent; sp = importlib.util.spec_from_file_location('fkx', C / 'mm7_m398_opus/scripts/gates/fk.py'); fk = importlib.util.module_from_spec(sp); sp.loader.exec_module(fk); cells = []
def load(p, clip):
    g = fk.G('x', str(p)); _, W = g.world(clip); V, F, o = [], [], 0; best = None
    for i, n in enumerate(g.n):
        if 'mesh' not in n or 'skin' not in n: continue
        nm = n.get('name', '')
        if any(q in nm for q in ('LOD1', 'LOD2', 'LOD3', 'lod1', 'lod2', 'lod3')): continue
        sk = g.j['skins'][n['skin']]; IB = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); M = np.stack([W[g.n[k]['name']][0] for k in sk['joints']]) @ IB
        for q in g.j['meshes'][n['mesh']]['primitives']:
            a = q['attributes']; v = g.acc(a['POSITION']).astype(float); j, w = g.acc(a['JOINTS_0']).astype(int), g.acc(a['WEIGHTS_0']).astype(float); w /= w.sum(1, keepdims=True); f = g.acc(q['indices']).reshape(-1, 3).astype(int); V.append(np.einsum('vk,vkij,vj->vi', w, M[j], np.c_[v, np.ones(len(v))])[:, :3]); F.append(f + o); o += len(v)
    V = np.vstack(V); V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); return V, np.vstack(F), {k: np.array([m[0, 0, 3], -m[0, 2, 3], m[0, 1, 3]]) for k, m in W.items() if k}
for p in (C / 'mm6_dwa1_opus/export/mm6_dwa1.glb', C / 'mm8_m456_opus/export/mm8_m456_opus.glb', P / 'export/mm7_7m452.glb'):
    V, F, J = load(p, 'Standing'); H = np.ptp(V[:, 2]) if '7m452' not in p.name else 1.75; print(p.name, round(float(H), 2), len(F), [k for k in J if 'Hand' in k][:4]); c = np.full((len(F), 3), .56)
    for s in 'LR':
        h = J.get(f'B_{s}_Hand')
        for az in (0, 90 if s == 'L' else 270): cells.append(view(V, F, c, az, 10, tuple(h), .19 * H, 460, wh=1., persp=1.3))
sheet(cells, 4, sys.argv[1])
