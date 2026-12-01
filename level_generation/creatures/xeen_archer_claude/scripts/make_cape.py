"""The long cape of the Evil Ranger (X35: a purple cape to the knees) as two rigid attachments for tiers B and C
(README "Cape"), built from the archer's own rest body (no Meshy):
- CapeTopMesh, rigid on the bone 'CapeTop' (child of B_Spine2): from under the capelet's dagged hem (TOP_Z) down to
  7 cm below the hinge (overlapping the lower piece), round the back within +-SPAN deg of straight behind; it hangs straight from the shoulder blades
  (per angle the radius is the largest back radius at or above that height plus CLEAR), and where the quiver lies on
  the back the cape passes UNDER it (radius kept 4 mm inside the quiver's inner side, but never closer than 4 mm to the
  back: where the quiver sits in the back the quiver pokes through the cape), so the quiver stays on top.
- CapeLowMesh, rigid on the bone 'CapeLow' (child of B_Spine2, its head on the hinge line just below the quiver's
  bottom): from the hinge to the knees, hanging straight from the buttocks with a slight flare toward the hem (5 cm back, 40 % wider at the hem, so it shows
  beside the legs from the front), 6 mm
  outside the top piece where they overlap. cape_tracks.py swings it back about the hinge (bone X) per frame by the
  least angle that keeps the posed legs, skirt and hands inside it, with a simple lag.
Both are solidified 6 mm cloth. UVs: each piece spans 0..1 of textures/cape_basecolor.png (split_attachment.py crops
the texture to the item's UVs, so no tiling UVs), a mirror-tiled crop of the capelet's paint sized to the piece
(compose_cape.py), so the cape takes the capelet region's tier ramps through its own material Cape_A. Writes work/cape.blend and work/cape_frame.json (axis, hinge, radius tables for cape_tracks.py).
Args: -- <rig blend (rest body)>"""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
blend = sys.argv[sys.argv.index('--') + 1]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEAR = float(os.environ.get('CAPE_CLEAR', '0.018')); SPAN = math.radians(float(os.environ.get('CAPE_SPAN', '52')))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data
if rig.animation_data:
    rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
pv = np.zeros(len(co), np.int32); me.attributes['piece'].data.foreach_get('value', pv)
vg = [g.name for g in body.vertex_groups]
ARMG = [i for i, n in enumerate(vg) if any(k in n for k in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]
armw = np.array([sum(e.weight for e in v.groups if e.group in ARMG) for v in me.vertices])
# body the cape drapes over: torso shell without the arms, legs, boots, capelet, strap, buckle
drape = (np.isin(pv, (0, 2, 6, 7, 8, 10, 13, 21)) & (armw < 0.3))
bm = bmesh.new(); bm.from_mesh(me); bm.transform(body.matrix_world)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not drape[v.index]], context='VERTS')
TREE = BVHTree.FromBMesh(bm)
qv = co[pv == 9]
bq = bmesh.new(); bq.from_mesh(me); bq.transform(body.matrix_world)
bmesh.ops.delete(bq, geom=[v for v in bq.verts if pv[v.index] != 9], context='VERTS')
QTREE = BVHTree.FromBMesh(bq)
pel = rig.data.bones['B_Pelvis'].head_local; sp2 = rig.data.bones['B_Spine2'].head_local
AX = Vector((float(pel.x), float((pel.y + sp2.y) / 2), 0.0))       # vertical body axis (x, y)
cap = co[pv == 6]
TOP_Z = float(np.percentile(cap[(cap[:, 1] > AX.y + 0.05)][:, 2], 8)) + 0.03      # just above the dagged hem at the back
HINGE_Z = float(qv[:, 2].min()) - 0.015
knees = [rig.data.bones[f'B_{s}_Calf'].head_local.z for s in 'LR']
HEM_Z = float(np.mean(knees)) - 0.02
print('CAPE axis', [round(AX.x, 3), round(AX.y, 3)], 'top z', round(TOP_Z, 3), 'hinge z', round(HINGE_Z, 3), 'hem z', round(HEM_Z, 3),
      'quiver z', round(float(qv[:, 2].min()), 3), '..', round(float(qv[:, 2].max()), 3))
NA, DZ = 25, 0.02
angles = np.linspace(-SPAN, SPAN, NA)                 # 0 = straight behind (+Y), positive toward his left (+X)
zs = np.arange(TOP_Z, HEM_Z - 1e-6, -DZ)


def ray_r(th, z, tree):
    d = Vector((math.sin(th), math.cos(th), 0.0)); o = Vector((AX.x, AX.y, z)) + d * 0.6
    hit = tree.ray_cast(o, -d, 0.6)
    return (Vector((hit[0].x - AX.x, hit[0].y - AX.y, 0)).length) if hit[0] is not None else 0.0


R = np.array([[ray_r(th, z, TREE) for th in angles] for z in zs])
# legs: between the legs the rays miss; per height the cape spans the outer envelope (convex in angle)
for i in range(len(zs)):
    row = R[i]
    if (row > 0).any():
        good = np.where(row > 0)[0]; row[row == 0] = np.interp(np.where(row == 0)[0], good, row[good])
        R[i] = np.maximum(row, np.convolve(np.pad(row, 2, mode='edge'), np.ones(5) / 5, 'valid'))   # cloth spans small hollows
