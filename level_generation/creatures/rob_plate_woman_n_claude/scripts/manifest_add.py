"""Adds or refreshes one model entry of the review viewer's manifest (review/viewer/manifest.json) from a GLB already in
review/viewer/: id = the file stem, url with its hash as cache-buster. Args: <glb file name in review/viewer> <label>"""
import hashlib, json, sys
from pathlib import Path

V = Path(__file__).resolve().parents[1] / 'review' / 'viewer'
name, label = sys.argv[1], sys.argv[2]
mid = Path(name).stem
h = hashlib.sha256((V / name).read_bytes()).hexdigest()
m = json.loads((V / 'manifest.json').read_text())
m['models'] = [x for x in m['models'] if x['id'] != mid] + [
    {'id': mid, 'label': label, 'url': f'{name}?v={h[:12]}', 'sha256': h, 'revision': 'cmp'}]
(V / 'manifest.json').write_text(json.dumps(m, indent=1))
print('MANIFEST', mid, h[:12])
