"""Rider rig v1, stage 'rig' (one Blender run): the goblin rider gets its own humanoid skeleton inside MM9_Rig, posed
MPFB five-finger hands and skin weights. The wolf's bones, weights and actions are untouched.

1. Hands cut by geometry (the rider is untextured and has no bracers): piece-4 faces past a plane 2 cm beyond the
   wrist joint, within the arm radius, go; small leftover shards near the wrists too.
2. Skeleton (source-frame route, build_rig.py of mm7_m246): bone heads from work/rider_joints_v1.json (two estimates,
   symmetric, inside the limbs) and the grafted MPFB finger joints; every rest frame is the RPG humanoid set's frame
   (work/source_rest.json) times the smallest swing onto our segment, hands from the grafted knuckle line, fingers
   swung on top of the hand. Names are the set's (B_*, with the right thumb's B_R_Finger0.001/.002 quirk), so library
   clips retarget by world-rotation copy (scene['rig_offsets'] holds q and R_src per bone). Root B_Rider at the seat,
   parented to Bone35 (the saddle bone); B_Pelvis is its child. Socket Sword on B_R_Hand.
3. Weights, rider vertices only: bone heat (Blender's automatic weights) on the torso-arms-head piece with the trunk
   and arm bones and on the trousers-legs piece with the pelvis, B_Spine and leg bones (B_Spine then kept only on
   the waistband, ramped between the B_Spine and B_Spine1 joints; the rest to B_Pelvis), then the garment rules of
   weights_fix.py / garments.py: helmet, eyes and tusks rigid on B_Head; anklet rigid on its calf; pauldrons copy
   the skin with the arm share capped at 0.5 (excess to the clavicle); hair strips copy the skin without arm weight,
   smoothed 20 passes along their own edges; chest disc, beads and belt copy without arm weight (belt also without
   thigh weight); shoulders fade off medially toward the neck; four influences at most.
4. Hands: MPFB relaxed hands (work/mpfb_hands_v1.blend) placed by (finger direction, palm normal) frames, scaled to
   the mesh's hand length, decimated, the stub conformed into the forearm (graft_hands.py), weighted per finger
   (MPFB groups mapped to the B_* fingers) and blended into the kept arm weights over 3 cm.
5. Sword bone: head at the grip centre, +Y along the grip (index side of the fist), +X toward the knuckles (the
   cutting edge), placed so the gate's channel (knuckle centroid - 1.2 cm h + n (palm surface + R + 2 mm)) lies on
   the handle axis 7 cm toward the guard.
Writes work/rider_rig_stage1.blend and work/rider_rig_stage1.json. Args: none."""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rider_lib as RL  # noqa: E402
import wr_common as W  # noqa: E402

work = lambda *a: W.p('work', *a)  # noqa: E731
JS = json.load(open(work('rider_joints_v1.json')))
J = {k: np.array(v) for k, v in JS['joints'].items()}
SRC = json.load(open(work('source_rest.json')))
MPH = json.load(open(work('mpfb_hands_v1.json')))['sides']
PROF = json.load(open(work('scimitar_profile.json')))
SWORD_LEN = 2.75                 # Maestro: about 274 px at about 0.0101 model units per px (README, Rider rig v1)
CUT_ALONG = 0.02                 # cut plane past the wrist joint (model units)
ARM_R = 0.17
BLEND = 0.03
HAND_TRIS = 1100
Y_OFF = 0.07                     # the fist channel sits this far up the grip from its centre (toward the guard)
REP = {'notes': []}

bpy.ops.wm.open_mainfile(filepath=work('wolf_anim_v1.blend'))
sc = bpy.context.scene
rig = bpy.data.objects['MM9_Rig']
body = bpy.data.objects['Body']
if rig.animation_data:
    rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
assert np.allclose(np.array(rig.matrix_world), np.eye(4)) and np.allclose(np.array(body.matrix_world), np.eye(4))
me = body.data
D = np.load(work('rider_dump_v1.npz'))
CO = np.array([v.co[:] for v in me.vertices])
assert len(CO) == len(D['co']) and np.abs(CO - D['co']).max() < 1e-5, 'wolf_anim_v1 Body differs from the dump'


def iattr(name):
    a = np.zeros(len(me.vertices), int)
    me.attributes[name].data.foreach_get('value', a)
    return a


