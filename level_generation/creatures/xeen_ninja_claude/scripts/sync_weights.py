"""Copy the gated chain's skin weights (work/rig_v5.blend Body) into the textured UV master (work/rig_v6.blend Body)
when a weight rule changed after the UVs were locked (polish pass 2026-12-01: the jacket tails' top band). The UV
master's mesh is the chain's reduced mesh welded by uv_ninja.py, so vertices are matched by rest position (nearest,
reported), not by index. Args: -- <src blend> <dst blend>"""
import bpy, sys, os
from mathutils.kdtree import KDTree
src, dst = (os.path.abspath(p) for p in sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.open_mainfile(filepath=src)
sb = bpy.data.objects['Body']; sw = sb.matrix_world
names = [g.name for g in sb.vertex_groups]
pos = [sw @ v.co for v in sb.data.vertices]
W = [{names[e.group]: e.weight for e in v.groups} for v in sb.data.vertices]
bpy.ops.wm.open_mainfile(filepath=dst)
db = bpy.data.objects['Body']; dw = db.matrix_world
kd = KDTree(len(pos))
for i, p in enumerate(pos):
    kd.insert(p, i)
kd.balance()
for n in names:
    if n not in db.vertex_groups:
        db.vertex_groups.new(name=n)
worst = 0.0; changed = 0
for v in db.data.vertices:
    p = dw @ v.co; co, i, d = kd.find(p); worst = max(worst, d)
    old = {db.vertex_groups[e.group].name: e.weight for e in v.groups}
    if any(abs(old.get(k, 0) - W[i].get(k, 0)) > 1e-4 for k in set(old) | set(W[i])):
        changed += 1
    for e in list(v.groups):
        db.vertex_groups[e.group].remove([v.index])
    for k, w in W[i].items():
        db.vertex_groups[k].add([v.index], w, 'REPLACE')
print('SYNCWEIGHTS vertices', len(db.data.vertices), 'changed', changed, 'max match distance mm', round(worst * 1000, 3))
bpy.ops.wm.save_as_mainfile(filepath=dst)
