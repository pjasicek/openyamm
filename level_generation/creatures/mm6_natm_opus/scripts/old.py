"""Reads the installed model (the accepted face): writes work/old/old.npz (rest mesh in our axes, colours sampled per corner, joints) and measures. Read only."""
import sys, io, json
from geo import *
from glblib import Glb
from PIL import Image
R = P.parents[2]; C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
def load(path, mesh=None):
    g = Glb(path); k = g.skinned_mesh() if mesh is None else mesh; out = []
    img = {}
    def tex(i):
        if i not in img:
            t = g.d['images'][i]; v = g.d['bufferViews'][t['bufferView']]; img[i] = np.asarray(Image.open(io.BytesIO(bytes(g.B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]))).convert('RGB')) / 255.
        return img[i]
    for p in g.d['meshes'][k]['primitives']:
        a = p['attributes']; V = g.acc(a['POSITION']).astype(float) @ C.T; F = g.acc(p['indices']).reshape(-1, 3).astype(int); UV = g.acc(a['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in a else None; m = g.d['materials'][p['material']]; q = m.get('pbrMetallicRoughness', {}); print(k, len(F), m['name'], q.keys())
        T = tex(g.d['textures'][q['baseColorTexture']['index']]['source']) if 'baseColorTexture' in q else None; out.append((V, F, UV, T, g.acc(a['JOINTS_0']).astype(int) if 'JOINTS_0' in a else None, g.acc(a['WEIGHTS_0']).astype(float) if 'WEIGHTS_0' in a else None))
    return g, out
if __name__ == '__main__':
    g, ps = load(R / 'assets_source/worlds/mm6/models/mm6_natm.glb'); print([n.get('name') for n in g.d['nodes']]); print([(m['name'], len(m['primitives'])) for m in g.d['meshes']]); print([(a['name'], round(g.end(a['name']), 3)) for a in g.d['animations']])
    N = g.d['nodes']; sk = g.d['skins'][0]; IB = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); B = np.linalg.inv(IB); J = {N[j]['name']: C @ B[i, :3, 3] for i, j in enumerate(sk['joints'])}
    for k, x in J.items(): print(k, x.round(3), end='; ')
    V, F, UV, T, JO, W = ps[0]; print('\n', V.min(0), V.max(0), T.shape); im = T; h, w = im.shape[:2]; c = im[np.clip((UV[:, 1] * h).astype(int), 0, h - 1), np.clip((UV[:, 0] * w).astype(int), 0, w - 1)]
    jn = [N[j]['name'] for j in sk['joints']]; hd = W * (np.isin(np.array(jn)[JO], ['B_Head', 'B_Neck'])); np.savez_compressed(P / 'work/old/old.npz', v=V, f=F, uv=UV, tex=(im * 255).astype('u1'), hw=hd.sum(1), jn=np.array(jn), jo=JO, w=W, jp=np.array([J[x] for x in jn]))