piece, group = iattr('piece'), iattr('group')
rider = group == 3
REP['rider_tris_before'] = int(sum(len(p.vertices) - 2 for p in me.polygons if rider[p.vertices[0]]))
x0 = JS['midline_x']

# ------------------------------------------------------------------ 1. hand frames and the cut
FC = np.array([CO[list(p.vertices)].mean(0) for p in me.polygons])
FP = np.array([piece[p.vertices[0]] if rider[p.vertices[0]] else -1 for p in me.polygons])
HINT_N = {'R': np.array([1.0, 0, 0]), 'L': np.array([0, 0.3, -1.0])}   # palm toward the thigh / down on the horn
OUR = {}
del_faces = set()
for s in ('R', 'L'):
    Wn = J[f'B_{s}_Hand']
    d = RL.unit(Wn - J[f'B_{s}_Forearm'])
    rel = FC - Wn
    al = rel @ d
    rad = np.linalg.norm(rel - np.outer(al, d), axis=1)
    sel = np.where((FP == 4) & (al > CUT_ALONG) & (rad < ARM_R + al * 0.6) & (np.linalg.norm(rel, axis=1) < 0.45))[0]
    del_faces.update(sel.tolist())
    hv = np.unique(np.concatenate([list(me.polygons[i].vertices) for i in sel]))
    P = CO[hv]
    # finger direction: wrist -> centroid of the palm half of the old hand, at most 25 degrees off the forearm (the
    # right mitten's fingers curl round the knee; a farthest-point axis bent the rest hand 46 degrees)
    L0 = float(((P - Wn) @ d).max())
    pal = P[((P - Wn) @ d > CUT_ALONG) & ((P - Wn) @ d < CUT_ALONG + 0.5 * L0)]
    h = RL.unit(pal.mean(0) - Wn)
    bend = math.degrees(math.acos(np.clip(h @ d, -1, 1)))
    if bend > 25:
        ax_ = RL.unit(np.cross(d, h))
        h = RL.rot(ax_, math.radians(25)) @ d
    REP.setdefault('rest_wrist_bend_deg', {})[s] = [round(bend, 1), round(min(bend, 25.0), 1)]
    n = HINT_N[s] - h * (HINT_N[s] @ h)
    n = RL.unit(n)
    L = float(((P - Wn) @ h).max())
    OUR[s] = dict(W=Wn, d=d, h=h, n=n, L=L, hv=hv)
    REP.setdefault('cut', {})[s] = {'faces': int(len(sel)), 'old_hand_verts': int(len(hv)), 'hand_len': round(L, 4),
                                    'h': np.round(h, 3).tolist(), 'n': np.round(n, 3).tolist()}
L_HAND = float(np.mean([OUR[s]['L'] for s in OUR]))
REP['hand_len_target'] = round(L_HAND, 4)
# surfaces for the stub conform: the original arm skin (before the cut) and the kept arm surface
for s, O in OUR.items():
    rel = FC - O['W']
    al = rel @ O['d']
    rad = np.linalg.norm(rel - np.outer(al, O['d']), axis=1)
    near = (FP == 4) & (rad < ARM_R) & (np.linalg.norm(rel, axis=1) < 0.5)
    for key, m in (('bvh', near & (al > CUT_ALONG - 0.06) & (al < 0.3)),
                   ('bvh_all', near & (al > CUT_ALONG - 0.15) & (al < 0.3))):
        ids = [i for i in np.where(m)[0] if key == 'bvh' or i not in del_faces]
        vidx = sorted(set(v for i in ids for v in me.polygons[i].vertices))
        remap = {v: k for k, v in enumerate(vidx)}
        O[key] = BVHTree.FromPolygons([Vector(CO[v].tolist()) for v in vidx],
                                      [[remap[v] for v in me.polygons[i].vertices] for i in ids])
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in sorted(del_faces)], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.verts.ensure_lookup_table()
seen, frag = set(), []
for v in bm.verts:
    if v.index in seen:
        continue
    st, part = [v], [v]
    seen.add(v.index)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen:
                seen.add(y.index)
                st.append(y)
                part.append(y)
    if len(part) < 40:
        pc = np.array([q.co[:] for q in part]).mean(0)
        if any(np.linalg.norm(pc - O['W']) < 0.45 for O in OUR.values()):
            frag += part
