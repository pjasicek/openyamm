#!/usr/bin/env python3
"""Line C-01: kr_breakable_actor.glb, the unseen box (lanes/C_WORKLIST.md). One file bound eleven times, for the
stand-in rows of lane W's deck structures (12570 to 12580) until engine item W-9 retires them.

The body draws nothing: one closed box on one bone, its material blended with alpha 0 (the renderer draws it
invisibly and the shadow pass skips blended materials, ModelRenderer::renderSunShadows). It is there for three
things the game reads from the model:
- the aim point: the party aims at 60 % of the collision height, or of the bound model's height when that is lower
  (actorTargetHeight), so the bind pose spans 0 to 1 m and each binding's scale is the row's height;
- picking: outdoors a modelled actor is targeted by the box of its posed geometry, indoors by its triangles
  (ModelInstanceSystem::pickingBounds, pickRay), so the box has the structure's rough size: 1.2 x 1 x 1.2 times the
  height across;
- clips: Standing (1 s, still), Death (one frame at 30 fps: the box collapses to scale 0) and Dead (collapsed), so
  a broken structure leaves no corpse to point at.
Written directly as glTF (no Blender), metres, glTF +Y up.

    python3 level_generation/creatures/kr_breakable_actor_claude/scripts/build_box.py
writes export/kr_breakable_actor.glb.
"""
import json
import struct
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / 'export' / 'kr_breakable_actor.glb'
HALF_WIDTH = 0.6
FRAME = 1.0 / 30.0


def box():
    """24 vertices (4 per face, flat normals), 36 indices, counter-clockwise from outside."""
    w = HALF_WIDTH
    faces = [  # (normal, four corners counter-clockwise seen from outside)
        ((1, 0, 0), [(w, 0, w), (w, 0, -w), (w, 1, -w), (w, 1, w)]),
        ((-1, 0, 0), [(-w, 0, -w), (-w, 0, w), (-w, 1, w), (-w, 1, -w)]),
        ((0, 1, 0), [(-w, 1, w), (w, 1, w), (w, 1, -w), (-w, 1, -w)]),
        ((0, -1, 0), [(-w, 0, -w), (w, 0, -w), (w, 0, w), (-w, 0, w)]),
        ((0, 0, 1), [(-w, 0, w), (w, 0, w), (w, 1, w), (-w, 1, w)]),
        ((0, 0, -1), [(w, 0, -w), (-w, 0, -w), (-w, 1, -w), (w, 1, -w)]),
    ]
    positions, normals, uvs, indices = [], [], [], []
    for normal, corners in faces:
        base = len(positions)
        for corner, uv in zip(corners, [(0, 1), (1, 1), (1, 0), (0, 0)]):
            positions.append(corner)
            normals.append(normal)
            uvs.append(uv)
        indices += [base, base + 1, base + 2, base, base + 2, base + 3]
    return positions, normals, uvs, indices


class Buffer:
    def __init__(self):
        self.data = bytearray()
        self.views = []
        self.accessors = []

    def add(self, fmt, values, accessor, target=None):
        while len(self.data) % 4:
            self.data.append(0)
        start = len(self.data)
        for value in values:
            self.data += struct.pack(fmt, *(value if isinstance(value, (tuple, list)) else (value,)))
        view = {'buffer': 0, 'byteOffset': start, 'byteLength': len(self.data) - start}
        if target is not None:
            view['target'] = target
        self.views.append(view)
        self.accessors.append({'bufferView': len(self.views) - 1, **accessor})
        return len(self.accessors) - 1


