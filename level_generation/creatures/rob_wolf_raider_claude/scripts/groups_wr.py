"""Piece groups of the Meshy wolf raider and an audit of the wolf body for hidden inner shells and overlapping layers.

Args: [in blend (work/clean_v0.blend)] [tag (v1)]
Reads work/clean_v0.blend ('WolfRaider', welded, ground at z = 0) and work/labels_v0.npy (piece per vertex).
Writes work/groups_<tag>.json (piece -> group, kind, numbers that back the call), review/groups_<tag>_*.png
(coloured by group: wolf body blue, wolf small pieces yellow, tack red, rider green) and, for the wolf body alone,
interior faces (every one of 24 hemisphere rays blocked by the body itself), covered faces (the ray along the normal
meets the body again within 1 cm: a layer lying over another), boundary and non-manifold edges and
self-intersecting face pairs (review/audit_<tag>_*.png when any are found).
"""
import json
import math
import random
import sys
import os

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wr_common as W  # noqa: E402

argv = W.args()
SRC = argv[0] if argv else W.p('work', 'clean_v0.blend')
TAG = argv[1] if len(argv) > 1 else 'v1'
bpy.ops.wm.open_mainfile(filepath=SRC)
ob = bpy.data.objects['WolfRaider']
me = ob.data
label = np.load(W.p('work', 'labels_v0.npy'))
bm = bmesh.new()
bm.from_mesh(me)
lab2, comps = W.components(bm)
assert len(label) == len(me.vertices), (len(label), len(me.vertices))
assert (lab2 == label).all(), 'labels_v0.npy does not match the mesh components'
co = np.array([tuple(v.co) for v in me.vertices])
npieces = len(comps)

# ------------------------------------------------------------------ the table (from the renders and the numbers)
BODY = 1
TACK = {24: 'saddle blanket / rear barding (one piece over both hind flanks)', 2: 'saddle horn (bar over the withers)'}
STUDS = {52: 'stud, chest left', 43: 'stud, hind flank right', 48: 'stud, shoulder left'}
WOLF_EYES = {46: 'wolf eye', 19: 'wolf eye'}
RIDER_NAMED = {4: 'rider torso, arms, head', 0: 'rider trousers, legs, feet', 15: 'helmet', 33: 'helmet top stud',
               3: 'pauldron', 11: 'pauldron', 37: 'belt', 31: 'anklet (hanging leg)', 21: 'chest disc',
               12: 'rider eye', 8: 'rider eye'}
info = []
for k, idx in enumerate(comps):
    P = co[idx]
    c = P.mean(0)
    ext = P.max(0) - P.min(0)
    info.append({'piece': k, 'n': len(idx), 'c': c.round(3).tolist(), 'ext': ext.round(3).tolist(),
                 'zmin': round(float(P[:, 2].min()), 3), 'zmax': round(float(P[:, 2].max()), 3)})


def kind_of(k, d):
    c = d['c']
    if k == BODY:
        return 0, 'wolf body (front barding as raised shapes)'
    if k in TACK:
        return 2, TACK[k]
    if k in STUDS:
        return 1, STUDS[k]
    if k in WOLF_EYES:
        return 1, WOLF_EYES[k]
    if d['n'] < 40 and c[1] < -0.40 and c[2] < 0.42:
        return 1, 'wolf tooth'
    if k in RIDER_NAMED:
        return 3, RIDER_NAMED[k]
    if c[1] > 0.06 and c[2] > 0.68 and max(d['ext']) > 0.05:
        return 3, 'rider hair strip'
    if abs(c[0]) < 0.03 and -0.05 < c[1] < -0.03 and 0.82 < c[2] < 0.85:
        return 3, 'rider tusk / tooth'
    if abs(c[0]) < 0.03 and -0.05 < c[1] < -0.03 and 0.77 < c[2] < 0.80:
        return 3, 'rider necklace bead'
    return -1, 'UNASSIGNED'


# distances that back each call: nearest wolf-body vertex, nearest rider torso/trouser vertex
bvh_body = None
group = np.zeros(npieces, int)
from mathutils.kdtree import KDTree  # noqa: E402


def kd(ids):
    t = KDTree(len(ids))
    for j, i in enumerate(ids):
        t.insert(Vector(co[i]), j)
    t.balance()
    return t


