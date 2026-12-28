"""One GLB per level for the renderer, which only sees the mesh of the node: work/lod/see<i>/mm8_m440{,_club}.glb"""
import json, struct
from data import P, D
for f in ('mm8_m440', 'mm8_m440_club'):
    b = (P / f'export/t/{f}.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; rest = b[20 + n:]
    for i in range(8):
        g = json.loads(b[20:20 + n]); g['nodes'][0]['mesh'] = i; g['meshes'][0].pop('extras', None); g['meshes'][i]['name'] = 'M'; j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); o = D / f'see{i}'; o.mkdir(exist_ok=True); (o / f'{f}.glb').write_bytes(b[:8] + struct.pack('<I', 20 + len(j) + len(rest)) + struct.pack('<I', len(j)) + b[16:20] + j + rest)
