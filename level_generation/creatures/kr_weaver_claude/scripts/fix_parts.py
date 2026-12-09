#!/usr/bin/env python3
"""C-04: mends the detached parts Kore's copy inherits from MM7's spider (audit before:
output/kore/C/audits/kr_weaver_detached.md). Animation, skin and vertex data only; textures, UVs and LODs untouched.

1. Fang pivots. MM7's Fang_L and Fang_R joints sit about 40 cm beside their fangs, so every clip that turns them
   (Death 24 degrees, Attack, Hit, Fidget, the runs) swings the fangs bodily off the head. Each joint moves to its
   fang's root (where the fang meets the body): the rest translation, the inverse bind matrix and the clips'
   constant translation keys change; the rotation keys stay, so the fangs now flex about their roots.
2. The claw piece on Femur_L1 (the audit's part 24, 16 mm off its leg at bind, in every pose) moves onto the leg by
   its gap plus 3 mm (LOD0; at LOD1 and beyond the gap is under a pixel).
3. The two palps beside the fangs (parts 12 and 23, on the fang joints but 7 cm from the head, resting on the front
   femurs): weighted wholly to the femur they rest on, so they ride the leg instead of swinging off it.
4. The small plate on the carapace weighted to Femur_L3 (part 18, 19 mm off the thorax at the end of Death): weighted
   wholly to Thorax.

    fix_parts.py <in.glb> <out.glb>
"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve()
CREATURES = HERE.parents[2]
sys.path.insert(0, str(CREATURES / 'claude_shared/floor'))
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import glb_pose  # noqa: E402
from detached_parts_audit import Creature  # noqa: E402

FANGS = ('Fang_L', 'Fang_R')
CLAW = {'component': 24, 'triangles': 142, 'joint': 'Femur_L1', 'gap_extra': 0.003}   # the audit's part
HIP = {'joint': 'Femur_L3', 'to': 'Thorax', 'max_triangles': 80}
PALP_FROM_BODY = 0.03          # a fang-joint piece farther than this from the body is a palp


def node_index(glb, name):
    return next(i for i, node in enumerate(glb.json['nodes']) if node.get('name') == name)


def vertex_owner(creature):
    """For each concatenated LOD0 vertex: (primitive index in creature.model.primitives, local index)."""
    owner = []
    for index, primitive in enumerate(creature.model.primitives):
        owner += [(index, k) for k in range(len(primitive['positions']))]
    return owner


def write_vec(glb, accessor_index, values):
    """Writes float32 rows into an existing float accessor in place (same count) and refreshes min and max."""
    accessor = glb.json['accessors'][accessor_index]
    assert accessor['componentType'] == 5126 and 'sparse' not in accessor
    view = glb.json['bufferViews'][accessor['bufferView']]
    width = glb_pose.WIDTHS[accessor['type']]
    stride = view.get('byteStride', 0) or 4 * width
    start = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
    raw = np.ndarray((accessor['count'], width), dtype=np.float32, buffer=glb.bin, offset=start, strides=(stride, 4))
    raw[:] = values.astype(np.float32)
    accessor['min'] = raw.min(axis=0).tolist()
    accessor['max'] = raw.max(axis=0).tolist()


def fang_pivots(creature, log):
    glb, model = creature.glb, creature.model
    nodes = glb.json['nodes']
    rest_world = model.world({})
    names = [nodes[j]['name'] for j in model.joints]
    body = creature.rest[creature.comp_verts[creature.body]]
    inverse_binds = model.inverse_binds.copy()
    for fang in FANGS:
        joint = node_index(glb, fang)
        assert not nodes[joint].get('children'), f'{fang} has children'
        slot = names.index(fang)
        # The fang's vertices: every LOD0 vertex whose dominant joint is the fang.
        points = []
        for primitive in model.primitives:
            if primitive['skinned']:
                dominant = primitive['joints'][np.arange(len(primitive['joints'])), primitive['weights'].argmax(1)]
                points.append(primitive['positions'][dominant == slot])
        points = np.concatenate(points)
        distance = np.array([np.min(np.linalg.norm(body - p, axis=1)) for p in points])
        root = points[distance <= distance.min() + 0.01].mean(axis=0)
        parent = model.parent[joint]
        translation, rotation, scale = model.rest[joint]
        new_translation = (np.linalg.inv(rest_world[parent]) @ np.append(root, 1.0))[:3]
        new_world = rest_world[parent] @ glb_pose.trs_matrix(new_translation, rotation, scale)
        inverse_binds[slot] = np.linalg.inv(new_world)
        nodes[joint]['translation'] = new_translation.tolist()
        moved = np.linalg.norm(rest_world[joint][:3, 3] - root)
        keys = 0
        for animation in glb.json['animations']:
            for channel in animation['channels']:
                if channel['target']['node'] == joint and channel['target']['path'] == 'translation':
                    sampler = animation['samplers'][channel['sampler']]
                    old = glb.accessor(sampler['output'])
                    assert np.abs(old - translation).max() < 1e-4, f'{fang} translation is animated'
                    sampler['output'] = glb.append_accessor(np.tile(new_translation, (len(old), 1)), 'VEC3')
                    keys += 1
        log(f'{fang}: pivot moved {moved * 1000:.0f} mm to the fang root {np.round(root, 3).tolist()} '
            f'(nearest the body {distance.min() * 1000:.1f} mm); {keys} translation channels rekeyed')
    skin = glb.json['skins'][0]
    skin['inverseBindMatrices'] = glb.append_accessor(inverse_binds.transpose(0, 2, 1).reshape(-1, 16), 'MAT4')


def source_primitive(glb, primitive):
    """The glTF primitive behind one of glb_pose.Model's LOD0 primitives (matched by node and positions)."""
    mesh = glb.json['meshes'][glb.json['nodes'][primitive['node']]['mesh']]
    return next(p for p in mesh['primitives']
                if np.array_equal(glb.accessor(p['attributes']['POSITION']).astype(np.float64), primitive['positions']))


