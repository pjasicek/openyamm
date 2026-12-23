"""backup_textures.py <models folder> <stem> <backup folder>: copies the cooked textures that <stem>.glb names, with their paths."""
import json, shutil, struct, sys
from pathlib import Path
d, stem, o = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); b = (d / f'{stem}.glb').read_bytes(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); k = 0
for i in j.get('images', []):
    if 'uri' in i: t = o / i['uri']; t.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(d / i['uri'], t); k += 1
print('cooked textures in the backup', k)
