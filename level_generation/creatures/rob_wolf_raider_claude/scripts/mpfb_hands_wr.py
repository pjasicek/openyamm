"""Posed MPFB (MakeHuman, CC0) hands in a relaxed rest curl, for the rider's hand graft (graft_hands.py's first half,
rob_horned_demon_claude). MPFB is loaded by mpfb_load.py after a factory reset (Blender 5.3 needs the 5.2 extension path).
Writes work/mpfb_hands_v1.blend (objects Hand.L, Hand.R with MPFB's hand groups, in MPFB world space, metres) and
work/mpfb_hands_v1.json (per side: wrist, finger direction, thumb side, palm normal, hand length, knuckle span, joint
heads and tails). Args: none."""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector


HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mpfb_load  # noqa: E402
work = lambda *a: os.path.join(os.path.dirname(HERE), 'work', *a)  # noqa: E731
CURL = [14, 18, 22, 26]          # relaxed rest: index, middle, ring, little MCP degrees (PIP x1.1, DIP x0.8)
SPREAD = [5, 1, -3, -7]          # fingers drawn together (local Z degrees)
THUMB = [6, 10, 12]              # thumb: CMC (searched), MCP, IP flex
THUMB_LIFT = 0.02                # thumb tip target above the middle finger's last joint (palm side), MPFB metres
FING = {f: [f'finger{f}-{j}' for j in (1, 2, 3)] for f in range(1, 6)}
HANDB = ['wrist'] + [f'metacarpal{i}' for i in range(1, 5)]
bpy.ops.wm.read_factory_settings(use_empty=True)
HumanService = mpfb_load.load()
macro = {"gender": 1.0, "age": 0.5, "muscle": 0.8, "weight": 0.6, "proportions": 0.5, "height": 0.5, "cupsize": 0.5,
         "firmness": 0.5, "race": {"asian": 0.33, "caucasian": 0.34, "african": 0.33}}
h = HumanService.create_human(macro_detail_dict=macro)
mrig = HumanService.add_builtin_rig(h, "default")
mask = next(m for m in h.modifiers if m.type == 'MASK')
MASK_GROUP, MASK_INV = mask.vertex_group, mask.invert_vertex_group
mask.show_viewport = False
mask.show_render = False
dg = lambda: bpy.context.evaluated_depsgraph_get()  # noqa: E731
nvm = len(h.data.vertices)
names = {g.index: g.name for g in h.vertex_groups}
WM = {}
for v in h.data.vertices:
    for g in v.groups:
        WM.setdefault(names[g.group], np.zeros(nvm))[v.index] = g.weight
bodymask = WM.get(MASK_GROUP, np.zeros(nvm)) > .5
if MASK_INV:
    bodymask = ~bodymask


def MJ(name, tail=False):
    pb = mrig.pose.bones[name]
    return mrig.matrix_world @ (pb.tail if tail else pb.head)


def flex_sign(bone, nn):
    pb = mrig.pose.bones[bone]
    pb.rotation_mode = 'XYZ'
    t0 = MJ(bone, True)
    pb.rotation_euler = (0.3, 0, 0)
    bpy.context.view_layer.update()
    t1 = MJ(bone, True)
    pb.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    return 1.0 if (t1 - t0).dot(nn) > 0 else -1.0


def mframe(sfx):
    w = MJ('wrist' + sfx)
    m3 = MJ('finger3-1' + sfx)
    i2 = MJ('finger2-1' + sfx)
    p5 = MJ('finger5-1' + sfx)
    hd = (m3 - w).normalized()
    t = (i2 - p5)
    t = (t - hd * t.dot(hd)).normalized()
    nn = t.cross(hd) if sfx == '.R' else hd.cross(t)
    return w, hd, t, nn.normalized()


for sfx in ('.L', '.R'):
    w, hd, t, nn = mframe(sfx)
    for f, deg, sp in zip((2, 3, 4, 5), CURL, SPREAD):
        for b, k in zip(FING[f], (1.0, 1.1, 0.8)):
            s = flex_sign(b + sfx, nn)
            pb = mrig.pose.bones[b + sfx]
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = (s * math.radians(deg * k), 0, math.radians(sp) if b.endswith('-1') else 0)
    bpy.context.view_layer.update()
    Tg = MJ('finger3-3' + sfx) + nn * THUMB_LIFT
    for b, a in list(zip(FING[1], THUMB))[1:]:
        s = flex_sign(b + sfx, nn)
        pb = mrig.pose.bones[b + sfx]
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (s * math.radians(a), 0, 0)
    pb = mrig.pose.bones['finger1-1' + sfx]
    pb.rotation_mode = 'XYZ'
    best = (1e9, 0, 0, 0)
    # relaxed: the thumb only partly across (target halfway between its rest tip and the middle finger, so it stays
    # off the index: a thumb touching the index reads as a ring, mm6_cle)
    pb.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    Tg = MJ('finger1-3' + sfx, True) * 0.55 + Tg * 0.45
    for ax in range(-60, 61, 10):
        for az in range(-60, 61, 10):
            for ay in (-30, -15, 0, 15, 30):
                pb.rotation_euler = (math.radians(ax), math.radians(ay), math.radians(az))
                bpy.context.view_layer.update()
                d_ = (MJ('finger1-3' + sfx, True) - Tg).length
                if d_ < best[0]:
                    best = (d_, ax, ay, az)
    pb.rotation_euler = tuple(math.radians(x) for x in best[1:])
    bpy.context.view_layer.update()
    print('THUMB', sfx, 'miss', round(best[0], 4), best[1:])
