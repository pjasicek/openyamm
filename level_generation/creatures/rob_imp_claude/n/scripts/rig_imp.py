"""Imp step 3: armature `Rig` from the fit (bones at the fitted joints, tails at the aimed children / leaf targets),
plus our own tail chain Tail1..TailN under Bip01 Pelvis along the measured tail centreline (LoMM's gargoyle has no
tail). Bone heat on the Body for the deforming bones (body, arms, legs, the wing bones), then rules:
- tail: vertices within RT of the tail polyline below the root take the tail chain (projection, linear blend between
  neighbouring bones), with a blend into the pelvis over the first segment;
- hands rigid on Bip01 <S> Hand past the wrist, feet rigid on Bip01 <S> Foot below the ankle (claws keep their shape;
  the fingers and toes of the donor stay unused);
- the head: pieces (part 5 teeth, 6 horn and frill bits) and every vertex whose heat is mostly Head or a ponytail go
  rigid on Bip01 Head; a ramp over the neck;
- at most four influences, normalised. Heat fails on thin membranes: if any vertex stays unweighted the heat is solved
  on a voxel remesh (VOXEL m) and copied back (nearest face, interpolated).
Args: <clean blend> <fit json> <tail json> <out blend> <report json> [spine core half-width m]"""
import bpy, bmesh, sys, json
import numpy as np
from mathutils import Vector
_a = sys.argv[sys.argv.index("--") + 1:]
IN, FIT, TAIL, OUT, REP = _a[:5]
SPINE_CORE = float(_a[5]) if len(_a) > 5 else 0.0     # half-width (m) of the torso core on the spine chain; 0 = off
TORSO_SMOOTH = int(_a[6]) if len(_a) > 6 else 0       # Laplacian iterations on the torso's spine/clavicle/thigh split
fit = json.load(open(FIT)); J = fit['joints']; order = fit['order']
tail = json.load(open(TAIL))
rep = {}
bpy.ops.wm.open_mainfile(filepath=IN)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name != 'Body': bpy.data.objects.remove(o, do_unlink=True)
body = bpy.data.objects['Body']
for md in list(body.modifiers):     # a re-rig of a rigged (UV'd) blend: the old armature is gone
    if md.type == 'ARMATURE': body.modifiers.remove(md)
mw = body.matrix_world.copy(); body.parent = None; body.matrix_world = mw
for g in list(body.vertex_groups): body.vertex_groups.remove(g)
NODEFORM = ('Scene Root', 'Finger', 'Toe', 'Hand1', 'Ponytail', 'Xwc')
ad = bpy.data.armatures.new('Rig'); rig = bpy.data.objects.new('Rig', ad); sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects: o.select_set(o is rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = {}
for n in order:
    if n not in J: continue
    b = ad.edit_bones.new(n)
    b.head = Vector(J[n]['world_blender']); b.tail = Vector(J[n]['tail_blender'])
    if (b.tail - b.head).length < 1e-3: b.tail = b.head + Vector((0, 0, 0.02))
    eb[n] = b
for n in order:
    if n in eb and J[n]['parent'] in eb:
        eb[n].parent = eb[J[n]['parent']]
pts = [Vector(p) for p in tail['points']]
prev = eb['Bip01 Pelvis']
tail_names = []
for k in range(len(pts) - 1):
    b = ad.edit_bones.new('Tail%d' % (k + 1)); b.head = pts[k]; b.tail = pts[k + 1]; b.parent = prev
    b.use_connect = k > 0; prev = b; tail_names.append(b.name)
bpy.ops.object.mode_set(mode='OBJECT')
for b in ad.bones:
    b.use_deform = not any(k in b.name for k in NODEFORM) and not b.name.startswith('Tail')
# heat
for o in bpy.data.objects: o.select_set(o in (body, rig))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
me = body.data
nv = len(me.vertices)


def weights_of(obj):
    names = [g.name for g in obj.vertex_groups]
    Wm = np.zeros((len(obj.data.vertices), len(names)))
    for v in obj.data.vertices:
        for g in v.groups:
            Wm[v.index, g.group] = g.weight
    return names, Wm


names, Wm = weights_of(body)
unw = int((Wm.sum(1) < 1e-6).sum())
rep['heat_unweighted'] = unw
if unw > 0:
    VOX = 0.006
    proxy = body.copy(); proxy.data = body.data.copy(); sc.collection.objects.link(proxy)
    for g in list(proxy.vertex_groups): proxy.vertex_groups.remove(g)
    for mdf in list(proxy.modifiers): proxy.modifiers.remove(mdf)
    proxy.parent = None
    proxy.data.remesh_voxel_size = VOX
    bpy.context.view_layer.objects.active = proxy
    for o in bpy.data.objects: o.select_set(o is proxy)
    bpy.ops.object.voxel_remesh()
    for o in bpy.data.objects: o.select_set(o in (proxy, rig))
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    pn, pW = weights_of(proxy)
    rep['proxy_unweighted'] = int((pW.sum(1) < 1e-6).sum()); rep['proxy_verts'] = len(proxy.data.vertices)
    for g in list(body.vertex_groups): body.vertex_groups.remove(g)
    for n in pn: body.vertex_groups.new(name=n)
    dt = body.modifiers.new('dt', 'DATA_TRANSFER'); dt.object = proxy
    dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}
    dt.vert_mapping = 'POLYINTERP_NEAREST'; dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
    bpy.context.view_layer.objects.active = body
    for o in bpy.data.objects: o.select_set(o is body)
    bpy.ops.object.modifier_move_to_index(modifier='dt', index=0)
    bpy.ops.object.modifier_apply(modifier='dt')
    bpy.data.objects.remove(proxy, do_unlink=True)
    names, Wm = weights_of(body)
    rep['after_transfer_unweighted'] = int((Wm.sum(1) < 1e-6).sum())
