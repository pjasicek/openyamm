"""Only the referenced buffers, from lod_repair_claude/splice_lods.py."""
import copy
def compact(doc, binary):
    used = set()
    for mesh in doc['meshes']:
        for primitive in mesh['primitives']:
            used |= set(primitive['attributes'].values()) | {primitive['indices']}
            for target in primitive.get('targets', []):
                used |= set(target.values())
    for skin in doc.get('skins', []):
        if 'inverseBindMatrices' in skin:
            used.add(skin['inverseBindMatrices'])
    for animation in doc.get('animations', []):
        for sampler in animation['samplers']:
            used |= {sampler['input'], sampler['output']}
    accessor_map = {old: new for new, old in enumerate(sorted(used))}
    views = sorted({doc['accessors'][i]['bufferView'] for i in used}
                   | {image['bufferView'] for image in doc.get('images', []) if 'bufferView' in image})
    view_map, packed, new_views = {}, bytearray(), []
    for new, old in enumerate(views):
        view = copy.deepcopy(doc['bufferViews'][old])
        start = view.get('byteOffset', 0)
        packed.extend(b'\0' * (-len(packed) % 4))
        view['byteOffset'] = len(packed)
        packed.extend(binary[start:start + view['byteLength']])
        new_views.append(view)
        view_map[old] = new
    doc['accessors'] = [dict(doc['accessors'][old], bufferView=view_map[doc['accessors'][old]['bufferView']])
                        for old in sorted(used)]
    doc['bufferViews'] = new_views
    for image in doc.get('images', []):
        if 'bufferView' in image:
            image['bufferView'] = view_map[image['bufferView']]
    for mesh in doc['meshes']:
        for primitive in mesh['primitives']:
            primitive['attributes'] = {k: accessor_map[v] for k, v in primitive['attributes'].items()}
            primitive['indices'] = accessor_map[primitive['indices']]
            for target in primitive.get('targets', []):
                for key in target:
                    target[key] = accessor_map[target[key]]
    for skin in doc.get('skins', []):
        if 'inverseBindMatrices' in skin:
            skin['inverseBindMatrices'] = accessor_map[skin['inverseBindMatrices']]
    for animation in doc.get('animations', []):
        for sampler in animation['samplers']:
            sampler['input'], sampler['output'] = accessor_map[sampler['input']], accessor_map[sampler['output']]
    return packed
