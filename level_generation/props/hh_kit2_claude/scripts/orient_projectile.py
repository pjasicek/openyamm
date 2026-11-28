#!/usr/bin/env python3
"""Turn a finished prop export into a projectile model: its long axis along glTF +Z, the blunt (leading) end at +Z,
the origin at the centre of its bounds (engine/models/projectiles.yml: models point along +Z, origin at the
projectile's centre). Every LOD mesh gets the same rigid transform (positions, normals, tangents).
Usage: orient_projectile.py <export.glb>   (rewrites it in place; keeps the original as work/<name>/upright.glb)"""
import shutil
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared'))
sys.path.insert(0, str(REPO / 'tools'))
from texture_quality import accessor
from link_static_model_lods import read_glb, write_glb


def main(path):
    path = Path(path)
    keep = KIT / 'work' / path.stem / 'upright.glb'
    if not keep.exists():
        shutil.copy2(path, keep)
    doc, buf = read_glb(keep)
    base = doc['meshes'][0]['primitives'][0]['attributes']['POSITION']
    points = accessor(doc, buf, base).astype(np.float64)
    centre = points.mean(0)
    _, vectors = np.linalg.eigh(np.cov((points - centre).T))
    axis = vectors[:, -1]
    along = (points - centre) @ axis
    # The leading end is the blunt one: wider cross-section in its last fifth.
    def spread(mask):
        q = points[mask] - centre
        q -= np.outer(q @ axis, axis)
        return np.linalg.norm(q, axis=1).mean()
    if spread(along < np.percentile(along, 20)) > spread(along > np.percentile(along, 80)):
        axis = -axis
    z = axis
    x = np.cross([0, 1, 0], z)
    x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-6 else np.array([1., 0, 0])
    y = np.cross(z, x)
    rotation = np.stack([x, y, z])        # rows: new axes in old coordinates
    turned = (points - centre) @ rotation.T
    middle = (turned.min(0) + turned.max(0)) / 2
    done = set()
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            for key in ('POSITION', 'NORMAL', 'TANGENT'):
                index = prim['attributes'].get(key)
                if index is None or index in done:
                    continue
                done.add(index)
                acc = doc['accessors'][index]
                view = doc['bufferViews'][acc['bufferView']]
                start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
                width = 4 if key == 'TANGENT' else 3
                data = np.frombuffer(buf, np.float32, acc['count'] * width, start).reshape(-1, width).copy()
                if key == 'POSITION':
                    data[:, :3] = (data[:, :3] - centre) @ rotation.T - middle
                    acc['min'] = data.min(0).tolist()
                    acc['max'] = data.max(0).tolist()
                else:
                    data[:, :3] = data[:, :3] @ rotation.T
                buf[start:start + data.nbytes] = data.astype(np.float32).tobytes()
    write_glb(path, doc, buf)
    extent = turned.max(0) - turned.min(0)
    print('ORIENTED', path.name, 'extent xyz m', np.round(extent, 3).tolist())


if __name__ == '__main__':
    main(sys.argv[1])
