"""Head-only Meshy face onto our head, same mesh (coordinator 2026-12-11; playbook "Problem heads: project and bake").

Our face skin keeps its vertices, faces, UV layers and weights; only positions change, so the neck ring, the body and
the skinning are untouched. Steps (rest pose, world space):
1. The dense head-only model (ap_head_multiview_v1, pre-remeshed) placed by work/meshy_head_fit.json.
2. Movable: vertices of the skin faces (part 1) flagged `head`. Fixed (weight 0): the ring where the head faces meet
   the rest of the skin, and skin the hair hood covers (a ray along the outward normal meets the hair part within 3 cm).
   The weight rises over FEATHER metres of edge-path distance from the fixed set (smoothstep).
3. Landmark field: a Gaussian displacement moves the old eye centres to Meshy's (the masters' eye spacing) and the
   midline landmarks (nose tip, mouth line, jaw) to their new heights, zero on the fixed set.
4. Each movable vertex goes to the Meshy surface (ray along its normal, both ways, else the nearest point), blended by
   its weight; then RELAX rounds of tangential smoothing, each re-projected onto the surface.
5. The eye shells (part 3) lie on the skin (it runs on under them): each moves by the field at its centre, and each
   shell vertex keeps PROTRUDE times its old height over the skin along the view axis (conforms to the new lids).
Args: <in blend> <out blend> <fit json> <report json> [FEATHER=0.012] [RELAX=3]"""
import bpy, sys, json, heapq
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:]
IN, OUT, FIT, REPORT = argv[:4]
opt = dict(a.split('=', 1) for a in argv[4:])
FEATHER = float(opt.get('FEATHER', 0.012))
RELAX = int(opt.get('RELAX', 3))
PROTRUDE = float(opt.get('PROTRUDE', 1.0))
XS = float(opt.get('XS', 1.0))   # narrows the Meshy face across to fit our hair hood's face opening
fit = json.load(open(FIT))

bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = body.parent
if rig and rig.animation_data: rig.animation_data.action = None
if rig:
    for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
M = np.array(body.matrix_world); Mi = np.linalg.inv(M)
nv, nf = len(me.vertices), len(me.polygons)
co = np.array([tuple(v.co) for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]
part = np.zeros(nf, np.int32); me.attributes['part'].data.foreach_get('value', part)
head = np.zeros(nf, np.int32); me.attributes['head'].data.foreach_get('value', head)
hand = np.zeros(nf, np.int32)
if 'hand' in me.attributes: me.attributes['hand'].data.foreach_get('value', hand)
polys = [list(p.vertices) for p in me.polygons]

# --- Meshy head in our space
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=fit['meshy_glb'])
imported = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
mv, mp = [], []
for o in imported:
    W = np.array(o.matrix_world)
    vv = np.array([tuple(v.co) for v in o.data.vertices]) @ W[:3, :3].T + W[:3, 3]
    base = len(mv)
    mv.extend(vv.tolist()); mp.extend([[base + i for i in p.vertices] for p in o.data.polygons])
mv = np.array(mv)
s = fit['scale']
mv = np.stack([(mv[:, 0] - fit['xc']) * s * XS, (mv[:, 1] - fit['tip_y']) * s + fit['y0'], mv[:, 2] * s + fit['z_offset']], 1)
for o in imported: bpy.data.objects.remove(o)
target = BVHTree.FromPolygons([Vector(p) for p in mv], mp)
print('MESHYHEAD', len(mv), 'verts', len(mp), 'faces', 'bbox', mv.min(0).round(3).tolist(), mv.max(0).round(3).tolist())

# --- vertex sets
vskin_head = np.zeros(nv, bool); vother = np.zeros(nv, bool); vhair = np.zeros(nv, bool)
for f, p in enumerate(polys):
    if part[f] == 1 and head[f] and not hand[f]:
        vskin_head[p] = True
    else:
        vother[p] = True
ring = vskin_head & vother
movable = vskin_head & ~vother
# vertex normals (area weighted) and adjacency
vn = np.zeros((nv, 3))
for f, p in enumerate(polys):
    pn = np.array(me.polygons[f].normal) @ M[:3, :3].T
    vn[p] += pn * me.polygons[f].area
vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
adj = [set() for _ in range(nv)]
for p in polys:
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        adj[a].add(b); adj[b].add(a)
edge_faces = {}
for p in polys:
    for i in range(len(p)):
        e = tuple(sorted((p[i], p[(i + 1) % len(p)])))
        edge_faces[e] = edge_faces.get(e, 0) + 1
rim = np.zeros(nv, bool)
for e, c in edge_faces.items():
    if c == 1: rim[list(e)] = True
rim &= movable
hair_polys = [p for f, p in enumerate(polys) if part[f] == 2]
hair_bvh = BVHTree.FromPolygons([Vector(c) for c in co], hair_polys)
covered = np.zeros(nv, bool)
for i in np.nonzero(movable)[0]:
    hit = hair_bvh.ray_cast(Vector(co[i]), Vector(vn[i]), 0.03)
    if hit[0] is not None:
        covered[i] = True
BACK_Y = float(opt.get('BACK_Y', 0.075))
behind = movable & (co[:, 1] > BACK_Y)   # the skull's sides and back, under the hair hood
fixed = ring | covered | behind
# edge-path distance from the fixed set, over the movable skin
dist = np.full(nv, np.inf); heap = []
for i in np.nonzero(fixed)[0]:
    dist[i] = 0.0; heap.append((0.0, int(i)))
heapq.heapify(heap)
while heap:
    d, i = heapq.heappop(heap)
    if d > dist[i]: continue
    for j in adj[i]:
        if not movable[j] and not fixed[j]: continue
        nd = d + float(np.linalg.norm(co[i] - co[j]))
        if nd < dist[j]:
            dist[j] = nd; heapq.heappush(heap, (nd, j))
t = np.clip(dist / FEATHER, 0, 1); w = t * t * (3 - 2 * t); w[~movable] = 0; w[fixed] = 0
print('SETS behind', int(behind.sum()), 'rim', int(rim.sum()), 'movable', int(movable.sum()), 'ring', int(ring.sum()), 'covered', int(covered.sum()), 'full weight', int((w > 0.99).sum()))

# --- landmark field (x and z only): old -> new
eye_old = fit['eye_old']; eye_new = fit['eye_new']
src, dst = [], []
for sx in (-1, 1):
    src.append([sx * eye_old[0], eye_old[1], eye_old[2]]); dst.append([sx * eye_new[0] * XS, eye_old[1], eye_new[2]])
for k in ('nose', 'mouth', 'jaw'):
    src.append([0.0, fit['mid_old_y'][k], fit['model_z_old'][k]]); dst.append([0.0, fit['mid_old_y'][k], fit['model_z_new'][k]])
src, dst = np.array(src), np.array(dst)
SIG = float(opt.get('SIGMA', 0.02))
K = np.exp(-np.sum((src[:, None] - src[None]) ** 2, 2) / (2 * SIG * SIG))
coef = np.linalg.solve(K + 1e-9 * np.eye(len(src)), dst - src)


def field(p):
    k = np.exp(-np.sum((p[:, None] - src[None]) ** 2, 2) / (2 * SIG * SIG))
    d = k @ coef
    d[:, 1] = 0.0
    return d


new = co.copy()
idx = np.nonzero(w > 0)[0]
pw = co[idx] + field(co[idx]) * w[idx, None]


def project(p, n):
    best = None
    for sgn in (1, -1):
        hit = target.ray_cast(Vector(p - sgn * n * 0.02), Vector(sgn * n), 0.04)
        if hit[0] is not None:
            q = np.array(hit[0])
            if best is None or np.linalg.norm(q - p) < np.linalg.norm(best - p): best = q
    if best is None or np.linalg.norm(best - p) > 0.02:
        q = target.find_nearest(Vector(p))[0]
        best = np.array(q)
    return best


for k, i in enumerate(idx):
    if rim[i]:
        hit = target.ray_cast(Vector(pw[k] - vn[i] * 0.01), Vector(vn[i]), 0.02)
        q = np.array(hit[0]) if hit[0] is not None else pw[k]
    else:
        q = project(pw[k], vn[i])
    new[i] = co[i] + w[i] * (q - co[i])
