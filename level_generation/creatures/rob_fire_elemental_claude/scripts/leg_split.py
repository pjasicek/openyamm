"""Split the legs where they touch below the knees (the master's ankles and feet overlap, so Smart Topology joined
them with a few faces that stretch into plates when the legs part). On the UV'd, weighted body, so the layout sent
to Meshy stays valid: every vertex below the knees goes to the leg whose knee-ankle-toe polyline is nearest; faces
with vertices of both legs are deleted; each leg's open border there is closed with a fan to its centroid. The fan
faces take one UV (the first border corner's: a single texel of that ankle's paint) and the centre vertex the
weights of the nearest border vertex.
Usage: run_creature_blender.sh ... leg_split.py -- <in blend> <out blend>"""
import bpy, bmesh, sys, os, json
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, OUT = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']
J = json.load(open(os.path.join(HERE, 'work', 'rig_joints.json')))['joints']
P = lambda n: np.array(J[n])


def seg_dist(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)


bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
uvl = bm.loops.layers.uv.active
dl = bm.verts.layers.deform.active
co = np.array([v.co[:] for v in bm.verts])
# the legs piece: the connected component reaching the feet (the skirt belongs to the trunk's piece)
comp = -np.ones(len(co), int); k = 0
for v in bm.verts:
    if comp[v.index] >= 0:
        continue
    st = [v]; comp[v.index] = k
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if comp[y.index] < 0:
                comp[y.index] = k; st.append(y)
    k += 1
legs_piece = comp == comp[int(np.argmin(co[:, 2]))]
dist = {}
for s in ('Left', 'Right'):
    pts = [P(s + n) for n in ('UpLeg', 'Leg', 'Foot', 'ToeBase')]
    pts.append(pts[3] + (pts[3] - pts[2]) * 0.6)
    dist[s] = np.min([seg_dist(co, pts[i], pts[i + 1]) for i in range(4)], axis=0)
crotch = min(P('LeftUpLeg')[2], P('RightUpLeg')[2]) - 0.02
knee = crotch          # bridges are cut anywhere below the crotch (the skirt hides the top)
side = np.where(dist['Left'] < dist['Right'], 1, -1) * (legs_piece & (co[:, 2] < crotch))
# majority smoothing over edge neighbours (labels stay only where the polyline split is ambiguous)
nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
for _ in range(3):
    new = side.copy()
    for i in np.nonzero(side)[0]:
        s = sum(side[j] for j in nb[i] if side[j] != 0)
        if s != 0 and abs(s) >= 2:
            new[i] = int(np.sign(s))
    side = new
lay = bm.verts.layers.int.new('leg_side')
for v in bm.verts:
    v[lay] = int(side[v.index])
# weights: a leg vertex keeps only its own leg's bones
legb = {s: [f'{n}{b}' for b in ('UpLeg', 'Leg', 'Foot', 'ToeBase')] for s, n in ((1, 'Left'), (-1, 'Right'))}
gidx = {vg.name: vg.index for vg in body.vertex_groups}
fixed = 0
for v in bm.verts:
    s = v[lay]
    if s == 0:
        continue
    d = v[dl]
    other = [gidx[n] for n in legb[-s] if n in gidx]
    if any(g in d for g in other):
        for g in other:
            if g in d:
                del d[g]
        fixed += 1
        tot = sum(d.values())
        if tot > 1e-6:
            for g in list(d.keys()):
                d[g] = d[g] / tot
        else:
            d[gidx[legb[s][1]]] = 1.0
print('LEG WEIGHTS cleaned on', fixed, 'vertices; labelled', int((side != 0).sum()))
bridges = [f for f in bm.faces if {v[lay] for v in f.verts} >= {1, -1}]
print('LEG BRIDGES', len(bridges))
bmesh.ops.delete(bm, geom=bridges, context='FACES_ONLY')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
added = 0
for s in (1, -1):
    border = [e for e in bm.edges if e.is_boundary and all(v[lay] == s for v in e.verts)
              and all(v.co.z < knee for v in e.verts)]
    if not border:
        continue
    cpos = Vector(np.mean([v.co[:] for e in border for v in e.verts], axis=0))
    c = bm.verts.new(cpos)
    near = min((v for e in border for v in e.verts), key=lambda v: (v.co - cpos).length)
    for g, w in near[dl].items():
        c[dl][g] = w
    for e in border:
        f = e.link_faces[0]
        a, b = e.verts
        lo = next(l for l in f.loops if l.vert == a)
        if lo.link_loop_next.vert != b:
            a, b = b, a
        uv = next(l for l in f.loops if l.vert == a)[uvl].uv.copy()
        nf = bm.faces.new((b, a, c))
        nf.material_index = f.material_index
        nf.smooth = True
        for l in nf.loops:
            l[uvl].uv = uv
        added += 1
    print('LEG CLOSED side', s, 'border edges', len(border))
bm.verts.layers.int.remove(lay)
bm.to_mesh(body.data); bm.free()
body.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('LEG SPLIT done: removed', len(bridges), 'added', added, 'triangles', len(body.data.polygons))
