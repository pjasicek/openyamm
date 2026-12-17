"""Writes the named images of a GLB to a folder as PNG. Usage: extract_images.py <glb> <out dir> <image name> ..."""
import sys
from pathlib import Path
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude/scripts')
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
for i, im in enumerate(g.doc['images']):
    if im.get('name') in sys.argv[3:]:
        g.image(i).save(out / f"{im['name']}.png")
        print('IMAGE', im['name'], g.image(i).size, g.image(i).mode)
