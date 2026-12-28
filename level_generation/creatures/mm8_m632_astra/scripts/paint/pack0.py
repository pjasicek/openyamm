"""The painted candidate, LOD0 only: export/ (clay with rig and clips) + work/maps + frozen UVs -> work/ready_b3/ (ready/ is frozen for the reviewers since STOP B2). pack0.py"""
import json, sys
import numpy as np
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from glblib import Glb
import geo, mesh as Q
geo.check(); P = geo.P; T = P / 'work/maps'; VAR = 'KHR_materials_variants'; (P / 'work/ready_b3').mkdir(exist_ok=True)
def pack(prop):
    base = 'mm8_m632_crossbow_astra' if prop else 'mm8_m632'; glb = Glb(P / 'export' / (base + '.glb')); d = glb.d; root = d['meshes'][0]; src = root['primitives'][0]; at = src['attributes']; get = lambda k: glb.acc(at[k]).copy(); pos, nor = get('POSITION'), get('NORMAL'); skin = None if prop else (get('JOINTS_0'), get('WEIGHTS_0')); off = len(Q.V) if prop else 0; assert len(pos) == (len(Q.bow) if prop else len(Q.V))
    cut = 4 if prop else 6; o = 0 if prop else d['bufferViews'][cut]['byteOffset']; glb.B = glb.B[o:] if o else bytearray()      # the clay's own arrays go
    for k in ('bufferViews', 'accessors'): d[k] = d[k][cut:]
    for x in d['bufferViews']: x['byteOffset'] -= o
    for x in d['accessors']: x['bufferView'] -= cut
    if not prop:
        d['skins'][0]['inverseBindMatrices'] -= cut
        for an in d['animations']:
            for s in an['samplers']: s['input'] -= cut; s['output'] -= cut
        d['extensionsUsed'] = [VAR]; d['extensions'] = {VAR: dict(variants=[dict(name='m632_' + k) for k in 'abc'])}
    root.update(primitives=[]); root.pop('extras', None); d.update(materials=[], images=[], textures=[], samplers=[dict(wrapS=33071, wrapT=33071, magFilter=9729, minFilter=9987)]); d['asset']['generator'] = 'OpenYAMM / Dark Dwarf'
    def image(f):
        glb.B.extend(bytes(-len(glb.B) % 4)); data = (T / f).read_bytes(); d['images'].append(dict(name=f[:-4], mimeType='image/png', bufferView=len(d['bufferViews']))); d['bufferViews'].append(dict(buffer=0, byteOffset=len(glb.B), byteLength=len(data))); glb.B.extend(data); d['textures'].append(dict(source=len(d['images']) - 1, sampler=0)); return dict(index=len(d['textures']) - 1)
    ramps = json.loads((T / 'mm8_m632_ramps.json').read_text())['ramps']
    for w in (['Bow'] if prop else ['Body', 'Head']):
        g = geo.load(w); stem = base + ('_head' if w == 'Head' else ''); bc, nm, orm = (image(f'{stem}_{k}.png') for k in ('basecolor', 'normal', 'orm')); mask = image('mm8_m632_region_mask.png') if w == 'Body' else None; first = len(d['materials']); maps = []
        for i, k in enumerate('abc' if mask else 'a'):
            ex = dict(openyamm_specular=1., openyamm_specular_mask=True); mask and ex.update(openyamm_region_mask=mask, openyamm_region_ramps=ramps['m632_' + k]); maps.append(dict(material=len(d['materials']), variants=[i])); d['materials'].append(dict(name=w + ('_' + k if mask else ''), pbrMetallicRoughness=dict(baseColorTexture=bc, roughnessFactor=1, metallicFactor=1, metallicRoughnessTexture=orm), normalTexture=nm, extras=ex))
        row, ix = np.unique(np.c_[(g['f'] - off).ravel(), g['uv'].reshape(-1, 2)], axis=0, return_inverse=True); i = row[:, 0].astype(int); assert len(row) < 65536; a = dict(POSITION=glb.add(pos[i], 'VEC3', mm=True), NORMAL=glb.add(nor[i], 'VEC3'), TEXCOORD_0=glb.add(row[:, 1:], 'VEC2'))
        if not prop: a.update(JOINTS_0=glb.add(skin[0][i], 'VEC4', 5123), WEIGHTS_0=glb.add(skin[1][i], 'VEC4'))
        pr = dict(attributes=a, indices=glb.add(ix.reshape(-1, 1), 'SCALAR', 5123), material=first)
        if not prop: pr['extensions'] = {VAR: dict(mappings=maps if mask else [dict(material=first, variants=[0, 1, 2])])}
        root['primitives'].append(pr); print(base, w, len(g['f']), 'triangles', len(row), 'vertices')
    glb.write(P / 'work/tmp' / (base + '.glb')); (P / 'work/tmp' / (base + '.glb')).replace(P / 'work/ready_b3' / (base + '.glb')); print(base, (P / 'work/ready_b3' / (base + '.glb')).stat().st_size)
pack(False); pack(True)
