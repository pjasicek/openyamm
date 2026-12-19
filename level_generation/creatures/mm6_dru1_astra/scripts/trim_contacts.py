"""Blender: far-level contacts in every clip at 30 fps, v7 against a candidate. Triangles of the far body are tagged
by their dominant joint (limbs, legs, panel); the cloak is the cloth primitive, the head the head primitive. Pairs of
intersecting triangles: cloak x limbs, cloak x head, panel x legs, and cloak x cloak (triangles that share no point).
v7 touches on every frame already (hood around the hair, the rolled cloak edge), so a candidate pair is new when no v7
pair of the same kind lies within 2 cm in the same frame. Only limb and panel contacts are gated: the hood always cuts the
hair and the outer cloak its lining, and larger triangles only count those differently. The bind-pose triangles of new
gated pairs are written for trim_build.py, which locks the original vertices under them. Usage:
blender --background --factory-startup --python trim_contacts.py -- <v7.glb> <candidate.glb> <out.json>"""
import json
import sys
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose  # noqa: E402

LIMBS = ('Thigh', 'Calf', 'Foot', 'Toe', 'UpperArm', 'Forearm', 'Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
LEGS = ('Thigh', 'Calf', 'Foot', 'Toe')
FPS = 30.0


def primitive(glb, p):
    t = glb.accessor(p['indices']).astype(np.int64).reshape(-1, 3)
    w = glb.accessor(p['attributes']['WEIGHTS_0']).astype(np.float64)
    return dict(pos=glb.accessor(p['attributes']['POSITION']).astype(np.float64), tri=t,
                joints=glb.accessor(p['attributes']['JOINTS_0']).astype(np.int64),
                weights=w / np.maximum(w.sum(1, keepdims=True), 1e-12))


def dominant_names(glb, model, prim):
    names = [glb.json['nodes'][j].get('name', '') for j in model.joints]
    vertex = prim['joints'][np.arange(len(prim['pos'])), np.argmax(prim['weights'], 1)]
    out = []
    for t in prim['tri']:
        values, counts = np.unique(vertex[t], return_counts=True)
        out.append(names[values[np.argmax(counts)]])
    return out


def skin(prim, palette):
    blended = np.einsum('vk,vkij->vij', prim['weights'], palette[prim['joints']])
    return np.einsum('vij,vj->vi', blended, np.c_[prim['pos'], np.ones(len(prim['pos']))])[:, :3]


def tree(points, tris):
    return BVHTree.FromPolygons(points.tolist(), tris.tolist(), all_triangles=True) if len(tris) else None


def contacts(glb, model, level):
    """{(clip, frame, kind): list of (point (posed, m), bind positions of the trimmable vertices involved)}."""
    mesh = next(m for m in glb.json['meshes'] if m['name'] == f'Druidess_LOD{level}')
    body, head, cloak = (primitive(glb, p) for p in mesh['primitives'])
    names = dominant_names(glb, model, body)
    limb_t = body['tri'][[any(k in n for k in LIMBS) for n in names]]
    leg_t = body['tri'][[any(k in n for k in LEGS) for n in names]]
    panel_t = body['tri'][['Panel' in n for n in names]]
    welded = np.unique(cloak['pos'].astype(np.float32), axis=0, return_inverse=True)[1].reshape(-1)
    cloak_points = welded[cloak['tri']]
    found = {}
    frames = {}
    for clip in model.clips:
        times = model.clip_times(clip)
        samples = np.arange(times[0], times[-1] + 1e-6, 1.0 / FPS)
        frames[clip] = len(samples)
        for f, time in enumerate(samples):
            world = model.world(model.sample(clip, float(time)))
            palette = world[model.joints] @ model.inverse_binds
            b, h, c = skin(body, palette), skin(head, palette), skin(cloak, palette)
            tc, tl, th = tree(c, cloak['tri']), tree(b, limb_t), tree(h, head['tri'])
            tp, tg = tree(b, panel_t), tree(b, leg_t)
            kinds = {
                'cloak_limbs': (tc.overlap(tl), (c, cloak['tri'], cloak['pos']), (b, limb_t, body['pos'])),
                'cloak_head': (tc.overlap(th), (c, cloak['tri'], cloak['pos']), None),
                'panel_legs': (tp.overlap(tg) if tp and tg else [], (b, panel_t, body['pos']),
                               (b, leg_t, body['pos'])),
                'cloak_self': ([(i, j) for i, j in tc.overlap(tc)
                                if i < j and not set(cloak_points[i]) & set(cloak_points[j])],
                               (c, cloak['tri'], cloak['pos']), (c, cloak['tri'], cloak['pos'])),
            }
            for kind, (pairs, first, second) in kinds.items():
                for i, j in pairs:
                    point = first[0][first[1][i]].mean(0)
                    bind = [first[2][first[1][i]]]
                    if second is not None:
                        point = (point + second[0][second[1][j]].mean(0)) / 2
                        bind.append(second[2][second[1][j]])
                    found.setdefault((clip, f, kind), []).append((point, np.concatenate(bind)))
    return found, frames


def main():
    args = sys.argv[sys.argv.index('--') + 1:]
    reference_path, candidate_path, out = args
    radius = 0.02
    gated = ('cloak_limbs', 'panel_legs')
    result = {'reference': reference_path, 'candidate': candidate_path, 'radius_m': radius, 'gated': gated}
    lock = {}
    for level in (2, 3):
        runs = []
        for path in (reference_path, candidate_path):
            glb = glb_pose.Glb(path)
            runs.append(contacts(glb, glb_pose.Model(glb), level))
        (ref, frames), (cand, _) = runs
        summary, positions = {}, []
        for key, items in cand.items():
            clip, f, kind = key
            known = np.array([p for p, _ in ref.get(key, [])]).reshape(-1, 3)
            for point, bind in items:
                entry = summary.setdefault(clip, {}).setdefault(kind, [0, 0, set()])
                entry[0] += 1
                if not len(known) or np.linalg.norm(known - point, axis=1).min() > radius:
                    entry[1] += 1
                    entry[2].add(f)
                    if kind in gated:
                        positions.extend(bind.reshape(-1, 3, 3).tolist())
        for clip, kinds in summary.items():
            for kind, (pairs, new_pairs, new_frames) in kinds.items():
                kinds[kind] = {'pairs': pairs, 'new_pairs': new_pairs, 'new_frames': len(new_frames)}
        reference_pairs = {}
        for (clip, f, kind), items in ref.items():
            reference_pairs.setdefault(clip, {}).setdefault(kind, 0)
            reference_pairs[clip][kind] += len(items)
        new_total = sum(v['new_pairs'] for kinds in summary.values() for k, v in kinds.items() if k in gated)
        result[f'LOD{level}'] = {'frames': frames, 'candidate': summary, 'reference_pairs': reference_pairs,
                                 'new_pairs': new_total}
        lock[f'LOD{level}'] = np.unique(np.round(np.array(positions).reshape(-1, 9), 7), axis=0).tolist() \
            if positions else []
        print(f'LOD{level}: new gated contact pairs {new_total}; ' + json.dumps(
            {c: {k: v for k, v in kinds.items() if v['new_pairs']} for c, kinds in summary.items()}), flush=True)
    result['lock_triangles'] = lock
    Path(out).write_text(json.dumps(result, indent=1))


main()
