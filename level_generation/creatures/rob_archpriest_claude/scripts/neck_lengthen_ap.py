"""Longer neck (2026-12-12; players: "the neck is far too short", the chin sat on the collarbones; the masters show a
long, slender neck). Rest pose, Blender world (z up, front -y). UV layers, the head set, face attributes and weights
are kept: new vertices take interpolated UVs and weights from the edges they split.

1. Sets on the skin (part 1, not the grafted hands): TOP = the head set (faces flagged `head`: the face, the
   under-chin, the scalp skin); BASE = skin below the neck's root (z < ZB + BSLOPE * max(y - YC, 0), the collarbones,
   trapezius and chest) or farther than RB from the neck axis (shoulders, arms); BAND = the rest (the neck's skin).
2. The band's long, steep edges (|dz| > SUBDZ) are cut CUTS times (bmesh subdivide, grid fill), so the stretched neck
   keeps about the mesh's own edge length instead of 3-4 times longer faces.
3. t on the band = d_base / (d_base + d_top), edge-graph distances over the skin from BASE and TOP: 0 at the root,
   1 at the head set, whatever the band's irregular outline (the throat runs up behind the chin, the sides meet the
   jaw higher than the front).
4. Lift: band + DZ * t; the head set, the eye shells (part 3) and the halo (part 4, rides on Bip01 Head) + DZ; the
   hair (part 2) + DZ times its Bip01 Head weight (the hood rises with the head, the long hair below the shoulders
   stays; the same split the skinning makes when the head moves).
5. Column: the old band was a cone from the trapezius to the jaw; lifted, it would stay a cone. Each band vertex's
   horizontal radius about the neck axis (x 0, y YC) is pulled toward the radius of its nearest head-set vertex:
   r = rT + (r - rT) * (1 - t)^K, so the neck rises as a column from a short flare at the root, as in the masters.
6. Bones: Bip01 Head (no children) moves up DZ in the bind, head and tail together: rest rotations stay the MM9 ones
   clips_mm9.py relies on; the Neck keeps its head and tail, so the Head's local translation grows and the clips,
   rebuilt from this rest, carry it (no snap back).
7. The hood's sides below the jaw (HN, HB > 0; hair with y < HYMAX, the long back hair stays): weight w rises
   (smoothstep) from 0 at the jaw (HZ1) to 1 at the hood's rim on the shoulders (HZ0) and fades out again over HFADE
   below it; the part farther than HXC from the midline narrows by HN * w and everything moves back by HB * w. The
   neck and the shoulder line show from the front and the hair falls behind the shoulders, as in the masters.
Args: <in blend> <out blend> <report json> [DZ=0.055] [ZB=0.805] [BSLOPE=0.5] [RB=0.11] [YC=auto] [CUTS=3]
      [SUBDZ=0.008] [K=1.0] [HN=0] [HB=0] [HXC=0.06] [HYMAX=0.26] [HZ0=0.80] [HZ1=0.844+DZ] [HFADE=0.06]"""
import bpy, bmesh, sys, json, heapq
import numpy as np
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, REPORT = argv[:3]
opt = {k: v for k, v in (a.split('=', 1) for a in argv[3:])}
fo = lambda k, d: float(opt.get(k, d))
DZ, ZB, BSLOPE, RB = fo('DZ', 0.055), fo('ZB', 0.805), fo('BSLOPE', 0.5), fo('RB', 0.11)
CUTS, SUBDZ, K = int(fo('CUTS', 3)), fo('SUBDZ', 0.008), fo('K', 1.0)
HN, HB, HXC, HYMAX = fo('HN', 0.0), fo('HB', 0.0), fo('HXC', 0.06), fo('HYMAX', 0.26)
HZ0, HZ1, HFADE = fo('HZ0', 0.80), fo('HZ1', 0.834 + DZ + 0.01), fo('HFADE', 0.06)

bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
M = np.array(body.matrix_world); Mi = np.linalg.inv(M)
bm = bmesh.new(); bm.from_mesh(me)
L_part = bm.faces.layers.int['part']; L_head = bm.faces.layers.int['head']
L_hand = bm.faces.layers.int.get('hand')
L_def = bm.verts.layers.deform.active
names = [g.name for g in body.vertex_groups]
HEADG = names.index('Bip01 Head')


