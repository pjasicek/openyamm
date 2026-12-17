"""Blooddrinker splice (GLB level): the base's nodes, skin and clips stay byte for byte; adds the six wing joints
(Wing_<L|R>_1..3, rest local transforms and inverse binds from the Blender export, Wing_*_1 under B_Spine2); LOD0
takes two primitives, the body (material 0) and the wings (material 1), each with new UVs and weights; the base's
lower LODs and shadow meshes are dropped (LODs are rebuilt); every clip gets rotation keys for the wing joints at the
clip's own key times (wing_motion.py: flap, raise, sweep, fold per clip; axes in the rest pose's world frame).
Usage: splice_bd.py <base glb> <skinned glb> <out glb> <body maps prefix> <wing maps prefix>
Maps: <prefix>_basecolor.png (graded, gutter-filled), _metal_rough.png, _normal.png."""
import sys
import json
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb, png
import wing_motion as wm

base_path, body_path, out_path, body_maps, wing_maps = sys.argv[1:6]
G = Glb(base_path)
E = Glb(body_path)
gd, ed = G.doc, E.doc
gnames = [n.get('name') for n in gd['nodes']]
enames = [n.get('name') for n in ed['nodes']]
gskin, eskin = gd['skins'][0], ed['skins'][0]
gj = [gnames[i] for i in gskin['joints']]
ej = [enames[i] for i in eskin['joints']]
g_ibm = G.accessor(gskin['inverseBindMatrices'])
e_ibm = E.accessor(eskin['inverseBindMatrices'])
worst = max(float(np.abs(g_ibm[gj.index(n)] - e_ibm[k]).max()) for k, n in enumerate(ej) if n in gj)
assert worst < 2e-4, f'bind matrices differ by {worst}'
new = [n for n in ej if n not in gj]
assert sorted(new) == sorted(f'Wing_{s}_{k}' for s in 'LR' for k in (1, 2, 3)), new


def add_accessor(array, ctype, atype):
    gd['bufferViews'].append({'buffer': 0, 'byteLength': 0})
    gd['accessors'].append({'bufferView': len(gd['bufferViews']) - 1, 'componentType': ctype, 'type': atype,
                            'count': 0})
    i = len(gd['accessors']) - 1
    G.set_accessor(i, array)
    return i


# new joint nodes (parents first, in the export's order)
ibm_rows = []
for name in ej:
    if name not in new:
        continue
    ei = enames.index(name)
    node = {k: v for k, v in ed['nodes'][ei].items() if k in ('name', 'translation', 'rotation', 'scale')}
    parent = next(enames[i] for i, n in enumerate(ed['nodes']) if ei in n.get('children', []))
    gd['nodes'].append(node)
    gi = len(gd['nodes']) - 1
    gd['nodes'][gnames.index(parent)].setdefault('children', []).append(gi)
    gnames.append(name)
    gskin['joints'].append(gi)
    gj.append(name)
    ibm_rows.append(e_ibm[ej.index(name)])
G.set_accessor(gskin['inverseBindMatrices'], np.concatenate([g_ibm, np.array(ibm_rows)], 0))
remap = np.array([gj.index(n) for n in ej])

def drop_shoulder_fins(pos, uv, joints, weights, idx):
    """Audit 2026-12-12 (blooddrinker REVIEW row 1, lane F4): the base's shoulder fins were still on, painted as beige
    membrane panels over each shoulder; the back wings replace them. They are the shirt's UV islands that lie mostly on
    a clavicle joint (two per side, outer and inner face); their faces are dropped (the vertices stay, unused)."""
    t = idx.reshape(-1, 3)
    _, u = np.unique(np.c_[np.round(pos / 1e-5), np.round(uv / 1e-5)].astype(np.int64), axis=0, return_inverse=True)
    u = u.ravel()
    parent = np.arange(u.max() + 1)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b, c in u[t]:
        for p_, q_ in ((a, b), (b, c)):
            rp, rq = find(p_), find(q_)
            if rp != rq:
                parent[rp] = rq
    isl = np.array([find(x) for x in u[t[:, 0]]])
    clav = [gj.index(n) for n in ('B_L_Clavicle', 'B_R_Clavicle')]
    dom = joints[np.arange(len(joints)), weights.argmax(1)]
    drop = np.zeros(len(t), bool)
    found = []
    for c in np.unique(isl):
        f = isl == c
        vs = np.unique(t[f])
        share = np.isin(dom[vs], clav).mean()
        if share >= 0.6 and f.sum() >= 20:
            drop |= f
            found.append((int(f.sum()), round(float(np.abs(pos[vs, 0]).max()), 3)))
    print('FINS dropped islands (tris, max |x|)', found, 'faces', int(drop.sum()))
    assert len(found) == 4, found
    return t[~drop].reshape(-1)