bmesh.ops.delete(bm, geom=frag, context='VERTS')
REP['fragments_removed_verts'] = len(frag)
bm.to_mesh(me)
bm.free()
CO = np.array([v.co[:] for v in me.vertices])
piece, group = iattr('piece'), iattr('group')
rider = group == 3

# ------------------------------------------------------------------ 2. MPFB placement and the skeleton


def frame(xa, ya):
    x = RL.unit(xa)
    y = RL.unit(ya - x * (ya @ x))
    return np.column_stack([x, y, np.cross(x, y)])


FJ = {}
for s, O in OUR.items():
    sfx = '.L' if (MPH['.L']['w'][0] > 0) == (O['W'][0] > 0) else '.R'
    F = MPH[sfx]
    S = L_HAND / F['L']
    Rm = frame(O['h'], O['n']) @ frame(np.array(F['h']), np.array(F['n'])).T
    T = np.eye(4)
    T[:3, :3] = Rm * S
    T[:3, 3] = O['W'] - Rm @ (np.array(F['w']) * S)
    O.update(sfx=sfx, S=S, T=T)
    tf = lambda p: T[:3, :3] @ np.array(p) + T[:3, 3]  # noqa: E731
    jj = F['joints']
    thumb = [f'B_{s}_Finger0', SRC[f'B_{s}_Finger0']['child']]
    thumb.append(SRC[thumb[1]]['child'])
    fj = {thumb[0]: tf(jj['finger1-1']), thumb[1]: tf(jj['finger1-2']), thumb[2]: tf(jj['finger1-3']),
          thumb[2] + '_tip': tf(jj['finger1-3_tail'])}
    for i in range(1, 5):
        b = f'B_{s}_Finger{i}'
        fj[b] = tf(jj[f'finger{i + 1}-1'])
        fj[b + '1'] = tf(jj[f'finger{i + 1}-2'])
        fj[b + '2'] = tf(jj[f'finger{i + 1}-3'])
        fj[b + '2_tip'] = tf(jj[f'finger{i + 1}-3_tail'])
    FJ[s] = fj
    th = fj[thumb[1]]
    REP['cut'][s].update(mpfb_side=sfx, scale=round(S, 4), palm_span=round(float(np.linalg.norm(
        fj[f'B_{s}_Finger1'] - fj[f'B_{s}_Finger4'])), 4))

order = []


def visit(n):
    order.append(n)
    for c in [k for k, v in SRC.items() if v['parent'] == n]:
        visit(c)


visit('B_Pelvis')
head, rot, swing = {}, {}, {}
Rsrc = {n: np.array(SRC[n]['rot']) for n in order}
for n in order:
    if n in J:
        head[n] = J[n].copy()
for n in order:
    if 'Finger' in n:
        continue
    c = SRC[n]['child']
    if c and c in head:
        q = RL.swing(np.array(SRC[n]['seg']), head[c] - head[n])
    elif SRC[n]['parent'] in swing:
        q = swing[SRC[n]['parent']]
    else:
        q = np.eye(3)
    swing[n] = q
for s in ('L', 'R'):
    hn = f'B_{s}_Hand'
    fj = FJ[s]
    f_our = fj[f'B_{s}_Finger2'] - head[hn]
    t_our = fj[f'B_{s}_Finger1'] - fj[f'B_{s}_Finger4']
    h0 = np.array(SRC[hn]['head'])
    f_src = np.array(SRC[f'B_{s}_Finger2']['head']) - h0
    t_src = np.array(SRC[f'B_{s}_Finger1']['head']) - np.array(SRC[f'B_{s}_Finger4']['head'])
    swing[hn] = RL.basis(f_our, t_our) @ RL.basis(f_src, t_src).T
    REP.setdefault('hand_swing_vs_forearm_deg', {})[s] = round(RL.angle_deg(swing[hn] @ swing[f'B_{s}_Forearm'].T), 1)
