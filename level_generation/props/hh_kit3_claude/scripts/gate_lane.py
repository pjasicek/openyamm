#!/usr/bin/env python3
"""Lane VD3 (2026-11-26): the collapsed Demon Gate as D11's dead gate, with a walkable lane through its rubble.

D11's Hold is entered through the gate's opening after the collapse (maps/d11: the vortex leaf sinks, the party
climbs the short flight). V-P's collapsed gate (export/hh_demon_gate_fallen.glb) is a continuous heap 3-5 m high
across its whole width, so it would close that way. This flattens the heap in a lane along the depth axis: every
LOD's vertices within |x| < LANE of the model's centre line are pressed down to FLAT of their height, easing back to
full height at |x| = EASE (smoothstep), normals carried through the deformation (inverse transpose of its Jacobian).
The stump, the fallen horns and the heap on either side stay as painted. Nothing else in the GLB changes.

    scripts/gate_lane.py [src] [dst]     default export/hh_demon_gate_fallen.glb -> export/hh_demon_gate_dead.glb

The result is installed under V-P's dead-state name `hh_demon_gate_dead` (props.json: built_as hh_demon_gate_fallen).
"""
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT.parents[2] / 'tools'))
from link_static_model_lods import read_glb, write_glb  # noqa: E402

LANE = 4.0      # metres either side of the centre line pressed flat (D11's flight is 1,152 = 14.4 m wide)
EASE = 6.4      # back to full height here (the Hold's opening jambs are at 7.2 m)
FLAT = 0.035    # the lane keeps this share of its height (a 5 m chunk becomes 0.18 m of trodden rubble)


def accessor(doc, binary, index):
    acc = doc['accessors'][index]
    view = doc['bufferViews'][acc['bufferView']]
    assert acc['componentType'] == 5126 and acc['type'] == 'VEC3' and not view.get('byteStride')
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    return start, np.frombuffer(binary, dtype='<f4', count=acc['count'] * 3, offset=start).reshape(-1, 3).copy()


def scale_of(x):
    t = np.clip((np.abs(x) - LANE) / (EASE - LANE), 0.0, 1.0)
    smooth = t * t * (3 - 2 * t)
    dsmooth = np.where((t > 0) & (t < 1), 6 * t * (1 - t) / (EASE - LANE), 0.0) * np.sign(x)
    return FLAT + (1 - FLAT) * smooth, (1 - FLAT) * dsmooth


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT / 'export/hh_demon_gate_fallen.glb'
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else PROJECT / 'export/hh_demon_gate_dead.glb'
    doc, binary = read_glb(src)
    for node in doc['nodes']:
        assert not any(k in node for k in ('matrix', 'rotation', 'scale', 'translation')), node
    out = bytearray(binary)
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            pstart, p = accessor(doc, binary, prim['attributes']['POSITION'])
            nstart, n = accessor(doc, binary, prim['attributes']['NORMAL'])
            s, ds = scale_of(p[:, 0])
            y = p[:, 1].copy()
            p[:, 1] = y * s
            # n' = J^-T n with J = d(x, y*s(x), z)/d(x, y, z)
            n2 = np.stack([n[:, 0] - y * ds / s * n[:, 1], n[:, 1] / s, n[:, 2]], axis=1)
            n2 /= np.linalg.norm(n2, axis=1, keepdims=True)
            out[pstart:pstart + p.nbytes] = p.astype('<f4').tobytes()
            out[nstart:nstart + n2.nbytes] = n2.astype('<f4').tobytes()
            acc = doc['accessors'][prim['attributes']['POSITION']]
            acc['min'] = p.min(axis=0).tolist()
            acc['max'] = p.max(axis=0).tolist()
    for node in doc['nodes']:
        node['name'] = dst.stem
    write_glb(dst, doc, bytes(out))
    print('GATE_LANE', dst, 'lane', LANE, 'ease', EASE, 'flat', FLAT)


if __name__ == '__main__':
    main()
