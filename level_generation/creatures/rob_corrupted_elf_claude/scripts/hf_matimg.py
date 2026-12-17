"""Write one material map of a GLB as PNG. slot: basecolor | normal | mr | mask.
Usage: hf_matimg.py <glb> <material name> <slot> <out png>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

src, name, slot, out = sys.argv[1:5]
g = Glb(src)
d = g.doc
m = next(x for x in d['materials'] if x['name'] == name)
pbr = m.get('pbrMetallicRoughness', {})
ref = {'basecolor': pbr.get('baseColorTexture'), 'normal': m.get('normalTexture'),
       'mr': pbr.get('metallicRoughnessTexture'), 'mask': m.get('extras', {}).get('openyamm_region_mask')}[slot]
g.image(d['textures'][ref['index']]['source']).save(out)
print('WROTE', out)
