"""Step 7: assemble.py [lod0.glb] [out.glb]: puts LOD1, LOD2 and LOD3 (lods.py) and the merged shadow meshes into the textured GLB with its colour tiers. LOD0, rig and clips stay byte for byte.
LOD1 uses LOD0's two materials; LOD2 and LOD3 have one material each with their own maps and one region mask (R coat, G cape, B hair)."""
import copy, json, os, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parents[2] / 'tools')); from build_actor_lods import append_accessor, merge_shadow, read_glb, write_glb
src, out = (Path(a) for a in (sys.argv[1:3] if len(sys.argv) > 2 else (P / 'work/lod0.glb', P / 'export/mm7_m422.glb'))); LD = Path(os.environ.get('LOD_DIR', P / 'work/lod')); doc, binary = read_glb(src); binary = bytearray(binary); g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['parts']]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); HEAD = [NM.index(n) for n in ('Skin', 'Eye.L', 'Eye.R', 'Hair', 'Teeth', 'Cavity')]
L0 = doc['meshes'][0]; assert L0['name'] == 'M422' and len(L0['primitives']) == 2; rp = {m['base']: m['ramps'] for m in json.loads((P / 'work/maps/ramps.json').read_text())['materials']}; VAR = json.loads((P / 'work/maps/ramps.json').read_text())['variants']


def acc(a, typ, comp, mm=False):
    a = np.ascontiguousarray(a, {5126: '<f4', 5125: '<u4', 5121: 'u1'}[comp]); assert np.isfinite(a).all(); d = dict(componentType=comp, count=len(a), type=typ)
    if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    return append_accessor(doc, binary, d, a.tobytes())


def prim(z, k):
    f, uv, n, W = z['f'][k], z['uv'][k], z['n'][k], z['W']; vi = f.ravel(); key, inv = np.unique(np.c_[vi, np.round(n.reshape(-1, 3), 4), np.round(uv.reshape(-1, 2), 6)], axis=0, return_inverse=True); v = key[:, 0].astype(int); nn = key[:, 1:4] / np.linalg.norm(key[:, 1:4], axis=1)[:, None]
    w = W[v]; top = np.argsort(-w, 1)[:, :4]; w = np.take_along_axis(w, top, 1); w[w < .004] = 0; w /= w.sum(1)[:, None]; top[w == 0] = 0
    return dict(attributes=dict(POSITION=acc(z['X'][v] @ C.T, 'VEC3', 5126, True), NORMAL=acc(nn @ C.T, 'VEC3', 5126), TEXCOORD_0=acc(key[:, 4:], 'VEC2', 5126), JOINTS_0=acc(top, 'VEC4', 5121), WEIGHTS_0=acc(w, 'VEC4', 5126)), indices=acc(inv.reshape(-1), 'SCALAR', 5125))


def tex(f):
    b = f.read_bytes(); binary.extend(b'\0' * (-len(binary) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(binary), byteLength=len(b))); binary.extend(b); doc['images'].append(dict(name='m422_' + f.stem, mimeType='image/png', bufferView=len(doc['bufferViews']) - 1)); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)


lods, tris = [], [sum(doc['accessors'][p['indices']]['count'] // 3 for p in L0['primitives'])]
for l in (1, 2, 3):
    z = np.load(LD / f'lod{l}.npz'); ps = []
    if l == 1:
        for s, k in enumerate((~np.isin(z['part'], HEAD), np.isin(z['part'], HEAD))): q = prim(z, k); q.update(material=L0['primitives'][s]['material'], extensions=copy.deepcopy(L0['primitives'][s]['extensions'])); ps.append(q)
    else:
        t = {k: tex(LD / f'far{l}_{k}.png') for k in ('basecolor', 'orm', 'normal', 'mask')}; ms = []
        for v in VAR:
            m = copy.deepcopy(doc['materials'][L0['primitives'][0]['material']]); m['name'] = f'M422Far{l}_{v[-1].upper()}'; m['pbrMetallicRoughness'].update(baseColorTexture=t['basecolor'], metallicRoughnessTexture=t['orm']); m['normalTexture'] = dict(t['normal']); m['extras'].update(openyamm_region_mask=dict(t['mask']), openyamm_region_ramps=rp['M422'][v] + rp['M422Head'][v]); doc['materials'].append(m); ms.append(len(doc['materials']) - 1)
        q = prim(z, np.ones(len(z['f']), bool)); q.update(material=ms[0], extensions=dict(KHR_materials_variants=dict(mappings=[dict(material=m, variants=[i]) for i, m in enumerate(ms)]))); ps.append(q)
    lods.append(len(doc['meshes'])); doc['meshes'].append(dict(name=f'M422_LOD{l}', primitives=ps)); tris.append(len(z['f']))
sh = []
for i in [0] + lods: m = merge_shadow(doc, binary, doc['meshes'][i]); sh.append(len(doc['meshes'])); doc['meshes'].append(m)
L0.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); write_glb(out, doc, binary); print('LOD triangles', tris, 'WROTE', out, round(out.stat().st_size / 1e6, 1), 'MB')
