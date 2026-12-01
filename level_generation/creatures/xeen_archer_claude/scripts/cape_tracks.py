"""Cape bones and tracks (make_cape.py's two rigid pieces; README "Cape"):
- 'CapeTop' (child of B_Spine2, no keys): the top piece rides the chest rigidly.
- 'CapeLow' (child of B_Pelvis (LOW_PARENT), head on the hinge line below the quiver): per frame the least back swing alpha about the
  hinge's X axis (0..85 deg, 1 deg steps) that keeps every posed point of the legs, boots, the jerkin's skirt and
  buttocks MARGIN behind the cape's inner side (tested in the cape's rest cylinder: radius table
  from work/cape_frame.json), then a simple lag: the swing follows a rise at once and falls back at most RELEASE deg per
  frame (loops wrap), Gaussian-smoothed but never below the required angle, plus a constant trail when running
  (TRAIL_RUN) and walking (TRAIL_WALK). In the death fall (FLOOR_CLIPS) the swing may also go forward (-80..85 deg) and
  is the one that clears the body and keeps the cape out of the floor (lying on his back it lies flat under him).
Also reports, per clip, how far the arm chains (shoulder -> elbow -> wrist -> knuckles) and the bow reach THROUGH either
piece (points on both sides of its surface inside its span; an arm swung back behind the cape passes round its edge and
is fine), and how far the hips push through the top piece's bottom (the pieces ride different bones).
BONES_ONLY=1 adds the bones only (rig_v6 before sync_actions.py). Writes work/cape_tracks.json.
Args: -- <in blend> <out blend> [actions...]"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
src, out, acts = a[0], a[1], a[2:]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CF = json.load(open(os.path.join(HERE, 'work', 'cape_frame.json')))
MARGIN, RELEASE = 0.006, float(os.environ.get('RELEASE', '3.0'))
TRAIL = {'Running': float(os.environ.get('TRAIL_RUN', '12')), 'Walking': float(os.environ.get('TRAIL_WALK', '3'))}
LOOPS = ('Standing', 'Walking', 'Running')
FLOOR_CLIPS = ('Death',)
LOW_PARENT = os.environ.get('LOW_PARENT', 'B_Pelvis')    # the hips carry the lower piece (Spine2 bent it into the buttocks)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
rig = bpy.data.objects['Rig']; body = bpy.data.objects['Body']; me = body.data; sc = bpy.context.scene
AXx, AXy = CF['axis']; H = Vector(CF['hinge']); ANG = np.array(CF['angles']); ZS = np.array(CF['zs']); RAD = np.array(CF['radius'])
TOP_Z, HINGE_Z, HEM_Z, SPAN = CF['top_z'], CF['hinge_z'], CF['hem_z'], CF['span']; TOP_BOT = CF['top_bottom']
rtop = float(RAD[0, len(ANG) // 2])
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects:
    o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
for name, head, tail in (('CapeTop', Vector((AXx, AXy + rtop, TOP_Z)), Vector((AXx, AXy + rtop, TOP_Z + 0.1))),
                         ('CapeLow', H.copy(), H + Vector((0, 0, -0.1)))):
    b = eb.get(name) or eb.new(name)
    b.head, b.tail = head, tail; b.roll = 0.0; b.parent = eb['B_Spine2']; b.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
for n in ('CapeTop', 'CapeLow'):
    if n not in body.vertex_groups:
        body.vertex_groups.new(name=n)
if os.environ.get('BONES_ONLY'):
    print('CAPERIG bones only')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out)); raise SystemExit
pv = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', pv)
vg = [g.name for g in body.vertex_groups]
ARMG = [i for i, n in enumerate(vg) if any(k in n for k in ('UpperArm', 'Forearm', 'Hand', 'Finger'))]
armw = np.array([sum(e.weight for e in v.groups if e.group in ARMG) for v in me.vertices])
LOWSET = np.isin(pv, (0, 2, 7, 8)) & (armw < 0.3)                          # legs, boots, skirt (the arms pass the edges)
ARMSET = np.isin(pv, (4, 5)) | ((pv == 0) & (armw >= 0.3))
idx_low = np.where(LOWSET)[0][::2]; idx_arm = np.where(ARMSET)[0][::2]
Ps0 = rig.matrix_world @ rig.data.bones['B_Spine2'].matrix_local
Pl0 = rig.matrix_world @ rig.data.bones[LOW_PARENT].matrix_local
BR = json.load(open(os.path.join(HERE, 'work', 'bow_rig.json'))); GEO = json.load(open(os.path.join(HERE, 'textures', 'props', 'bow_geometry.json')))
B_hand = Matrix(BR['bow_hand'])
ARMCH = [[f'B_{sd}_UpperArm', f'B_{sd}_Forearm', f'B_{sd}_Hand', f'B_{sd}_Finger2'] for sd in 'LR']
bow_local = [Vector(GEO['top_tip']).lerp(Vector(GEO['bot_tip']), t) for t in np.linspace(0, 1, 15)]


def set_act(x):
    rig.animation_data_create(); rig.animation_data.action = x
    if x is not None and len(x.slots): rig.animation_data.action_slot = x.slots[0]


lo = [i for i, z in enumerate(ZS) if HEM_Z - 1e-6 <= z <= HINGE_Z + 1e-6]
CAPEPTS = np.array([(AXx + RAD[i, j] * math.sin(ANG[j]), AXy + RAD[i, j] * math.cos(ANG[j]), ZS[i])
                    for i in lo[::2] for j in range(0, len(ANG), 3)])


def cape_r(th, z):
    """cape inner radius at (angle, height) in the rest cylinder; nan outside the cape"""
    out_ = np.full(th.shape, np.nan)
    ok = (np.abs(th) <= SPAN) & (z <= TOP_Z) & (z >= HEM_Z)
    if ok.any():
        zi = np.interp(-z[ok], -ZS, np.arange(len(ZS))); ai = np.interp(th[ok], ANG, np.arange(len(ANG)))
        z0 = np.clip(np.floor(zi).astype(int), 0, len(ZS) - 2); a0 = np.clip(np.floor(ai).astype(int), 0, len(ANG) - 2)
        fz, fa = zi - z0, ai - a0
        r = (RAD[z0, a0] * (1 - fz) * (1 - fa) + RAD[z0 + 1, a0] * fz * (1 - fa) + RAD[z0, a0 + 1] * (1 - fz) * fa
             + RAD[z0 + 1, a0 + 1] * fz * fa)
        out_[ok] = r - 0.006
    return out_


def depth(pts_rest, zlo, zhi):
    """worst depth (m) of points (rest-cylinder coords) behind the cape's inner side between zlo and zhi"""
    dx, dy, z = pts_rest[:, 0] - AXx, pts_rest[:, 1] - AXy, pts_rest[:, 2]
    th = np.arctan2(dx, dy); r = np.hypot(dx, dy)
    sel = (z >= zlo) & (z <= zhi)
    if not sel.any():
        return 0.0
    cr = cape_r(th[sel], z[sel])
    d = r[sel] - cr + MARGIN
    d = d[~np.isnan(d)]
    return float(max(d.max(), 0.0)) if len(d) else 0.0


