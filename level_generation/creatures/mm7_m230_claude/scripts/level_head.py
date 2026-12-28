#!/usr/bin/env python3
"""Level the head of MM7's Fighter Plate (m230) in its clips (GitHub issue 253, 2026-12-28).

Its clips tilt B_Head about 17 degrees up over a level bind pose, and the engine's head look adds its turn toward the
party on top, so the closed helmet stared at the ceiling. This pitches only B_Head's rotation keys (a leaf bone: nothing
else moves) by TILT, down. In the fidget, which throws the head back to 60 degrees, what is left above KNEE is
compressed. The Hit clip keeps its snap: the correction fades out toward its middle and returns for its last frame,
which meets the stand. Death fades it out as the body falls, so the lying pose and the Dead clip are unchanged.

    level_head.py <source.glb> <export.glb>
"""
import json
import struct
import sys

import numpy as np

HEAD = 'B_Head'
TILT = 16.5
KNEE, OVER = 12.0, 0.3
UNCHANGED = {'Dead'}


def multiply(a, b):
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def conjugate(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def rotate(q, v):
    return multiply(multiply(q, np.append(v, 0.0)), conjugate(q))[:3]


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def main():
    source, target = sys.argv[1:]
    data = bytearray(open(source, 'rb').read())
    length = struct.unpack_from('<I', data, 12)[0]
    gltf = json.loads(data[20:20 + length])
    base = 28 + length

    def view(index):
        accessor = gltf['accessors'][index]
        assert accessor['componentType'] == 5126 and 'sparse' not in accessor
        buffer_view = gltf['bufferViews'][accessor['bufferView']]
        width = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[accessor['type']]
        stride = buffer_view.get('byteStride') or width * 4
        return np.ndarray((accessor['count'], width), '<f4', data,
                          base + buffer_view.get('byteOffset', 0) + accessor.get('byteOffset', 0), (stride, 4))

    nodes = gltf['nodes']
    names = [node.get('name') for node in nodes]
    parent = {child: i for i, node in enumerate(nodes) for child in node.get('children', [])}
    head = names.index(HEAD)
    chain = []
    node = parent.get(head)
    while node is not None:
        chain.insert(0, node)
        node = parent.get(node)
    # The bind pose is the rest pose, level, facing +Z: the head's forward in its own space.
    rest = np.array([0.0, 0.0, 0.0, 1.0])
    for node in chain + [head]:
        rest = multiply(rest, nodes[node].get('rotation', [0, 0, 0, 1]))
    forward = rotate(conjugate(rest), np.array([0.0, 0.0, 1.0]))

    uses = {}
    for animation in gltf['animations']:
        for sampler in animation['samplers']:
            uses[sampler['output']] = uses.get(sampler['output'], 0) + 1
    for animation in gltf['animations']:
        if animation['name'] in UNCHANGED:
            continue
        rotations = {c['target']['node']: animation['samplers'][c['sampler']] for c in animation['channels']
                     if c['target']['path'] == 'rotation'}
        sampler = rotations[head]
        assert sampler.get('interpolation', 'LINEAR') == 'LINEAR' and uses[sampler['output']] == 1
        times, keys = view(sampler['input'])[:, 0], view(sampler['output'])

        def sampled(node, time):
            if node not in rotations:
                return np.array(nodes[node].get('rotation', [0, 0, 0, 1]), float)
            assert rotations[node].get('interpolation', 'LINEAR') == 'LINEAR'
            at, values = view(rotations[node]['input'])[:, 0], view(rotations[node]['output'])
            right = int(np.clip(np.searchsorted(at, time), 1, len(at) - 1)) if len(at) > 1 else 0
            if right == 0:
                return values[0].astype(float)
            a, b = values[right - 1].astype(float), values[right].astype(float)
            t = np.clip((time - at[right - 1]) / (at[right] - at[right - 1]), 0.0, 1.0)
            mixed = a + (b if a @ b >= 0 else -b) * t - a * t
            return mixed / np.linalg.norm(mixed)

        before, after = [], []
        for k, time in enumerate(times):
            above = np.array([0.0, 0.0, 0.0, 1.0])
            for node in chain:
                above = multiply(above, sampled(node, time))
            above /= np.linalg.norm(above)
            world = multiply(above, keys[k].astype(float))
            facing = rotate(world, forward)
            up = np.degrees(np.arctan2(facing[1], np.hypot(facing[0], facing[2])))
            part = (time - times[0]) / (times[-1] - times[0])
            down = TILT
            if animation['name'] == 'Hit':
                down *= 1.0 - smooth(min(part, 1.0 - part) / 0.3)
            elif animation['name'] == 'Death':
                down *= 1.0 - smooth(part / 0.4)
            elif animation['name'] == 'Fidget':
                # Its glance down (-20) stays as it was.
                down = TILT * smooth((up + 20.0) / 20.0) + max(0.0, up - TILT - KNEE) * (1.0 - OVER)
            side = np.cross(facing, [0.0, 1.0, 0.0])
            side /= np.linalg.norm(side)
            half = np.radians(-down) / 2.0
            turned = multiply(np.append(side * np.sin(half), np.cos(half)), world)
            local = multiply(conjugate(above), turned)
            local /= np.linalg.norm(local)
            keys[k] = local if local @ keys[k] >= 0 else -local
            before.append(up)
            after.append(up - down)
        accessor = gltf['accessors'][sampler['output']]
        if 'min' in accessor:
            accessor['min'] = [float(value) for value in keys.min(axis=0)]
            accessor['max'] = [float(value) for value in keys.max(axis=0)]
        print(f"{animation['name']:9} head elevation {min(before):6.1f}..{max(before):5.1f}"
              f" -> {min(after):6.1f}..{max(after):5.1f}")
    header = json.dumps(gltf, separators=(',', ':'), ensure_ascii=False).encode()
    header += b' ' * (-len(header) % 4)
    binary = bytes(data[20 + length:])
    with open(target, 'xb') as file:
        file.write(struct.pack('<4sIII4s', b'glTF', 2, 20 + len(header) + len(binary), len(header), b'JSON'))
        file.write(header + binary)


if __name__ == '__main__':
    main()