# tangential relaxation, re-projected
for _ in range(RELAX):
    nn = new.copy()
    for i in idx:
        if w[i] < 0.5 or rim[i]: continue
        nb = np.array([new[j] for j in adj[i]])
        lap = nb.mean(0) - new[i]
        lap -= np.dot(lap, vn[i]) * vn[i]
        p = new[i] + 0.5 * w[i] * lap
        q = np.array(target.find_nearest(Vector(p))[0])
        nn[i] = p + w[i] * (q - p)
    new = nn
disp = np.linalg.norm(new - co, axis=1)
top = np.argsort(-disp)[:6]
print('TOPMOVES', [(int(i), round(float(disp[i]) * 1000, 1), co[i].round(3).tolist(), bool(rim[i]), round(float(w[i]), 2)) for i in top])
print('MOVED', len(idx), 'max mm %.1f' % (disp.max() * 1000), 'median mm %.1f' % (np.median(disp[idx]) * 1000))

# --- eye shells: components of part 3
vpart3 = np.zeros(nv, bool)
for f, p in enumerate(polys):
    if part[f] == 3: vpart3[p] = True
comp = np.full(nv, -1); c_id = 0
for i in np.nonzero(vpart3)[0]:
    if comp[i] >= 0: continue
    stack = [i]; comp[i] = c_id
    while stack:
        a = stack.pop()
        for b in adj[a]:
            if vpart3[b] and comp[b] < 0:
                comp[b] = c_id; stack.append(b)
    c_id += 1
skin_polys = [p for f, p in enumerate(polys) if part[f] == 1]
old_skin = BVHTree.FromPolygons([Vector(c) for c in co], skin_polys)
new_skin = BVHTree.FromPolygons([Vector(c) for c in new], skin_polys)
eyes = []
for c in range(c_id):
    m = comp == c
    cen = co[m].mean(0)
    d = field(cen[None])[0]
    d[1] = 0.0
    moved = co[m] + d
    cx, cz = moved[:, 0].mean(), moved[:, 2].mean()
    ox, oz = co[m][:, 0].mean(), co[m][:, 2].mean()
    h_old = old_skin.ray_cast(Vector((ox, -0.5, oz)), Vector((0, 1, 0)), 1.0)
    h_new = new_skin.ray_cast(Vector((cx, -0.5, cz)), Vector((0, 1, 0)), 1.0)
    prot = h_old[0].y - co[m][:, 1].min()
    # per vertex: keep PROTRUDE times its old height over the skin along the view axis, so the rim stays tucked in
    vi = np.nonzero(m)[0]
    for k, i in enumerate(vi):
        ho = old_skin.ray_cast(Vector((co[i, 0], -0.5, co[i, 2])), Vector((0, 1, 0)), 1.0)
        hn = new_skin.ray_cast(Vector((moved[k, 0], -0.5, moved[k, 2])), Vector((0, 1, 0)), 1.0)
        if ho[0] is None or hn[0] is None:
            continue
        moved[k, 1] = hn[0].y - PROTRUDE * (ho[0].y - co[i, 1])
    dy = float(np.mean(moved[:, 1] - (co[m][:, 1])))
    new[m] = moved
    eyes.append({'verts': int(m.sum()), 'centre_old': cen.round(4).tolist(), 'shift_mm': (np.array([d[0], dy, d[2]]) * 1000).round(1).tolist(),
                 'protrusion_old_mm': round(float(prot) * 1000, 1)})
print('EYES', json.dumps(eyes))

loc = new @ np.linalg.inv(M[:3, :3]).T - (Mi[:3, 3] if False else 0)
loc = (np.c_[new, np.ones(nv)] @ Mi.T)[:, :3]
for i, v in enumerate(me.vertices):
    v.co = Vector(loc[i])
me.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump({'movable': int(movable.sum()), 'ring': int(ring.sum()), 'covered': int(covered.sum()), 'moved': len(idx),
           'max_mm': float(disp.max() * 1000), 'eyes': eyes, 'feather': FEATHER, 'relax': RELAX},
          open(REPORT, 'w'), indent=1)
print('GRAFT', OUT)