def world(v):
    return M[:3, :3] @ np.array(v.co) + M[:3, 3]


def classify():
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    n = len(bm.verts)
    P = np.array([world(v) for v in bm.verts])
    vpart = np.zeros(n, np.int32); vhead = np.zeros(n, bool); vhand = np.zeros(n, bool); vskin = np.zeros(n, bool)
    for f in bm.faces:
        ids = [v.index for v in f.verts]
        p = f[L_part]
        vpart[ids] = np.where(vpart[ids] == 1, 1, p)
        if p == 1:
            if L_hand is not None and f[L_hand]: vhand[ids] = True
            else: vskin[ids] = True
            if f[L_head]: vhead[ids] = True
    return P, vpart, vhead, vhand, vskin


P, vpart, vhead, vhand, vskin = classify()
# neck axis: the head set's lower ring (head-set vertices with a non-head skin neighbour), its mean y
ring = [v.index for v in bm.verts if vhead[v.index] and any(vskin[e.other_vert(v).index] and not vhead[e.other_vert(v).index] for e in v.link_edges)]
YC = fo('YC', float(np.mean(P[ring, 1])))


def sets(P):
    top = vskin & vhead
    r = np.hypot(P[:, 0], P[:, 1] - YC)
    base = vskin & ~vhead & ((P[:, 2] < ZB + BSLOPE * np.clip(P[:, 1] - YC, 0, None)) | (r > RB))
    band = vskin & ~vhead & ~base
    return top, base, band


top, base, band = sets(P)
n_band0 = int(band.sum())
# 2. cut the band's long steep edges
cut = []
for e in bm.edges:
    a, b = e.verts[0].index, e.verts[1].index
    if not (vskin[a] and vskin[b]): continue
    if not (band[a] or band[b] or (top[a] and base[b]) or (top[b] and base[a])): continue
    if abs(P[a, 2] - P[b, 2]) > SUBDZ:
        cut.append(e)
if CUTS > 0 and cut:
    bmesh.ops.subdivide_edges(bm, edges=cut, cuts=CUTS, use_grid_fill=True, use_single_edge=False, use_only_quads=False,
                              smooth=0.0)
P, vpart, vhead, vhand, vskin = classify()
top, base, band = sets(P)


# 3. graph distances over the skin
def dijkstra(src):
    n = len(bm.verts); d = np.full(n, np.inf); s = np.full(n, -1)
    h = []
    for i in np.nonzero(src)[0]:
        d[i] = 0; s[i] = i; h.append((0.0, int(i)))
    heapq.heapify(h)
    while h:
        dd, i = heapq.heappop(h)
        if dd > d[i]: continue
        v = bm.verts[i]
        for e in v.link_edges:
            j = e.other_vert(v).index
            if not band[j]: continue
            nd = dd + float(np.linalg.norm(P[i] - P[j]))
            if nd < d[j]: d[j] = nd; s[j] = s[i]; heapq.heappush(h, (nd, j))
    return d, s


db, _ = dijkstra(base); dt, st = dijkstra(top)
t = np.zeros(len(P)); t[top] = 1.0
ok = band & np.isfinite(db) & np.isfinite(dt)
t[ok] = db[ok] / (db[ok] + dt[ok])
orphan = band & ~ok
t[orphan & np.isfinite(dt)] = 1.0   # band pieces cut off from the root ride with the head
# 4. lift
new = P.copy()
lift = np.zeros(len(P))
lift[band] = DZ * t[band]
lift[top] = DZ
lift[vpart == 3] = DZ; lift[vpart == 4] = DZ
hairv = (vpart == 2)
wh = np.zeros(len(P))
for v in bm.verts:
    if hairv[v.index]:
        dv = v[L_def]; tot = sum(dv.values()) or 1.0
        wh[v.index] = dv.get(HEADG, 0.0) / tot
