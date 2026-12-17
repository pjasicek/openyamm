"""Diagnostic: folded edges (dihedral over 100 degrees) on the face's skin and where they are. Args: <blend>"""
import sys

import bmesh
import bpy
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
body = bpy.data.objects['Body']
bm = bmesh.new(); bm.from_mesh(body.data); bm.normal_update()
out = []
for e in bm.edges:
    c = (e.verts[0].co + e.verts[1].co) / 2
    if len(e.link_faces) == 2 and abs(c.x) < 0.08 and 0.83 < c.z < 0.98 and c.y < 0.06:
        a = np.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0.0))
        if a > 100:
            mats = {f.material_index for f in e.link_faces}
            out.append((a, c.x, c.y, c.z, sorted(mats)))
bd = [tuple(round(x, 4) for x in (e.verts[0].co + e.verts[1].co) / 2) for e in bm.edges if len(e.link_faces) == 1
      and abs(e.verts[0].co.x) < 0.03 and 0.87 < e.verts[0].co.z < 0.93 and e.verts[0].co.y < 0.04]
print('NOSEBOUNDARY', len(bd), bd[:10])
out.sort(key=lambda r: -r[0])
print('FACEFOLDS', len(out))
for r in out[:30]:
    print('FOLD %5.1f x %+.4f y %+.4f z %.4f mats %s' % r)
