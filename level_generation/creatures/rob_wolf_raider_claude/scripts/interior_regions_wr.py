"""What the wolf body's interior faces are: face-connected regions of the faces groups_wr.py flags as interior (every
hemisphere ray blocked by the body alone), each with its size, area, centre, depth under the visible surface (mean
distance from its face centres to the nearest visible body face) and how many of its faces cross other faces.
Renders the body in X-ray with the interior faces as a solid red object: review/interior_<tag>_{left,right,top}.png.

Args: <labelled blend (int 'group' attribute)> <tag>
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

SRC, TAG = W.args()[:2]
bpy.ops.wm.open_mainfile(filepath=SRC)
ob = bpy.data.objects['WolfRaider']
me = ob.data
bm = bmesh.new()
bm.from_mesh(me)
gl = bm.verts.layers.int['group']
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[gl] != 0], context='VERTS')
bm.verts.index_update()
bm.faces.index_update()
bm.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm)
rng = random.Random(1)
dirs = []
for _ in range(24):
    z = rng.random() * 0.95 + 0.05
    phi = rng.random() * 2 * math.pi
    r = math.sqrt(1 - z * z)
    dirs.append(Vector((r * math.cos(phi), r * math.sin(phi), z)))
inter = np.zeros(len(bm.faces), bool)
for f in bm.faces:
    n = f.normal
    if n.length < 1e-9:
        continue
    t = n.orthogonal().normalized()
    b = n.cross(t)
    o = f.calc_center_median() + n * 1e-4
    inter[f.index] = all(bvh.ray_cast(o, t * d.x + b * d.y + n * d.z, 5.0)[0] is not None for d in dirs)
pairs = bvh.overlap(bvh)
fv = [set(v.index for v in f.verts) for f in bm.faces]
cross = np.zeros(len(bm.faces), bool)
for a, b in pairs:
    if a != b and not (fv[a] & fv[b]):
        cross[a] = cross[b] = True
vis_ids = [f.index for f in bm.faces if not inter[f.index]]
vis_bvh = BVHTree.FromPolygons([tuple(v.co) for v in bm.verts], [[v.index for v in bm.faces[i].verts] for i in vis_ids])
seen = set()
regions = []
for f in bm.faces:
    if not inter[f.index] or f.index in seen:
        continue
    st = [f]
    seen.add(f.index)
    ids = []
    while st:
        x = st.pop()
        ids.append(x.index)
        for e in x.edges:
            for g in e.link_faces:
                if inter[g.index] and g.index not in seen:
                    seen.add(g.index)
                    st.append(g)
    C = np.array([tuple(bm.faces[i].calc_center_median()) for i in ids])
    depth = [vis_bvh.find_nearest(Vector(c))[3] for c in C]
    bnd = sum(1 for i in ids for e in bm.faces[i].edges if len(e.link_faces) == 1)
    regions.append({'faces': len(ids), 'area': round(sum(bm.faces[i].calc_area() for i in ids), 5),
                    'centre': C.mean(0).round(3).tolist(), 'min': C.min(0).round(3).tolist(),
                    'max': C.max(0).round(3).tolist(), 'depth_mean': round(float(np.mean(depth)), 4),
                    'depth_max': round(float(np.max(depth)), 4), 'crossing_faces': int(cross[ids].sum()),
                    'boundary_edges': bnd, 'normal_mean': np.mean([tuple(bm.faces[i].normal) for i in ids], 0).round(2).tolist()})
regions.sort(key=lambda r: -r['area'])
for r in regions:
    print('REGION', json.dumps(r))
print('INTERIOR faces', int(inter.sum()), 'regions', len(regions), 'crossing faces (all)', int(cross.sum()))
json.dump({'regions': regions, 'interior_faces': int(inter.sum()), 'crossing_faces': int(cross.sum())},
          open(W.p('work', f'interior_{TAG}.json'), 'w'), indent=1)
# renders: body ghost in X-ray, interior faces solid red
ib = bm.copy()
ib.faces.index_update()
ib.faces.ensure_lookup_table()
bmesh.ops.delete(ib, geom=[f for f in ib.faces if not inter[f.index]], context='FACES')
ime = bpy.data.meshes.new('interior')
ib.to_mesh(ime)
iob = bpy.data.objects.new('interior', ime)
bpy.context.scene.collection.objects.link(iob)
bme = bpy.data.meshes.new('bodyonly')
bm.to_mesh(bme)
bob = bpy.data.objects.new('bodyonly', bme)
bpy.context.scene.collection.objects.link(bob)
ob.hide_render = True
sc = W.setup_workbench(color_type='OBJECT')
iob.color = (1.0, 0.1, 0.1, 1.0)
bob.color = (0.75, 0.75, 0.8, 1.0)
sh = sc.display.shading
sh.show_xray = True
sh.xray_alpha = 0.35
co = np.array([tuple(v.co) for v in bm.verts])
for name, d, up in (('left', (1, 0, 0), (0, 0, 1)), ('right', (-1, 0, 0), (0, 0, 1)), ('top', (0, 0, 1), (0, 1, 0)),
                    ('front', (0, -1, 0), (0, 0, 1))):
    cam = W.ortho_camera(co, d, up)
    W.render_to(W.p('review', f'interior_{TAG}_{name}.png'), cam)
    W.remove_object(cam)
print('RENDERED interior')
