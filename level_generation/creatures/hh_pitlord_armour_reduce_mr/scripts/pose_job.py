#!/usr/bin/env python3
"""Posed composite for Blender renders: the Pit Lord body skinned at <clip> <time> written as a static grey GLB plus the
world matrices of the add-on nodes; writes work/scene/<name>.json for scene_render.py.
    pose_job.py <name> <clip|rest> <time> <set>   set = before | after | <dir with hh_pitlord_*.glb>"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import preview  # noqa: E402
from vis_scene import BODY, PARTS  # noqa: E402


def write_static(path, tris):
    P = tris.reshape(-1, 3).astype(np.float32)
    idx = np.arange(len(P), dtype=np.uint32)
    binary = P.tobytes() + idx.tobytes()
    doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'Body', 'mesh': 0}],
           'meshes': [{'primitives': [{'attributes': {'POSITION': 0}, 'indices': 1, 'material': 0}]}],
           'materials': [{'name': 'body', 'pbrMetallicRoughness': {'baseColorFactor': [0.42, 0.36, 0.36, 1],
                                                                    'metallicFactor': 0, 'roughnessFactor': 0.8}}],
           'buffers': [{'byteLength': len(binary)}],
           'bufferViews': [{'buffer': 0, 'byteOffset': 0, 'byteLength': P.nbytes},
                           {'buffer': 0, 'byteOffset': P.nbytes, 'byteLength': idx.nbytes}],
           'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': len(P), 'type': 'VEC3',
                          'min': P.min(0).tolist(), 'max': P.max(0).tolist()},
                         {'bufferView': 1, 'componentType': 5125, 'count': len(idx), 'type': 'SCALAR'}]}
    text = json.dumps(doc).encode()
    text += b' ' * (-len(text) % 4)
    binary += b'\0' * (-len(binary) % 4)
    Path(path).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(binary))
                           + struct.pack('<II', len(text), 0x4E4F534A) + text
                           + struct.pack('<II', len(binary), 0x004E4942) + binary)


def main():
    name, clip, time, which = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    clip = None if clip == 'rest' else clip
    folder = {'before': HERE / 'work/before/export', 'after': HERE / 'export'}.get(which, Path(which))
    g = preview.glb_pose.Glb(BODY)
    m = preview.glb_pose.Model(g)
    world = m.world(m.sample(clip, time) if clip else {})
    names = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
    body = np.concatenate([pts[tri] for pts, tri in m.skinned_positions(world)])
    out = HERE / 'work/scene'
    out.mkdir(parents=True, exist_ok=True)
    write_static(out / f'body_{clip or "rest"}_{time:.3f}.glb', body)
    job = {'body': str(out / f'body_{clip or "rest"}_{time:.3f}.glb'),
           'attachments': [{'glb': str(folder / f'hh_pitlord_{p}.glb'), 'matrix': world[names[n]].tolist()}
                           for p, n in PARTS]}
    (out / f'{name}.json').write_text(json.dumps(job))
    print('JOB', out / f'{name}.json')


if __name__ == '__main__':
    main()
