#!/usr/bin/env python3
"""List cooked model textures that no cooked model names any more (read only)."""
import json, struct, subprocess, time
from pathlib import Path
R = Path(__file__).resolve().parents[3]; D = R / 'assets_dev'
used = set()
for p in D.rglob('*.glb'):
    with p.open('rb') as f:
        h = f.read(20)
        if len(h) < 20 or h[:4] != b'glTF': continue
        t = f.read(struct.unpack('<I', h[12:16])[0]).decode('utf8', 'ignore')
    for i in json.loads(t).get('images', []):
        if 'uri' in i: used.add((p.parent / i['uri']).resolve())
tracked = set(subprocess.run(['git', '-C', str(R), 'ls-files', 'assets_dev'], capture_output=True, text=True).stdout.split('\n'))
total = 0
for d in D.rglob('models/textures'):
    o = [p for p in d.iterdir() if p.is_file() and p.resolve() not in used]
    b = sum(p.stat().st_size for p in o); total += b
    today = [p for p in o if time.strftime('%m-%d', time.localtime(p.stat().st_mtime)) in ('12-22', '12-23')]
    print(d.relative_to(R), 'files', sum(1 for _ in d.iterdir()), 'unused', len(o), f'{b/1e6:.0f} MB', 'tracked', sum(str(p.relative_to(R)) in tracked for p in o), 'from 22-23 Dec', len(today))
print(f'{total/1e6:.0f} MB')
