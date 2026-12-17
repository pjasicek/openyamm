"""Tier C body geometry (Blender bmesh, through tools/run_creature_blender.sh), from work/base_lod0.npz and the locked
body layout work/uv_body_v1.npz. Bind pose, glTF axes (Y up, +X character left, +Z forward) kept inside Blender.
1. The base LOD0 welded by position; loops carry 'uv' (body faces: the new layout; head faces: the base atlas) and
   face ints 'part' (0 body, 1 head set, 2 stump shafts, 3 new forearm, 4 bridge, 5 stump ring).
2. Stump bone shafts (part 2) deleted.
3. Right stump cut by a plane DCUT along B_R_Forearm's axis from the elbow; everything past it deleted (the stump end
   and its wound cap).
4. New right forearm and hand: the LEFT forearm + hand faces (main skin, dominant joint on the left forearm/hand/fingers)
   past DCUT + GAP along B_L_Forearm, reflected across the body's mid plane (x = XM) and turned rigidly about the right
   elbow onto B_R_Forearm's axis (least rotation), faces reversed; weights renamed L -> R (thumb chain Finger01/02 ->
   Finger0.001/.002); UVs kept (it shares the left arm's paint). Its cut ring is scaled radially to the stump ring's
   radius, blended out over BLEND m.
5. The two cut loops bridged (part 4); bridge corners take the UV of the nearest stump-ring corner (a narrow band of the
   stump's own paint). Stump faces within RING m above the cut are part 5 (their wound paint is regraded to skin).
6. Left boot zone: the left foot piece and the left trouser leg below TROUSER_CUT deleted (hidden by the boot).
Writes work/body_c_v1.npz: per face corner 'pos' (F,3,3), 'uv' (F,3,2), per face 'part'; per vertex 'vpos', dense
'w' (V, joints) and 'tri' (F,3) for the welded mesh, plus 'transform' (the 4x4 model-space map of the left piece).
Args after --: none (constants below)."""
import json
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DCUT, GAP, BLEND, RING, TROUSER_CUT = 0.035, 0.010, 0.05, 0.03, 0.40
d = np.load(os.path.join(HERE, 'work', 'base_lod0.npz'))
L = np.load(os.path.join(HERE, 'work', 'uv_body_v1.npz'))
pos, tri, part, comp, weld = d['pos'], d['tri'], d['part'].copy(), d['comp'], d['weld']
jn = [str(n) for n in d['joint_names']]
J = {n: i for i, n in enumerate(jn)}
rest = d['rest']
cuv = d['uv'][tri].copy()
cuv[L['faces']] = L['uv']
nweld = int(weld.max()) + 1
first = np.full(nweld, -1)
first[weld[::-1]] = np.arange(len(weld))[::-1]
wpos = pos[first]
W = np.zeros((nweld, len(jn)))
for k in range(nweld):
    v = first[k]
    for j, w in zip(d['joints'][v], d['weights'][v]):
        W[k, j] += w
wtri = weld[tri]
dom = np.argmax(W, 1)


def axis(name):
    m = rest[J[name]]
    return m[:3, 3].copy(), m[:3, 1] / np.linalg.norm(m[:3, 1])


eL, aL = axis('B_L_Forearm')
eR, aR = axis('B_R_Forearm')
XM = 0.5 * (rest[J['B_L_UpperArm']][0, 3] + rest[J['B_R_UpperArm']][0, 3])
LARM = {J[n] for n in jn if n.startswith(('B_L_Forearm', 'B_L_Hand', 'B_L_Finger'))}

bm = bmesh.new()
dl = bm.verts.layers.deform.verify()
uvl = bm.loops.layers.uv.new('uv')
pl = bm.faces.layers.int.new('part')
verts = [bm.verts.new(p) for p in wpos]
bm.verts.ensure_lookup_table()
for k, v in enumerate(verts):
    for j in np.nonzero(W[k] > 1e-5)[0]:
        v[dl][int(j)] = float(W[k, j])
for f, t in enumerate(wtri):
    try:
        face = bm.faces.new([verts[i] for i in t])
    except ValueError:
        raise SystemExit(f'duplicate face {f}')
    face[pl] = int(part[f])
    for k, lp in enumerate(face.loops):
        lp[uvl].uv = Vector((cuv[f, k, 0], cuv[f, k, 1]))
bm.faces.ensure_lookup_table()
fcomp = comp.copy()
report = {'faces_base': len(tri)}

# 2. shafts
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[pl] == 2], context='FACES')


def tparam(co, e, a):
    return float((np.array(co) - e) @ a)


def rparam(co, e, a):
    r = np.array(co) - e
    return float(np.linalg.norm(r - (r @ a) * a))


