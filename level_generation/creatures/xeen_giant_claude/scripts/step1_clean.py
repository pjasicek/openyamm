"""Step 1 cleanup of the Giant's Smart Topology return (work/st_v1_parts.blend, 308 loose parts, 2.0 m to the scalp,
soles z=0): P00 is the body shell (skin, arm bands, hand wraps, trousers in one shell); P01 the rope belt; the rest are
small pieces: beard, eyebrow and ear-tuft hair cards, the torn cloth flaps at the waist and the hems, eyes and teeth.
- parts of a single triangle: deleted.
- P00: every face longer than 10 cm with a length / height ratio above 9 is deleted (sliver flaps), then loose verts.
Joins the parts into 'Body' with a 'piece' point attribute (part index) and 'orig_co' (positions as uploaded to the
Meshy auto-rig, for the nearest-vertex weight transfer). Args: -- <in blend> <out blend>"""
import bpy, bmesh, sys, os
import numpy as np
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
P = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
tiny = [n for n, o in P.items() if len(o.data.polygons) < 2]
for n in tiny:
    bpy.data.objects.remove(P.pop(n), do_unlink=True)
print('CLEAN single-triangle parts removed', len(tiny))
# ---- P00 slivers
o = P['P00']
bm = bmesh.new(); bm.from_mesh(o.data)
bad = []
for f in bm.faces:
    vs = [v.co for v in f.verts]
    L = max((vs[i] - vs[(i + 1) % len(vs)]).length for i in range(len(vs)))
    a = f.calc_area()
    h = 2 * a / L if L > 0 else 0
    if L > 0.10 and (h == 0 or L / h > 9):
        bad.append(f)
nb = len(bad)
bmesh.ops.delete(bm, geom=bad, context='FACES_ONLY')
loose = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.to_mesh(o.data); bm.free(); o.data.update()
print('CLEAN P00 sliver faces removed', nb, 'loose verts', len(loose))
# ---- left hand = the mirrored right hand (Giant). The Smart Topology hands are not mirror images (L hand to the
# mirrored R hand median 1.65 cm, p90 3.4 cm) and the left fingers are webbed deeper: the left finger split failed and
# every repair left torn left fingers (review/grip_v3_L, grip_v4_L). The head is turned about 15 deg in the mesh, so
# the whole body cannot be symmetrized. Both forearms are cut across the leather wrap (a cylinder of the same size on
# both arms, perimeter 59 cm) WRAPCUT m before Meshy's wrist (work/meshy_joints.json); the left hand beyond the cut is deleted, the right
# hand beyond its cut is copied, mirrored (x -> -x), moved so its cut ring centre lands on the left cut ring centre and
# turned onto the left forearm axis, and the two rings are bridged.
import json as _json
_J = _json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', 'meshy_joints.json')))['joints']
WRAPCUT = float(os.environ.get('WRAPCUT', '0.07'))
from mathutils import Vector as _V, Matrix as _M
def _ring(bm, plane_co, n):
    """boundary verts on the cut plane, ordered round the loop"""
    bv = [v for v in bm.verts if v.is_boundary and abs((v.co - plane_co) @ n) < 1e-4]
    return bv
bm = bmesh.new(); bm.from_mesh(o.data)
cuts = {}
for sd in ('R', 'L'):
    wr = _V(_J[f'{sd}_Hand']); el = _V(_J[f'{sd}_Forearm']); d = (wr - el).normalized()
    pc = wr - d * WRAPCUT
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=pc, plane_no=d, dist=1e-5)
    cuts[sd] = (pc, d)
bm.verts.ensure_lookup_table()
def hand_faces(sd):
    """faces of the hand beyond the cut: flood fill from the faces on the cut ring's far side, never crossing an edge
    that lies on the cut plane (the trousers beside the hanging hand are not connected to it)"""
    pc, d = cuts[sd]
    on = lambda v: abs((v.co - pc) @ d) < 1e-4 and (v.co - pc).length < 0.15
    seeds = [f for f in bm.faces if (f.calc_center_median() - pc) @ d > 0 and any(on(v) for v in f.verts)]
    seen = set(seeds); st = list(seeds)
    while st:
        f = st.pop()
        for e in f.edges:
            if on(e.verts[0]) and on(e.verts[1]):
                continue
            for g in e.link_faces:
                if g not in seen:
                    seen.add(g); st.append(g)
    return list(seen)
handR = hand_faces('R')
handL = hand_faces('L')
print('CLEAN hand faces beyond the cut R', len(handR), 'L', len(handL))
# copy of the right hand
dup = bmesh.ops.duplicate(bm, geom=handR)
newf = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMFace)]
newv = list({v for f in newf for v in f.verts})
bmesh.ops.delete(bm, geom=handL, context='FACES')
loose_ = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose_, context='VERTS')
# mirror + align: ring centres and forearm axes
pcR, dR = cuts['R']; pcL, dL = cuts['L']
mir = _M.Scale(-1, 4, _V((1, 0, 0)))
for v in newv:
    v.co = mir @ v.co
pcRm = mir @ pcR; dRm = (mir.to_3x3() @ dR).normalized()
rot = dRm.rotation_difference(dL).to_matrix().to_4x4()
T = _M.Translation(pcL) @ rot @ _M.Translation(-pcRm)
for v in newv:
    v.co = T @ v.co
bmesh.ops.reverse_faces(bm, faces=newf)
bm.verts.ensure_lookup_table()
ringA = [e for e in bm.edges if e.is_boundary and all(abs((v.co - pcL) @ dL) < 2e-3 for v in e.verts) and all(v.co.x > 0 for v in e.verts)]
print('CLEAN left hand replaced: deleted faces', len(handL), 'copied faces', len(newf), 'boundary edges at the cut', len(ringA))
res = bmesh.ops.bridge_loops(bm, edges=ringA)
print('CLEAN bridged faces', len(res['faces']))
bm.to_mesh(o.data); bm.free(); o.data.update()
for ob in bpy.data.objects:
    ob.select_set(False)
for n, ob in P.items():
    ob.data.attributes.new('piece', 'INT', 'POINT').data.foreach_set('value', [int(n[1:])] * len(ob.data.vertices))
    ob.data.materials.clear()
    ob.select_set(True)
bpy.context.view_layer.objects.active = P['P00']
bpy.ops.object.join()
body = bpy.context.view_layer.objects.active
body.name = body.data.name = 'Body'
me = body.data
co = np.array([tuple(v.co) for v in me.vertices])
me.attributes.new('orig_co', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co.ravel())
for p in me.polygons:
    p.use_smooth = True
print('CLEAN tris', sum(len(p.vertices) - 2 for p in me.polygons), 'verts', len(co), 'height', round(float(co[:, 2].max()), 3))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
