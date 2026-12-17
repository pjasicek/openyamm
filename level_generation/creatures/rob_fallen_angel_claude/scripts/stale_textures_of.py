"""Which textures that cook_models.py --verify lists as unreferenced were cooked from one model's old images: each
unreferenced file's receipt (assets_source/.cook-cache/models/<profile>.json, keyed by its path under the output root)
names its source PNG's sha256, which is matched against the old images' hashes (PNGs extracted from the replaced GLB).
Prints OWN <path> <image> for the model's own stale textures and OTHER <path> for the rest.
Usage: stale_textures_of.py <verify log> <dir of the old GLB's extracted PNGs>"""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path('/home/pjasicek/github/OpenYAMM')
old = {hashlib.sha256(p.read_bytes()).hexdigest(): p.name for p in Path(sys.argv[2]).glob('*.png')}
receipts = {}
for profile, root in (('desktop', REPO / 'assets_dev'), ('android', REPO / 'assets_cooked/android')):
    data = json.loads((REPO / f'assets_source/.cook-cache/models/{profile}.json').read_text())
    receipts[profile] = (root, data)
for line in Path(sys.argv[1]).read_text().splitlines():
    if not line.startswith('unreferenced '):
        continue
    path = Path(line.split(' ', 1)[1].strip())
    profile = 'android' if 'assets_cooked/android' in str(path) else 'desktop'
    root, data = receipts[profile]
    key = str(path.relative_to(root))
    entry = data.get(key) or data.get('entries', {}).get(key) or {}
    png = (entry.get('inputs') or {}).get('png')
    if png in old:
        print('OWN', path, old[png])
    else:
        print('OTHER', path, png[:12] if png else 'no receipt')
