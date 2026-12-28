"""leadh_levels.py <body.glb> <out dir> [1,2,3]: one GLB per far level (the body node points to that level's mesh), for leadh_film.sh. Writes <out>/L<k>.glb."""
import json, struct, sys
from pathlib import Path
b = Path(sys.argv[1]).read_bytes(); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); rest = b[20 + n:]
names = [m.get('name', '') for m in J['meshes']]; body = [i for i, x in enumerate(J['nodes']) if 'mesh' in x]
for k in (sys.argv[3] if len(sys.argv) > 3 else '1,2,3').split(','):
    j = json.loads(json.dumps(J))
    for i in body:
        base = names[J['nodes'][i]['mesh']]; want = f'{base}_LOD{k}'
        if want in names: j['nodes'][i]['mesh'] = names.index(want)
        else: j['nodes'][i].pop('mesh'); j['nodes'][i].pop('skin', None); print('no', want)
    t = json.dumps(j).encode(); t += b' ' * (-len(t) % 4)
    d = struct.pack('<II', len(t), 0x4E4F534A) + t + rest; (out / f'L{k}.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 12 + len(d)) + d); print(k, out / f'L{k}.glb')
