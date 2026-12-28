"""Hand solve adapted from mm7_m190_opus/scripts/body.py. MakeHuman MPFB CC0."""
import bpy, math
from pathlib import Path
import numpy as np
import addon_utils
from mathutils import Vector, Matrix
P = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("bl_ext.blender_org.mpfb", default_set=True)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
macro = {"gender": 1.0, "age": 0.66, "muscle": 0.92, "weight": 0.72, "proportions": 0.5, "height": 0.45, "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.0, "caucasian": 1.0, "african": 0.0}}
h = HumanService.create_human(macro_detail_dict=macro)
rig = HumanService.add_builtin_rig(h, "default"); bpy.context.view_layer.update()
def head(b, tail=False): pb = rig.pose.bones[b]; return rig.matrix_world @ (pb.tail if tail else pb.head)
def A(b, tail=False): return np.array(head(b, tail))
def setm(pb, m): pb.matrix = rig.matrix_world.inverted() @ m; bpy.context.view_layer.update()
def aim(bone, child_tail, direction):
    pb = rig.pose.bones[bone]; a = head(bone); d = (head(*child_tail) - a).normalized(); q = d.rotation_difference(Vector(direction).normalized()); setm(pb, Matrix.Translation(a) @ q.to_matrix().to_4x4() @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix)
def bend(bone, deg, axis):
    pb = rig.pose.bones[bone]; a = head(bone); setm(pb, Matrix.Translation(a) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-a) @ rig.matrix_world @ pb.matrix)
for s, k in (('.L', 1), ('.R', -1)):
    aim('upperarm01' + s, ('lowerarm01' + s,), (k * math.sin(math.radians(24)), 0.03, -math.cos(math.radians(24)))); aim('lowerarm01' + s, ('wrist' + s,), (k * math.sin(math.radians(22)), -0.16, -math.cos(math.radians(22))))
# ---- hands
def palm(s):
    w = A('wrist' + s); K = {f: A(f'finger{f}-1' + s) for f in range(2, 6)}; al = np.mean(list(K.values()), axis=0) - w; al /= np.linalg.norm(al); ax = K[2] - K[5]; ax -= al * (ax @ al); ax /= np.linalg.norm(ax); pn = np.cross(al, ax); pn *= np.sign(pn @ (A('finger1-3' + s, True) - w)) or 1
    return w, K, al, ax, pn
def curl(s, tab, splay=1.0):
    w, K, al, ax, pn = palm(s); sg = 1 if np.dot(np.cross(ax, al), pn) > 0 else -1
    for f in range(2, 6):
        b = f'finger{f}-1' + s; d = A(f'finger{f}-3' + s, True) - A(b); bend(b, splay * math.degrees(math.atan2(d @ ax, d @ al)) * -np.sign(np.cross(al, ax) @ pn), pn)
    for f, a_ in tab.items():
        for j, d_ in zip((1, 2, 3), a_): bend(f'finger{f}-{j}' + s, d_ * sg, ax)
    return w, K, al, ax, pn
s = '.R'; HAND = 1.03; HAFT = .021 / HAND; GAP = .0004; fb = [f'finger{f}-{j_}{s}' for f in range(1, 6) for j_ in (1, 2, 3)]
class Fit:
    def __init__(s, x, c): s.x, s.cost = x, c
def least_squares(f, x0, bounds):                        # Levenberg-Marquardt inside a box (Blender's Python has no scipy)
    lo, hi = np.array(bounds[0], float), np.array(bounds[1], float); x = np.clip(np.array(x0, float), lo, hi); r = f(x); c = .5 * r @ r; mu = 1e-2
    for _ in range(60):
        J_ = np.stack([(f(np.where(np.arange(len(x)) == i, x + 1e-5, x)) - r) / 1e-5 for i in range(len(x))], 1); H_ = J_.T @ J_; y = np.clip(x - np.linalg.solve(H_ + mu * np.diag(np.diag(H_) + 1e-9), J_.T @ r), lo, hi); r2 = f(y); c2 = .5 * r2 @ r2
        if c2 < c: done = c - c2 < 1e-9 * max(c, 1e-9); x, r, c, mu = y, r2, c2, max(mu * .4, 1e-9)
        else: done = mu > 1e8; mu *= 4
        if done: break
    return Fit(x, c)

