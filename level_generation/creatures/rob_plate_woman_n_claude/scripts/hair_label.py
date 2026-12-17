"""Tell the fused hair from the skin (part 1/19 -> 2) by projecting tier A's master hair masks (hair_mask.py) onto the
rest mesh: tier C's closed helm has no hair, so its export drops part 2.
Views (orthographic): 01_front (camera at -Y, image right = +X), 02_back (camera at +Y, image right = -X), 03_left
(camera at +X, image right = +Y), 04_right (camera at -X, image right = -Y). Each image is fitted to tier A's own parts
(no other tier's): vertical by the alpha box (helmet top to soles), horizontal by the silhouette's centre on rows through
the neck and the waist (the arms are posed differently: they are left out).
A skin face is hair when, in the views that see it (normal toward the camera, nothing of tier A in front of it by a ray
cast), at least half of the votes say hair; hair zone only (z above Spine2, |x| < 0.25). Then two smoothing passes by
face adjacency (majority of neighbours).
Args: <in blend> <out blend> <clean masters dir> <report json>"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
IN, OUT, SRC, REP = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
A_PARTS = [1, 19, 3, 4, 5, 6, 7, 9, 18, 20]
part = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', part)
CO = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
TRI = [list(p.vertices) for p in me.polygons]
FC = np.array([CO[t].mean(0) for t in TRI]); FN = np.array([tuple(body.matrix_world.to_3x3() @ p.normal) for p in me.polygons])
FN /= np.linalg.norm(FN, axis=1, keepdims=True) + 1e-12
inA = np.isin(part, A_PARTS)
bvh = BVHTree.FromPolygons([Vector(c) for c in CO.tolist()], [t for t, k in zip(TRI, inA) if k])
J = {b.name: np.array(tuple(rig.matrix_world @ b.head_local)) for b in rig.data.bones}
zA = CO[np.unique(np.concatenate([t for t, k in zip(TRI, inA) if k]))][:, 2]
top, bot = zA.max(), zA.min()
VIEWS = {'01_front': (np.array([0, -1, 0.]), 0, 1), '02_back': (np.array([0, 1, 0.]), 0, -1),
         '03_left': (np.array([1, 0, 0.]), 1, 1), '04_right': (np.array([-1, 0, 0.]), 1, -1)}
votes = np.zeros(len(FC)); seen = np.zeros(len(FC))
zone = np.isin(part, [1, 19]) & (FC[:, 2] > J['Bip01 Spine2'][2]) & (np.abs(FC[:, 0]) < 0.25)
rep = {}
for v, (cam, ax, sgn) in VIEWS.items():
    hair = np.load(f'{SRC}/hair_{v}.npy'); alpha = np.load(f'{SRC}/alpha_{v}.npy')
    rows = np.nonzero(alpha.any(1))[0]; r0, r1 = rows.min(), rows.max()
    k = (r1 - r0) / (top - bot)                                   # pixels per metre
    rowz = lambda z: int(round(r0 + (top - z) * k))
    # horizontal: silhouette centre on the neck and waist rows <-> the model's centre there
    offs = []
    for zz in (J['Bip01 Neck'][2] + 0.03, J['Bip01 Spine1'][2]):
        cols = np.nonzero(alpha[rowz(zz)])[0]
        runs = np.split(cols, np.nonzero(np.diff(cols) > 1)[0] + 1)
        mid = alpha.shape[1] / 2
        run = min(runs, key=lambda r: abs((r[0] + r[-1]) / 2 - mid))
        band = CO[np.isin(np.arange(len(CO)), np.unique(np.concatenate([t for t, kk in zip(TRI, inA & np.isin(part, [1, 19])) if kk])))
                  & (np.abs(CO[:, 2] - zz) < 0.01) & (np.abs(CO[:, 0]) < 0.15)]
        m_c = (band[:, ax].min() + band[:, ax].max()) / 2
        offs.append((run[0] + run[-1]) / 2 - sgn * m_c * k)
    off = float(np.mean(offs))
    rep[v] = {'px_per_m': round(float(k), 1), 'col_off': round(off, 1), 'offs': [round(o, 1) for o in offs]}
    see = zone & (FN @ cam > 0.25)
    for i in np.nonzero(see)[0]:
        o = Vector(FC[i] + FN[i] * 0.002)
        hit = bvh.ray_cast(o, Vector(cam.tolist()), 2.0)
        if hit[0] is not None:
            continue
        col = int(round(off + sgn * FC[i, ax] * k)); row = rowz(FC[i, 2])
        if 0 <= row < hair.shape[0] and 0 <= col < hair.shape[1]:
            seen[i] += 1; votes[i] += hair[row, col]
is_hair = zone & (seen > 0) & (votes >= 0.5 * seen)
# smoothing by face adjacency (faces sharing an edge), unseen zone faces take their neighbours' majority
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
nb = [[f2.index for e in f.edges for f2 in e.link_faces if f2.index != f.index] for f in bm.faces]
bm.free()
for it in range(3):
    new = is_hair.copy()
    for i in np.nonzero(zone)[0]:
        if not nb[i]: continue
        m = np.mean(is_hair[nb[i]])
        if seen[i] == 0 or it > 0:
            new[i] = m > 0.5 if seen[i] == 0 else (is_hair[i] if 0.25 < m < 0.75 else m >= 0.75)
    is_hair = new
# thin sheets: the long strands over the shoulders and chest are open sheets a few mm thick hanging in front of the
# body (the masks miss them where tier A's pauldrons hide them). A skin face in the hair zone whose inward ray (from
# just inside it) leaves the shell within SHEET metres through a face turned the other way is a sheet; sheets join the
# hair, and so do skin faces enclosed by hair (two growth passes, majority of neighbours)
SHEET = 0.02
bvh_skin = BVHTree.FromPolygons([Vector(c) for c in CO.tolist()], TRI)
zone2 = np.isin(part, [1, 19]) & (FC[:, 2] > J["Bip01 Spine2"][2] - 0.12) & (np.abs(FC[:, 0]) < 0.35)
sheet = np.zeros(len(FC), bool)
for i in np.nonzero(zone2 & ~is_hair)[0]:
    o = Vector((FC[i] - FN[i] * 0.0005).tolist())
    hit = bvh_skin.ray_cast(o, Vector((-FN[i]).tolist()), SHEET)
    if hit[0] is not None and hit[1].dot(Vector(FN[i].tolist())) < -0.3:
        sheet[i] = True
rep['sheet_faces'] = int(sheet.sum())
is_hair |= sheet
for it in range(2):
    new = is_hair.copy()
    for i in np.nonzero(zone2 & ~is_hair)[0]:
        if nb[i] and np.mean(is_hair[nb[i]]) > 0.6:
            new[i] = True
    is_hair = new
part[is_hair] = 2
me.attributes['part'].data.foreach_set('value', part.tolist())
rep['hair_faces'] = int(is_hair.sum()); rep['zone_faces'] = int(zone.sum()); rep['unseen_zone'] = int((zone & (seen == 0)).sum())
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('HAIR ' + json.dumps(rep))