def crossing(pts_rest, zlo, zhi):
    """how far (m) a polyline (the bow) reaches through the cape: inside the span it has points on both sides of the
    cape's surface; the depth is the smaller side's reach"""
    dx, dy, z = pts_rest[:, 0] - AXx, pts_rest[:, 1] - AXy, pts_rest[:, 2]
    th = np.arctan2(dx, dy); r = np.hypot(dx, dy); cr = cape_r(th, z) + 0.006
    ok = (z >= zlo) & (z <= zhi) & ~np.isnan(cr)
    if ok.sum() < 2:
        return 0.0
    d = r[ok] - cr[ok]
    if d.max() <= 0 or d.min() >= 0:
        return 0.0
    return float(min(d.max(), -d.min()))


def rot(alpha):
    return Matrix.Translation(H) @ Matrix.Rotation(alpha, 4, 'X') @ Matrix.Translation(-H)


report = {}
low_rest = rig.data.bones['CapeLow'].matrix_local
for name in acts:
    act = bpy.data.actions[name]; f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    req, top_d, bow_d, low_arm, skirt_top = [], 0.0, 0.0, 0.0, 0.0
    for f in range(f0, f1 + 1):
        set_act(act); sc.frame_set(f)
        ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh()
        P = np.array([tuple(body.matrix_world @ m.vertices[i].co) for i in idx_low]); A_ = np.array([tuple(body.matrix_world @ m.vertices[i].co) for i in idx_arm])
        ev.to_mesh_clear()
        Ps = rig.matrix_world @ rig.pose.bones['B_Spine2'].matrix
        Atop = Ps @ Ps0.inverted(); Ainv = np.array(Atop.inverted())
        Arel = (rig.matrix_world @ rig.pose.bones[LOW_PARENT].matrix) @ Pl0.inverted()
        chains = []
        for ch in ARMCH:
            js = [rig.matrix_world @ rig.pose.bones[b].head for b in ch]
            chains.append(np.array([tuple(js[k].lerp(js[k + 1], t)) for k in range(len(js) - 1) for t in np.linspace(0, 1, 6)]))
        Hb = rig.matrix_world @ rig.pose.bones['B_R_Hand'].matrix @ B_hand
        bow = np.array([tuple(Hb @ p) for p in bow_local])
        top_d = max([top_d] + [crossing((Ainv[:3, :3] @ c.T).T + Ainv[:3, 3], TOP_BOT, TOP_Z) for c in chains])
        skirt_top = max(skirt_top, depth((Ainv[:3, :3] @ P.T).T + Ainv[:3, 3], TOP_BOT, HINGE_Z + 0.02))
        need = 85.0
        if name in FLOOR_CLIPS:
            # the fall: among the swings that clear the body (forward ones too), the one that keeps the cape out of the
            # floor; ties -> the smallest swing. Lying on his back the cape lies flat under him instead of standing out
            best = None
            for adeg in range(-80, 86, 2):
                Cm = Arel @ rot(math.radians(adeg))
                Ci = np.array(Cm.inverted())
                body_in = depth((Ci[:3, :3] @ P.T).T + Ci[:3, 3], HEM_Z, HINGE_Z)
                cz = (np.array(Cm)[:3, :3] @ CAPEPTS.T).T[:, 2] + np.array(Cm)[2, 3]
                floor_in = float(max(0.0, -cz.min()))
                key = (body_in > 0.0, round(floor_in, 2), abs(adeg))
                if best is None or key < best[0]:
                    best = (key, float(adeg))
            need = best[1]
        else:
          for adeg in range(0, 86):
            Ci = np.array((Arel @ rot(math.radians(adeg))).inverted())
            if depth((Ci[:3, :3] @ P.T).T + Ci[:3, 3], HEM_Z, HINGE_Z) <= 0.0:
                need = float(adeg); break
        req.append(need)
        Ci = np.array((Arel @ rot(math.radians(need))).inverted())
        bow_d = max(bow_d, crossing((Ainv[:3, :3] @ bow.T).T + Ainv[:3, 3], TOP_BOT, TOP_Z),
                    crossing((Ci[:3, :3] @ bow.T).T + Ci[:3, 3], HEM_Z, HINGE_Z))
        low_arm = max([low_arm] + [crossing((Ci[:3, :3] @ c.T).T + Ci[:3, 3], HEM_Z, HINGE_Z) for c in chains])
    req = np.array(req); n = len(req)
    sm = req.copy()
    passes = 2 if name in LOOPS else 1
    prev = req[-1] if name in LOOPS else req[0]
    for _ in range(passes):
        for i in range(n):
            sm[i] = max(req[i], prev - RELEASE); prev = sm[i]
    gk = np.exp(-0.5 * (np.arange(-3, 4) / 1.0) ** 2); gk /= gk.sum()
    pad = np.concatenate([sm[-3:], sm, sm[:3]]) if name in LOOPS else np.concatenate([np.repeat(sm[:1], 3), sm, np.repeat(sm[-1:], 3)])
    final = np.maximum(np.convolve(pad, gk, 'valid'), req) + TRAIL.get(name, 0.0)
    if name in FLOOR_CLIPS:                          # signed swings: plain smoothing, no lag floor
        pad = np.concatenate([np.repeat(req[:1], 3), req, np.repeat(req[-1:], 3)])
        final = np.convolve(pad, gk, 'valid')
    pb = rig.pose.bones['CapeLow']; pb.rotation_mode = 'QUATERNION'
    set_act(act)
    for i, f in enumerate(range(f0, f1 + 1)):
        sc.frame_set(f)
        Pl = rig.matrix_world @ rig.pose.bones[LOW_PARENT].matrix
        M = (Pl @ Pl0.inverted()) @ rot(math.radians(float(final[i]))) @ (rig.matrix_world @ low_rest)
        pb.matrix = rig.matrix_world.inverted() @ M; bpy.context.view_layer.update()
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    report[name] = {'swing_deg': [round(float(final.min()), 1), round(float(final.max()), 1)], 'required_max': float(req.max()),
                    'unresolved_frames': int((req >= 85).sum()), 'arms_through_top_cm': round(top_d * 100, 1), 'arms_through_low_cm': round(low_arm * 100, 1), 'hips_through_top_cm': round(skirt_top * 100, 1), 'bow_in_cape_cm': round(bow_d * 100, 1)}
    print('CAPETRACK', name, json.dumps(report[name]))
set_act(None)
json.dump(report, open(os.path.join(HERE, 'work', 'cape_tracks.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
