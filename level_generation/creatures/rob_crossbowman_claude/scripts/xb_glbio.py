"""Crossbowman (lane L6b): GLB rewrite helpers on glb_pose.Glb: replace a clip's channels with new keys, and compact
the file (drop accessors and buffer views nothing references, re-pack the binary chunk in order)."""
import numpy as np


def set_clip(glb, name, times, channels):
    """Replace (or add) animation `name`: channels = list of (node index, path, values (n, k)) sharing `times`
    (LINEAR). One input accessor for the clip."""
    doc = glb.json
    anims = doc.setdefault('animations', [])
    idx = next((i for i, a in enumerate(anims) if a.get('name') == name), None)
    inp = glb.append_accessor(np.asarray(times, np.float32).reshape(-1, 1), 'SCALAR')
    samplers, chans = [], []
    for node, path, values in channels:
        values = np.asarray(values, np.float32)
        kind = {'rotation': 'VEC4', 'translation': 'VEC3', 'scale': 'VEC3'}[path]
        out = glb.append_accessor(values.reshape(len(times), -1), kind)
        samplers.append({'input': inp, 'output': out, 'interpolation': 'LINEAR'})
        chans.append({'sampler': len(samplers) - 1, 'target': {'node': int(node), 'path': path}})
    anim = {'name': name, 'samplers': samplers, 'channels': chans}
    if idx is None:
        anims.append(anim)
    else:
        anims[idx] = anim


def compact(glb):
    """Keep only referenced accessors and buffer views; rebuild the binary chunk."""
    doc = glb.json
    used_acc = set()

    def acc(i):
        used_acc.add(i)
        return i
    for m in doc.get('meshes', []):
        for p in m['primitives']:
            for k in p['attributes']:
                acc(p['attributes'][k])
            if 'indices' in p:
                acc(p['indices'])
            for t in p.get('targets', []):
                for k in t:
                    acc(t[k])
    for s in doc.get('skins', []):
        if 'inverseBindMatrices' in s:
            acc(s['inverseBindMatrices'])
    for a in doc.get('animations', []):
        for s in a['samplers']:
            acc(s['input'])
            acc(s['output'])
    # accessors referenced from extras (none expected) are kept by scanning ints is unsafe: refuse if any extras name
    # an accessor key
    acc_order = sorted(used_acc)
    acc_map = {old: new for new, old in enumerate(acc_order)}
    used_views = set(doc['accessors'][i]['bufferView'] for i in acc_order if 'bufferView' in doc['accessors'][i])
    used_views |= set(im['bufferView'] for im in doc.get('images', []) if 'bufferView' in im)
    view_order = sorted(used_views)
    view_map = {old: new for new, old in enumerate(view_order)}
    new_bin = bytearray()
    new_views = []
    for old in view_order:
        v = dict(doc['bufferViews'][old])
        start = v.get('byteOffset', 0)
        data = glb.bin[start:start + v['byteLength']]
        new_bin += b'\0' * (-len(new_bin) % 4)
        v['byteOffset'] = len(new_bin)
        new_bin += data
        new_views.append(v)
    new_acc = []
    for old in acc_order:
        a = dict(doc['accessors'][old])
        if 'bufferView' in a:
            a['bufferView'] = view_map[a['bufferView']]
        new_acc.append(a)
    for m in doc.get('meshes', []):
        for p in m['primitives']:
            p['attributes'] = {k: acc_map[v] for k, v in p['attributes'].items()}
            if 'indices' in p:
                p['indices'] = acc_map[p['indices']]
            if 'targets' in p:
                p['targets'] = [{k: acc_map[v] for k, v in t.items()} for t in p['targets']]
    for s in doc.get('skins', []):
        if 'inverseBindMatrices' in s:
            s['inverseBindMatrices'] = acc_map[s['inverseBindMatrices']]
    for a in doc.get('animations', []):
        for s in a['samplers']:
            s['input'] = acc_map[s['input']]
            s['output'] = acc_map[s['output']]
    for im in doc.get('images', []):
        if 'bufferView' in im:
            im['bufferView'] = view_map[im['bufferView']]
    doc['accessors'] = new_acc
    doc['bufferViews'] = new_views
    glb.bin = new_bin
    doc['buffers'][0]['byteLength'] = len(new_bin)
