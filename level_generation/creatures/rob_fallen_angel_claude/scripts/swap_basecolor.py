"""Review-only copy of a GLB whose material's base colour image is replaced by a PNG (resized to the old image's size),
to look at a paint fix before the rebuild. Usage: swap_basecolor.py <in glb> <material name> <png> <out glb>"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb, png  # noqa: E402

src, mname, pngf, dst = sys.argv[1:5]
G = Glb(src)
doc = G.doc
mat = next(m for m in doc['materials'] if m['name'] == mname)
img_i = doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
old = G.image(img_i)
old = old if isinstance(old, Image.Image) else Image.open(__import__('io').BytesIO(old))
new = Image.open(pngf).convert('RGB')
if new.size != old.size:
    new = new.resize(old.size, Image.LANCZOS)
G.set_image(img_i, png(new))
G.save(dst)
print('SWAPPED', mname, 'image', img_i, new.size, '->', dst)
