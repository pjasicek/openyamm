"""Manticore splice (GLB level; from the Blooddrinker's splice_bd.py): the base's nodes, skin and clips stay byte for
byte; adds the six wing joints (Wing_<L|R>_1..3, rest local transforms and inverse binds from the Blender export,
Wing_*_1 under Spine3); LOD0 takes two primitives, the body and the wings, each with new UVs and weights; the base's
lower LODs and shadow meshes are dropped (LODs are rebuilt); every clip gets rotation keys for the wing joints at the
clip's own key times (wing_motion.py). Body: one material per tier (its own paint: TIERS.md, different patterns and
faces) as KHR_materials_variants ma_a, ma_b, ma_c; wings: tier A's paint, and with wingramps=<json> (wing_regions.py) one
material per further tier: A's paint with the region mask (membrane, bones) and that tier's ramps.
Usage: splice_ma.py <base glb> <skinned glb> <out glb> <wing maps prefix> a=<body prefix> b=<...> c=<...> [wingramps=<json>]
Maps: <prefix>_basecolor.png (graded, gutter-filled), _metal_rough.png, _normal.png."""
import sys
import json
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb, png
import wing_motion as wm

base_path, body_path, out_path, wing_maps = sys.argv[1:5]
opts = [a.split('=', 1) for a in sys.argv[5:]]
wing_ramps = json.load(open(dict(opts)['wingramps'])) if 'wingramps' in dict(opts) else None
tiers = [o for o in opts if o[0] != 'wingramps']
VARIANTS = [f'ma_{t}' for t, _ in tiers]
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


def flip_inverted(idx, pos, label):
    """Closed parts (every edge in two triangles, by welded position) with a negative signed volume are wound inside
    out (some small Meshy pieces of the body: check_winding found four); reverse their triangles."""
    t = idx.reshape(-1, 3).copy()
    pid = np.unique(np.round(pos / 1e-5), axis=0, return_inverse=True)[1].ravel()
    pt = pid[t]
    n = int(pid.max()) + 1
    parent = np.arange(n)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in pt:
        for u, v in ((a, b), (b, c)):
            ru, rv = find(u), find(v)
            if ru != rv:
                parent[ru] = rv
    comp = np.array([find(a) for a in pt[:, 0]])
    flipped, flip_rows = 0, []
    for cid in np.unique(comp):
        sel = np.nonzero(comp == cid)[0]
        e = np.sort(np.concatenate([pt[sel][:, [0, 1]], pt[sel][:, [1, 2]], pt[sel][:, [2, 0]]]), 1)
        _, cnt = np.unique(e, axis=0, return_counts=True)
        if not (cnt == 2).all():
            continue
        p = pos[t[sel]]
        vol = np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() / 6
        if vol < 0:
            t[sel] = t[sel][:, ::-1]
            flip_rows.extend(sel.tolist())
            flipped += 1
    print('WINDING FIX', label, 'closed parts flipped', flipped)
    return t.reshape(-1), np.unique(t[flip_rows]) if flip_rows else np.zeros(0, int)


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