for m_ in h.modifiers:
    if m_.type == 'MASK': m_.show_viewport = False
names_ = {g.index: g.name for g in h.vertex_groups}; dom = np.array([max([(e.weight, names_[e.group]) for e in v.groups if names_[e.group] in rig.pose.bones] or [(0, '')])[1] for v in h.data.vertices]); nb = np.zeros(len(dom), bool)
for v in h.data.vertices: nb[v.index] = v.index < 13380      # the body itself, not MakeHuman's helper cages
def skin_now():
    e_ = h.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e_.to_mesh(); c = np.array([h.matrix_world @ v.co for v in m.vertices]); e_.to_mesh_clear(); assert len(c) == len(dom); return c
def line(p, a, g): d = np.asarray(p) - a; return np.linalg.norm(d - np.outer(d @ g, g) if d.ndim == 2 else d - g * (d @ g), axis=-1)
w, K, al, ax, pn = curl(s, {}); base = {b: rig.pose.bones[b].matrix_basis.copy() for b in fb}; w, K, al, ax, pn = palm(s); sg = 1 if np.dot(np.cross(ax, al), pn) > 0 else -1
g = ax + al * .17; g /= np.linalg.norm(g); REST = {f: np.array([A(f'finger{f}-1' + s), A(f'finger{f}-2' + s), A(f'finger{f}-3' + s), A(f'finger{f}-3' + s, True)]) for f in range(2, 6)}      # the shaft lies a little aslant, as in a real fist
rot = lambda v, an: v * math.cos(an) + np.cross(ax, v) * math.sin(an) + ax * (ax @ v) * (1 - math.cos(an))
def chain(f, x):
    q = REST[f]; o_ = [q[0]]; an = 0
    for k in range(3): an += x[k] * sg; o_.append(o_[-1] + rot(q[k + 1] - q[k], an))
    return np.array(o_)
kn = np.mean([K[f] for f in range(2, 6)], axis=0); dp = HAFT + .012; dl = -.021; TH = {(f, k): .0085 for f in range(2, 6) for k in range(3)}
for rnd in range(9):
    for b in fb: rig.pose.bones[b].matrix_basis = base[b]
    bpy.context.view_layer.update(); gc = kn + pn * dp + al * dl; X = {}
    for f in range(2, 6):
        def cost(x):                                       # every phalanx lies on the shaft with its middle and enters it nowhere
            c = chain(f, x); r_ = []
            for k in range(3):
                d_ = np.array([line(c[k] * (1 - u_) + c[k + 1] * u_, gc, g) for u_ in (.3, .5, .7, .9, 1.)]) - HAFT - TH[f, k]; r_ += [900 * min(0, z) for z in d_]; r_.append(170 * (d_[1] if k < 2 else d_[2]))
            return np.r_[r_, .10 * (x - [1.1, 1.15, .75])]
        x = min((least_squares(cost, x0, bounds=([.15, .1, .05], [1.60, 1.90, 1.25])) for x0 in ([1.1, 1.1, .7], [.8, 1.3, .8], [.7, .8, .6], [1.3, .8, .5])), key=lambda r: r.cost).x
        X[f] = x
        for k in range(3): bend(f'finger{f}-{k + 1}' + s, math.degrees(X[f][k]) * sg, ax)
    c = skin_now(); pal = nb & np.array([d_.endswith(s) and d_.startswith(('wrist', 'metacarpal')) for d_ in dom]); near = pal & (np.abs((c - gc) @ g) < .055); gp = line(c[near], gc, g).min() - HAFT; dp -= .8 * (gp - GAP); say = []
    for f in range(2, 6):
        for k in range(3): m_ = nb & (dom == f'finger{f}-{k + 1}' + s); q_ = line(c[m_], gc, g).min() - HAFT; TH[f, k] -= .8 * (q_ - GAP); TH[f, k] = min(max(TH[f, k], .005), .015); say.append(round(float(q_ * HAND * 1000), 1))
    print('grip round', rnd, 'palm gap mm', round(gp * HAND * 1000, 1), 'finger gaps mm', say)
print('finger angles', {f: np.degrees(x).round().tolist() for f, x in X.items()})
# Shape the final hook at the tips. The true polygonal shaft fit runs after reduction.
for f in range(2,6):
    bend(f'finger{f}-2.R',sg*([17,16,19,19][f-2]),ax)
    bend(f'finger{f}-3.R',sg*([5,2,6,25][f-2]),ax)