for n in order:
    if 'Finger' not in n:
        continue
    s = 'L' if '_L_' in n else 'R'
    head[n] = FJ[s][n]
    c = SRC[n]['child']
    tgt = FJ[s][c] if c else FJ[s][n + '_tip']
    sseg = np.array(SRC[n]['seg']) if c else (np.array(SRC[n]['head']) - np.array(SRC[SRC[n]['parent']]['head']))
    qh = swing[f'B_{s}_Hand']
    swing[n] = RL.swing(qh @ sseg, tgt - head[n]) @ qh
for n in order:
    rot[n] = swing[n] @ Rsrc[n]


def tail_len(n):
    c = SRC[n]['child']
    s = 'L' if '_L_' in n else 'R'
    if c and c in head:
        return float(np.linalg.norm(head[c] - head[n]))
    if 'Finger' in n:
        return float(np.linalg.norm(FJ[s][n + '_tip'] - head[n]))
    if 'Toe0' in n:
        return float(np.linalg.norm(head[n] - head[SRC[n]['parent']])) * 0.45
    if n == 'B_Head':
        return 0.3
    return 0.1


bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
for n in order:
    b = eb.new(n)
    R = rot[n]
    b.head = Vector(head[n].tolist())
    b.tail = Vector((head[n] + R[:, 1] * max(tail_len(n), 0.02)).tolist())
    b.align_roll(Vector(R[:, 2].tolist()))
    b.use_deform = True
br = eb.new('B_Rider')
br.head = Vector(J['B_Rider'].tolist())
br.tail = Vector(J['B_Pelvis'].tolist())
br.align_roll(Vector((0, -1, 0)))
br.parent = eb['Bone35']
br.use_deform = False
for n in order:
    p = SRC[n]['parent']
    eb[n].parent = eb[p] if p in SRC else br
    eb[n].use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
ferr = max(RL.angle_deg(np.array(rig.data.bones[n].matrix_local.to_3x3()) @ rot[n].T) for n in order)
REP['bones_added'] = len(order) + 1
REP['frame_error_deg'] = round(ferr, 4)
sc['rig_offsets'] = json.dumps({n: {'q': np.round(swing[n], 6).tolist(), 'R_src': SRC[n]['rot']} for n in order})
RIDER_BONES = ['B_Rider'] + order

# ------------------------------------------------------------------ 3. weights (rider vertices only)
BONES4 = ['B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head'] + \
    [f'B_{s}_{b}' for s in 'LR' for b in ('Clavicle', 'UpperArm', 'Forearm')]
BONES0 = ['B_Pelvis', 'B_Spine'] + [f'B_{s}_{b}' for s in 'LR' for b in ('Thigh', 'Calf', 'Foot', 'Toe0')]
deform0 = {b.name: b.use_deform for b in rig.data.bones}


def heat(pc, bones):
    """Bone heat weights for one rider piece on a temporary object; returns {vertex index: {bone: w}}."""
    vids = np.where(rider & (piece == pc))[0]
    vset = set(vids.tolist())
    remap = {v: k for k, v in enumerate(vids)}
    faces = [[remap[v] for v in p.vertices] for p in me.polygons if all(v in vset for v in p.vertices)]
    tm = bpy.data.meshes.new(f'heat{pc}')
    tm.from_pydata([tuple(CO[v]) for v in vids], [], faces)
    to = bpy.data.objects.new(f'heat{pc}', tm)
    sc.collection.objects.link(to)
    for b in rig.data.bones:
        b.use_deform = b.name in bones
    for o in bpy.data.objects:
        o.select_set(o in (to, rig))
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    gi = {g.index: g.name for g in to.vertex_groups}
    out = {}
    for v in tm.vertices:
        out[int(vids[v.index])] = {gi[g.group]: g.weight for g in v.groups if g.weight > 1e-4 and gi[g.group] in bones}
    bpy.data.objects.remove(to, do_unlink=True)
    bpy.data.meshes.remove(tm)
    return out


WT = {}
WT.update(heat(4, BONES4))
WT.update(heat(0, BONES0))
for b in rig.data.bones:
    b.use_deform = deform0.get(b.name, b.name in order)
skin = np.array(sorted(WT))
empty = [v for v in skin if not WT[v]]
kd = KDTree(len(skin))
for k, v in enumerate(skin):
    kd.insert(CO[v], k)
kd.balance()
full = [v for v in skin if WT[v]]
kdf = KDTree(len(full))
for k, v in enumerate(full):
    kdf.insert(CO[v], k)
