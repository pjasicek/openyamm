"""Shared helpers for the Pit Lord body build (lane K7a): GLB clip writing, compaction, pose helpers."""
from pathlib import Path
import sys

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

WORK = PROJECT / 'work/body'
BODY_SRC = REPO / 'assets_source/worlds/hesper/models/hh_drudge.glb'
DONOR_SRC = REPO / 'anim_library/humanoid_set/2Hand Axe.glb'


def unit(v):
    return v / max(float(np.linalg.norm(v)), 1e-12)


def rot_between(a, b):
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float))
    v = np.cross(a, b)
    c = float(a @ b)
    s = float(np.linalg.norm(v))
    if s < 1e-9:
        if c > 0:
            return np.eye(3)
        p = unit(np.cross(a, [1, 0, 0] if abs(a[0]) < 0.9 else [0, 1, 0]))
        return 2 * np.outer(p, p) - np.eye(3)
    k = v / s
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    ang = np.arctan2(s, c)
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def idx(glb):
    return {n.get('name'): i for i, n in enumerate(glb.json['nodes'])}


def add_clip(glb, name, times, locals_per_node, replace=True):
    """locals_per_node: {node: (T(n,3), R(n,4), S(n,3))} keyed at `times`."""
    anims = glb.json.setdefault('animations', [])
    if replace:
        anims[:] = [a for a in anims if a.get('name') != name]
    t_acc = glb.append_accessor(np.asarray(times, float).reshape(-1, 1), 'SCALAR')
    channels, samplers = [], []
    for node, (tr, ro, sc) in sorted(locals_per_node.items()):
        q = np.array(ro, float)
        q /= np.linalg.norm(q, axis=1, keepdims=True)
        for i in range(1, len(q)):
            if np.dot(q[i], q[i - 1]) < 0:
                q[i] = -q[i]
        for path, values, kind in (('translation', np.asarray(tr), 'VEC3'), ('rotation', q, 'VEC4'),
                                   ('scale', np.asarray(sc), 'VEC3')):
            out = glb.append_accessor(values, kind)
            samplers.append({'input': t_acc, 'output': out, 'interpolation': 'LINEAR'})
            channels.append({'sampler': len(samplers) - 1, 'target': {'node': int(node), 'path': path}})
    anims.append({'name': name, 'channels': channels, 'samplers': samplers})


def compact(glb):
    """Drop accessors and bufferViews nothing references (old clips), rebuilding the binary chunk."""
    d = glb.json
    used_acc = set()
    for m in d.get('meshes', []):
        for p in m['primitives']:
            used_acc.update(p['attributes'].values())
            if 'indices' in p:
                used_acc.add(p['indices'])
            for t in p.get('targets', []):
                used_acc.update(t.values())
    for s in d.get('skins', []):
        if 'inverseBindMatrices' in s:
            used_acc.add(s['inverseBindMatrices'])
    for a in d.get('animations', []):
        for s in a['samplers']:
            used_acc.update([s['input'], s['output']])
    acc_map = {old: new for new, old in enumerate(sorted(used_acc))}
    used_views = {d['accessors'][a]['bufferView'] for a in used_acc if 'bufferView' in d['accessors'][a]}
    used_views.update(img['bufferView'] for img in d.get('images', []) if 'bufferView' in img)
    view_map, new_bin, views = {}, bytearray(), []
    for old in sorted(used_views):
        v = dict(d['bufferViews'][old])
        start = v.get('byteOffset', 0)
        chunk = glb.bin[start:start + v['byteLength']]
        new_bin += b'\0' * (-len(new_bin) % 16)
        v['byteOffset'] = len(new_bin)
        new_bin += chunk
        view_map[old] = len(views)
        views.append(v)
    accessors = []
    for old in sorted(used_acc):
        a = dict(d['accessors'][old])
        if 'bufferView' in a:
            a['bufferView'] = view_map[a['bufferView']]
        accessors.append(a)
    d['accessors'], d['bufferViews'] = accessors, views
    for img in d.get('images', []):
        if 'bufferView' in img:
            img['bufferView'] = view_map[img['bufferView']]
    for m in d.get('meshes', []):
        for p in m['primitives']:
            p['attributes'] = {k: acc_map[v] for k, v in p['attributes'].items()}
            if 'indices' in p:
                p['indices'] = acc_map[p['indices']]
            p['targets'] = [{k: acc_map[v] for k, v in t.items()} for t in p.get('targets', [])] or p.pop('targets', None)
            if p.get('targets') is None:
                p.pop('targets', None)
    for s in d.get('skins', []):
        if 'inverseBindMatrices' in s:
            s['inverseBindMatrices'] = acc_map[s['inverseBindMatrices']]
    for a in d.get('animations', []):
        for s in a['samplers']:
            s['input'], s['output'] = acc_map[s['input']], acc_map[s['output']]
    glb.bin = new_bin
    d['buffers'][0]['byteLength'] = len(new_bin)