down=al-g*(g@al)
for j,(inward,along,across) in enumerate([(30,4,19),(38,19,1),(8,31,-16)],1):
    b=f'finger1-{j}.R'
    aim(b,(b,True),inward*pn+along*down+across*g)
GRIP = {'centre': gc, 'axis': g, 'palm': pn, 'along': al}
curl('.L', {2: (5,10,6), 3: (6,12,8), 4: (9,16,10), 5: (13,18,11)}, .55)
w, K, al, ax, pn = palm('.L'); bend('finger1-1.L', 10, np.cross(al, pn) * 1.0); PL = {'along': al, 'thumbward': ax, 'palm': pn}
mask = next(m for m in h.modifiers if m.type == 'MASK'); mask.show_viewport = True
J = {pb.name: np.array([list(head(pb.name)), list(head(pb.name, True))]) for pb in rig.pose.bones}
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o = bpy.data.objects.new('Body', me); bpy.context.scene.collection.objects.link(o); me.transform(h.matrix_world)
for g in h.vertex_groups:
    if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x, do_unlink=True)
co = np.array([v.co[:] for v in me.vertices]); print('adult', co.min(0).round(3), co.max(0).round(3), {k: J[k][0].round(3).tolist() for k in ('head', 'eye.L', 'neck01', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05')})

import bmesh
from mathutils.kdtree import KDTree
out={}
for side,sign in [('R',-1),('L',1)]:
    w=J['wrist.'+side][0]
    al,ax,pn=(GRIP['along'],GRIP['axis'],GRIP['palm']) if side=='R' else (PL['along'],PL['thumbward'],PL['palm'])
    down=al-ax*(al@ax)
    M=np.stack([-sign*pn,-down/np.linalg.norm(down),ax],axis=1)*HAND*1000
    if side=='R': out['socket']=(GRIP['centre']-w)@M
    names=[f'finger{f}-{k}.'+side for f in [2,3,4,5,1] for k in (1,2,3)]
    out[side+'j']=(np.array([J[n][0] for n in names])-w)@M
    tree=KDTree(len(co))
    for v in me.vertices:
        name=max([(e.weight,o.vertex_groups[e.group].name) for e in v.groups if o.vertex_groups[e.group].name in J] or [(0,'')])[1]
        tree.insert(v.co,1+names.index(name) if name in names else 0)
    tree.balance()
    b=bmesh.new()
    b.from_mesh(me)
    bmesh.ops.delete(b,geom=[v for v in b.verts if (v.co-Vector(w)).length>.225],context='VERTS')
    bmesh.ops.bisect_plane(b,geom=list(b.verts)+list(b.edges)+list(b.faces),plane_co=w-al*.024,plane_no=al,clear_inner=True)
    seed=min(b.verts,key=lambda v:(v.co-Vector(J[names[0]][0])).length)
    connected={seed}
    queue=[seed]
    for v in queue:
        for edge in v.link_edges:
            n=edge.other_vert(v)
            if n not in connected:
                connected.add(n)
                queue.append(n)
    bmesh.ops.delete(b,geom=list(set(b.verts)-connected),context='VERTS')
    bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary])
    bmesh.ops.triangulate(b,faces=list(b.faces))
    assert all(e.is_manifold for e in b.edges)
    mesh=bpy.data.meshes.new(side)
    b.to_mesh(mesh)
    b.free()
    obj=bpy.data.objects.new(side,mesh)
    bpy.context.scene.collection.objects.link(obj)
    dec=obj.modifiers.new('Hand','DECIMATE')
    dec.ratio=min(1.,850/len(mesh.polygons))
    dec.use_collapse_triangulate=True
    bpy.context.view_layer.update()
    reduced=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    out[side+'v']=(np.array([v.co[:] for v in reduced.vertices])-w)@M
    out[side+'f']=np.array([p.vertices[:] for p in reduced.polygons])
    out[side+'b']=np.array([tree.find(v.co)[1] for v in reduced.vertices])
    print(side,len(mesh.polygons),len(reduced.polygons),out[side+'v'].min(0),out[side+'v'].max(0),np.bincount(out[side+'b']),out['socket'])
np.savez(P/'work/hands.npz',**out)