kdf.balance()
for v in empty:
    same = [full[i] for _, i, _ in kdf.find_n(CO[v], 8) if piece[full[i]] == piece[v]]
    WT[v] = dict(WT[same[0]] if same else WT[full[kdf.find(CO[v])[1]]])
REP['heat'] = {'skin_verts': int(len(skin)), 'empty_filled': len(empty)}
# trousers on pelvis and legs: bone heat also gave B_Spine to the seat (up to 0.73 below the pelvis joint). B_Spine
# keeps a share only on the waistband, ramping from 0 at the B_Spine joint to full at B_Spine1 (under the belt, so the
# band stays closed against the torso); the rest goes to B_Pelvis.
zS, zS1 = J['B_Spine'][2], J['B_Spine1'][2]
moved_n = 0
for v in np.where(rider & (piece == 0))[0]:
    w = WT[int(v)]
    if 'B_Spine' in w:
        f = min(1.0, max(0.0, (CO[v][2] - zS) / (zS1 - zS)))
        mv = w['B_Spine'] * (1 - f)
        if mv > 0:
            w['B_Spine'] -= mv
            w['B_Pelvis'] = w.get('B_Pelvis', 0) + mv
            if w['B_Spine'] < 1e-4:
                del w['B_Spine']
            moved_n += 1
REP['trousers_spine_to_pelvis'] = {'verts': moved_n, 'ramp_z': [round(float(zS), 3), round(float(zS1), 3)]}
ARM = {s: [f'B_{s}_UpperArm', f'B_{s}_Forearm', f'B_{s}_Hand'] for s in 'LR'}
ALL_ARM = ARM['L'] + ARM['R'] + ['B_L_Clavicle', 'B_R_Clavicle']
THIGH = ['B_L_Thigh', 'B_R_Thigh', 'B_L_Calf', 'B_R_Calf']


def norm(w):
    t = sum(w.values())
    return {k: x / t for k, x in w.items() if x > 0} if t > 0 else w


# shoulders fade off medially (7 cm in human scale = 0.15 here) and the neck/jaw carries no shoulder weight
for v in skin:
    if piece[v] != 4:
        continue
    w = WT[v]
    for s in 'LR':
        sh = J[f'B_{s}_UpperArm']
        ua = f'B_{s}_UpperArm'
        if w.get(ua, 0) > 0:
            m = np.clip((abs(CO[v][0] - x0) - (abs(sh[0] - x0) - 0.2)) / 0.15, 0, 1)
            if m < 1:
                moved = w[ua] * (1 - m)
                w[ua] -= moved
                w[f'B_{s}_Clavicle'] = w.get(f'B_{s}_Clavicle', 0) + moved
    if CO[v][2] > J['B_Neck'][2] - 0.03 and abs(CO[v][0] - x0) < 0.3:
        moved = sum(w.pop(b, 0) for b in ALL_ARM)
        if moved:
            tgt = 'B_Head' if CO[v][2] > J['B_Head'][2] else 'B_Neck'
            w[tgt] = w.get(tgt, 0) + moved
    WT[v] = norm(w)
HAIR = [7, 13, 20, 23, 26, 32, 34, 36, 39, 49, 53, 54]
RIGID = {15: 'B_Head', 33: 'B_Head', 8: 'B_Head', 12: 'B_Head', 6: 'B_Head', 18: 'B_Head', 38: 'B_Head',
         51: 'B_Head'}
COPY_NOARM = {21: [], 10: [], 16: [], 45: [], 47: [], 50: [], 37: THIGH}
PAULDRON = [3, 11]
ANKLET = [31]
skin4 = skin[piece[skin] == 4]
skinall = skin
trees = {}


def tree(ids):
    key = id(ids)
    if key not in trees:
        t = KDTree(len(ids))
        for k, v in enumerate(ids):
            t.insert(CO[v], k)
        t.balance()
        trees[key] = t
    return trees[key]


def copy_w(v, ids, drop=()):
    acc = {}
    for co_, k, dist in tree(ids).find_n(CO[v], 4):
        wgt = 1.0 / max(dist, 1e-4)
        for b, x in WT[int(ids[k])].items():
            if b not in drop:
                acc[b] = acc.get(b, 0) + x * wgt
    return norm(acc) if acc else {'B_Spine2': 1.0}