P = np.array([v.co[:] for v in me.vertices])
fp = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', fp)
vpart = np.ones(nv, int)
for p in me.polygons:
    for v in p.vertices: vpart[v] = fp[p.index]
# ensure groups for every deforming bone and the tail bones
for n in [b.name for b in ad.bones if b.use_deform] + tail_names:
    if n not in names:
        body.vertex_groups.new(name=n); names.append(n)
        Wm = np.concatenate([Wm, np.zeros((nv, 1))], 1)
col = {n: i for i, n in enumerate(names)}
heat0 = Wm.copy()


def setrigid(mask, bone, blend=None):
    """mask vertices -> bone weight 1 (blend: per-vertex factor 0..1 mixing with the existing weights)."""
    f = np.ones(mask.sum()) if blend is None else blend
    Wm[mask] *= (1 - f)[:, None]
    Wm[mask, col[bone]] += f


bw = lambda n: np.array(J[n]['world_blender'])
# head: pieces + heat-dominated head
hc = [col[n] for n in names if n in ('Bip01 Head',)]
head_dom = Wm[:, col['Bip01 Head']] > 0.5 * Wm.sum(1).clip(1e-9)
nk, hd = bw('Bip01 Neck'), bw('Bip01 Head')
far_head = np.linalg.norm(P - hd, axis=1) > 0.5          # heat leaks the head onto the wing claws
Wm[far_head, col['Bip01 Head']] = 0
rep['head_far_cleared'] = int(far_head.sum())
ax = (hd - nk) / np.linalg.norm(hd - nk)
s = (P - nk) @ ax / np.linalg.norm(hd - nk)
near_head = np.linalg.norm(P - hd, axis=1) < 0.35
m = near_head & (s > 0.9) & (vpart == 1)
setrigid(m, 'Bip01 Head')
m2 = near_head & (s > 0.3) & (s <= 0.9) & (vpart == 1)
setrigid(m2, 'Bip01 Head', blend=((s[m2] - 0.3) / 0.6) * 0.8)
# loose pieces (teeth, eyes, crest spikes; parts other than the body): each piece rigid with the mean weights of the
# body vertices nearest to its own vertices (crest spikes on the neck follow the neck, teeth and eyes the head)
from mathutils.kdtree import KDTree
bodyv = np.where(vpart == 1)[0]
kd = KDTree(len(bodyv))
for k, i in enumerate(bodyv): kd.insert(P[i], k)
kd.balance()
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen = np.zeros(nv, bool); npieces = 0
for v0 in range(nv):
    if seen[v0] or vpart[v0] == 1: continue
    comp = [v0]; seen[v0] = True; q = [v0]
    while q:
        x = q.pop()
        for e in bm.verts[x].link_edges:
            y = e.other_vert(bm.verts[x]).index
            if not seen[y]: seen[y] = True; comp.append(y); q.append(y)
    near = [bodyv[kd.find(P[i])[1]] for i in comp]
    w = Wm[near].mean(0)
    Wm[comp] = w[None]
    npieces += 1
