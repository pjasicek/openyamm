"""Write a GLB's base colour and region mask images (the given material indices) as PNGs for reading. Read only.

    dump_textures.py <model.glb> <out dir> <material index> [...]"""
import io
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402

doc, binary = xt.read(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for mi in map(int, sys.argv[3:]):
    mat = doc['materials'][mi]
    keys = {'base': mat['pbrMetallicRoughness']['baseColorTexture']['index']}
    if 'openyamm_region_mask' in mat.get('extras', {}):
        keys['mask'] = mat['extras']['openyamm_region_mask']['index']
    for k, tex in keys.items():
        img = Image.open(io.BytesIO(ar.image_bytes(doc, binary, doc['textures'][tex]['source'])))
        if k == 'mask':
            img = img.convert('RGBA')
            Image.merge('RGB', img.split()[:3]).save(out / f'mat{mi}_{mat["name"]}_mask_rgb.png')
            img.split()[3].save(out / f'mat{mi}_{mat["name"]}_mask_a.png')
        else:
            img.convert('RGB').save(out / f'mat{mi}_{mat["name"]}_{k}.png')
        print(mi, mat['name'], k, img.size)