garment_stats = {}
others = np.where(rider & ~np.isin(piece, [0, 4]))[0]
for v in others:
    pc = int(piece[v])
    if pc in RIGID:
        WT[v] = {RIGID[pc]: 1.0}
    elif pc in ANKLET:
        side = 'R' if CO[v][0] < x0 else 'L'
        WT[v] = {f'B_{side}_Calf': 1.0}
    elif pc in HAIR:
        WT[v] = copy_w(v, skin4, ALL_ARM)
    elif pc in COPY_NOARM:
        WT[v] = copy_w(v, skinall, ALL_ARM + COPY_NOARM[pc])
    elif pc in PAULDRON:
        w = copy_w(v, skin4)
        side = 'R' if CO[v][0] < x0 else 'L'
        arm = sum(w.get(b, 0) for b in ARM[side])
        if arm > 0.5:
            k = 0.5 / arm
            for b in ARM[side]:
                if b in w:
                    w[b] *= k
            w[f'B_{side}_Clavicle'] = w.get(f'B_{side}_Clavicle', 0) + arm - 0.5
        WT[v] = norm(w)
    else:
        WT[v] = copy_w(v, skinall, ALL_ARM)
        REP['notes'].append(f'piece {pc}: no rule, copied the skin without arm weight')
    garment_stats[pc] = garment_stats.get(pc, 0) + 1
# hair strips: 20 smoothing passes along their own edges
nb = {}
for e in me.edges:
    a, b = e.vertices
    if piece[a] == piece[b] and piece[a] in HAIR and rider[a]:
        nb.setdefault(a, []).append(b)
        nb.setdefault(b, []).append(a)
for _ in range(20):
    new = {}
    for v, ns in nb.items():
        acc = {k: 0.5 * x for k, x in WT[v].items()}
        for u in ns:
            for k, x in WT[u].items():
                acc[k] = acc.get(k, 0) + 0.5 * x / len(ns)
        new[v] = norm(acc)
    WT.update(new)
REP['garments'] = {str(k): v for k, v in sorted(garment_stats.items())}


def limit4(w):
    top = sorted(w.items(), key=lambda kv: -kv[1])[:4]
    return norm(dict(top))


# write: rider vertices leave every wolf group (Bone35), keep RIDER
gname = {g.index: g.name for g in body.vertex_groups}
for v in np.where(rider)[0]:
    for g in list(me.vertices[int(v)].groups):
        nm = gname[g.group]
        if nm != 'RIDER':
            body.vertex_groups[nm].remove([int(v)])
for v in np.where(rider)[0]:
    for b, x in limit4(WT[int(v)]).items():
        (body.vertex_groups.get(b) or body.vertex_groups.new(name=b)).add([int(v)], float(x), 'REPLACE')

# ------------------------------------------------------------------ 4. MPFB hands: place, decimate, conform, weigh, join
with bpy.data.libraries.load(work('mpfb_hands_v1.blend')) as (src, dst):
    dst.objects = ['Hand.L', 'Hand.R']
HANDS = {}
for o in dst.objects:
    sc.collection.objects.link(o)
    HANDS[o.name[-2:]] = o
WKEPT = {int(v): limit4(WT[int(v)]) for v in skin4}
kv = np.array(sorted(WKEPT))
kdk = KDTree(len(kv))
for k, v in enumerate(kv):
    kdk.insert(CO[v], k)
