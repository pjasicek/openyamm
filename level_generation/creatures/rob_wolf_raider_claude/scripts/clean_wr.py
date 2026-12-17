"""Wolf clean-up and labels: the clean v0 mesh with integer vertex attributes 'piece' (Meshy connected piece, the
v0 numbering) and 'group' (0 wolf body, 1 wolf small, 2 wolf tack, 3 rider, from work/groups_<tag>.json); the old
'piece' colour attribute is renamed 'piece_colour'. With delete_interior 1 the wolf body's interior faces (every
hemisphere ray blocked by the body alone, as groups_wr.py) are deleted with their loose vertices; rider and tack
pieces are never touched. The labels are written before any delete, so they ride along with the vertices.

Args: <in blend> <groups json> <out blend> <delete_interior 0|1>
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wr_common as W  # noqa: E402

SRC, GJ, OUT, DEL = W.args()[:4]
bpy.ops.wm.open_mainfile(filepath=SRC)
ob = bpy.data.objects['WolfRaider']
me = ob.data
G = json.load(open(GJ))
gid = {d['piece']: W.GROUPS.index(d['group']) for d in G['pieces']}
bm = bmesh.new()
bm.from_mesh(me)
label, comps = W.components(bm)
bm.free()
if 'piece' in me.color_attributes:
    me.color_attributes['piece'].name = 'piece_colour'
for name in ('group', 'audit'):
    if name in me.color_attributes:
        me.color_attributes.remove(me.color_attributes[name])
group = np.array([gid[k] for k in label])
for name, vals in (('piece', label), ('group', group)):
    a = me.attributes.new(name, 'INT', 'POINT')
    a.data.foreach_set('value', vals.astype(np.int32))
removed = 0
if DEL == '1':
    bb = bmesh.new()
    bb.from_mesh(me)
    bb.verts.ensure_lookup_table()
    gl = bb.verts.layers.int['group']
    body_faces = [f for f in bb.faces if all(v[gl] == 0 for v in f.verts)]
    verts = [tuple(v.co) for v in bb.verts]
    bvh = BVHTree.FromPolygons(verts, [[v.index for v in f.verts] for f in body_faces])
    rng = random.Random(1)
    dirs = []
    for _ in range(24):
        z = rng.random() * 0.95 + 0.05
        phi = rng.random() * 2 * math.pi
        r = math.sqrt(1 - z * z)
        dirs.append(Vector((r * math.cos(phi), r * math.sin(phi), z)))
    interior = []
    for f in body_faces:
        n = f.normal
        if n.length < 1e-9:
            continue
        t = n.orthogonal().normalized()
        b = n.cross(t)
        o = f.calc_center_median() + n * 1e-4
        if all(bvh.ray_cast(o, t * d.x + b * d.y + n * d.z, 5.0)[0] is not None for d in dirs):
            interior.append(f)
    removed = len(interior)
    bmesh.ops.delete(bb, geom=interior, context='FACES')
    loose = [v for v in bb.verts if not v.link_faces]
    bmesh.ops.delete(bb, geom=loose, context='VERTS')
    bb.to_mesh(me)
    bb.free()
    print('DELETED interior faces', removed, 'loose verts', len(loose))
piece = np.zeros(len(me.vertices), np.int32)
me.attributes['piece'].data.foreach_get('value', piece)
group = np.zeros(len(me.vertices), np.int32)
me.attributes['group'].data.foreach_get('value', group)
print('LABELS pieces', len(set(piece.tolist())), 'group verts', np.bincount(group).tolist(), 'verts',
      len(me.vertices), 'faces', len(me.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
