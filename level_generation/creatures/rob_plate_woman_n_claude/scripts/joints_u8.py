"""Re-encodes uint16 JOINTS_0 accessors as uint8 (all joint indices under 256), in place of a GLB: for a LOD0 built
before tasset_follow.py kept the source's joint encoding (v3 B and C, 2026-12-11), so build_actor_lods.py can merge
the shadow. Values are unchanged. Args: <in> <out>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb

g = Glb(sys.argv[1]); doc = g.json; n = 0
for mesh in doc['meshes']:
    for pr in mesh['primitives']:
        k = pr['attributes'].get('JOINTS_0')
        if k is None or doc['accessors'][k]['componentType'] != 5123: continue
        J = g.accessor(k)
        assert J.max() < 256
        v = np.ascontiguousarray(J, dtype=np.uint8)
        g.bin += b'\0' * (-len(g.bin) % 4)
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': v.nbytes})
        g.bin += v.tobytes()
        doc['accessors'].append({'bufferView': len(doc['bufferViews']) - 1, 'componentType': 5121,
                                 'count': len(v), 'type': 'VEC4'})
        doc['buffers'][0]['byteLength'] = len(g.bin)
        pr['attributes']['JOINTS_0'] = len(doc['accessors']) - 1; n += 1
g.write(sys.argv[2]); print(f'JOINTS_U8 {n} primitives re-encoded -> {sys.argv[2]}')
