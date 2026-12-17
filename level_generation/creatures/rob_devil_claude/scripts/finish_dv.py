"""Baa devil step 5 (copy of rob_horned_demon_claude finish_hd.py, STAGE1DEMON names; the neck chain's first and last
links get helpers) (after the hand graft): MPFB groups dropped, wrist ramp relaxed (the graft stub's weight step),
half-rotation helper bones (mm9_gezzampt_claude/scripts/helpers_gezz.py rules), then the triangle budget by region
after weighting (head and hands protected, then reduced on their own budget). Skin = every face but the pauldron
plates (fpart 8). Args: <hands blend> <out blend> <report json> <body tris> <head tris> <hand tris>"""
import bpy, bmesh, sys, json
import numpy as np
IN, OUT, REP, TB, TH, THA = sys.argv[sys.argv.index('--') + 1:]
TB, TH, THA = int(TB), int(TH), int(THA)
rep = {}
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = bpy.data.objects['MM9_Rig']; me = body.data
B = 'Bip01 '
for g in list(body.vertex_groups):
    if g.name.startswith('MP_') or g.name not in rig.data.bones: body.vertex_groups.remove(g)


def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


rep['tris_before'] = tris(body)
# ---- reduction first (weights ride along through decimation), protected regions by vertex group
C = np.array([0.0, -0.015, 0.565]); N = np.array([0.0, -0.316, 0.949]); N /= np.linalg.norm(N)
names = {g.index: g.name for g in body.vertex_groups}


def protect(fn):
    g = body.vertex_groups.new(name='protect')
    for v in me.vertices:
        hand = sum(q.weight for q in v.groups if names.get(q.group, '').endswith('Hand'))
        head = (np.array(v.co[:]) - C) @ N > -0.02 and v.co.z > 0.45
        g.add([v.index], 1.0 if fn(head, hand > 0.5) else 0.0, 'REPLACE')
    pv = set(v.index for v in me.vertices if any(q.group == g.index and q.weight > 0.5 for q in v.groups))
    return g, sum(len(p.vertices) - 2 for p in me.polygons if all(x in pv for x in p.vertices))


def decimate(target, g):
    bpy.context.view_layer.objects.active = body
    for x in bpy.data.objects: x.select_set(x is body)
    r0 = tris(body)
    m = body.modifiers.new('d', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.ratio = min(1.0, target / r0)
    m.use_collapse_triangulate = True; m.vertex_group = g.name; m.invert_vertex_group = True; m.vertex_group_factor = 1.0
    bpy.ops.object.modifier_move_to_index(modifier='d', index=0)
    bpy.ops.object.modifier_apply(modifier='d')
    return r0, tris(body)


for nm, fn, tgt in (('body', lambda h, a: h or a, TB), ('head', lambda h, a: not h, TH), ('hands', lambda h, a: not a, THA)):
    g, keep = protect(fn)
    rep[f'dec_{nm}'] = decimate(keep + tgt, g)
    body.vertex_groups.remove(body.vertex_groups['protect'])
    names = {g_.index: g_.name for g_ in body.vertex_groups}
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
rep['tris_after'] = tris(body)
# ---- weights
n = len(me.vertices); P = np.array([v.co[:] for v in me.vertices])
fpart = np.zeros(len(me.polygons), int); me.attributes['fpart'].data.foreach_get('value', fpart)
plate = np.zeros(n, bool)
for p in me.polygons:
    if fpart[p.index] == 8:
        for v in p.vertices: plate[v] = True
skin = ~plate
HELP = (('Bip01 L Thigh', ('Bip01 Spine', 'Bip01 Pelvis')), ('Bip01 R Thigh', ('Bip01 Spine', 'Bip01 Pelvis')),
        ('Bip01 L Calf', ('Bip01 L Thigh',)), ('Bip01 R Calf', ('Bip01 R Thigh',)),
        ('Bip01 L Foot', ('Bip01 L Calf',)), ('Bip01 R Foot', ('Bip01 R Calf',)),
        ('Bip01 L Forearm', ('Bip01 L UpperArm',)), ('Bip01 R Forearm', ('Bip01 R UpperArm',)),
        ('Bip01 L Hand', ('Bip01 L Forearm',)), ('Bip01 R Hand', ('Bip01 R Forearm',)),
        ('Bip01 L UpperArm', ('Bip01 L Clavicle', 'Bip01 Spine2')), ('Bip01 R UpperArm', ('Bip01 R Clavicle', 'Bip01 Spine2')),
        ('Xhead', ('Xheadpiv',)), ('Bip01 Neck', ('Bip01 Spine2',)))
parents = {b.name: (b.parent.name if b.parent else None) for b in rig.data.bones}
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects: o.select_set(o is rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
for c, ps in HELP:
    h = eb.new(c + '_h'); t = eb[c]
    h.head = t.head; h.tail = t.tail; h.roll = t.roll; h.parent = eb[parents[c]]; h.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
have = [g.name for g in body.vertex_groups]
for b in rig.data.bones:
    if b.name not in have and b.use_deform: body.vertex_groups.new(name=b.name)
gn = [g.name for g in body.vertex_groups]; idx = {k: i for i, k in enumerate(gn)}
W = np.zeros((n, len(gn)))
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
nbr = [[] for _ in range(n)]
for e in me.edges:
    a, b = e.vertices; nbr[a].append(b); nbr[b].append(a)
J = {b.name: np.array(rig.matrix_world @ b.head_local) for b in rig.data.bones}


def relax(mask, its, k=0.5):
    ids = np.nonzero(mask & skin)[0]
    for _ in range(its):
        W[ids] = (1 - k) * W[ids] + k * np.array([W[nbr[i]].mean(0) if nbr[i] else W[i] for i in ids])


# wrist: relax 6 cm either side of the hand joint
for s in 'LR':
    h = J[B + f'{s} Hand']
    relax(np.linalg.norm(P - h, axis=1) < 0.07, 6)
for c, ps in HELP:
    ci = idx[c]; pi = [idx[p] for p in ps if p in idx]; hi = idx[c + '_h']
    wc = W[:, ci]; wp = W[:, pi].sum(1); tot = wc + wp
    m = (wc > 1e-3) & (wp > 1e-3) & skin
    t = wc[m] / tot[m]
    scale = np.maximum(1 - 2 * t, 0)
    for p in pi: W[m, p] = W[m, p] * scale
    W[m, ci] = tot[m] * np.maximum(2 * t - 1, 0)
    W[m, hi] = tot[m] * (1 - np.abs(2 * t - 1))
order = np.argsort(-W, axis=1)
for i in range(n):
    keep = order[i, :4]; row = np.zeros(len(gn)); row[keep] = W[i, keep]; row[row < 0.015] = 0
    W[i] = row / max(row.sum(), 1e-9)
rep['zero_weight'] = int((W.sum(1) < 0.5).sum())
for g in body.vertex_groups:
    j = idx[g.name]
    g.remove(list(range(n)))
    ids = np.nonzero(W[:, j])[0]
    for i in ids: g.add([int(i)], float(W[i, j]), 'REPLACE')
for g in list(body.vertex_groups):
    if not np.any(W[:, idx[g.name]] > 0): body.vertex_groups.remove(g)
rep['bones'] = len(rig.data.bones)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(rep, open(REP, 'w'), indent=1)
print('FINISH ' + json.dumps(rep))