def main():
    positions, normals, uvs, indices = box()
    buf = Buffer()
    count = len(positions)
    a_pos = buf.add('<3f', positions, {'componentType': 5126, 'count': count, 'type': 'VEC3',
                                       'min': [-HALF_WIDTH, 0.0, -HALF_WIDTH], 'max': [HALF_WIDTH, 1.0, HALF_WIDTH]},
                    34962)
    a_nrm = buf.add('<3f', normals, {'componentType': 5126, 'count': count, 'type': 'VEC3'}, 34962)
    a_uv = buf.add('<2f', uvs, {'componentType': 5126, 'count': count, 'type': 'VEC2'}, 34962)
    a_jnt = buf.add('<4B', [(0, 0, 0, 0)] * count, {'componentType': 5121, 'count': count, 'type': 'VEC4'}, 34962)
    a_wgt = buf.add('<4f', [(1.0, 0.0, 0.0, 0.0)] * count, {'componentType': 5126, 'count': count, 'type': 'VEC4'},
                    34962)
    a_idx = buf.add('<H', indices, {'componentType': 5123, 'count': len(indices), 'type': 'SCALAR'}, 34963)
    identity = (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)
    a_ibm = buf.add('<16f', [identity], {'componentType': 5126, 'count': 1, 'type': 'MAT4'})

    # Clips: (name, [(time, scale)]); every clip keys the Root bone's scale only.
    clips = [('Standing', [(0.0, 1.0), (1.0, 1.0)]),
             ('Death', [(0.0, 1.0), (FRAME, 0.0)]),
             ('Dead', [(0.0, 0.0), (1.0, 0.0)])]
    animations = []
    for name, keys in clips:
        a_t = buf.add('<f', [t for t, _ in keys], {'componentType': 5126, 'count': len(keys), 'type': 'SCALAR',
                                                    'min': [keys[0][0]], 'max': [keys[-1][0]]})
        a_s = buf.add('<3f', [(s, s, s) for _, s in keys], {'componentType': 5126, 'count': len(keys),
                                                             'type': 'VEC3'})
        animations.append({'name': name, 'samplers': [{'input': a_t, 'output': a_s, 'interpolation': 'STEP'}],
                           'channels': [{'sampler': 0, 'target': {'node': 1, 'path': 'scale'}}]})

    gltf = {
        'asset': {'version': '2.0', 'generator': 'kr_breakable_actor_claude/scripts/build_box.py'},
        'scene': 0,
        'scenes': [{'nodes': [0]}],
        'nodes': [{'name': 'BoxRig', 'children': [1, 2]},
                  {'name': 'Root'},
                  {'name': 'UnseenBox', 'mesh': 0, 'skin': 0}],
        'skins': [{'joints': [1], 'inverseBindMatrices': a_ibm, 'skeleton': 1}],
        'meshes': [{'name': 'UnseenBox', 'primitives': [{
            'attributes': {'POSITION': a_pos, 'NORMAL': a_nrm, 'TEXCOORD_0': a_uv, 'JOINTS_0': a_jnt,
                           'WEIGHTS_0': a_wgt},
            'indices': a_idx, 'material': 0}]}],
        'materials': [{'name': 'Unseen', 'alphaMode': 'BLEND', 'doubleSided': False,
                       'pbrMetallicRoughness': {'baseColorFactor': [1.0, 1.0, 1.0, 0.0], 'metallicFactor': 0.0,
                                                'roughnessFactor': 1.0}}],
        'animations': animations,
        'buffers': [{'byteLength': 0}],
        'bufferViews': buf.views,
        'accessors': buf.accessors,
    }
    while len(buf.data) % 4:
        buf.data.append(0)
    gltf['buffers'][0]['byteLength'] = len(buf.data)
    text = json.dumps(gltf, separators=(',', ':')).encode('utf-8')
    text += b' ' * ((4 - len(text) % 4) % 4)
    total = 12 + 8 + len(text) + 8 + len(buf.data)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('wb') as handle:
        handle.write(struct.pack('<III', 0x46546C67, 2, total))
        handle.write(struct.pack('<II', len(text), 0x4E4F534A))
        handle.write(text)
        handle.write(struct.pack('<II', len(buf.data), 0x004E4942))
        handle.write(bytes(buf.data))
    print(f'wrote {OUT} ({total} bytes, {len(indices) // 3} triangles, clips {[c[0] for c in clips]})')


if __name__ == '__main__':
    main()
