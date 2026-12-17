"""Baa devil whip (0 credits): the burning whip of the masters (prop_whip/), modelled here and skinned into Body.
Grip: a bound handle in the right fist (grip line from fist_dv.py calc, glTF world -> Blender), bone Whip_Grip under
Bip01 R Hand. Lash: a tapered tube along a hanging coil (the standing pose of Maestro's frames: a loop from the fist to
the knee), bones Whip01..WhipNN along it, Socket_WhipTip at the tip. Face attribute fpart 9 and `whip` 1; corner
attributes wp_s (metres along the whip, the grip negative) and wp_phi (0..1 around) drive the texture bake.
Args: <in blend> <out blend> <fist json> <report json>"""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector
IN, OUT, FIST, REP = sys.argv[sys.argv.index('--') + 1:]
LIFT = 1.30327570438385                 # export_quick's lift (glTF y = Blender z + LIFT)
NB, L = 24, 1.75                        # lash bones, lash length (m)
R0, R1 = 0.018, 0.0045                  # lash radius at the grip and at the tip
NS = 8                                  # sides
GR, G_BACK, G_FRONT = 0.023, 0.075, 0.085   # grip radius, butt and lash-end distances from the grip centre
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; rig = bpy.data.objects['MM9_Rig']; me = body.data
if rig.animation_data: rig.animation_data.action = None
for b in rig.pose.bones: b.matrix_basis.identity()
bpy.context.view_layer.update()
f = json.load(open(FIST))
g2b = lambda p: np.array([p[0], -p[2], p[1] - LIFT])
g2bd = lambda d: np.array([d[0], -d[2], d[1]])
C = g2b(f['grip_centre']); A = g2bd(f['grip_axis']); A /= np.linalg.norm(A)
E = C + A * G_FRONT; BUTT = C - A * G_BACK
# ---- the coil path (model frame): a short lead out of the fist, then 1.5 loops in the frontal plane hanging below
lead = [E, E + A * 0.03 + np.array([0, 0, -0.015])]
top = lead[-1] + np.array([0.0, 0.0, -0.01])
pts = [lead[0], lead[1]]
cx, cz = top[0] - 0.035, top[2] - 0.27
for k in range(1, 2000):
    th = math.pi / 2 + k * 0.01                     # from the top, outward (-x) first
    loop = (th - math.pi / 2) / (2 * math.pi)
    sc = 1.0 - 0.08 * min(loop, 1.5)
    ax, bz = 0.115 * sc, 0.27 * sc
    p = np.array([cx + ax * math.cos(th),
                  top[1] + 0.045 * loop, cz + bz * math.sin(th)])
    pts.append(p)
    if loop > 2.2:
        break
pts = np.array(pts)
seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); s_acc = np.concatenate([[0], np.cumsum(seg)])
assert s_acc[-1] > L, s_acc[-1]


def path(s):
    i = min(int(np.searchsorted(s_acc, s, side='right')) - 1, len(pts) - 2)
    t = (s - s_acc[i]) / max(seg[i], 1e-9)
    return pts[i] + (pts[i + 1] - pts[i]) * t


def tangent(s):
    a, b = path(max(s - 0.01, 0)), path(min(s + 0.01, L))
    return (b - a) / np.linalg.norm(b - a)


# ---- bones
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects: o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
mw = rig.matrix_world.inverted()
toarm = lambda p: mw @ Vector(p.tolist())
g = eb.new('Whip_Grip'); g.head = toarm(BUTT); g.tail = toarm(E); g.parent = eb['Bip01 R Hand']; g.use_deform = True
prev = g
jpos = [path(L * i / NB) for i in range(NB + 1)]
for i in range(NB):
    b = eb.new(f'Whip{i + 1:02d}'); b.head = toarm(jpos[i]); b.tail = toarm(jpos[i + 1]); b.parent = prev
    b.use_connect = i > 0; b.use_deform = True; prev = b
tip = jpos[-1]; td = tangent(L)
s_ = eb.new('Socket_WhipTip'); s_.head = toarm(tip); s_.tail = toarm(tip + td * 0.03); s_.parent = prev; s_.use_deform = False
bpy.ops.object.mode_set(mode='OBJECT')
# ---- mesh
bm = bmesh.new(); bm.from_mesh(me)
dl = bm.verts.layers.deform.verify()
fl = bm.faces.layers.int['fpart']
wl = bm.faces.layers.int.get('whip') or bm.faces.layers.int.new('whip')
sl = bm.loops.layers.float.get('wp_s') or bm.loops.layers.float.new('wp_s')
pl = bm.loops.layers.float.get('wp_phi') or bm.loops.layers.float.new('wp_phi')
vg = {}
for nm in ['Whip_Grip'] + [f'Whip{i + 1:02d}' for i in range(NB)]:
    vg[nm] = (body.vertex_groups.get(nm) or body.vertex_groups.new(name=nm)).index
