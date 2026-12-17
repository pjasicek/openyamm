"""Untangle the skin between the nose's underside and the upper lip (2026-12-11). The head graft (head_graft_ap.py)
projected EBORA's nose base and philtrum onto the Meshy face along their normals; where the two shapes differ the
triangles there folded over (dihedrals 165-180 degrees, one vertex 15 mm off its neighbours' mean), which the viewer
showed as a dark wedge from the nostrils to the lip; the lids' outer corners folded over the eye shells too. Taubin smoothing (lambda/mu, no shrink) of the vertices in the box
below, the box's outer ring fixed, until no edge inside folds past FOLD_DEG; positions only (UVs and weights stay).
A back-to-back face pair at the nose tip is deleted first.
Args: <in blend> <out blend>"""
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
body = bpy.data.objects['Body']
bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
# the box: the nose tip and underside, the philtrum and the upper lip's top edge (the mouth line at z 0.880 stays)
BOX_X, Z_LO, Z_HI, Y_HI = 0.028, 0.884, 0.922, 0.03
FOLD_DEG = 100.0
# a back-to-back face pair on the nose tip's midline (same three vertices, opposite winding: a zero-thickness fin
# that folds 180 degrees): delete such pairs on the face, then the vertices they leave loose
_seen = {}
_pairs = []
for f in bm.faces:
    c = f.calc_center_median()
    if abs(c.x) < 0.08 and 0.83 < c.z < 0.98 and c.y < 0.06:
        k = frozenset(v.index for v in f.verts)
        if k in _seen:
            _pairs += [_seen[k], f]
        else:
            _seen[k] = f
_vs = {v for f in _pairs for v in f.verts}
bmesh.ops.delete(bm, geom=_pairs, context='FACES_ONLY')
_loose = [v for v in _vs if not v.link_faces]
bmesh.ops.delete(bm, geom=_loose, context='VERTS')
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.verts.index_update()
print('SEPTUMFIN faces deleted', len(_pairs), 'loose vertices deleted', len(_loose))
co = np.array([v.co[:] for v in bm.verts])
inbox = (np.abs(co[:, 0]) < BOX_X) & (co[:, 2] > Z_LO) & (co[:, 2] < Z_HI) & (co[:, 1] < Y_HI)
# and the eyelids' outer corners, where the lids folded over the eye shells (176 degrees): skin vertices only, the
# shells (part EYE_PART) stay
EYE_PART = json.load(open(Path(__file__).with_name('head_landmarks.json')))['eye_part']
_pl = bm.faces.layers.int.get('part')
_skin_v = np.array([bool(v.link_faces) and all(f[_pl] != EYE_PART for f in v.link_faces) for v in bm.verts])
inbox |= (_skin_v & (np.abs(co[:, 0]) > 0.026) & (np.abs(co[:, 0]) < 0.05) & (co[:, 2] > 0.932) & (co[:, 2] < 0.956)
          & (co[:, 1] < 0.05))
region = [v for v in bm.verts if inbox[v.index]]
nbrs = {v.index: [e.other_vert(v).index for e in v.link_edges] for v in region}


def folds():
    bm.normal_update()
    n, worst = 0, 0.0
    for e in bm.edges:
        if len(e.link_faces) == 2 and (inbox[e.verts[0].index] or inbox[e.verts[1].index]):
            a = np.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0))
            worst = max(worst, a); n += a > FOLD_DEG
    return n, worst


start = co.copy()
print('SEPTUMSMOOTH region', len(region), 'folds before', folds())
for it in range(60):
    for lam in (0.5, -0.53):
        cur = np.array([v.co[:] for v in bm.verts])
        for v in region:
            m = cur[nbrs[v.index]].mean(0)
            v.co = cur[v.index] + lam * (m - cur[v.index])
    if it % 5 == 4:
        n, worst = folds()
        if n == 0:
            break
n, worst = folds()
moved = np.linalg.norm(np.array([v.co[:] for v in bm.verts]) - start, axis=1)
print('SEPTUMSMOOTH iterations', it + 1, 'folds after', (n, round(worst, 1)), 'moved max %.1f mm median %.1f mm' % (
    moved[inbox].max() * 1000, np.median(moved[inbox]) * 1000))
bm.to_mesh(body.data); bm.free()
body.data.update()
bpy.ops.wm.save_as_mainfile(filepath=argv[1])
print('SEPTUMSAVED', argv[1])
