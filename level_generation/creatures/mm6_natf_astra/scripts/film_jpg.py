"""now_*.png films made since the given file changed, as JPEG for the review folder: film_jpg.py <from> <to>"""
import sys
from pathlib import Path
from PIL import Image
glb = Path(__file__).resolve().parents[1] / 'export/mm6_natf.glb'
for f in sorted(Path(sys.argv[1]).glob('now_*.png')):
    if f.stat().st_mtime < glb.stat().st_mtime: print('old, left out', f.name); continue
    Image.open(f).convert('RGB').save(Path(sys.argv[2]) / ('film_' + f.stem[4:] + '.jpg'), quality=88); print(f.stem)
