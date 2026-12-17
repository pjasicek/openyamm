"""Write the base GLB's images to base/textures/<image name>.png (read-only reference: normal tilt, AO, old mask).
Usage: extract_base.py"""
from pathlib import Path

from glb import Glb

HERE = Path(__file__).resolve().parents[1]
g = Glb(HERE / 'base' / 'hh_cerberus.glb')
out = HERE / 'base' / 'textures'
out.mkdir(parents=True, exist_ok=True)
for i, im in enumerate(g.doc['images']):
    name = im.get('name', f'image{i}')
    data = g.view_bytes(im['bufferView'])
    (out / f'{i:02d}_{name}.png').write_bytes(data)
    print(i, name, len(data))