bm.free()
rep['pieces_bound_to_skin'] = npieces
# hands past the wrist, feet below the ankle
def share(keys):
    """per vertex: the heat weight (before the rules) on groups whose names contain one of keys"""
    cs = [col[n] for n in names if any(k in n for k in keys)]
    return heat0[:, cs].sum(1) / np.maximum(heat0.sum(1), 1e-9)


SPINE = ['Bip01 Pelvis', 'Bip01 Spine', 'Bip01 Spine1', 'Bip01 Spine2', 'Bip01 Neck', 'Bip01 Head']
if SPINE_CORE:
    # heat gives the chest and belly to the long clavicles and the thighs (the LoMM spine has three short bones), so
    # the torso folds where an arm or a wing moves: the torso core takes the spine chain by height (tent weights
    # around each bone's middle), fading into the heat weights toward the shoulders and hips
    J_ = np.array([bw(n) for n in SPINE])
    seg = J_[1:] - J_[:-1]
    best = np.full(nv, 9.0); s_ = np.zeros(nv)
    for k in range(len(seg)):
        u = np.clip(((P - J_[k]) @ seg[k]) / (seg[k] @ seg[k]), 0, 1)
        d = np.linalg.norm(P - (J_[k] + u[:, None] * seg[k]), axis=1)
        b = d < best; best[b] = d[b]; s_[b] = k + u[b]
    tent = np.stack([np.maximum(0, 1 - np.abs(s_ - (k + 0.5))) for k in range(len(seg))], 1)
    tent[s_ < 0.5, 0] = 1; tent[s_ > len(seg) - 0.5, -1] = 1
    tent /= tent.sum(1, keepdims=True)
    limb = share(['UpperArm', 'Forearm', 'Hand', 'Finger', 'Calf', 'Foot', 'Toe', 'Xw', 'Xp', 'Xa', 'Head'])
    zc = P[:, 2]
    f = np.clip((SPINE_CORE - np.abs(P[:, 0])) / 0.12, 0, 1) * np.clip(1 - limb * 2, 0, 1) * \
        (zc > J_[0][2] - 0.02) * (zc < J_[4][2] + 0.02) * (vpart == 1)
    m = f > 0
    core = np.zeros((int(m.sum()), Wm.shape[1]))
    for k in range(len(seg)):
        core[:, col[SPINE[k]]] = tent[m, k]
    Wm[m] = Wm[m] * (1 - f[m, None]) + core * f[m, None]
    rep['spine_core_verts'] = int(m.sum())
for S in ('L', 'R'):
    fa, wr = bw('Bip01 %s Forearm' % S), bw('Bip01 %s Hand' % S)
    ax = (wr - fa) / np.linalg.norm(wr - fa)
    t = (P - wr) @ ax
    close = (np.linalg.norm(P - wr, axis=1) < 0.30) & \
        (share(['%s Forearm' % S, '%s Hand' % S, '%s Finger' % S]) > 0.5)
    m = close & (t > 0.02); setrigid(m, 'Bip01 %s Hand' % S)
    m = close & (t > -0.05) & (t <= 0.02); setrigid(m, 'Bip01 %s Hand' % S, blend=(t[m] + 0.05) / 0.07)
    an = bw('Bip01 %s Foot' % S)
    close = (np.abs(P[:, 0] - an[0]) < 0.25) & (np.linalg.norm(P[:, :2] - an[:2], axis=1) < 0.45) & \
        (share(['%s Calf' % S, '%s Foot' % S, '%s Toe' % S]) > 0.5)
    m = close & (P[:, 2] < an[2] - 0.04); setrigid(m, 'Bip01 %s Foot' % S)
    m = close & (P[:, 2] >= an[2] - 0.04) & (P[:, 2] < an[2] + 0.03)
    setrigid(m, 'Bip01 %s Foot' % S, blend=(an[2] + 0.03 - P[m, 2]) / 0.07)