def weld_claw(creature, log):
    """Moves the floating claw piece (the audit's part 24) onto the nearest vertex of a larger component (a holder,
    as the audit's root rules have it), by the gap plus 3 mm."""
    owner = vertex_owner(creature)
    rest = creature.rest
    k = CLAW['component']
    assert creature.comp_joint[k] == CLAW['joint'] and len(creature.comp_tris[k]) == CLAW['triangles'], \
        'the claw is no longer component 24: re-read the audit'
    verts = creature.comp_verts[k]
    holders = np.concatenate([creature.comp_verts[j] for j in range(creature.ncomp)
                              if j != k and creature.comp_area[j] > creature.comp_area[k]])
    gaps, nearest = cKDTree(rest[holders]).query(rest[verts])
    vertex, target = verts[int(gaps.argmin())], holders[nearest[int(gaps.argmin())]]
    gap = gaps.min()
    direction = rest[target] - rest[vertex]
    shift = direction / np.linalg.norm(direction) * (gap + CLAW['gap_extra'])
    by_primitive = {}
    for v in verts:
        index, local = owner[v]
        by_primitive.setdefault(index, []).append(local)
    for index, locals_ in by_primitive.items():
        primitive = creature.model.primitives[index]
        positions = primitive['positions'].copy()
        positions[np.array(locals_)] += shift
        write_vec(creature.glb, creature.sources[index]['attributes']['POSITION'], positions)
        primitive['positions'] = positions
    creature.rest[verts] += shift
    log(f'claw: component {k} ({len(verts)} vertices) moved {np.linalg.norm(shift) * 1000:.1f} mm '
        f'(vertex gap {gap * 1000:.1f} mm)')


def rigid(creature, k, joint_name):
    """Every vertex of component k weighted wholly to one joint."""
    glb, model = creature.glb, creature.model
    names = [glb.json['nodes'][j]['name'] for j in model.joints]
    slot = names.index(joint_name)
    owner = vertex_owner(creature)
    by_primitive = {}
    for v in creature.comp_verts[k]:
        index, local = owner[v]
        by_primitive.setdefault(index, []).append(local)
    for index, locals_ in by_primitive.items():
        source = creature.sources[index]
        joints = glb.accessor(source['attributes']['JOINTS_0']).astype(np.int64)
        weights = glb.accessor(source['attributes']['WEIGHTS_0']).astype(np.float64)
        locals_ = np.array(locals_)
        joints[locals_] = [slot, 0, 0, 0]
        weights[locals_] = [1.0, 0.0, 0.0, 0.0]
        assert glb.json['accessors'][source['attributes']['WEIGHTS_0']]['componentType'] == 5126, 'weights not float'
        write_vec(glb, source['attributes']['WEIGHTS_0'], weights)
        joint_accessor = glb.json['accessors'][source['attributes']['JOINTS_0']]
        dtype = np.dtype(glb_pose.COMPONENTS[joint_accessor['componentType']])
        view = glb.json['bufferViews'][joint_accessor['bufferView']]
        start = view.get('byteOffset', 0) + joint_accessor.get('byteOffset', 0)
        stride = view.get('byteStride', 0) or dtype.itemsize * 4
        raw = np.ndarray((joint_accessor['count'], 4), dtype=dtype, buffer=glb.bin, offset=start,
                         strides=(stride, dtype.itemsize))
        raw[:] = joints.astype(dtype)


def palps(creature, log):
    """Fang-joint pieces away from the body ride the joint of the larger piece they rest on at bind."""
    rest = creature.rest
    body = cKDTree(rest[creature.comp_verts[creature.body]])
    for k in range(creature.ncomp):
        if creature.comp_joint[k] not in FANGS or body.query(rest[creature.comp_verts[k]])[0].min() < PALP_FROM_BODY:
            continue
        best = None
        for j in range(creature.ncomp):
            if j == k or creature.comp_area[j] <= creature.comp_area[k] or creature.comp_joint[j] in FANGS:
                continue
            gap = cKDTree(rest[creature.comp_verts[j]]).query(rest[creature.comp_verts[k]])[0].min()
            if best is None or gap < best[0]:
                best = (gap, creature.comp_joint[j], j)
        rigid(creature, k, best[1])
        log(f'palp: component {k} ({len(creature.comp_tris[k])} triangles) now rides {best[1]} '
            f'(rests on component {best[2]}, {best[0] * 1000:.1f} mm)')


def hip_plate(creature, log):
    for k in range(creature.ncomp):
        if creature.comp_joint[k] == HIP['joint'] and len(creature.comp_tris[k]) <= HIP['max_triangles'] \
                and creature.describe(k) == 'central':
            rigid(creature, k, HIP['to'])
            log(f'plate: component {k} ({len(creature.comp_tris[k])} triangles) now rides {HIP["to"]}')


def main():
    source, out = sys.argv[1], sys.argv[2]
    creature = Creature(source)
    creature.sources = [source_primitive(creature.glb, primitive) for primitive in creature.model.primitives]
    fang_pivots(creature, print)
    weld_claw(creature, print)
    palps(creature, print)
    hip_plate(creature, print)
    creature.glb.write(out)
    print('wrote', out)


if __name__ == '__main__':
    main()