# LOD0: body + wings primitives
gnode = next(n for n in gd['nodes'] if 'mesh' in n and 'skin' in n)
mesh = gd['meshes'][gnode['mesh']]
template = mesh['primitives'][0]
prims = []
for mname, mat in (('Body', 0), ('Wings', 1)):
    en = next(n for n in ed['nodes'] if 'mesh' in n and ed['meshes'][n['mesh']].get('name') == mname)
    assert not any(k in en for k in ('translation', 'rotation', 'scale', 'matrix')), en
    ep = ed['meshes'][en['mesh']]['primitives'][0]
    p = {'attributes': {}, 'material': mat}
    # weld copies with the same position and UV (the wings come flat-split: one vertex per triangle corner), so the
    # LOD collapse can reduce them and the membrane shades smoothly; normals averaged, weights of the first copy
    pos = E.accessor(ep['attributes']['POSITION'])
    uv = E.accessor(ep['attributes']['TEXCOORD_0'])
    if mname == 'Wings':
        key = np.concatenate([np.round(pos / 1e-5), np.round(uv / 1e-5)], 1)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        inv = inv.ravel()
    else:   # the body keeps its vertices (and its hard edges) as exported
        first = inv = np.arange(len(pos))
    for sem in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'WEIGHTS_0', 'JOINTS_0'):
        data = E.accessor(ep['attributes'][sem])
        if sem == 'NORMAL':
            acc_n = np.zeros((len(first), 3))
            np.add.at(acc_n, inv, data)
            data = (acc_n / np.maximum(np.linalg.norm(acc_n, axis=1, keepdims=True), 1e-9)).astype(np.float32)
        else:
            data = data[first]
        if sem == 'JOINTS_0':
            data = remap[data]
        acc = dict(gd['accessors'][template['attributes'][sem]])
        acc.pop('sparse', None)
        gd['accessors'].append(acc)
        p['attributes'][sem] = len(gd['accessors']) - 1
        G.set_accessor(p['attributes'][sem], data)
    idx = inv[E.accessor(ep['indices'])].astype(np.uint32)
    if mname == 'Body':
        idx = drop_shoulder_fins(pos, uv, remap[E.accessor(ep['attributes']['JOINTS_0'])],
                                 E.accessor(ep['attributes']['WEIGHTS_0']), idx)
    acc = dict(gd['accessors'][template['indices']])
    acc['componentType'] = 5123 if idx.max() < 65535 else 5125
    gd['accessors'].append(acc)
    p['indices'] = len(gd['accessors']) - 1
    G.set_accessor(p['indices'], idx)
    prims.append(p)
    print('PRIM', mname, 'tris', len(idx) // 3, 'verts', len(pos), '->', len(first))
mesh['primitives'] = prims
mesh.pop('extras', None)
gd['meshes'] = [mesh]
gnode['mesh'] = 0

# materials
gd['materials'], gd['textures'], gd['images'] = [], [], []
for name, prefix in (('Rob_Blooddrinker', body_maps), ('Rob_Blooddrinker_Wings', wing_maps)):
    t0 = len(gd['textures'])
    for kind in ('basecolor', 'metal_rough', 'normal'):
        gd['images'].append({'name': f'{name}_{kind}', 'mimeType': 'image/png'})
        G.set_image(len(gd['images']) - 1, png(Image.open(f'{prefix}_{kind}.png').convert('RGB')))
        gd['textures'].append({'source': len(gd['images']) - 1, 'sampler': 0})
    gd['materials'].append({'name': name, 'pbrMetallicRoughness': {
        'baseColorTexture': {'index': t0}, 'metallicRoughnessTexture': {'index': t0 + 1}, 'metallicFactor': 0},
        'normalTexture': {'index': t0 + 2}, 'extras': {'openyamm_specular': 0}})
gd.pop('extensions', None)
gd.pop('extensionsUsed', None)

# wing clips
rest_world = wm.rest_world(gd, G)
for anim in gd.get('animations', []):
    times = None
    for ch in anim['channels']:
        if gnames[ch['target']['node']] == 'B_Spine2' and ch['target']['path'] == 'rotation':
            times = G.accessor(anim['samplers'][ch['sampler']]['input'])
            break
    assert times is not None, anim['name']
    keys = wm.clip_keys(anim['name'], times, gd, G, rest_world)
    tin = add_accessor(times.astype(np.float32), 5126, 'SCALAR')
    gd['accessors'][tin]['min'] = [float(times.min())]
    gd['accessors'][tin]['max'] = [float(times.max())]
    for name, q in keys.items():
        out = add_accessor(q.astype(np.float32), 5126, 'VEC4')
        anim['samplers'].append({'input': tin, 'output': out, 'interpolation': 'LINEAR'})
        anim['channels'].append({'sampler': len(anim['samplers']) - 1,
                                 'target': {'node': gnames.index(name), 'path': 'rotation'}})
    print('CLIP', anim['name'], 'keys', len(times), 'duration', round(float(times.max()), 3),
          wm.LAST_REPORT.get(anim['name'], ''))

# drop accessors nothing uses
used = set()
for m in gd['meshes']:
    for p in m['primitives']:
        used |= set(p['attributes'].values()) | {p['indices']}
for s in gd['skins']:
    used.add(s['inverseBindMatrices'])
for a in gd.get('animations', []):
    for s in a['samplers']:
        used |= {s['input'], s['output']}
order = sorted(used)
amap = {old: new_ for new_, old in enumerate(order)}
gd['accessors'] = [gd['accessors'][i] for i in order]
for m in gd['meshes']:
    for p in m['primitives']:
        p['attributes'] = {k: amap[v] for k, v in p['attributes'].items()}
        p['indices'] = amap[p['indices']]
for s in gd['skins']:
    s['inverseBindMatrices'] = amap[s['inverseBindMatrices']]
for a in gd.get('animations', []):
    for s in a['samplers']:
        s['input'], s['output'] = amap[s['input']], amap[s['output']]
G.save(out_path)
print('SPLICED', out_path, 'bind worst', worst, 'joints', len(gskin['joints']))
