"""Print a GLB's meshes (primitives, material per primitive, variants) and each material's textures and image sizes.
Usage: glb_materials.py <glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
d = G.doc
for i, m in enumerate(d['meshes']):
    for p in m['primitives']:
        ext = p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
        print('mesh', i, m.get('name'), 'mat', p.get('material'), 'variants', [(x['material'], x['variants'])
                                                                                for x in ext])
for i, m in enumerate(d.get('materials', [])):
    pb = m.get('pbrMetallicRoughness', {})
    tex = {k: pb[k]['index'] for k in ('baseColorTexture', 'metallicRoughnessTexture') if k in pb}
    for k in ('normalTexture', 'emissiveTexture', 'occlusionTexture'):
        if k in m:
            tex[k] = m[k]['index']
    imgs = {k: (d['textures'][t]['source'], d['images'][d['textures'][t]['source']].get('name'),
                G.image(d['textures'][t]['source']).size) for k, t in tex.items()}
    print('material', i, m.get('name'), imgs)
for v in d.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', []):
    print('variant', v)