lift[hairv] = DZ * wh[hairv]
new[:, 2] += lift
# 5. column
r = np.hypot(P[:, 0], P[:, 1] - YC); ang = np.arctan2(P[:, 1] - YC, P[:, 0])
bi = np.nonzero(ok)[0]
rT = r[st[bi]]
rn = rT + (r[bi] - rT) * (1 - t[bi]) ** K
new[bi, 0] = rn * np.cos(ang[bi]); new[bi, 1] = YC + rn * np.sin(ang[bi])
# 7. the hood's sides below the jaw: narrower and further back, so the neck and the shoulder line show from the front
hair_moved = 0
if HN > 0 or HB > 0:
    z = new[:, 2]
    t1 = np.clip((HZ1 - z) / max(HZ1 - HZ0, 1e-4), 0, 1)          # 0 at the jaw, 1 at the hood's rim
    t0 = np.clip((z - (HZ0 - HFADE)) / HFADE, 0, 1)                 # fades out below the rim (hair on the back)
    sm = lambda x: x * x * (3 - 2 * x)
    w = sm(t1) * sm(t0) * (hairv & (P[:, 1] < HYMAX))
    ax = np.abs(new[:, 0]); sx = np.sign(new[:, 0])
    outer = np.clip(ax - HXC, 0, None)
    new[:, 0] = sx * (np.minimum(ax, HXC) + outer * (1 - HN * w))
    new[:, 1] += HB * w
    hair_moved = int((w > 1e-3).sum())
loc = (new - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T
for v in bm.verts:
    v.co = Vector(loc[v.index])
# 8. triangle quality: the cuts leave n-gons with collinear corners where a cut edge borders an uncut face (fan
# triangulation then makes zero-angle slivers whose normals flip at the slightest motion). Triangulate them (beauty),
# then rotate edges toward better triangles on the final shape, only edges inside the skin's neck region whose two
# faces share part, head flag and every UV layer (no seam moves, no paint changes).
ngons = [f for f in bm.faces if len(f.verts) > 3]
bmesh.ops.triangulate(bm, faces=ngons, quad_method='BEAUTY', ngon_method='BEAUTY')
uvl = list(bm.loops.layers.uv.values())
zone = set()
bm.verts.ensure_lookup_table()
for v in bm.verts:
    i = v.index
    if i < len(P) and vskin[i] and (band[i] or top[i] or base[i]) and P[i, 2] > ZB - 0.05 and np.hypot(P[i, 0], P[i, 1] - YC) < RB + 0.04:
        zone.add(i)


def continuous(e):
    if len(e.link_faces) != 2: return False
    f1, f2 = e.link_faces
    if f1[L_part] != f2[L_part] or f1[L_head] != f2[L_head] or f1[L_part] != 1: return False
    if L_hand is not None and (f1[L_hand] or f2[L_hand]): return False
    for lay in uvl:
        for v in e.verts:
            u1 = next(l[lay].uv for l in v.link_loops if l.face is f1)
            u2 = next(l[lay].uv for l in v.link_loops if l.face is f2)
            if (u1 - u2).length > 1e-6: return False
    return True


bed = [e for e in bm.edges if all(v.index in zone for v in e.verts) and continuous(e)]
bfaces = list({f for e in bed for f in e.link_faces})
n_ng = len(ngons)
if bed:
    bmesh.ops.beautify_fill(bm, faces=bfaces, edges=bed, use_restrict_tag=False, method='ANGLE')
bm.to_mesh(me); bm.free(); me.update()
# 6. bind pose
RM = np.array(rig.matrix_world); d_arm = Vector(np.linalg.inv(RM[:3, :3]) @ np.array([0, 0, DZ]))
bpy.context.view_layer.objects.active = rig
for o in bpy.context.view_layer.objects: o.select_set(o is rig)
bpy.ops.object.mode_set(mode='EDIT')
hbone = rig.data.edit_bones['Bip01 Head']
was_connected = hbone.use_connect; hbone.use_connect = False
moved = [hbone] + list(hbone.children_recursive)
for b in moved:
    b.head += d_arm; b.tail += d_arm
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()
rep = {'args': opt, 'DZ': DZ, 'YC': round(YC, 4), 'band_vertices_before_cut': n_band0, 'edges_cut': len(cut),
       'vertices': len(me.vertices), 'faces': len(me.polygons), 'band_vertices': int(band.sum()),
       'ngons_triangulated': n_ng, 'edges_beautified_candidates': len(bed),
       'orphans': int(orphan.sum()), 'hair_lifted': int((lift[hairv] > 1e-5).sum()), 'hair_narrowed': hair_moved,
       'bones_moved': ['Bip01 Head'], 'head_was_connected': bool(was_connected)}
json.dump(rep, open(REPORT, 'w'), indent=1)
print('NECKLEN', json.dumps(rep))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