k_body = kd(comps[BODY])
k_rider = kd(comps[4] + comps[0])
for d in info:
    k = d['piece']
    g, kind = kind_of(k, d)
    group[k] = g
    d['group'] = W.GROUPS[g] if g >= 0 else 'UNASSIGNED'
    d['kind'] = kind
    ids = comps[k]
    d['dist_wolf_body'] = round(min(k_body.find(Vector(co[i]))[2] for i in ids), 4) if k != BODY else 0.0
    d['dist_rider_core'] = round(min(k_rider.find(Vector(co[i]))[2] for i in ids), 4) if k not in (0, 4) else 0.0
unassigned = [d['piece'] for d in info if d['group'] == 'UNASSIGNED']
for d in sorted(info, key=lambda d: (d['group'], -d['n'])):
    print('PIECE', d['piece'], d['n'], d['group'], '|', d['kind'], '| c', d['c'], 'z', d['zmin'], d['zmax'],
          'd_wolf %.4f d_rider %.4f' % (d['dist_wolf_body'], d['dist_rider_core']))
print('UNASSIGNED', unassigned)
assert not unassigned, f'pieces without a group: {unassigned}'
summary = {}
for d in info:
    s = summary.setdefault(d['group'], {'pieces': 0, 'verts': 0, 'list': []})
    s['pieces'] += 1
    s['verts'] += d['n']
    s['list'].append(d['piece'])
print('GROUPS', json.dumps({g: {k: v for k, v in s.items() if k != 'list'} for g, s in summary.items()}))
vgroup = group[label]

# ------------------------------------------------------------------ wolf body audit (the body alone)
body_set = set(comps[BODY])
bb = bmesh.new()
bb.from_mesh(me)
bb.verts.ensure_lookup_table()
bmesh.ops.delete(bb, geom=[v for v in bb.verts if v.index not in body_set], context='VERTS')
bb.verts.index_update()
bb.faces.index_update()
bb.faces.ensure_lookup_table()
bb.verts.ensure_lookup_table()
assert np.allclose([tuple(v.co) for v in bb.verts], co[sorted(body_set)]), 'body vertex order changed'
bvh = BVHTree.FromBMesh(bb)
rng = random.Random(1)
dirs = []
for _ in range(24):
    z = rng.random() * 0.95 + 0.05
    phi = rng.random() * 2 * math.pi
    r = math.sqrt(1 - z * z)
    dirs.append(Vector((r * math.cos(phi), r * math.sin(phi), z)))
interior, covered = [], []
for f in bb.faces:
    n = f.normal
    if n.length < 1e-9:
        continue
    t = n.orthogonal().normalized()
    b = n.cross(t)
    o = f.calc_center_median() + n * 1e-4
    blocked = True
    for dv in dirs:
        w = t * dv.x + b * dv.y + n * dv.z
        if bvh.ray_cast(o, w, 5.0)[0] is None:
            blocked = False
            break
    if blocked:
        interior.append(f.index)
    hit = bvh.ray_cast(o, n, 0.01)
    if hit[0] is not None:
        covered.append(f.index)
area = lambda ids: sum(bb.faces[i].calc_area() for i in ids)  # noqa: E731
total = sum(f.calc_area() for f in bb.faces)
boundary = sum(1 for e in bb.edges if len(e.link_faces) == 1)
nonman = sum(1 for e in bb.edges if len(e.link_faces) > 2)
pairs = bvh.overlap(bvh)
fv = [set(v.index for v in f.verts) for f in bb.faces]
selfx = [(a, b) for a, b in pairs if a < b and not (fv[a] & fv[b])]
edge_len = np.array([e.calc_length() for e in bb.edges])
audit = {'body_faces': len(bb.faces), 'body_verts': len(bb.verts), 'interior_faces': len(interior),
         'interior_area_frac': round(area(interior) / total, 4), 'covered_faces_1cm': len(covered),
         'covered_area_frac': round(area(covered) / total, 4), 'boundary_edges': boundary,
         'non_manifold_edges': nonman, 'self_intersecting_pairs': len(selfx),
         'edge_len_mean': round(float(edge_len.mean()), 4), 'edge_len_median': round(float(np.median(edge_len)), 4)}
