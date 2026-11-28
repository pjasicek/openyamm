"""Copy one animation from a rig-only GLB (Blender export of the same Rig) into the accepted model GLB, by node name.

    python3 scripts/graft_clip.py <model.glb> <animation.glb> <clip> <out.glb> [--check Standing]

The meshes, skins, materials and every other animation stay byte for byte; the clip's keys are appended to the binary
chunk and an existing animation of that name is replaced. `--check <clip>` first requires that clip's keys to match
between the two files (same rest skeleton, same units) or stops.
"""
import json
import struct
import sys

import numpy as np

COMPONENTS = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}


def read_glb(path):
    data = open(path, 'rb').read()
    json_length = struct.unpack('<I', data[12:16])[0]
    document = json.loads(data[20:20 + json_length])
    offset = 20 + json_length
    bin_length = struct.unpack('<I', data[offset:offset + 4])[0]
    return document, bytearray(data[offset + 8:offset + 8 + bin_length])


def write_glb(path, document, binary):
    while len(binary) % 4:
        binary.append(0)
    document['buffers'][0]['byteLength'] = len(binary)
    text = json.dumps(document, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    total = 12 + 8 + len(text) + 8 + len(binary)
    with open(path, 'wb') as handle:
        handle.write(struct.pack('<III', 0x46546C67, 2, total))
        handle.write(struct.pack('<II', len(text), 0x4E4F534A) + text)
        handle.write(struct.pack('<II', len(binary), 0x004E4942) + bytes(binary))


def accessor(document, binary, index):
    item = document['accessors'][index]
    view = document['bufferViews'][item['bufferView']]
    count, width = item['count'], COMPONENTS[item['type']]
    start = view.get('byteOffset', 0) + item.get('byteOffset', 0)
    return np.frombuffer(bytes(binary[start:start + count * width * 4]), np.float32).reshape(count, width)


def channels(document, binary, name):
    animation = next((a for a in document.get('animations', []) if a['name'] == name), None)
    if animation is None:
        sys.exit(f'no animation {name}')
    out = {}
    for channel in animation['channels']:
        sampler = animation['samplers'][channel['sampler']]
        key = (document['nodes'][channel['target']['node']]['name'], channel['target']['path'])
        out[key] = (accessor(document, binary, sampler['input']), accessor(document, binary, sampler['output']),
                    sampler.get('interpolation', 'LINEAR'))
    return out


def main():
    arguments = sys.argv[1:]
    check = None
    if '--check' in arguments:
        index = arguments.index('--check')
        check = arguments[index + 1]
        del arguments[index:index + 2]
    model_path, animation_path, clip, out_path = arguments
    model, model_bin = read_glb(model_path)
    source, source_bin = read_glb(animation_path)
    if check:
        ours, theirs = channels(model, model_bin, check), channels(source, source_bin, check)
        worst = 0.0
        for key, (_, values, _) in ours.items():
            if key not in theirs or len(theirs[key][1]) != len(values):
                sys.exit(f'--check {check}: channel {key} differs in shape')
            difference = np.abs(values - theirs[key][1]).max()
            if key[1] == 'rotation':
                difference = min(difference, np.abs(values + theirs[key][1]).max())
            worst = max(worst, float(difference))
        if worst > 1e-4:
            sys.exit(f'--check {check}: keys differ by up to {worst}')
        print(f'check {check}: {len(ours)} channels match (max difference {worst:.2e})')
    nodes = {node.get('name'): index for index, node in enumerate(model['nodes'])}
    model['animations'] = [a for a in model.get('animations', []) if a['name'] != clip]
    animation = {'name': clip, 'channels': [], 'samplers': []}
    for (node_name, path), (times, values, interpolation) in channels(source, source_bin, clip).items():
        if node_name not in nodes:
            continue
        indices = []
        for array, kind in ((times, 'SCALAR'), (values, {1: 'SCALAR', 3: 'VEC3', 4: 'VEC4'}[values.shape[1]])):
            while len(model_bin) % 4:
                model_bin.append(0)
            raw = np.ascontiguousarray(array, np.float32).tobytes()
            model['bufferViews'].append({'buffer': 0, 'byteOffset': len(model_bin), 'byteLength': len(raw)})
            model_bin.extend(raw)
            item = {'bufferView': len(model['bufferViews']) - 1, 'componentType': 5126, 'count': len(array),
                    'type': kind}
            if kind == 'SCALAR' and array is times:
                item['min'], item['max'] = [float(times.min())], [float(times.max())]
            model['accessors'].append(item)
            indices.append(len(model['accessors']) - 1)
        animation['samplers'].append({'input': indices[0], 'output': indices[1], 'interpolation': interpolation})
        animation['channels'].append({'sampler': len(animation['samplers']) - 1,
                                      'target': {'node': nodes[node_name], 'path': path}})
    model['animations'].append(animation)
    write_glb(out_path, model, model_bin)
    print(f'{clip}: {len(animation["channels"])} channels grafted -> {out_path}')


if __name__ == '__main__':
    main()
