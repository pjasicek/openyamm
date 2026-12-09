#!/usr/bin/env python3
"""C-08 Hatch Warden: the gun pod (Smart Topology, 16 pieces) on Hesper's lightning turret skeleton and clips
(lanes/C.md 6.1, new mesh on a rig that exists; C_WORKLIST C-08). Untextured; the paint follows on this mesh.

The turret's clips turn B_Head (traverse) and B_Barrel (pitch) and slide B_Recoil; B_Barrel's and the sockets'
translation keys only repeat their rest, so those joints move to our geometry (and their keys with them): B_Head's axis through the pod's top collar, B_Barrel at
the back of the barrel mantle, the muzzle sockets at our barrel tips (the twin barrels sit side by side, so `upper`
and `lower` are the left and right barrel). Pieces: barrels on B_Recoil, mantle on B_Barrel, the base ring, feet and
the top collar on B_Root (they stay with the mast while the shell turns), the rest on B_Head.

The mast (built geometry, its own verdigris material, on B_Root) rises from the collar to the ceiling rail: 1,280
over the floor at the row's 200 tall (baseline/world/dungeons.yml D01 room 3).

The eye lens (piece EYE_PIECE) is its own flat cyan material `Turret_Eye` (emission.py adds the glow), out of the
paint. Primitives: 0 the pod, 1 the eye, 2 the mast. With --layout and --textures the pod and the eye take the layout's
UVs (faces in this order: layout.py) and the pod the composed maps (base.png, orm.png, normal.png).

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
from saw import normals, tube  # noqa: E402

TURRET = REPO / 'assets_source/worlds/hesper/models/hh_lightning_turret.glb'
SCALE = 2.0                         # our pod (0.8 tall) to the turret's 1.6
AXIS = (-0.0045, -0.066)            # the top collar's centre (x, z) in the Smart Topology's coordinates
ROW_HEIGHT, RAIL = 200.0, 1280.0
MAST_RADIUS = 0.09
PIECES = {'B_Recoil': [11, 13], 'B_Barrel': [9, 12], 'B_Root': [2, 4, 7]}
FOOT_BELOW = -0.34                  # other pieces under this height (feet) go on B_Root
MANTLE_BACK_Z = 0.209               # the barrel mantle's back, where it leaves the shell (ST coordinates)
BARREL_TIP_Z = 0.5
BARREL_Y = -0.13
BARREL_X = 0.039
POD = [0.80, 0.78, 0.72, 1.0]
# Joints whose rest translation moves to our geometry: their constant translation keys move with them.
MOVED = ('B_Barrel', 'Socket_Muzzle', 'Socket_Muzzle_Upper', 'Socket_Muzzle_Lower')
BRONZE = [0.32, 0.42, 0.30, 1.0]
EYE_PIECE = 10
EYE = [0.11, 0.75, 0.79]          # signal cyan #5ee0e6 (linear)


def main():
    args, options, argv = [], {}, sys.argv[1:]
    while argv:
        item = argv.pop(0)
        if item.startswith('--'):
            options[item[2:]] = argv.pop(0)
        else:
            args.append(item)
    source, out = args[0], Path(args[1])
    P, T = load(source)
    tri_comp, count = components(P, T)
    floor = P[:, 1].min()

    def place(p):
        return (np.asarray(p) - [AXIS[0], floor, AXIS[1]]) * SCALE

    P = place(P)
    height = P[:, 1].max()
    scale_for_row = ROW_HEIGHT / height
    turret = glb_pose.Glb(TURRET)
    tnodes = turret.json['nodes']
    keep = [i for i, n in enumerate(tnodes) if 'mesh' not in n]
    index = {old: new for new, old in enumerate(keep)}
    name_of = {i: tnodes[i]['name'] for i in keep}
    by_name = {v: k for k, v in name_of.items()}
    nodes = []
    for old in keep:
        node = {k: v for k, v in tnodes[old].items() if k in ('name', 'translation', 'rotation', 'scale')}
        children = [index[c] for c in tnodes[old].get('children', []) if c in index]
        if children:
            node['children'] = children
        nodes.append(node)
    by_new = {n['name']: i for i, n in enumerate(nodes)}
    # Joints moved to our geometry (B_Head keeps its height: only its vertical axis matters for the traverse).
    head_y = nodes[by_new['B_Head']]['translation'][1]
    barrel = place([0.0, BARREL_Y, MANTLE_BACK_Z])
    nodes[by_new['B_Barrel']]['translation'] = [0.0, float(barrel[1] - head_y), float(barrel[2])]
    reach = float((place([0, 0, BARREL_TIP_Z]) - place([0, 0, MANTLE_BACK_Z]))[2])
    side = BARREL_X * SCALE
    # B_Barrel's frame maps local x to world -x, local y to world +z (forward), local z to world +y.
    nodes[by_new['Socket_Muzzle']]['translation'] = [0.0, reach, 0.0]
    nodes[by_new['Socket_Muzzle_Upper']]['translation'] = [-side, reach, 0.0]
    nodes[by_new['Socket_Muzzle_Lower']]['translation'] = [side, reach, 0.0]
    skin = turret.json['skins'][0]
    joints = [index[j] for j in skin['joints']]
    root = by_new.get('SentinelRig')
    glb = glb_pose.Glb.__new__(glb_pose.Glb)
    glb.json = {'asset': {'version': '2.0', 'generator': 'kr_rail_turret_claude/scripts/rig.py'}, 'scene': 0,
                'scenes': [{'nodes': [root]}], 'nodes': nodes, 'accessors': [], 'bufferViews': [],
                'buffers': [{'byteLength': 0}],
                'materials': [{'name': 'Turret_Pod', 'pbrMetallicRoughness': {'baseColorFactor': POD,
                                                                              'metallicFactor': 0.0,
                                                                              'roughnessFactor': 0.7}},
                              {'name': 'Turret_Mast', 'pbrMetallicRoughness': {'baseColorFactor': BRONZE,
                                                                               'metallicFactor': 0.0,
                                                                               'roughnessFactor': 0.6}},
                              {'name': 'Turret_Eye', 'pbrMetallicRoughness': {'baseColorFactor': EYE + [1.0],
                                                                              'metallicFactor': 0.0,
                                                                              'roughnessFactor': 0.3},
                               'emissiveFactor': EYE}]}
    glb.bin = bytearray()
    # World rest matrices of the new skeleton, for the inverse binds and the vertex frames.
    model_nodes = glb.json['nodes']
    parent = {c: i for i, n in enumerate(model_nodes) for c in n.get('children', [])}
    world = {}

    def world_of(i):
        if i not in world:
            n = model_nodes[i]
            local = glb_pose.trs_matrix(np.array(n.get('translation', [0, 0, 0])), np.array(n.get('rotation', [0, 0, 0, 1])),
                                        np.array(n.get('scale', [1, 1, 1])))
            world[i] = local if i not in parent else world_of(parent[i]) @ local
        return world[i]

    bone_of_piece = {}
    for bone, pieces in PIECES.items():
        for k in pieces:
            bone_of_piece[k] = bone
    for k in range(count):
        if k not in bone_of_piece:
            centre = P[np.unique(T[tri_comp == k])].mean(0) / SCALE + [0, floor, 0]
            bone_of_piece[k] = 'B_Root' if centre[1] < FOOT_BELOW else 'B_Head'
    slot = {model_nodes[j]['name']: s for s, j in enumerate(joints)}
    vertex_joint = np.zeros(len(P), np.uint16)
    for k, bone in bone_of_piece.items():
        vertex_joint[np.unique(T[tri_comp == k])] = slot[bone]
    mast_p, mast_t = tube([[0, height * 0.97, 0], [0, RAIL / scale_for_row, 0]], MAST_RADIUS, sides=12)
    a, b, c = (mast_p[mast_t[:, k]] for k in range(3))
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:      # wind the tube outward (check_winding)
        mast_t = mast_t[:, ::-1].copy()
    eye_faces = tri_comp == EYE_PIECE
    groups = [T[~eye_faces], T[eye_faces]]
    uv = None
    if 'layout' in options:
        uv = np.load(options['layout'])['uv']
        if len(uv) != len(T):
            raise ValueError(f'layout has {len(uv)} faces, the pod {len(T)}')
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
            glb.json['images'].append({'name': f'Turret_{name}', 'mimeType': 'image/png',
                                       'bufferView': len(glb.json['bufferViews']) - 1})
            glb.json['textures'].append({'sampler': 0, 'source': i})
    parts = []
    for g, (faces, material) in enumerate(zip(groups, (0, 2))):
        if uv is None:
            used, local = np.unique(faces.reshape(-1), return_inverse=True)
            corner_uv = None
        else:
            key = np.column_stack([faces.reshape(-1), np.round(uv[g].reshape(-1, 2) * 2 ** 20)])
            _, first, local = np.unique(key, axis=0, return_index=True, return_inverse=True)
            used = faces.reshape(-1)[first]
            corner_uv = uv[g].reshape(-1, 2)[first]
        parts.append((P[used], local.reshape(-1, 3), material, vertex_joint[used], corner_uv))
    # The mast's material is untextured; with a layout it still carries a (constant) UV so every primitive has the
    # same attributes (the LOD step merges the shadow geometry and refuses mismatched attributes).
    mast_uv = np.zeros((len(mast_p), 2), np.float32) if uv is not None else None
    parts.append((mast_p, mast_t, 1, np.full(len(mast_p), slot['B_Root'], np.uint16), mast_uv))
    primitives = []
    for positions, triangles, material, joint, corner_uv in parts:
        attributes = {'POSITION': glb.append_accessor(positions, 'VEC3'),
                      'NORMAL': glb.append_accessor(normals(positions, triangles), 'VEC3')}
        if corner_uv is not None:
            attributes['TEXCOORD_0'] = glb.append_accessor(corner_uv, 'VEC2')
        joints4 = np.zeros((len(positions), 4), np.uint16)
        joints4[:, 0] = joint
        weights = np.zeros((len(positions), 4), np.float32)
        weights[:, 0] = 1.0
        attributes['WEIGHTS_0'] = glb.append_accessor(weights, 'VEC4')
        glb.bin += b'\0' * (-len(glb.bin) % 4)
        for name, data, kind, component in (('JOINTS_0', joints4, 'VEC4', 5123),
                                            ('indices', triangles.astype(np.uint32).reshape(-1), 'SCALAR', 5125)):
            glb.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(glb.bin), 'byteLength': data.nbytes})
            glb.bin += data.tobytes()
            glb.bin += b'\0' * (-len(glb.bin) % 4)
            glb.json['accessors'].append({'bufferView': len(glb.json['bufferViews']) - 1, 'componentType': component,
                                          'count': len(data), 'type': kind})
            if name == 'JOINTS_0':
                attributes['JOINTS_0'] = len(glb.json['accessors']) - 1
            else:
                indices = len(glb.json['accessors']) - 1
        primitives.append({'attributes': attributes, 'indices': indices, 'material': material})
    glb.json['meshes'] = [{'name': 'RailTurret', 'primitives': primitives}]
    mesh_node = len(model_nodes)
    model_nodes.append({'name': 'RailTurret', 'mesh': 0, 'skin': 0})
    model_nodes[root].setdefault('children', []).append(mesh_node)
    inverse = np.array([np.linalg.inv(world_of(j)).T.reshape(-1) for j in joints], np.float32)
    glb.json['skins'] = [{'joints': joints, 'inverseBindMatrices': glb.append_accessor(inverse, 'MAT4'),
                          'skeleton': by_new['B_Root']}]
    animations = []
    for animation in turret.json['animations']:
        copy = {'name': animation['name'], 'channels': [], 'samplers': []}
        moved = {}
        for channel in animation['channels']:
            target = channel['target']['node']
            if channel['target']['path'] == 'translation' and target in index \
                    and tnodes[target]['name'] in MOVED:
                moved[channel['sampler']] = (target, model_nodes[index[target]]['translation'])
        for number, sampler in enumerate(animation['samplers']):
            values = turret.accessor(sampler['output'])
            if number in moved:
                target, translation = moved[number]
                rest = np.array(tnodes[target].get('translation', [0, 0, 0]))
                assert np.abs(values - rest).max() < 1e-4, f'{tnodes[target]["name"]} translation is animated'
                values = np.tile(np.array(translation, np.float32), (len(values), 1))
            kind = {3: 'VEC3', 4: 'VEC4', 1: 'SCALAR'}[values.shape[1]]
            copy['samplers'].append({'input': glb.append_accessor(turret.accessor(sampler['input']), 'SCALAR'),
                                     'output': glb.append_accessor(values, kind),
                                     'interpolation': sampler.get('interpolation', 'LINEAR')})
        for channel in animation['channels']:
            target = channel['target']['node']
            if target in index:
                copy['channels'].append({'sampler': channel['sampler'],
                                         'target': {'node': index[target], 'path': channel['target']['path']}})
        animations.append(copy)
    glb.json['animations'] = animations
    glb.json['buffers'][0]['byteLength'] = len(glb.bin)
    out.parent.mkdir(parents=True, exist_ok=True)
    glb.write(out)
    print(f'wrote {out}: pod {len(T)} + mast {len(mast_t)} triangles, {height:.3f} tall, binding scale '
          f'{scale_for_row:.1f} for {ROW_HEIGHT:.0f}, mast top {RAIL / scale_for_row:.2f}; pieces '
          f'{ {b: sum(1 for v in bone_of_piece.values() if v == b) for b in set(bone_of_piece.values())} }')


if __name__ == '__main__':
    main()
