"""Put repainted wing maps into a built GLB without a rebuild: the images that the LOD0/LOD1 wing material
(Rob_Manticore_Wings and its tier copies) uses for base colour, normal and metal_rough are replaced by the given PNGs,
resized to each embedded image's size. The LOD2/LOD3 wing materials keep their own baked atlases.
Usage: swap_wing_maps.py <in glb> <out glb> <maps prefix>   (prefix_basecolor.png, _normal.png, _metal_rough.png)
       swap_wing_maps.py <glb> --list"""
import io
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
d = G.doc
slots = {'basecolor': ('pbrMetallicRoughness', 'baseColorTexture'), 'normal': (None, 'normalTexture'),
         'metal_rough': ('pbrMetallicRoughness', 'metallicRoughnessTexture')}
found = {}
for m in d['materials']:
    if not m['name'].startswith('Rob_Manticore_Wings') or 'LOD' in m['name']:
        continue
    for key, (outer, inner) in slots.items():
        holder = m.get(outer, {}) if outer else m
        if inner in holder:
            img = d['textures'][holder[inner]['index']]['source']
            found.setdefault(key, set()).add(img)
for key, imgs in found.items():
    for i in sorted(imgs):
        im = G.image(i)
        print(key, 'image', i, d['images'][i].get('name'), im.size, im.mode, d['images'][i].get('mimeType'))
if sys.argv[2] == '--list':
    sys.exit(0)
out, prefix = sys.argv[2], sys.argv[3]
for key, imgs in found.items():
    new = Image.open(f'{prefix}_{key}.png')
    for i in sorted(imgs):
        old = G.image(i)
        im = new.convert(old.mode) if new.mode != old.mode else new
        if im.size != old.size:
            im = im.resize(old.size, Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, 'PNG', optimize=True)
        G.set_image(i, buf.getvalue())
        print('SWAPPED', key, 'image', i, im.size)
G.save(out)
