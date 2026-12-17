"""Cooked runtime GLB: each material's normalTexture scale and the cooked image (oytex) of it."""
import json, struct, sys
from pathlib import Path
for p in sys.argv[1:]:
    raw = Path(p).read_bytes()
    doc = json.loads(raw[20:20 + struct.unpack_from('<I', raw, 12)[0]])
    rows = {}
    for m in doc.get('materials', []):
        n = m.get('normalTexture')
        if n:
            img = doc['images'][doc['textures'][n['index']]['source']]
            oy = Path(p).parent / img['uri']
            rows.setdefault((img.get('name'), round(n.get('scale', 1.0), 3)), []).append(m['name'])
    print(Path(p).name, {f'{k[0]} x{k[1]}': len(v) for k, v in rows.items()})
