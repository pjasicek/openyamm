"""Demon head rig on work/clean_v2.blend -> work/rig_v1.blend. Forward -Y, up +Z, the head's left +X.

Bones:
  Body      hover root at the head's centre (moves, bobs, tilts the whole head)
  Cranium   everything but the jaw; pivot at the head's centre (look node, upper body root)
  Jaw       hinge across the back of the mouth (HINGE), tail to the chin; + X rotation opens the mouth
Sockets (non-deform bones, exported as nodes): Socket_Eye_Left / Socket_Eye_Right just in front of the eyes (eye glow),
Socket_Mouth in the opening between the tooth rows, on the Cranium (release point of the spell).

Weights (two bones, summing to 1):
  face shell and mouth interior (parts 0, 10): the jaw weight is a product of three smooth steps: below the mouth's
    middle plane (z < 0.30 by 2-3 cm), in front of the hinge (y < 0.06), inside the mouth's width (|x| < 0.30),
    then three Laplacian passes along the shell's edges so the cheeks stretch instead of creasing;
  lower teeth (part 9) the jaw, upper teeth (part 8) the cranium;
  the loose spikes, cheek nubs and tendrils rigidly the jaw weight of the shell vertex nearest to it (the bloodsucker rule: tendrils
    under the chin follow the jaw, the lower cheek spikes partly); horns, ridges, crest and eyes the cranium.
Also measures the jaw's closing range: the angle at which the lower row first comes within 3 mm of the upper row or
the palate (work/rig_info.json 'jaw_close_deg')."""
import bpy, bmesh, os, json, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'work', 'clean_v2.blend'))
mesh = bpy.data.objects['Head']; me = mesh.data
info = json.load(open(os.path.join(HERE, 'work', 'head_info.json')))
HINGE = Vector((0.0, 0.0, 0.300))
MOUTH = Vector((0.0, -0.262, 0.300))

co = np.array([tuple(v.co) for v in me.vertices])
fp = np.zeros(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', fp)
vpart = -np.ones(len(co), np.int32)
for p, k in zip(me.polygons, fp):
    for v in p.vertices:
        vpart[v] = k


def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


shell = (vpart == 0) | (vpart == 10)
w = np.zeros(len(co))
x, y, z = co[:, 0], co[:, 1], co[:, 2]
wz = ss(0.02, -0.03, z - HINGE.z)
wy = ss(0.06, -0.06, y)
wx = ss(0.30, 0.18, np.abs(x))
w[shell] = (wz * wy * wx)[shell]
# Laplacian passes on the shell
edges = np.array([tuple(e.vertices) for e in me.edges])
se = edges[shell[edges[:, 0]] & shell[edges[:, 1]]]
for it in range(3):
    acc = np.zeros(len(co)); cnt = np.zeros(len(co))
    np.add.at(acc, se[:, 0], w[se[:, 1]]); np.add.at(acc, se[:, 1], w[se[:, 0]])
    np.add.at(cnt, se[:, 0], 1); np.add.at(cnt, se[:, 1], 1)
    upd = shell & (cnt > 0)
    w[upd] = 0.5 * w[upd] + 0.5 * acc[upd] / cnt[upd]
w[vpart == 9] = 1.0
w[vpart == 8] = 0.0
# loose pieces (not shell, not teeth): rigid, the nearest shell vertex's weight
adj = [[] for _ in range(len(co))]
for a, b in edges:
    adj[a].append(b); adj[b].append(a)
label = -np.ones(len(co), int); comps = []
for s in range(len(co)):
    if label[s] >= 0:
        continue
    st = [s]; label[s] = len(comps); idx = []
    while st:
        u = st.pop(); idx.append(u)
        for v in adj[u]:
            if label[v] < 0:
                label[v] = len(comps); st.append(v)
    comps.append(np.array(idx))
kd = KDTree(int(shell.sum()))
shell_idx = np.where(shell)[0]
for i, k in enumerate(shell_idx):
    kd.insert(Vector(co[k]), i)
kd.balance()
piece_w = {}
for c in comps:
    parts = set(vpart[c].tolist())
    if parts & {0, 10, 8, 9}:
        continue
    if not parts & {3, 6, 7}:          # ridges, horns, crest and eyes stay on the cranium
        w[c] = 0.0
        continue
    best = (1e9, 0.0)
    for k in c:
        _, j, d = kd.find(Vector(co[k]))
        if d < best[0]:
            best = (d, w[shell_idx[j]])
    w[c] = best[1]
    p = sorted(parts)[0]
    piece_w.setdefault(p, []).append(round(float(best[1]), 3))
print('PIECE jaw weights by part', {k: v for k, v in piece_w.items() if max(v) > 0.01})

# rig
cran = co[shell]
centre = Vector(((co.min(0) + co.max(0)) / 2).tolist()); centre.x = 0.0
chin = Vector((0.0, float(co[vpart == 0][:, 1].min()) + 0.05, float(co[vpart == 0][:, 2].min()) + 0.06))
arm = bpy.data.armatures.new('Demon_Rig')
rig = bpy.data.objects.new('Demon_Rig', arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
for o in bpy.data.objects: o.select_set(o == rig)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.edit_bones


def bone(name, head, tail, parent=None, deform=True):
    b = eb.new(name); b.head = head; b.tail = tail; b.parent = parent; b.use_deform = deform
    d = (tail - head).normalized()
    b.align_roll(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, -1, 0)))
    return b


