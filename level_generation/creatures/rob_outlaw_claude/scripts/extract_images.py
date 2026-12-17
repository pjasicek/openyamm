"""Write every image of a GLB as base/textures/<image name>.png (the base's maps, for compose and comparison).
Usage: extract_images.py <glb> [out dir, default base/textures]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glb  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
g = glb.Glb(sys.argv[1])
out = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / 'base' / 'textures'
out.mkdir(parents=True, exist_ok=True)
for i, im in enumerate(g.doc.get('images', [])):
    name = im.get('name', f'image{i}')
    g.image(i).save(out / f'{name}.png')
    print(i, name)
