"""export_far.py [out dir, default export]: hangs the far levels (work/reduce) onto the painted files of export_paint.py: openyamm_lods (LOD1 to LOD3, each one mesh with its own small textures and all three skins) and, for the body, openyamm_shadow_lods
(four light copies for the shadow map). LOD0, skeleton, clips and LOD0's textures are not touched: everything is added behind them. Also work/tools/export/ske_lod<n>.glb: every far level alone on the full rig, for the gates."""
import json, struct, sys
import numpy as np
from pathlib import Path
import glbw
P = Path(__file__).resolve().parents[1]; O = P / 'work/reduce'; V = ('ske_a', 'ske_b', 'ske_c'); RAMP = json.loads((P / 'work/maps/ramps.json').read_text())
def load(f):
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; G = glbw.Glb('x'); G.d = json.loads(b[20:20 + n]); G.b = bytearray(b[28 + n:]); G.b = G.b[:G.d['buffers'][0]['byteLength']]; return G
def tex(G, f):
    d = G.d; k = G.__dict__.setdefault('seen', {})
    if f not in k: b = (O / 'maps' / f).read_bytes(); G.b.extend(b'\0' * (-len(G.b) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(G.b), byteLength=len(b))); G.b.extend(b); d['images'].append(dict(name='ske_far_' + f[:-4], mimeType='image/png', bufferView=len(d['bufferViews']) - 1)); d['textures'].append(dict(source=len(d['images']) - 1, sampler=0)); k[f] = len(d['textures']) - 1
    return dict(index=k[f])
def skins(G, name, l, ramps, glow):
    first = len(G.d['materials'])
    for v in V:
        m = dict(name=f'{name}_{v[-1].upper()}_LOD{l[-1]}', pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1, baseColorTexture=tex(G, f'{l}_basecolor.png'), metallicRoughnessTexture=tex(G, f'{l}_orm.png')), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0, openyamm_region_mask=tex(G, f'{l}_mask.png'), openyamm_region_ramps=ramps[v]))
        if (O / f'maps/{l}_normal.png').exists(): m['normalTexture'] = tex(G, f'{l}_normal.png')
        if glow: m['emissiveTexture'] = tex(G, f'{l}_glow.png'); m['emissiveFactor'] = RAMP['eyes'][v]
        if l[0] == 'w' or True: m['doubleSided'] = l[0] != 'w'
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
    m = next(i for i, x in enumerate(G.d['meshes']) if x['name'] == 'Skeleton'); lods = [mesh(G, str(l), skins(G, 'Ske', str(l), RAMP['bone'], True), glbw.C, True, f'Skeleton_LOD{l}') for l in (1, 2, 3)]; mat = len(G.d['materials']); G.d['materials'].append(dict(name='Ske_Shadow', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1)))
    sh = [mesh(G, f's{l}', mat, glbw.C, True, f'Skeleton{"" if not l else f"_LOD{l}"}_Shadow', False) for l in range(4)]; G.d['meshes'][m]['extras'] = dict(openyamm_lods=lods, openyamm_shadow_lods=sh)
def sword(G): m = 0; G.d['meshes'][m]['extras'] = dict(openyamm_lods=[mesh(G, f'w{l}', skins(G, 'SkeSword', f'w{l}', RAMP['copper'], False), np.eye(3), False, f'Sword_LOD{l}') for l in (1, 2, 3)])
if __name__ == '__main__':
    E = P / (sys.argv[1] if len(sys.argv) > 1 else 'export')
    for f, g in ((E / 'mm6_ske.glb', body), (E / 'mm6_ske_sword_opus.glb', sword)):
        G = load(f); assert not any('extras' in m for m in G.d['meshes']), f'{f} already has far levels: run export_paint.py first'; g(G); G.save(f)
    for l in ('1', '2', '3', 's0', 's1', 's2', 's3'):
        G = load(P / 'work/tools/export/ske.glb'); s = l[0] == 's'; k = mesh(G, l, 0 if s else skins(G, 'Ske', l, RAMP['bone'], True), glbw.C, True, 'Skeleton', not s); G.d['meshes'][0] = G.d['meshes'].pop(k); G.save(P / f'work/tools/export/ske_lod{l}.glb')