def on_stump(co):
    return co.x < XM - 0.12 and -0.05 < tparam(co, eR, aR) < 0.25 and rparam(co, eR, aR) < 0.09


# 6. left boot zone: left foot piece (comp 14) and the left trouser leg below TROUSER_CUT
bm.faces.ensure_lookup_table()
foot = [f for f in bm.faces if fcomp[f.index] == 14] if False else None
# faces keep their creation index until the first delete; use positions instead: the left foot piece is the only
# geometry with x > XM + 0.03 and y < 0.11 apart from the trouser hem, and comp 14 vertices are listed in the dump
foot_verts = set(np.unique(wtri[comp == 14]).tolist())
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in foot_verts for v in f.verts)], context='FACES')
legz = [f for f in bm.faces if all(v.co.x > XM + 0.01 and v.co.y < TROUSER_CUT + 0.06 for v in f.verts)]
geom = list({e for f in legz for e in f.edges}) + legz + list({v for f in legz for v in f.verts})
bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector((0, TROUSER_CUT, 0)), plane_no=Vector((0, 1, 0)))
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.x > XM + 0.01 for v in f.verts)
                           and f.calc_center_median().y < TROUSER_CUT], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')

# 3. stump cut
stump = [f for f in bm.faces if f[pl] == 0 and all(on_stump(v.co) and tparam(v.co, eR, aR) > 0.01 for v in f.verts)]
geom = list({e for f in stump for e in f.edges}) + stump + list({v for f in stump for v in f.verts})
bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector(eR + aR * DCUT), plane_no=Vector(aR))
gone = [f for f in bm.faces if f[pl] == 0 and on_stump(f.calc_center_median())
        and tparam(f.calc_center_median(), eR, aR) > DCUT]
report['stump_faces_deleted'] = len(gone)
bmesh.ops.delete(bm, geom=gone, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
for f in bm.faces:
    c = f.calc_center_median()
    if f[pl] == 0 and on_stump(c) and DCUT - RING < tparam(c, eR, aR) <= DCUT:
        f[pl] = 5

# 4. the left piece, copied
src = [f for f in bm.faces if f[pl] == 0 and all(
    max(v[dl].items(), key=lambda kv: kv[1])[0] in LARM and tparam(v.co, eL, aL) > DCUT - 0.03 for v in f.verts)]
dup = bmesh.ops.duplicate(bm, geom=src)
nf = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMFace)]
nv = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMVert)]
for f in nf:
    f[pl] = 3
ne = list({e for f in nf for e in f.edges})
bmesh.ops.bisect_plane(bm, geom=nf + ne + nv, plane_co=Vector(eL + aL * (DCUT + GAP)), plane_no=Vector(aL))
cut = [f for f in bm.faces if f[pl] == 3 and tparam(f.calc_center_median(), eL, aL) < DCUT + GAP]
bmesh.ops.delete(bm, geom=cut, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
# keep the largest connected new piece
newf = [f for f in bm.faces if f[pl] == 3]
seen, pieces = set(), []
for f in newf:
    if f in seen:
        continue
    st, pc = [f], []
    while st:
        x = st.pop()
        if x in seen:
            continue
        seen.add(x)
        pc.append(x)
        for e in x.edges:
            st.extend(g for g in e.link_faces if g[pl] == 3 and g not in seen)
    pieces.append(pc)
pieces.sort(key=len)
for pc in pieces[:-1]:
    bmesh.ops.delete(bm, geom=pc, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
report['new_piece_faces'] = len(pieces[-1])
report['dropped_pieces'] = [len(p) for p in pieces[:-1]]
newv = list({v for f in bm.faces if f[pl] == 3 for v in f.verts})


def rot_between(a, b):
    v = np.cross(a, b)
    c = float(a @ b)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx / (1 + c)


Mref = np.diag([-1.0, 1, 1])
mL = Mref @ (eL - np.array([XM, 0, 0])) + np.array([XM, 0, 0])
amL = Mref @ aL
R = rot_between(amL, aR)
T = np.eye(4)
T[:3, :3] = R @ Mref
T[:3, 3] = eR - R @ mL + (R @ Mref @ np.array([-XM, 0, 0]) + R @ np.array([XM, 0, 0])) * 0
# full map p -> R (Mref (p - XM) + XM - mL) + eR
def tmap(p):
    q = Mref @ (np.asarray(p) - np.array([XM, 0, 0])) + np.array([XM, 0, 0])
    return R @ (q - mL) + eR


T[:3, 3] = tmap(np.zeros(3))
for v in newv:
    v.co = Vector(tmap(v.co))
    w = dict(v[dl].items())
    v[dl].clear()
    for j, x in w.items():
        n = jn[j]
        if n.startswith('B_L_'):
            n = 'B_R_' + n[4:]
            n = n.replace('Finger01', 'Finger0.001').replace('Finger02', 'Finger0.002')
        v[dl][J[n]] = x
bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f[pl] == 3])