bpy.context.view_layer.update()
ev = h.evaluated_get(dg())
me_ev = ev.to_mesh()
PM = np.array([(h.matrix_world @ v.co)[:] for v in me_ev.vertices])
ev.to_mesh_clear()
MP = {}
for sfx in ('.L', '.R'):
    w, hd, t, nn = mframe(sfx)
    hw = sum(WM.get(b + sfx, 0) for b in HANDB + sum(FING.values(), []))
    hv = np.where((hw > 0.5) & bodymask)[0]
    rel = PM[hv] - np.array(w[:])
    L = float((rel @ np.array(hd[:])).max())
    c = PM[hv].mean(0)
    U = np.linalg.svd(PM[hv] - c)[2]
    n2 = Vector(U[2].tolist())
    n2 = (n2 - hd * n2.dot(hd)).normalized()
    if n2.dot(nn) < 0:
        n2 = -n2
    tt = n2.cross(hd).normalized()
    if tt.dot(t) < 0:
        tt = -tt
    joints = {b: list(MJ(b + sfx)) for b in HANDB + sum(FING.values(), [])}
    for f in range(1, 6):
        for j in (1, 2, 3):
            joints[f'finger{f}-{j}_tail'] = list(MJ(f'finger{f}-{j}' + sfx, True))
    # palm width: index knuckle to little knuckle
    span = float((MJ('finger2-1' + sfx) - MJ('finger5-1' + sfx)).length)
    MP[sfx] = dict(w=list(w), h=list(hd), t=list(tt), n=list(n2), L=L, span=span, joints=joints, hw=hw)
STUB_F = 0.6
cut = {}
for sfx in ('.L', '.R'):
    F = MP[sfx]
    mm = bpy.data.meshes.new_from_object(h.evaluated_get(dg()), preserve_all_data_layers=True, depsgraph=dg())
    bm = bmesh.new()
    bm.from_mesh(mm)
    bm.verts.ensure_lookup_table()
    keepv = set()
    for v in bm.verts:
        if v.index >= nvm or not bodymask[v.index]:
            continue
        p = h.matrix_world @ v.co
        armw = F['hw'][v.index] + WM.get('lowerarm02' + sfx, np.zeros(nvm))[v.index] + \
            WM.get('lowerarm01' + sfx, np.zeros(nvm))[v.index]
        if F['hw'][v.index] > 0.5 or ((p - Vector(F['w'])).dot(Vector(F['h'])) > -STUB_F * F['L'] and armw > 0.3):
            keepv.add(v.index)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in keepv for v in f.verts)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.faces.ensure_lookup_table()
    comp = {}
    cid = 0
    for f in bm.faces:
        if f.index in comp:
            continue
        st = [f]
        comp[f.index] = cid
        while st:
            x = st.pop()
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in comp:
                        comp[y.index] = cid
                        st.append(y)
        cid += 1
    big = max(range(cid), key=lambda c: sum(1 for v in comp.values() if v == c))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if comp[f.index] != big], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.transform(h.matrix_world)
    bm.to_mesh(mm)
    bm.free()
    o = bpy.data.objects.new('Hand' + sfx, mm)
    bpy.context.scene.collection.objects.link(o)
    cut[sfx] = o
for sfx, o in cut.items():
    keepg = [b + sfx for b in HANDB + sum(FING.values(), [])] + ['lowerarm02' + sfx, 'lowerarm01' + sfx]
    for g in list(o.vertex_groups):
        if g.name not in keepg:
            o.vertex_groups.remove(g)
    MP[sfx]['tris'] = sum(len(p.vertices) - 2 for p in o.data.polygons)
    MP[sfx]['verts'] = len(o.data.vertices)
for o in list(bpy.data.objects):
    if o not in cut.values():
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=work('mpfb_hands_v1.blend'))
json.dump({'config': {'macro': macro, 'curl': CURL, 'spread': SPREAD, 'thumb': THUMB, 'thumb_lift': THUMB_LIFT,
                      'stub_frac': STUB_F},
           'sides': {sfx: {k: v for k, v in F.items() if k != 'hw'} for sfx, F in MP.items()}},
          open(work('mpfb_hands_v1.json'), 'w'), indent=1)
print('MPFB', json.dumps({sfx: {'L': round(F['L'], 4), 'span': round(F['span'], 4), 'tris': F['tris'],
                                'verts': F['verts']} for sfx, F in MP.items()}))

print('MPFBDONE')