segl = L / NB


def lash_weights(s):
    if s <= 0:
        return {'Whip_Grip': 1.0}
    b = s / segl; k = min(int(b), NB - 1); u = b - k
    cur = f'Whip{k + 1:02d}'
    if u < 0.5:
        other = 'Whip_Grip' if k == 0 else f'Whip{k:02d}'
        return {cur: 0.5 + u, other: 0.5 - u}
    if k == NB - 1:
        return {cur: 1.0}
    return {cur: 1.5 - u, f'Whip{k + 2:02d}': u - 0.5}


# rings: (s, centre, radius, frame); parallel-transport frames from the grip axis
rings = []
for s, r in ((-G_FRONT - G_BACK - 0.012, 0.0), (-G_FRONT - G_BACK, 0.030), (-G_FRONT - G_BACK + 0.02, 0.029),
             (-G_FRONT - G_BACK + 0.03, GR), (-0.03, GR), (-0.012, GR * 1.08), (0.0, 0.021)):
    rings.append((s, E + A * s, r, A))
n_l = int(round(L / 0.018))
for k in range(1, n_l + 1):
    s = L * k / n_l
    rr = R1 + (R0 - R1) * (1 - s / L) ** 0.75
    if k == n_l:
        rr = 0.0
    rings.append((s, path(s), rr, tangent(s)))
u0 = np.cross(A, [0, 0, 1.0]); u0 /= np.linalg.norm(u0)
frames = []
u = u0
for s, c, r, t in rings:
    u = u - t * (u @ t); u /= np.linalg.norm(u)
    frames.append((u.copy(), np.cross(t, u)))
ring_verts = []
for (s, c, r, t), (u, w) in zip(rings, frames):
    if r == 0.0:
        v = bm.verts.new(Vector(c.tolist())); ring_verts.append([v] * NS); vs = [v]
    else:
        vs = [bm.verts.new(Vector((c + r * (math.cos(2 * math.pi * j / NS) * u + math.sin(2 * math.pi * j / NS) * w)).tolist()))
              for j in range(NS)]
        ring_verts.append(vs)
    for v in set(vs):
        v[dl].clear()
        for nm, wt in lash_weights(s).items():
            v[dl][vg[nm]] = wt
new_faces = []
for k in range(len(rings) - 1):
    a_, b_ = ring_verts[k], ring_verts[k + 1]
    for j in range(NS):
        j2 = (j + 1) % NS
        quad = [a_[j], a_[j2], b_[j2], b_[j]]
        uniq = []
        for v in quad:
            if v not in uniq: uniq.append(v)
        if len(uniq) < 3:
            continue
        fc = bm.faces.new(uniq); new_faces.append((fc, k, j))
for fc, k, j in new_faces:
    fc[fl] = 9; fc[wl] = 1; fc.smooth = True
    for lp in fc.loops:
        v = lp.vert
        kk = k if v in ring_verts[k] else k + 1
        jj = ring_verts[kk].index(v) if ring_verts[kk][0] is not ring_verts[kk][1] else j
        # the wrap: corners of the last column read 1.0, not 0.0
        ph = jj / NS
        if j == NS - 1 and jj == 0:
            ph = 1.0
        lp[sl] = rings[kk][0]; lp[pl] = ph
bmesh.ops.recalc_face_normals(bm, faces=[x[0] for x in new_faces])
bmesh.ops.triangulate(bm, faces=[x[0] for x in new_faces if len(x[0].verts) > 3])
bm.to_mesh(me); bm.free(); me.update()
wf = np.zeros(len(me.polygons), np.int32); me.attributes['whip'].data.foreach_get('value', wf)
rep = {'whip_tris': int(wf.sum()), 'body_tris': int(len(me.polygons) - wf.sum()), 'lash_m': L, 'bones': NB,
       'grip_centre_bl': C.round(4).tolist(), 'grip_axis_bl': A.round(4).tolist(), 'lash_start': E.round(4).tolist(),
       'tip_bind': tip.round(4).tolist(), 'lowest_z': float(min(p[2] for p in jpos))}
json.dump(rep, open(REP, 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('WHIP ' + json.dumps(rep))
