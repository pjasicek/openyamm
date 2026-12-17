"""Replace images of a GLB by index with PNG files (everything else kept) and write a new GLB.
Usage: glb_set_images.py <in glb> <out glb> <index>=<png> [<index>=<png> ...]"""
import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
for spec in sys.argv[3:]:
    i, png = spec.split('=', 1)
    G.set_image(int(i), Path(png).read_bytes())
    print('IMAGE', i, '<-', png)
G.save(sys.argv[2])
print('WROTE', sys.argv[2])