hang = np.maximum.accumulate(R, axis=0) + CLEAR       # hangs straight below its widest point above
# quiver: the top piece stays under it
qin = np.zeros_like(hang)
for i, z in enumerate(zs):
    for j, th in enumerate(angles):
        if z > HINGE_Z - 0.05:
            rq = ray_r(th, z, QTREE)
            if rq > 0:
                d = Vector((math.sin(th), math.cos(th), 0.0)); o = Vector((AX.x, AX.y, z))
                hit = QTREE.ray_cast(o + d * 0.01, d, 0.6)          # inner side of the quiver from the inside
                if hit[0] is not None:
                    inner = Vector((hit[0].x - AX.x, hit[0].y - AX.y, 0)).length
                    lim = max(inner - 0.004, float(R[i, j]) + 0.004)      # never into the back itself: there the quiver
                    if hang[i, j] > lim:                                   # pokes through the cape and lies on top of it
                        qin[i, j] = hang[i, j] - lim; hang[i, j] = lim
# the strap pulls the cloth in round the quiver: the press spreads softly to the neighbouring cells (no crease)
qs = qin.copy()
for _ in range(3):
    pad = np.pad(qs, 1, mode='edge')
    qs = np.maximum(qs, 0.75 * (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:]) / 4)
top_rows = (zs > HINGE_Z - 0.05)[:, None]
hang = np.where(top_rows, np.maximum(hang - (qs - qin), R + 0.004), hang)
print('CAPE quiver clamp: cells', int((qin > 0).sum()), 'max pulled in cm', round(float(qin.max()) * 100, 1))
flare = np.clip((HINGE_Z - zs) / max(HINGE_Z - HEM_Z, 1e-6), 0, 1)[:, None] * 0.05


EXT = {}
WIDEN = float(os.environ.get('CAPE_WIDEN', '0.4'))


def sheet(z0, z1, extra, name):
    rows = [i for i, z in enumerate(zs) if z1 - 1e-6 <= z <= z0 + 1e-6]
    b = bmesh.new(); uvl = b.loops.layers.uv.new('UVMap'); grid = []
    for i in rows:
        row = []
        for j, th in enumerate(angles):
            r = hang[i, j] + extra + (flare[i, 0] if name == 'low' else 0.0)
            wide = 1.0 + (WIDEN * flare[i, 0] / 0.05 if name == 'low' else 0.0)      # the hem flares out beside the legs
            row.append(b.verts.new((AX.x + wide * r * math.sin(th), AX.y + r * math.cos(th), zs[i])))
        grid.append(row)
    arc = [0.0]
    for j in range(1, NA):
        arc.append(arc[-1] + hang[rows[0], j] * (angles[1] - angles[0]))
    for a_, i in enumerate(rows[:-1]):
        for j in range(NA - 1):
            f = b.faces.new((grid[a_][j], grid[a_ + 1][j], grid[a_ + 1][j + 1], grid[a_][j + 1]))
            for lp, (ii, jj) in zip(f.loops, ((i, j), (rows[a_ + 1], j), (rows[a_ + 1], j + 1), (i, j + 1))):
                lp[uvl].uv = (arc[jj] / arc[-1], (zs[ii] - z1) / (z0 - z1))     # one tile per piece (split_attachment crops to 0..1)
    m = bpy.data.meshes.new('Cape' + name); b.to_mesh(m); b.free()
    o = bpy.data.objects.new('Cape' + ('TopMesh' if name == 'top' else 'LowMesh'), m); bpy.context.scene.collection.objects.link(o)
    m.update()
    if sum(1 for p in m.polygons if (p.center - Vector((AX.x, AX.y, p.center.z))).dot(p.normal) < 0) > len(m.polygons) / 2:
        for p in m.polygons:
            p.flip()
    mod = o.modifiers.new('cloth', 'SOLIDIFY'); mod.thickness = 0.006; mod.offset = -1.0; mod.use_rim = True
    bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects:
        x.select_set(x == o)
    bpy.ops.object.modifier_apply(modifier='cloth')
    for p in m.polygons:
        p.use_smooth = True
    EXT[name] = [arc[-1], z0 - z1]
    print('CAPE', name, 'size m', [round(arc[-1], 3), round(z0 - z1, 3)], 'tris', sum(len(p.vertices) - 2 for p in m.polygons), 'z', round(z1, 3), '..', round(z0, 3))
    return o


TOP_BOT = HINGE_Z - 0.07                              # overlaps the lower piece (the pieces ride chest and hips)
top = sheet(TOP_Z, TOP_BOT, 0.0, 'top')
low = sheet(HINGE_Z, HEM_Z, 0.006, 'low')
hi = int(np.argmin(np.abs(zs - HINGE_Z)))
hinge_r = float(hang[hi, NA // 2] + 0.006)
json.dump({'axis': [AX.x, AX.y], 'top_z': TOP_Z, 'top_bottom': TOP_BOT, 'hinge_z': HINGE_Z, 'hem_z': HEM_Z, 'span': SPAN,
           'angles': angles.tolist(), 'zs': zs.tolist(), 'radius': (hang + flare).tolist(),
           'hinge': [AX.x, AX.y + hinge_r, HINGE_Z], 'extent_m': EXT},
          open(os.path.join(HERE, 'work', 'cape_frame.json'), 'w'), indent=1)
for o in list(bpy.data.objects):
    if o not in (top, low):
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'cape.blend'))
