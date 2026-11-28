#!/usr/bin/env python3
"""The Ancient gate's collision shell (lane PG) from the hh_web_gate export, which installs as hh_gate_ring.glb:
collision.py's shell with its gate_ring profile, scaled to the binding height of hh_gate_ring (binding.yml).
Opaque materials only, so the vortex card is not solid.
Usage: web_gate_collision.py <export.glb> <out.gltf>"""
from pathlib import Path
import sys

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import collision  # noqa: E402


def main(model, out):
    bindings = yaml.safe_load((HERE.parent / 'binding.yml').read_text())['decorations']
    height = next(b['height'] for b in bindings if b['name'] == 'hh_gate_ring')
    scale = height / np.ptp(collision.vertices(model)[0][:, 1])
    triangles = collision.lod_levels(model)[0][1][:, :, [0, 2, 1]] * [-1, 1, 1] * scale
    shape = collision.shell(triangles, *collision.PROFILES['gate_ring'])
    collision.write_proxy(out, shape, scale)
    points = np.array(shape['vertices'])
    print('COLLISION', out, len(shape['vertices']), 'vertices', len(shape['faces']), 'faces, bounds',
          points.min(0).tolist(), points.max(0).tolist())


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