# LOD0: body + wings primitives
gnode = next(n for n in gd['nodes'] if 'mesh' in n and 'skin' in n)
mesh = gd['meshes'][gnode['mesh']]
template = mesh['primitives'][0]
prims = []
for mname, mat in (('Body', 0), ('Wings', len(tiers))):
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
        if sem in ('WEIGHTS_0', 'JOINTS_0'):
            # copies at one position (UV and hard-edge splits) take the first copy's weights, so the LOD collapse
            # can weld them and a protected seam point has one weight set
            _, pfirst, pinv = np.unique(np.round(pos[first] / 1e-5), axis=0, return_index=True, return_inverse=True)
            data = data[pfirst][pinv.ravel()]
        if sem == 'JOINTS_0':
            data = remap[data]
        acc = dict(gd['accessors'][template['attributes'][sem]])
        acc.pop('sparse', None)
        gd['accessors'].append(acc)
        p['attributes'][sem] = len(gd['accessors']) - 1
        G.set_accessor(p['attributes'][sem], data)
    idx = inv[E.accessor(ep['indices'])].astype(np.uint32)
    idx, fv = flip_inverted(idx, pos[first], mname)
    if len(fv):   # if their normals pointed inward with the old winding, turn them out too
        nrm = np.array(G.accessor(p['attributes']['NORMAL']))
        tt = idx.reshape(-1, 3)
        tt = tt[np.isin(tt, fv).all(1)]
        P3 = pos[first][tt]
        fn = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0])
        agree = float(np.einsum('ij,ij->i', fn, nrm[tt].mean(1)).mean())
        if agree < 0:
            nrm[fv] *= -1
            G.set_accessor(p['attributes']['NORMAL'], nrm)
        print('WINDING FIX normals', 'turned' if agree < 0 else 'kept', len(fv), 'vertices')
    acc = dict(gd['accessors'][template['indices']])
    acc['componentType'] = 5123 if idx.max() < 65535 else 5125
    gd['accessors'].append(acc)
    p['indices'] = len(gd['accessors']) - 1
    G.set_accessor(p['indices'], idx)
    prims.append(p)
    print('PRIM', mname, 'tris', len(idx) // 3, 'verts', len(pos), '->', len(first))
prims[0]['extensions'] = {'KHR_materials_variants': {
    'mappings': [{'material': i, 'variants': [i]} for i in range(len(tiers))]}}
if wing_ramps:   # wings: tier A plain (material n), the other tiers A's paint with the region mask and their ramps
    prims[1]['extensions'] = {'KHR_materials_variants': {
        'mappings': [{'material': len(tiers) + i, 'variants': [i]} for i in range(len(tiers))]}}
mesh['primitives'] = prims
mesh.pop('extras', None)
gd['meshes'] = [mesh]
gnode['mesh'] = 0

# materials: body per tier (0..n-1), then the wings (n)
gd['materials'], gd['textures'], gd['images'] = [], [], []
mats = [(f'Rob_Manticore_{t.upper()}', p) for t, p in tiers] + [('Rob_Manticore_Wings', wing_maps)]
for name, prefix in mats:
    t0 = len(gd['textures'])
    for kind in ('basecolor', 'metal_rough', 'normal'):
        gd['images'].append({'name': f'{name}_{kind}', 'mimeType': 'image/png'})
        G.set_image(len(gd['images']) - 1, png(Image.open(f'{prefix}_{kind}.png').convert('RGB')))
        gd['textures'].append({'source': len(gd['images']) - 1, 'sampler': 0})
    gd['materials'].append({'name': name, 'pbrMetallicRoughness': {
        'baseColorTexture': {'index': t0}, 'metallicRoughnessTexture': {'index': t0 + 1}, 'metallicFactor': 0},
        'normalTexture': {'index': t0 + 2}, 'extras': {'openyamm_specular': 0}})
if wing_ramps:
    gd['images'].append({'name': 'Rob_Manticore_Wings_region_mask', 'mimeType': 'image/png'})
    G.set_image(len(gd['images']) - 1, open(wing_ramps['mask'], 'rb').read())
    gd['textures'].append({'source': len(gd['images']) - 1, 'sampler': 0})
    mask_tex = len(gd['textures']) - 1
    for t, _ in tiers[1:]:
        m = json.loads(json.dumps(gd['materials'][len(tiers)]))
        m['name'] = f'Rob_Manticore_Wings_{t.upper()}'
        m['extras'].update({'openyamm_region_mask': {'index': mask_tex},
                            'openyamm_region_ramps': wing_ramps['ramps'][f'ma_{t}']})
        gd['materials'].append(m)
gd['extensions'] = {'KHR_materials_variants': {'variants': [{'name': v} for v in VARIANTS]}}
gd['extensionsUsed'] = ['KHR_materials_variants']

# wing clips
rest_world = wm.rest_world(gd, G)
for anim in gd.get('animations', []):
    # the clip's densest key track (some clips key Spine3 only at the ends)
    times = max((G.accessor(s['input']) for s in anim['samplers']), key=len)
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