if TORSO_SMOOTH:
    # the torso's split between the spine chain, clavicles and thighs smoothed over the surface (Laplacian, half
    # step per iteration); each vertex keeps its total on these bones, so arm, wing, head and tail weights stay
    TG = [col[n] for n in SPINE[:-1] + ['Bip01 L Clavicle', 'Bip01 R Clavicle', 'Bip01 L Thigh', 'Bip01 R Thigh']]
    tot = Wm[:, TG].sum(1); allw = Wm.sum(1).clip(1e-9)
    sel = (vpart == 1) & (tot / allw > 0.5)
    ev = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get('vertices', ev); ev = ev.reshape(-1, 2)
    src = np.r_[ev[:, 0], ev[:, 1]]; dst = np.r_[ev[:, 1], ev[:, 0]]
    deg = np.bincount(src, minlength=nv).clip(1).astype(float)
    for _ in range(TORSO_SMOOTH):
        G = Wm[:, TG]
        Gn = G / G.sum(1, keepdims=True).clip(1e-9)
        avg = np.zeros_like(Gn); np.add.at(avg, src, Gn[dst]); avg /= deg[:, None]
        new = 0.5 * Gn + 0.5 * avg
        new = new / new.sum(1, keepdims=True).clip(1e-9) * tot[:, None]
        Wm[np.ix_(sel, TG)] = new[sel]
    rep['torso_smooth_verts'] = int(sel.sum())
# tail by projection onto the polyline
T = np.array(tail['points'])
segs = len(T) - 1
best_d = np.full(nv, 9.0); best_k = np.zeros(nv, int); best_u = np.zeros(nv)
for k in range(segs):
    a, b = T[k], T[k + 1]; d = b - a; L2 = float(d @ d)
    u = np.clip((P - a) @ d / L2, 0, 1)
    q = a + u[:, None] * d
    dd = np.linalg.norm(P - q, axis=1)
    better = dd < best_d
    best_d[better] = dd[better]; best_k[better] = k; best_u[better] = u[better]
RT = float(tail.get('radius', 0.06))
tm = (best_d < RT) & (vpart == 1) & (P[:, 2] < T[0][2] + 0.01) & (np.abs(P[:, 0] - T[:, 0].mean()) < RT + 0.01)
idx = np.where(tm)[0]
for i in idx:
    k, u = best_k[i], best_u[i]
    Wm[i] = 0
    # bone k spans T[k]..T[k+1]; blend toward the next bone in its second half
    if k == 0 and u < 0.5:
        f = u / 0.5
        Wm[i, col['Bip01 Pelvis']] = 1 - f; Wm[i, col[tail_names[0]]] = f
    elif u > 0.5 and k + 1 < segs:
        f = (u - 0.5)
        Wm[i, col[tail_names[k]]] = 1 - f; Wm[i, col[tail_names[k + 1]]] = f
    else:
        Wm[i, col[tail_names[k]]] = 1
rep['tail_verts'] = int(len(idx))
# no tail weight outside the tail
for n in tail_names:
    Wm[~tm, col[n]] = 0
# limit 4, normalise
for i in range(nv):
    r = Wm[i]
    if (r > 0).sum() > 4:
        keep = np.argsort(r)[-4:]; z = np.zeros_like(r); z[keep] = r[keep]; Wm[i] = z
s = Wm.sum(1, keepdims=True)
empty = np.where(s[:, 0] < 1e-6)[0]
full = np.where(s[:, 0] >= 1e-6)[0]
for i in empty:     # the nearest weighted vertex's weights
    j = full[np.argmin(np.linalg.norm(P[full] - P[i], axis=1))]
    Wm[i] = Wm[j]
rep['filled_unweighted'] = int(len(empty))
s = Wm.sum(1, keepdims=True)
rep['final_unweighted'] = int((s[:, 0] < 1e-6).sum())
Wm = np.where(s > 1e-9, Wm / np.maximum(s, 1e-9), 0)
for g in list(body.vertex_groups): body.vertex_groups.remove(g)
for n in names:
    g = body.vertex_groups.new(name=n)
    nz = np.where(Wm[:, col[n]] > 1e-4)[0]
    for i in nz: g.add([int(i)], float(Wm[i, col[n]]), 'REPLACE')
dom = np.array(names)[Wm.argmax(1)]
u, c = np.unique(dom, return_counts=True)
rep['dominant'] = {str(a): int(b) for a, b in zip(u, c)}
body.parent = rig
mod = next((x for x in body.modifiers if x.type == 'ARMATURE'), None)
if mod is None:
    mod = body.modifiers.new('Armature', 'ARMATURE')
mod.object = rig
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('RIG', {k: v for k, v in rep.items() if k != 'dominant'})
print('DOMINANT', rep['dominant'])
