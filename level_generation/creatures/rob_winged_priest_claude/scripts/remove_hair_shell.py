"""Deletes the base Cleric's hair shell from the bald body: make_bald.py projected it onto the skull together with the
scalp under it, so two coincident layers z-fought (contour lines on the scalp in the viewer) and the AO bake blotched
the scalp. The shell is the loose piece (about 650 triangles, open) whose faces lie mostly on the skull ellipsoid;
the head piece under it keeps a complete scalp. UVs of the remaining faces are unchanged (the locked uv_v1 layout).
Args: <in blend> <out blend>"""
import bpy, bmesh, sys
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
body = bpy.data.objects['Body']
C = np.array([0.006, -0.080, 1.452]); R = np.array([0.076, 0.092, 0.112])
bm = bmesh.new(); bm.from_mesh(body.data)
bm.faces.ensure_lookup_table()
mw = body.matrix_world
seen = set(); pieces = []
for f in bm.faces:
    if f.index in seen:
        continue
    stack = [f]; part = []
    seen.add(f.index)
    while stack:
        g = stack.pop(); part.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen:
                    seen.add(h.index); stack.append(h)
    cen = np.array([tuple(mw @ g.calc_center_median()) for g in part])
    rr = np.sqrt((((cen - C) / R) ** 2).sum(1))
    on = ((rr > 0.9) & (rr < 1.1) & (cen[:, 2] > 1.38)).mean()
    pieces.append((part, on, len(part)))
cands = [(p, on, n) for p, on, n in pieces if on > 0.8 and 300 < n < 1000]
print('PIECES', sorted([(n, round(on, 2)) for _, on, n in pieces if on > 0.05], reverse=True))
assert len(cands) == 1, [(n, on) for _, on, n in cands]
part, on, n = cands[0]
verts = {v for f in part for v in f.verts}
bmesh.ops.delete(bm, geom=list(part), context='FACES')
loose = [v for v in verts if v.is_valid and not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.to_mesh(body.data); bm.free()
body.data.update()
print('REMOVED hair shell', n, 'triangles (on skull', round(on, 3), ') ->', len(body.data.polygons), 'faces')
bpy.ops.wm.save_as_mainfile(filepath=argv[1])