body = bone('Body', centre, centre + Vector((0, 0, 0.2)))
cr = bone('Cranium', centre, centre + Vector((0, -0.25, 0)), body)
bone('Jaw', HINGE, chin, cr)
eyes = {'Left': Vector(info['eye_left']), 'Right': Vector(info['eye_right'])}
for s, e in eyes.items():
    sock = e + Vector((0, -0.02, 0))
    bone(f'Socket_Eye_{s}', sock, sock + Vector((0, -0.03, 0)), cr, deform=False)
bone('Socket_Mouth', MOUTH, MOUTH + Vector((0, -0.03, 0)), cr, deform=False)
bpy.ops.object.mode_set(mode='OBJECT')
gj = mesh.vertex_groups.new(name='Jaw'); gc = mesh.vertex_groups.new(name='Cranium')
for i, wi in enumerate(w):
    if wi > 1e-4:
        gj.add([i], float(wi), 'REPLACE')
    if wi < 1 - 1e-4:
        gc.add([i], float(1 - wi), 'REPLACE')
mod = mesh.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
mesh.parent = rig

# jaw closing range: rotate the jaw-weighted lower row (rigid, weight 1) about the hinge's X axis
upper = co[vpart == 8]
palate = co[shell & (w < 0.05) & (np.abs(co[:, 0]) < 0.2) & (co[:, 2] > 0.3) & (co[:, 1] < -0.02)]
ku = KDTree(len(upper) + len(palate))
for i, p in enumerate(np.vstack([upper, palate])):
    ku.insert(Vector(p), i)
ku.balance()
lower = co[vpart == 9] - np.array(HINGE)
close = None; table = []
for deg10 in range(0, -301, -5):
    a = math.radians(deg10 / 10)
    R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    pts = lower @ R.T + np.array(HINGE)
    dmin = min(ku.find(Vector(p))[2] for p in pts)
    table.append((deg10 / 10, round(dmin * 100, 2)))
    if close is None and dmin < 0.003:
        close = deg10 / 10 + 0.5
print('JAW clearance (deg, cm)', table[::4], 'closes at', close)
out = {'centre': list(centre), 'hinge': list(HINGE), 'chin': list(chin), 'mouth': list(MOUTH),
       'jaw_close_deg': close, 'clearance': table, 'height': float(co[:, 2].max()),
       'shell_jaw_weight_p50_p90': [float(np.percentile(w[shell], 50)), float(np.percentile(w[shell], 90))]}
json.dump(out, open(os.path.join(HERE, 'work', 'rig_info.json'), 'w'), indent=1)
print('RIGGED bones', len(arm.bones), 'jaw verts', int((w > 0.5).sum()))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'work', 'rig_v1.blend'))
