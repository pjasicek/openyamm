"""Move a prop node (child of the hand) by a constant offset in the hand's frame, in the node's rest translation and
in every clip's translation keys: the grip gate's fix when the base keyed the handle over the back of the hand.
Usage: shift_prop.py <in glb> <out glb> <node> <dx> <dy> <dz>   (metres, the parent's local axes)"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

src, out, name = sys.argv[1:4]
d = np.array([float(v) for v in sys.argv[4:7]], np.float32)
g = Glb(src)
doc = g.doc
ix = next(i for i, n in enumerate(doc['nodes']) if n.get('name') == name)
n = doc['nodes'][ix]
n['translation'] = (np.array(n.get('translation', [0, 0, 0]), np.float32) + d).tolist()
done = set()
for a in doc['animations']:
    for c in a['channels']:
        if c['target']['node'] != ix or c['target']['path'] != 'translation':
            continue
        acc = a['samplers'][c['sampler']]['output']
        if acc in done:
            continue
        done.add(acc)
        v = g.accessor(acc).reshape(-1, 3) + d
        g.set_accessor(acc, v.astype(np.float32))
g.save(out)
print('SHIFTED', name, d.tolist(), 'clips keyed', len(done), '->', out)
