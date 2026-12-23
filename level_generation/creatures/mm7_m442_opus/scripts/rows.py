"""Every actors.yml row that uses her model, with what must change at the install: rows.py (reads only)."""
import re, yaml
from pathlib import Path
R = Path(__file__).resolve().parents[4]
for f in sorted((R / 'assets_dev').rglob('actors.yml')):
    t = f.read_text()
    if 'mm7_m442' not in t: continue
    d = yaml.load(t, getattr(yaml, 'CSafeLoader', yaml.SafeLoader)); rows = []
    def walk(x):
        if isinstance(x, dict):
            if str(x.get('model', '')).endswith('mm7_m442.glb'): rows.append(x)
            for v in x.values(): walk(v)
        elif isinstance(x, list): [walk(v) for v in x]
    walk(d); print('==', f.relative_to(R), len(rows), 'rows')
    for r in rows:
        a, c = r.get('animation', {}), r.get('clips', {}); print('  ', r.get('descriptor') or r.get('id') or r.get('name'), r.get('skin'), 'scale', r.get('scale'), 'stride', a.get('stride_length'), a.get('run_stride_length'), 'melee', c.get('attack_melee'), 'events', a.get('events'), 'pitch', a.get('look', {}).get('max_pitch_degrees'), 'other', {k: v for k, v in c.items() if k != 'attack_melee'}, [x.get('node') for x in r.get('attachments', [])])