def boundary_loop(faces_part, near_t):
    es = [e for e in bm.edges if e.is_boundary and e.link_faces[0][pl] in faces_part]
    adj = {}
    for e in es:
        a, b = e.verts
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    loops, seen = [], set()
    for s in adj:
        if s in seen:
            continue
        lp, prev = [s], None
        seen.add(s)
        while True:
            nx = [x for x in adj[lp[-1]] if x is not prev and (x not in seen or x is lp[0])]
            if not nx or nx[0] is lp[0]:
                break
            prev = lp[-1]
            lp.append(nx[0])
            seen.add(nx[0])
        loops.append(lp)
    # the loop nearest the cut plane position near_t along aR, on the right arm
    best = min(loops, key=lambda lp: abs(np.mean([tparam(v.co, eR, aR) for v in lp]) - near_t)
               + 10 * (np.mean([v.co.x for v in lp]) > XM - 0.12))
    return best, loops


stump_loop, sl = boundary_loop({0, 5}, DCUT)
new_loop, nl = boundary_loop({3}, DCUT + GAP)
report['stump_loop'] = len(stump_loop)
report['new_loop'] = len(new_loop)


def ring_radius(lp):
    P = np.array([tuple(v.co) for v in lp])
    c = P.mean(0)
    r = P - c
    r -= np.outer(r @ aR, aR)
    return c, float(np.linalg.norm(r, axis=1).mean())


cs, rs = ring_radius(stump_loop)
cn, rn = ring_radius(new_loop)
report['stump_ring_radius'] = rs
report['new_ring_radius'] = rn
report['ring_centre_offset'] = float(np.linalg.norm((cs - cn) - np.outer((cs - cn) @ aR, aR)))
# radial match near the cut, blended out over BLEND, and the ring centre onto the stump's axis
for v in newv:
    t = tparam(v.co, eR, aR) - (DCUT + GAP)
    if t < BLEND:
        s = 1 - max(t, 0) / BLEND
        p = np.array(v.co)
        rel = p - cn
        along = rel @ aR
        radial = rel - along * aR
        k = 1 + (rs / rn - 1) * s
        shift = (cs - cn) - ((cs - cn) @ aR) * aR
        v.co = Vector(cn + along * aR + radial * k + shift * s)
# 5. bridge
ret = bmesh.ops.bridge_loops(bm, edges=[e for e in bm.edges if e.is_boundary and set(e.verts) <= set(stump_loop + new_loop)])
bf = ret['faces']
report['bridge_faces'] = len(bf)
sp = np.array([tuple(v.co) for v in stump_loop])
for f in bf:
    f[pl] = 4
# bridge UVs: each corner takes the UV of its nearest stump-ring corner (stump faces at the ring)
ring_uv = {}
for v in stump_loop:
    for lp in v.link_loops:
        if lp.face[pl] in (0, 5):
            ring_uv[v] = lp[uvl].uv.copy()
            break
for f in bf:
    for lp in f.loops:
        v = lp.vert
        if v not in ring_uv:
            k = int(np.argmin(np.linalg.norm(sp - np.array(v.co), axis=1)))
            lp[uvl].uv = ring_uv[stump_loop[k]]
        else:
            lp[uvl].uv = ring_uv[v]
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f[pl] in (3, 4)])
bm.verts.index_update()
bm.faces.index_update()
vpos = np.array([tuple(v.co) for v in bm.verts])
Wn = np.zeros((len(bm.verts), len(jn)))
for v in bm.verts:
    for j, x in v[dl].items():
        Wn[v.index, j] = x
Wn /= np.maximum(Wn.sum(1, keepdims=True), 1e-12)
ftri = np.array([[v.index for v in f.verts] for f in bm.faces])
fuv = np.array([[tuple(lp[uvl].uv) for lp in f.loops] for f in bm.faces])
fpart = np.array([f[pl] for f in bm.faces])
np.savez_compressed(os.path.join(HERE, 'work', 'body_c_v1.npz'), vpos=vpos, w=Wn, tri=ftri, uv=fuv, part=fpart,
                    pos=vpos[ftri], transform=T, xm=XM, joint_names=np.array(jn))
report.update(faces=len(ftri), verts=len(vpos), parts=np.bincount(fpart).tolist(), XM=XM)
json.dump(report, open(os.path.join(HERE, 'work', 'body_c_v1.json'), 'w'), indent=1, default=float)
print('BODY', json.dumps(report, default=float))