kdk.balance()
for s, O in OUR.items():
    o = HANDS[O['sfx']]
    o.data.transform(Matrix(O['T'].tolist()))
    o.matrix_world = Matrix.Identity(4)
    for x in bpy.data.objects:
        x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    dm = o.modifiers.new('Dec', 'DECIMATE')
    dm.ratio = min(1.0, HAND_TRIS / tris)
    dm.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=dm.name)
    Wn, dn = O['W'], O['d']
    edge = CUT_ALONG
    sv = np.zeros(len(o.data.vertices))
    pulled = 0
    for v in o.data.vertices:
        p = np.array(v.co[:])
        a = (p - Wn) @ dn
        ax = Wn + a * dn
        qr = p - ax
        r = np.linalg.norm(qr)
        t = 0.0 if a < edge else (1.0 if a >= edge + BLEND else (a - edge) / BLEND)
        sv[v.index] = t * t * (3 - 2 * t)
        if r < 1e-6:
            continue
        if a < edge + BLEND:
            hit = O['bvh_all'].ray_cast(Vector(ax.tolist()), Vector((qr / r).tolist()), 0.4)
            if hit[0] is not None:
                r_in = (np.array(hit[0][:]) - ax) @ (qr / r)
                if 0 < r_in and r > 0.95 * r_in:
                    r = 0.95 * r_in
                    p = ax + qr / np.linalg.norm(qr) * r
                    qr = p - ax
                    pulled += 1
                    v.co = Vector(p.tolist())
        if sv[v.index] >= 1.0:
            continue
        hit = O['bvh'].ray_cast(Vector(ax.tolist()), Vector((qr / r).tolist()), 0.4)
        if hit[0] is None:
            continue
        r_old = min((np.array(hit[0][:]) - ax) @ (qr / r), 1.35 * r)
        r_new = min(r, 0.95 * r_old) if a < edge else r_old * (1 - sv[v.index]) + r * sv[v.index]
        v.co = Vector((ax + qr / r * r_new).tolist())
        pulled += 1
    mpw = {}
    gi = {g.index: g.name for g in o.vertex_groups}
    for v in o.data.vertices:
        for g in v.groups:
            mpw.setdefault(gi[g.group], np.zeros(len(o.data.vertices)))[v.index] = g.weight
    o.vertex_groups.clear()
    thumb = [f'B_{s}_Finger0', SRC[f'B_{s}_Finger0']['child']]
    thumb.append(SRC[thumb[1]]['child'])

    def target(mp):
        base = mp[:-2]
        if base.startswith('finger1-'):
            return thumb[int(base[-1]) - 1]
        if base.startswith('finger'):
            f, j = int(base[6]), int(base[-1])
            return f'B_{s}_Finger{f - 1}' + ('' if j == 1 else str(j - 1))
        if base.startswith('lowerarm'):
            return f'B_{s}_Forearm'
        return f'B_{s}_Hand'

    outw = [dict() for _ in o.data.vertices]
    for mp, arr in mpw.items():
        tb = target(mp)
        for i in np.where(arr > 1e-4)[0]:
            outw[i][tb] = outw[i].get(tb, 0) + arr[i]
    for v in o.data.vertices:
        t = sv[v.index]
        wv = {k: x * t for k, x in norm(outw[v.index]).items()} if outw[v.index] else {}
        if t < 1.0:
            _, k, _ = kdk.find(v.co)
            for b, x in WKEPT[int(kv[k])].items():
                wv[b] = wv.get(b, 0) + x * (1 - t)
        for b, x in limit4(wv).items():
            (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([v.index], float(x), 'REPLACE')
        o.vertex_groups.get('RIDER') or o.vertex_groups.new(name='RIDER')
        o.vertex_groups['RIDER'].add([v.index], 1.0, 'REPLACE')
    nv = len(o.data.vertices)
    for nm, val in (('piece', 4), ('group', 3), ('graft_hand', 1 if s == 'R' else 2)):
        a = o.data.attributes.get(nm) or o.data.attributes.new(nm, 'INT', 'POINT')
        a.data.foreach_set('value', [val] * nv)
    while o.data.uv_layers:
        o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.materials.clear()
    for p in o.data.polygons:
        p.use_smooth = True
    REP['cut'][s].update(conformed=pulled, stub_verts=int((sv < 1).sum()),
                         new_tris=sum(len(p.vertices) - 2 for p in o.data.polygons))
if 'graft_hand' not in me.attributes:
    me.attributes.new('graft_hand', 'INT', 'POINT')
for nm in [a.name for a in me.attributes if a.domain == 'POINT' and a.data_type == 'INT' and
           a.name not in ('piece', 'group', 'graft_hand') and not a.name.startswith('.')]:
    for o in HANDS.values():
        if nm not in o.data.attributes:
            o.data.attributes.new(nm, 'INT', 'POINT')
for o in bpy.data.objects:
    o.select_set(o in list(HANDS.values()) + [body])
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
me = body.data
CO = np.array([v.co[:] for v in me.vertices])
piece, group = iattr('piece'), iattr('group')
rider = group == 3
gh = iattr('graft_hand')
REP['rider_tris_after'] = int(sum(len(p.vertices) - 2 for p in me.polygons if rider[p.vertices[0]]))
REP['body_tris_after'] = int(sum(len(p.vertices) - 2 for p in me.polygons))
for p in me.polygons:
    p.material_index = 0

# ------------------------------------------------------------------ 5. Sword socket from the gate's fist channel
bones = rig.data.bones
BH = lambda n: np.array(bones[n].head_local[:])  # noqa: E731
wr = BH('B_R_Hand')
kn = np.mean([BH(f'B_R_Finger{i}') for i in range(1, 5)], 0)
h = RL.unit(kn - wr)
a = BH('B_R_Finger1') - BH('B_R_Finger4')
span = float(np.linalg.norm(a))
a = RL.unit(a - h * (a @ h))
n = RL.unit(np.cross(a, h))                    # palmar for a right hand (the gate's handedness rule, n_sign +1)
gi = {g.index: g.name for g in body.vertex_groups}
w_hand = np.zeros(len(me.vertices))
for v in me.vertices:
    for g in v.groups:
        if gi[g.group] == 'B_R_Hand':
            w_hand[v.index] = g.weight
rel = CO - kn
plen = float(np.linalg.norm(kn - wr))
box = (w_hand >= 0.6) & (np.abs(rel @ a) < span / 2 + 0.005) & (rel @ h > -0.3 * plen) & (rel @ h < -0.005)
palm_surf = float(np.percentile(rel[box] @ n, 90))
R_grip = PROF['grip_radius_median'] * SWORD_LEN
C = kn - h * 0.012 + n * (palm_surf + R_grip + 0.002)
edge = RL.unit(h - a * (h @ a))
sw_head = C - a * Y_OFF
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
b = eb.new('Sword')
b.head = Vector(sw_head.tolist())
b.tail = Vector((sw_head + a * 0.3).tolist())
b.align_roll(Vector(np.cross(edge, a).tolist()))
b.parent = eb['B_R_Hand']
b.use_deform = False
bpy.ops.object.mode_set(mode='OBJECT')
Msw = np.array(rig.data.bones['Sword'].matrix_local)
REP['sword_socket'] = {'palm_surface': round(palm_surf, 4), 'palm_len': round(plen, 4), 'palm_span': round(span, 4),
                       'grip_radius': round(R_grip, 4), 'channel': np.round(C, 4).tolist(),
                       'x_vs_edge_deg': round(math.degrees(math.acos(min(1, Msw[:3, 0] @ edge))), 3),
                       'y_vs_a_deg': round(math.degrees(math.acos(min(1, Msw[:3, 1] @ a))), 3),
                       'matrix_rest': np.round(Msw, 5).tolist(), 'y_off': Y_OFF, 'sword_len': SWORD_LEN}
REP['bones_total'] = len(rig.data.bones)
REP['rider_bones'] = len([b for b in rig.data.bones if b.name.startswith('B_') or b.name == 'Sword'])
REP['joints_used'] = {n: np.round(head[n], 4).tolist() for n in order}
REP['frames'] = {s: {k: (np.round(v, 4).tolist() if isinstance(v, np.ndarray) and v.ndim == 1 else
                         (np.round(v, 5).tolist() if isinstance(v, np.ndarray) else v))
                     for k, v in O.items() if k in ('W', 'd', 'h', 'n', 'L', 'S', 'T', 'sfx')} for s, O in OUR.items()}
bpy.ops.wm.save_as_mainfile(filepath=work('rider_rig_stage1.blend'))
json.dump(REP, open(work('rider_rig_stage1.json'), 'w'), indent=1)
print('RIG', json.dumps({k: REP[k] for k in ('bones_added', 'bones_total', 'rider_bones', 'frame_error_deg',
                                             'rider_tris_before', 'rider_tris_after', 'hand_len_target', 'heat',
                                             'hand_swing_vs_forearm_deg', 'fragments_removed_verts', 'notes')}))
print('CUT', json.dumps(REP['cut']))
print('SOCKET', json.dumps({k: v for k, v in REP['sword_socket'].items() if k != 'matrix_rest'}))
