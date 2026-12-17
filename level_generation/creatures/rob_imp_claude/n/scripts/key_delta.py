"""Largest rotation difference (deg) per key between two GLBs for one clip and bone. Args: <a.glb> <b.glb> <clip> <bone>"""
import sys
import numpy as np
from pygltflib import GLTF2


def keys(path, clip, bone):
    g = GLTF2().load(path); blob = g.binary_blob()
    node = next(i for i, n in enumerate(g.nodes) if n.name == bone)
    an = next(a for a in g.animations if a.name == clip)
    ch = next(c for c in an.channels if c.target.node == node and c.target.path == 'rotation')
    s = an.samplers[ch.sampler]
    ai = g.accessors[s.input]; bi = g.bufferViews[ai.bufferView]; oi = (bi.byteOffset or 0) + (ai.byteOffset or 0)
    ao = g.accessors[s.output]; bo = g.bufferViews[ao.bufferView]; oo = (bo.byteOffset or 0) + (ao.byteOffset or 0)
    return (np.frombuffer(blob[oi:oi + 4 * ai.count], 'f4'),
            np.frombuffer(blob[oo:oo + 16 * ao.count], 'f4').reshape(-1, 4))


ta, qa = keys(sys.argv[1], sys.argv[3], sys.argv[4]); tb, qb = keys(sys.argv[2], sys.argv[3], sys.argv[4])
d = np.degrees(2 * np.arccos(np.clip(np.abs((qa * qb).sum(1)), 0, 1)))
print(sys.argv[3], sys.argv[4], 'max %.1f deg at t %.3f;' % (d.max(), ta[d.argmax()]),
      'keys over 1 deg:', [(round(float(t), 3), round(float(x), 1)) for t, x in zip(ta, d) if x > 1])