print('AUDIT', json.dumps(audit))
# where the flagged faces are (centres)
for name, ids in (('interior', interior), ('covered', covered)):
    if ids:
        C = np.array([tuple(bb.faces[i].calc_center_median()) for i in ids])
        print('WHERE', name, 'min', C.min(0).round(3), 'max', C.max(0).round(3), 'mean', C.mean(0).round(3))
selfx_c = [tuple(((bb.faces[a].calc_center_median() + bb.faces[b].calc_center_median()) / 2)) for a, b in selfx]
if selfx_c:
    print('WHERE selfx', np.array(selfx_c).min(0).round(3), np.array(selfx_c).max(0).round(3))

json.dump({'source': os.path.relpath(SRC, W.N), 'groups': W.GROUPS,
           'pieces': sorted(info, key=lambda d: d['piece']),
           'summary': summary, 'body_audit': audit,
           'body_audit_lists': {'interior_faces_body_mesh': interior, 'covered_faces_body_mesh': covered,
                                'self_intersecting_pairs': selfx}},
          open(W.p('work', f'groups_{TAG}.json'), 'w'), indent=1)

# ------------------------------------------------------------------ renders coloured by group
W.setup_workbench()
rgb = np.array([W.GROUP_COLOURS.get(g, (1, 0, 1)) for g in vgroup])
W.set_vertex_colours(ob, 'group', rgb)
for poly in me.polygons:
    poly.use_smooth = True
for name, d, up in (('left', (1, 0, 0), (0, 0, 1)), ('right', (-1, 0, 0), (0, 0, 1)),
                    ('tq', (0.7, -0.7, 0.45), (0, 0, 1)), ('tq_back', (-0.6, 0.75, 0.45), (0, 0, 1)),
                    ('top', (0, 0, 1), (0, -1, 0))):
    cam = W.ortho_camera(co, d, up)
    W.render_to(W.p('review', f'groups_{TAG}_{name}.png'), cam)
    W.remove_object(cam)
# audit renders: the body alone, flagged faces in red
if interior or covered or selfx:
    flag = np.zeros(len(me.vertices), int)
    body_ids = sorted(body_set)   # bb vertex j <-> mesh vertex body_ids[j] (delete keeps order)
    for i in covered:
        for v in bb.faces[i].verts:
            flag[body_ids[v.index]] = max(flag[body_ids[v.index]], 1)
    for i in interior:
        for v in bb.faces[i].verts:
            flag[body_ids[v.index]] = 2
    for a, b in selfx:
        for f in (a, b):
            for v in bb.faces[f].verts:
                flag[body_ids[v.index]] = 3
    pal = {0: (0.6, 0.6, 0.65), 1: (1.0, 0.8, 0.1), 2: (1.0, 0.1, 0.1), 3: (0.1, 0.9, 1.0)}
    W.set_vertex_colours(ob, 'audit', np.array([pal[f] for f in flag]))
    # hide everything but the wolf body: a copy of the body only
    bdel = bmesh.new()
    bdel.from_mesh(me)
    bdel.verts.ensure_lookup_table()
    bmesh.ops.delete(bdel, geom=[v for v in bdel.verts if v.index not in body_set], context='VERTS')
    me2 = bpy.data.meshes.new('audit')
    bdel.to_mesh(me2)
    ob2 = bpy.data.objects.new('audit', me2)
    bpy.context.scene.collection.objects.link(ob2)
    ob.hide_render = True
    me2.color_attributes.active_color = me2.color_attributes['audit']
    try:
        me2.color_attributes.render_color_index = list(me2.color_attributes).index(me2.color_attributes['audit'])
    except Exception:
        pass
    for name, d, up in (('left', (1, 0, 0), (0, 0, 1)), ('right', (-1, 0, 0), (0, 0, 1)), ('top', (0, 0, 1), (0, -1, 0)),
                        ('below', (0, 0, -1), (0, -1, 0))):
        cam = W.ortho_camera(co[sorted(body_set)], d, up)
        W.render_to(W.p('review', f'audit_{TAG}_{name}.png'), cam)
        W.remove_object(cam)
print('DONE groups', TAG)
