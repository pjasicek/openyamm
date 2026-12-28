"""export_far.py [file, default export/mm8_m628.glb]: hangs the far levels (work/reduce) onto the painted file of paint.sh: openyamm_lods (LOD1 to LOD3, each one mesh with one texture set of its own and all three colours) and openyamm_shadow_lods (four light copies for the shadow map).
LOD0, skeleton, clips and LOD0's textures are not touched: everything is added behind them. Also work/reduce/lod<n>.glb: every far level alone on the full rig, for the gates. After mm6_ske_opus."""
import json, struct, sys
import numpy as np
from pathlib import Path
import glbw
P = Path(__file__).resolve().parents[1]; O = P / 'work/reduce'; V = 'ABC'
def load(f):
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; G = glbw.Glb('x'); G.d = json.loads(b[20:20 + n]); G.b = bytearray(b[28 + n:]); G.b = G.b[:G.d['buffers'][0]['byteLength']]; return G
def tex(G, f):
    d = G.d; k = G.__dict__.setdefault('seen', {})
    if f not in k: b = (O / 'maps' / f).read_bytes(); G.b.extend(b'\0' * (-len(G.b) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(G.b), byteLength=len(b))); G.b.extend(b); d['images'].append(dict(name='m628_far_' + f[:-4], mimeType='image/png', bufferView=len(d['bufferViews']) - 1)); d['textures'].append(dict(source=len(d['images']) - 1, sampler=0)); k[f] = len(d['textures']) - 1
    return dict(index=k[f])
def skins(G, name, l):
    first = len(G.d['materials']); lod0 = {m['name']: m for m in G.d['materials']}
    for v in V:
        m = dict(name=f'{name}_{v}_LOD{l}', pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1, baseColorTexture=tex(G, f'{l}_basecolor.png'), metallicRoughnessTexture=tex(G, f'{l}_orm.png')), doubleSided=True, extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0, openyamm_region_mask=tex(G, f'{l}_mask.png'), openyamm_region_ramps=lod0[f'M628_{v}']['extras']['openyamm_region_ramps']))
        if (O / f'maps/{l}_normal.png').exists(): m['normalTexture'] = tex(G, f'{l}_normal.png')
        G.d['materials'].append(m)
    return first
def mesh(G, l, mat, axes, skin, name, variants=True):
    z = np.load(O / f'geo_{l}.npz'); f, n = z['f'], z['n'].reshape(-1, 3); uv = np.load(O / f'uv_{l}.npz')['uv'].reshape(-1, 2) * [1, -1] + [0, 1] if variants else np.zeros((len(n), 2)); key, inv = np.unique(np.c_[f.ravel(), n.round(4), uv.round(6)], axis=0, return_inverse=True); i = key[:, 0].astype(int); nn = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]
    at = dict(POSITION=G.acc(z['v'][i] @ axes.T, 'VEC3', mm=True), NORMAL=G.acc(nn @ axes.T, 'VEC3'), TEXCOORD_0=G.acc(key[:, 4:], 'VEC2'))
    if skin: W = z['w'][i]; q = np.argsort(-W, 1)[:, :4]; y = np.take_along_axis(W, q, 1); q = np.where(y > 0, q, 0); y /= y.sum(1, keepdims=True); at.update(JOINTS_0=G.acc(q, 'VEC4', '|u1'), WEIGHTS_0=G.acc(y, 'VEC4'))
    p = dict(attributes=at, indices=G.acc(inv.reshape(-1), 'SCALAR', '<u4'), material=mat)
    if variants: p['extensions'] = dict(KHR_materials_variants=dict(mappings=[dict(material=mat + k, variants=[k]) for k in range(3)]))
    G.d['meshes'].append(dict(name=name, primitives=[p])); print(name, len(f), 'triangles', len(i), 'vertices'); return len(G.d['meshes']) - 1
def body(G):
    lods = [mesh(G, str(l), skins(G, 'M628', l), glbw.C, True, f'M628_LOD{l}') for l in (1, 2, 3)]; mat = len(G.d['materials']); G.d['materials'].append(dict(name='M628_Shadow', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1)))
    sh = [mesh(G, f's{l}', mat, glbw.C, True, f'M628{"" if not l else f"_LOD{l}"}_Shadow', False) for l in range(4)]; G.d['meshes'][0]['extras'] = dict(openyamm_lods=lods, openyamm_shadow_lods=sh)
if __name__ == '__main__':
    f = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'export/mm8_m628.glb'; G = load(f); assert G.d['meshes'][0]['name'] == 'M628' and not any('extras' in m for m in G.d['meshes']), f'{f} already has far levels: run paint.sh compose first'
    for l in '123':
        A = load(f); k = mesh(A, l, skins(A, 'M628', l), glbw.C, True, 'M628'); A.d['meshes'][0] = A.d['meshes'].pop(k); A.save(O / f'lod{l}.glb')
    body(G); G.save(f)
