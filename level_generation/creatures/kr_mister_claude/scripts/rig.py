#!/usr/bin/env python3
"""C-17 Mister: the Smart Topology dome (284 pieces) on Hesper's corrupted drone skeleton and clips (lanes/C.md 6.1,
new mesh on a rig that exists; C_WORKLIST C-17). Untextured until --layout/--textures; written without Blender, as
C-08's rig (kr_rail_turret_claude/scripts/rig.py).

The drone (hh_drone_corrupt.glb, 0.525 tall, faces +z like our dome) turns and bobs `Body`, closes its `Lens` (scale
0.7 in Death) and swings three hanging tendon chains of three joints. Our mesh is scaled to the drone's height with its
bottom on the floor at rest, so `Body` (0.263 up) sits at the dome's waist band and keeps its rest.

- The lens (the inner disc of piece EYE_PIECE, centroid radius under LENS_R) goes on `Lens` (its joint moved to the
  lens, its translation keys offset by the move) and has its own flat material `Mister_Eye` (emission.py adds the glow).
- Three bells hang on the tendon chains (CHAINS): the pipe on `TendonN_1` (joint moved to the knuckle where the pipe
  leaves the underside), the neck and bell on `TendonN_2` (joint moved to the neck's top, where pipe and neck meet), so
  each bell swings from two ball joints and droops in Death. The knuckles stay on `Body`. The tendon joints' translation
  keys only repeat their rest (asserted), so they move with the joints.
- `Socket_Muzzle` moves from the drone's lens to the middle bell's mouth (child of `Tendon2_2`, upright): the row's
  `Water` missile leaves there.
- The other three bells, the dome, rim, underside, moss and the back eye ring stay on `Body`.

Floor rule: Death and Dead are lifted where a tilted bell would go under the floor and lowered so the corpse rests on
it (the engine drops a dead flier to the ground; its clip lands it). Primitives: 0 the body, 1 the lens.

    rig.py <smart topology glb> <out glb> [--layout <layout.npz> --textures <dir>]
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
CREATURES = HERE.parents[2]
REPO = HERE.parents[4]
sys.path.insert(0, str(CREATURES / 'claude_shared/floor'))
sys.path.insert(0, str(CREATURES / 'kr_arborist_claude/scripts'))
import glb_pose  # noqa: E402
from parts import components, load  # noqa: E402
from saw import normals  # noqa: E402
sys.path.insert(0, str(CREATURES / 'kr_shared'))
from winding import inward_faces  # noqa: E402
from chips import collapse_free_chips  # noqa: E402

AUDIT_CHIPS = [(-0.26736, 0.35991, 0.02474), (-0.01439, 0.50773, -0.07471), (-0.04228, 0.5003, 0.1055),
               (-0.06386, 0.49668, 0.08313), (-0.22531, 0.31998, 0.14888), (-0.22218, 0.36092, -0.11096)]

DRONE = REPO / 'assets_source/worlds/hesper/models/hh_drone_corrupt.glb'
DRONE_HEIGHT = 0.525
ROW_HEIGHT = 110.0
EYE_PIECE, LENS_R, EYE_C = 232, 0.058, (0.026, 0.040)      # ST coordinates (x, y) of the lens's axis
# chain: (knuckle piece kept on Body, pieces on _1, neck piece whose top is _2's joint, pieces on _2, mouth piece)
CHAINS = {'Tendon1': (280, [281], 283, [283, 282]),
          'Tendon2': (238, [243, 252], 255, [255, 246]),
          'Tendon3': (152, [135], 140, [140, 138, 113])}
MOUTH_PIECE = 246                                           # the middle bell: Socket_Muzzle at its mouth
MOVED = tuple(f'Tendon{k}_{j}' for k in (1, 2, 3) for j in (1, 2))
BODY = [0.80, 0.78, 0.72, 1.0]
EYE = [0.11, 0.75, 0.79]                                    # signal cyan #5ee0e6 (linear)
FLOOR_CLIPS = ('Death', 'Dead')


def world_matrices(nodes):
    parent = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}
    world = {}

    def of(i):
        if i not in world:
            n = nodes[i]
            local = glb_pose.trs_matrix(np.array(n.get('translation', [0, 0, 0]), float),
                                        np.array(n.get('rotation', [0, 0, 0, 1]), float),
                                        np.array(n.get('scale', [1, 1, 1]), float))
            world[i] = local if i not in parent else of(parent[i]) @ local
        return world[i]
    return of, parent


def main():
    args, options, argv = [], {}, sys.argv[1:]
    while argv:
        item = argv.pop(0)
        if item.startswith('--'):
            options[item[2:]] = argv.pop(0)
        else:
            args.append(item)
    source, out = args[0], Path(args[1])
    P0, T = load(source)
    tri_comp, count = components(P0, T)
    floor = P0[:, 1].min()
    scale = DRONE_HEIGHT / (P0[:, 1].max() - floor)

    def place(p):
        return (np.asarray(p, float) - [0.0, floor, 0.0]) * scale

    P = place(P0)
    piece_verts = {k: np.unique(T[tri_comp == k]) for k in range(count)}
    centre = {k: P[v].mean(0) for k, v in piece_verts.items()}

    drone = glb_pose.Glb(DRONE)
    dnodes = drone.json['nodes']
    keep = [i for i, n in enumerate(dnodes) if 'mesh' not in n]
    index = {old: new for new, old in enumerate(keep)}
    nodes = []
    for old in keep:
        node = {k: v for k, v in dnodes[old].items() if k in ('name', 'translation', 'rotation', 'scale')}
        children = [index[c] for c in dnodes[old].get('children', []) if c in index]
        if children:
            node['children'] = children
        nodes.append(node)
    by = {n['name']: i for i, n in enumerate(nodes)}
    root = by['HDR_Rig']

    # Bones per piece: chains first, then the lens, the rest on Body.
    bone_of = {}
    pivots = {}
    for chain, (knuckle, upper, neck, lower) in CHAINS.items():
        top = centre[knuckle]
        neck_top = P[piece_verts[neck]]
        pivots[chain] = (top, np.array([neck_top[:, 0].mean(), neck_top[:, 1].max(), neck_top[:, 2].mean()]))
        group = upper + lower
        lo = np.min([P[piece_verts[k]].min(0) for k in group], 0) - 0.006
        hi = np.max([P[piece_verts[k]].max(0) for k in group], 0) + 0.006
        for k in range(count):          # small bits of the same assembly (rings, seams) follow it
            c = centre[k]
            if k == knuckle or k in bone_of or not (np.all(c >= lo) and np.all(c <= hi)) or c[1] > top[1]:
                continue
            bone_of[k] = f'{chain}_2' if (k in lower or (k not in upper and c[1] < pivots[chain][1][1])) \
                else f'{chain}_1'
    eye_faces = tri_comp == EYE_PIECE
    face_centres = P0[T].mean(1)
    lens_faces = eye_faces & (np.hypot(face_centres[:, 0] - EYE_C[0], face_centres[:, 1] - EYE_C[1]) < LENS_R) \
        & (face_centres[:, 2] > 0.3)
    lens_point = P[np.unique(T[lens_faces])].mean(0)

    # Move the joints (Body keeps its rest; it sits at our waist band).
    def set_world(name, point):
        of, parent = world_matrices(nodes)
        i = by[name]
        local = np.linalg.inv(of(parent[i])) @ np.append(point, 1.0)
        nodes[i]['translation'] = [float(v) for v in local[:3]]

    old_lens = np.array(nodes[by['Lens']]['translation'], float)
    set_world('Lens', lens_point)
    lens_delta = np.array(nodes[by['Lens']]['translation']) - old_lens
    for chain, (top, neck_top) in pivots.items():
        set_world(f'{chain}_1', top)
        set_world(f'{chain}_2', neck_top)
    # Socket_Muzzle: from the lens to the middle bell's mouth, upright in the world.
    muzzle, lens = by['Socket_Muzzle'], by['Lens']
    nodes[lens]['children'].remove(muzzle)
    if not nodes[lens]['children']:
        del nodes[lens]['children']
    nodes[by['Tendon2_2']].setdefault('children', []).append(muzzle)
    mouth = P[piece_verts[MOUTH_PIECE]]
    set_world('Socket_Muzzle', np.array([mouth[:, 0].mean(), mouth[:, 1].min(), mouth[:, 2].mean()]))
    of, parent = world_matrices(nodes)
    parent_rotation = of(by['Tendon2_2'])[:3, :3]
    parent_rotation = parent_rotation / np.linalg.norm(parent_rotation, axis=0)
    nodes[muzzle]['rotation'] = [float(v) for v in glb_pose.matrix_quaternion(parent_rotation.T)]
    nodes[muzzle].pop('scale', None)

    skin = drone.json['skins'][0]
    joints = [index[j] for j in skin['joints']]
    slot = {nodes[j]['name']: s for s, j in enumerate(joints)}
    vertex_joint = np.full(len(P), slot['Body'], np.uint16)
    for k, bone in bone_of.items():
        vertex_joint[piece_verts[k]] = slot[bone]
    lens_verts = np.unique(T[lens_faces])
    vertex_joint[lens_verts] = slot['Lens']

    glb = glb_pose.Glb.__new__(glb_pose.Glb)
    glb.json = {'asset': {'version': '2.0', 'generator': 'kr_mister_claude/scripts/rig.py'}, 'scene': 0,
                'scenes': [{'nodes': [root]}], 'nodes': nodes, 'accessors': [], 'bufferViews': [],
                'buffers': [{'byteLength': 0}],
                'materials': [{'name': 'Mister_Body', 'pbrMetallicRoughness': {'baseColorFactor': BODY,
                                                                               'metallicFactor': 0.0,
                                                                               'roughnessFactor': 0.7}},
                              {'name': 'Mister_Eye', 'pbrMetallicRoughness': {'baseColorFactor': EYE + [1.0],
                                                                              'metallicFactor': 0.0,
                                                                              'roughnessFactor': 0.3},
                               'emissiveFactor': EYE}]}
    glb.bin = bytearray()
    # Closed parts that wind inward (48 six-triangle moss chips, volume about 0) turn outward, their layout corners
    # with them (kr_shared/winding.py); the face count and order stay the layout's.
    flip = inward_faces(P, T, tri_comp)
    # Moss chips of 2-6 triangles hover 6-14 mm over the dome (the detached-parts audit): unseen. The points are the
    # audit's parts 10, 244, 226, 221, 90 and 96 (bind centres in the stint-6 export): chips resting on other chips,
    # which the contact graph keeps (stint 7).
    P = collapse_free_chips(P, T, tri_comp, tiny=8, gap=0.005, points=AUDIT_CHIPS)
    T = T.copy()
    T[flip] = T[flip][:, ::-1]
    groups = [T[~lens_faces], T[lens_faces]]
    uv = None
    if 'layout' in options:
        uv = np.load(options['layout'])['uv'].copy()
        if len(uv) != len(T):
            raise ValueError(f'layout has {len(uv)} faces, the mesh {len(T)}')
        flip_in_order = np.concatenate([flip[~lens_faces], flip[lens_faces]])
        uv[flip_in_order] = uv[flip_in_order][:, ::-1]
        uv = [uv[:len(groups[0])], uv[len(groups[0]):]]
        textures = Path(options['textures'])
        material = glb.json['materials'][0]
        material['pbrMetallicRoughness'] = {'baseColorTexture': {'index': 0}, 'metallicRoughnessTexture': {'index': 1},
                                            'metallicFactor': 1.0, 'roughnessFactor': 1.0}
        material['normalTexture'] = {'index': 2}
        glb.json['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]
        glb.json['images'], glb.json['textures'] = [], []
        for i, name in enumerate(('base', 'orm', 'normal')):
            data = (textures / f'{name}.png').read_bytes()
            glb.bin += b'\0' * (-len(glb.bin) % 4)
            glb.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(glb.bin), 'byteLength': len(data)})
            glb.bin += data
            glb.json['images'].append({'name': f'Mister_{name}', 'mimeType': 'image/png',
                                       'bufferView': len(glb.json['bufferViews']) - 1})
            glb.json['textures'].append({'sampler': 0, 'source': i})
    primitives = []
    for g, (faces, material) in enumerate(zip(groups, (0, 1))):
        if uv is None:
            used, local = np.unique(faces.reshape(-1), return_inverse=True)
            corner_uv = None
        else:
            key = np.column_stack([faces.reshape(-1), np.round(uv[g].reshape(-1, 2) * 2 ** 20)])
            _, first, local = np.unique(key, axis=0, return_index=True, return_inverse=True)
            used = faces.reshape(-1)[first]
            corner_uv = uv[g].reshape(-1, 2)[first]
        positions, triangles = P[used], local.reshape(-1, 3)
        attributes = {'POSITION': glb.append_accessor(positions, 'VEC3'),
                      'NORMAL': glb.append_accessor(normals(positions, triangles), 'VEC3')}
        if corner_uv is not None:
            attributes['TEXCOORD_0'] = glb.append_accessor(corner_uv, 'VEC2')
        joints4 = np.zeros((len(positions), 4), np.uint16)
        joints4[:, 0] = vertex_joint[used]
        weights = np.zeros((len(positions), 4), np.float32)
        weights[:, 0] = 1.0
        attributes['WEIGHTS_0'] = glb.append_accessor(weights, 'VEC4')
        for name, data, kind, component in (('JOINTS_0', joints4, 'VEC4', 5123),
                                            ('indices', triangles.astype(np.uint32).reshape(-1), 'SCALAR', 5125)):
            glb.bin += b'\0' * (-len(glb.bin) % 4)
            glb.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(glb.bin), 'byteLength': data.nbytes})
            glb.bin += data.tobytes()
            glb.json['accessors'].append({'bufferView': len(glb.json['bufferViews']) - 1, 'componentType': component,
                                          'count': len(data), 'type': kind})
            if name == 'JOINTS_0':
                attributes['JOINTS_0'] = len(glb.json['accessors']) - 1
            else:
                indices = len(glb.json['accessors']) - 1
        primitives.append({'attributes': attributes, 'indices': indices, 'material': material})
    glb.json['meshes'] = [{'name': 'Mister', 'primitives': primitives}]
    mesh_node = len(nodes)
    nodes.append({'name': 'Mister', 'mesh': 0, 'skin': 0})
    nodes[root].setdefault('children', []).append(mesh_node)
    of, _ = world_matrices(nodes)
    inverse = np.array([np.linalg.inv(of(j)).T.reshape(-1) for j in joints], np.float32)
    glb.json['skins'] = [{'joints': joints, 'inverseBindMatrices': glb.append_accessor(inverse, 'MAT4'),
                          'skeleton': by['Body']}]

    animations, body_translation = [], {}
    for animation in drone.json['animations']:
        copy = {'name': animation['name'], 'channels': [], 'samplers': []}
        targets = {}
        for channel in animation['channels']:
            node = channel['target']['node']
            if node in index:
                targets[channel['sampler']] = (dnodes[node]['name'], channel['target']['path'])
        for number, sampler in enumerate(animation['samplers']):
            values = drone.accessor(sampler['output'])
            name, path = targets.get(number, ('', ''))
            if path == 'translation' and name in MOVED:
                rest = np.array(dnodes[by_old(dnodes, name)].get('translation', [0, 0, 0]))
                assert np.abs(values - rest).max() < 1e-4, f'{name} translation is animated'
                values = np.tile(np.array(nodes[by[name]]['translation'], np.float32), (len(values), 1))
            elif path == 'translation' and name == 'Lens':
                values = (values + lens_delta).astype(np.float32)
            kind = {3: 'VEC3', 4: 'VEC4', 1: 'SCALAR'}[values.shape[1]]
            times = drone.accessor(sampler['input'])
            copy['samplers'].append({'input': glb.append_accessor(times, 'SCALAR'),
                                     'output': glb.append_accessor(values, kind),
                                     'interpolation': sampler.get('interpolation', 'LINEAR')})
            if path == 'translation' and name == 'Body':
                body_translation[animation['name']] = (len(copy['samplers']) - 1, times[:, 0].copy(), values.copy())
        for channel in animation['channels']:
            node = channel['target']['node']
            if node in index:
                copy['channels'].append({'sampler': channel['sampler'],
                                         'target': {'node': index[node], 'path': channel['target']['path']}})
        animations.append(copy)
    glb.json['animations'] = animations
    glb.json['buffers'][0]['byteLength'] = len(glb.bin)

    # Floor pass on Death and Dead: Body's height keys so the lowest point never goes under the floor and the corpse
    # rests on it (the last key of Death and every key of Dead at exactly 0).
    model = glb_pose.Model(glb)
    report = {}
    for clip in FLOOR_CLIPS:
        number, times, values = body_translation[clip]
        lift = np.array([model.lowest(clip, float(t)) for t in times])
        if clip == 'Dead':
            lift[:] = lift.min()
        fixed = values.copy()
        land = np.minimum(lift, 0.0)
        land[-1] = lift[-1]
        if clip == 'Dead':
            land[:] = lift
        fixed[:, 1] -= land
        animations[model.clips[clip]]['samplers'][number]['output'] = glb.append_accessor(fixed.astype(np.float32),
                                                                                         'VEC3')
        report[clip] = (float(lift.min()), float(lift[-1]))
    glb.json['buffers'][0]['byteLength'] = len(glb.bin)
    model = glb_pose.Model(glb)
    lowest = {clip: min(model.lowest(clip, t) for t in model.clip_times(clip)) for clip in model.clips}
    out.parent.mkdir(parents=True, exist_ok=True)
    glb.write(out)
    counts = {}
    for bone in vertex_joint:
        counts[int(bone)] = counts.get(int(bone), 0) + 1
    print(f'wrote {out}: {len(T)} triangles ({int(lens_faces.sum())} lens), {DRONE_HEIGHT:.3f} tall (scale '
          f'{scale:.4f} from the Smart Topology), binding scale {ROW_HEIGHT / DRONE_HEIGHT:.1f} for {ROW_HEIGHT:.0f}')
    print('vertices per joint:', {nodes[joints[s]]['name']: n for s, n in sorted(counts.items())})
    print('floor pass (lowest before, last before):', {k: tuple(round(x, 4) for x in v) for k, v in report.items()})
    print('lowest per clip after:', {k: round(v, 4) for k, v in lowest.items()})


def by_old(dnodes, name):
    return next(i for i, n in enumerate(dnodes) if n.get('name') == name)


if __name__ == '__main__':
    main()
